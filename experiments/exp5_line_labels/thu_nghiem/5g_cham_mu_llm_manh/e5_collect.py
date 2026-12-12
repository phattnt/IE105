"""E5: thu cặp hàm (bản lỗi / bản vá) của nhân Linux, TRƯỚC và SAU mốc kiến thức của giám khảo.

Vì sao: ở E2 giám khảo tự khai "nhận ra CVE" ở phần lớn hàm PrimeVul (CVE công khai từ trước 2024).
Muốn biết nó ĐỌC ra lỗi hay NHỚ bản vá thì phải thử trên bản vá nó không thể đã thấy.

Nguồn (đều công khai):
  * danh sách CVE của nhân Linux: git.kernel.org/pub/scm/linux/security/vulns.git (đã clone về --vulns);
    mỗi CVE có file .sha1 (commit sửa trên mainline) và .json (programFiles, phiên bản sửa);
  * nội dung commit và file: GitHub API của kho torvalds/linux, gọi qua `gh api` (chỉ đọc, kho công khai).

Luật chọn (giống cách PrimeVul gán nhãn): commit sửa đúng MỘT file .c và mọi dòng thay đổi nằm trong
đúng MỘT hàm.  Bản trước commit = "bản lỗi", bản sau commit = "bản vá".

Nhóm:
  post : commit có ngày tác giả >= --post_from (mặc định 2026-08-01; mốc kiến thức giám khảo: 06/2026)
  pre  : commit có ngày tác giả trong [--pre_from, --pre_to] (mặc định 2024-11-01 .. 2025-04-30)

Chạy nhiều lần được (có cache, mỗi lần dừng sau --max_seconds):
    python thu_nghiem/5g_cham_mu_llm_manh/e5_collect.py --vulns <dir vulns> --cache <dir cache> --out thu_nghiem/5g_cham_mu_llm_manh/e5_pairs.jsonl
Chỉ dùng thư viện chuẩn + lệnh `gh`.
"""
import argparse
import difflib
import json
import os
import random
import re
import subprocess
import time

REPO = "torvalds/linux"


def gh(args, cache_path, raw=False):
    if os.path.exists(cache_path):
        with open(cache_path, "rb") as fh:
            return fh.read()
    cmd = ["gh", "api"]
    if raw:
        cmd += ["-H", "Accept: application/vnd.github.raw"]
    cmd += args
    p = subprocess.run(cmd, capture_output=True)
    if p.returncode != 0:
        return None
    with open(cache_path, "wb") as fh:
        fh.write(p.stdout)
    return p.stdout


def spans(lines):
    """Các hàm kiểu nhân Linux: thân mở bằng '{' ở cột 0 và đóng bằng '}' ở cột 0."""
    out = []
    i = 0
    n = len(lines)
    while i < n:
        if lines[i].rstrip() == "{":
            h = i
            while h > 0:
                prev = lines[h - 1]
                s = prev.strip()
                if not s or s.endswith(";") or s.endswith("}") or s.startswith("#") or s.endswith("*/") or s.startswith("//"):
                    break
                h -= 1
            e = i + 1
            while e < n and not lines[e].startswith("}"):
                e += 1
            if e < n and h < i:
                header = " ".join(l.strip() for l in lines[h:i])
                m = re.search(r"([A-Za-z_]\w*)\s*\(", header)
                if m and not re.match(r"\s*(struct|enum|union|typedef)\b[^()]*$", header):
                    out.append((h, e, m.group(1), header))
            i = e + 1
        else:
            i += 1
    return out


def find_span(sp, lo, hi):
    """Hàm chứa trọn khoảng dòng [lo, hi) (hoặc điểm chèn lo nếu khoảng rỗng)."""
    for h, e, name, header in sp:
        if lo == hi:
            if h < lo <= e:
                return (h, e, name, header)
        elif h <= lo and hi - 1 <= e:
            return (h, e, name, header)
    return None


def code_only(s):
    s = re.sub(r"/\*.*?\*/", "", s, flags=re.S)
    s = re.sub(r"//[^\n]*", "", s)
    return re.sub(r"\s+", "", s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vulns", required=True)
    ap.add_argument("--cache", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--post_from", default="2026-08-01")
    ap.add_argument("--pre_from", default="2024-11-01")
    ap.add_argument("--pre_to", default="2025-04-30")
    ap.add_argument("--target", type=int, default=45, help="số cặp mỗi nhóm")
    ap.add_argument("--min_chars", type=int, default=400)
    ap.add_argument("--cap", type=int, default=12000)
    ap.add_argument("--seed", type=int, default=20261121)
    ap.add_argument("--max_seconds", type=int, default=95)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    os.makedirs(a.cache, exist_ok=True)
    t0 = time.time()

    # 1) ứng viên từ danh sách CVE: đúng một file .c, biết phiên bản mainline chứa bản sửa
    def candidates(year, ver_ok):
        d = os.path.join(a.vulns, "cve", "published", str(year))
        res = []
        for fn in sorted(os.listdir(d)):
            if not fn.endswith(".json"):
                continue
            try:
                j = json.load(open(os.path.join(d, fn), encoding="utf-8"))
            except Exception:
                continue
            aff = j["containers"]["cna"].get("affected", [])
            files = sorted({f for x in aff for f in x.get("programFiles", [])})
            if len(files) != 1 or not files[0].endswith(".c"):
                continue
            fixver = None
            for x in aff:
                for v in x.get("versions", []):
                    if v.get("versionType") == "original_commit_for_fix":
                        fixver = v.get("version")
            if fixver is None or not ver_ok(fixver):
                continue
            sp = os.path.join(d, fn[:-5] + ".sha1")
            if not os.path.exists(sp):
                continue
            sha = open(sp).read().strip().split()[0]
            res.append({"cve": fn[:-5], "sha": sha, "path": files[0], "fixver": fixver,
                        "title": j["containers"]["cna"].get("title", "")})
        return res

    def major_minor(v):
        m = re.match(r"(\d+)\.(\d+)", v)
        return (int(m.group(1)), int(m.group(2))) if m else (0, 0)

    cand = {
        "post": candidates(2026, lambda v: major_minor(v) >= (7, 3)),
        "pre": candidates(2025, lambda v: (6, 13) <= major_minor(v) <= (6, 15)),
    }
    rng = random.Random(a.seed)
    for g in cand:
        rng.shuffle(cand[g])
        print(f"nhóm {g}: {len(cand[g])} ứng viên (một file .c, đúng dải phiên bản)")

    done = {}
    if os.path.exists(a.out):
        for l in open(a.out, encoding="utf-8"):
            if l.strip():
                r = json.loads(l)
                done[r["sha"]] = r
    stat_path = os.path.join(a.cache, "_status.json")
    status = json.load(open(stat_path)) if os.path.exists(stat_path) else {}
    out = open(a.out, "a", encoding="utf-8", newline="\n")

    def process(g, c):
        """Trả về (trạng thái, bản ghi hoặc None) cho một ứng viên; chỉ đọc mạng và cache."""
        sha = c["sha"]
        raw = gh([f"repos/{REPO}/commits/{sha}"], os.path.join(a.cache, sha + ".commit.json"))
        if raw is None:
            return "api_fail", None
        cj = json.loads(raw)
        date = cj["commit"]["author"]["date"][:10]
        cdate = cj["commit"]["committer"]["date"][:10]
        files = cj.get("files", [])
        if g == "post" and min(date, cdate) < a.post_from:
            return "date", None
        if g == "pre" and not (a.pre_from <= date <= a.pre_to and cdate <= a.pre_to):
            return "date", None
        if len(cj.get("parents", [])) != 1 or len(files) != 1 or files[0].get("status") != "modified":
            return "not_single_file", None
        path = files[0]["filename"]
        par = cj["parents"][0]["sha"]
        post = gh([f"repos/{REPO}/contents/{path}?ref={sha}"], os.path.join(a.cache, sha + ".post.c"), raw=True)
        pre = gh([f"repos/{REPO}/contents/{path}?ref={par}"], os.path.join(a.cache, sha + ".pre.c"), raw=True)
        if post is None or pre is None:
            return "content_fail", None
        A = pre.decode("utf-8", "replace").split("\n")
        B = post.decode("utf-8", "replace").split("\n")
        sa, sb = spans(A), spans(B)
        ops = [o for o in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes() if o[0] != "equal"]
        fa = fb = None
        n_del = n_add = 0
        for tag, i1, i2, j1, j2 in ops:
            xa, xb = find_span(sa, i1, i2), find_span(sb, j1, j2)
            if xa is None or xb is None or (fa and xa != fa) or (fb and xb != fb):
                return "not_single_function", None
            fa, fb = xa, xb
            n_del += i2 - i1
            n_add += j2 - j1
        if fa is None or fa[2] != fb[2]:
            return "not_single_function", None
        fv = "\n".join(A[fa[0]:fa[1] + 1])
        ff = "\n".join(B[fb[0]:fb[1] + 1])
        if code_only(fv) == code_only(ff):
            return "comment_only", None
        if not (a.min_chars <= len(fv) <= a.cap and a.min_chars <= len(ff) <= a.cap):
            return "length", None
        return "ok", {"group": g, "cve": c["cve"], "sha": sha, "date": date, "commit_date": cdate, "fixver": c["fixver"],
                      "path": path, "name": fa[2], "title": c["title"], "n_del": n_del, "n_add": n_add,
                      "kind": "add_only" if n_del == 0 else ("del_only" if n_add == 0 else "modify"),
                      "func_v": fv, "func_f": ff}

    from concurrent.futures import ThreadPoolExecutor
    for g in ("post", "pre"):
        have = sum(1 for r in done.values() if r["group"] == g)
        todo = [c for c in cand[g] if c["sha"] not in done and c["sha"] not in status]
        k = 0
        with ThreadPoolExecutor(a.workers) as ex:
            while have < a.target and k < len(todo) and time.time() - t0 < a.max_seconds:
                chunk = todo[k:k + a.workers * 2]
                k += len(chunk)
                for c, (st, rec) in zip(chunk, ex.map(lambda c: process(g, c), chunk)):
                    status[c["sha"]] = st
                    if rec is not None and have < a.target:      # giữ đúng thứ tự xáo trộn theo hạt giống
                        out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                        out.flush()
                        done[c["sha"]] = rec
                        have += 1
                    elif rec is not None:
                        status[c["sha"]] = "ok_surplus"
        print(f"nhóm {g}: đã có {have} cặp")
    out.close()
    json.dump(status, open(stat_path, "w"))
    cnt = {}
    for v in status.values():
        cnt[v] = cnt.get(v, 0) + 1
    print("trạng thái ứng viên đã xét:", cnt, f"| {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
