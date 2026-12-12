"""E7: cặp hàm (bản lỗi / bản vá) của các dự án C/C++ NGOÀI nhân Linux, trước và sau mốc kiến thức giám khảo.

Vì sao: E5 chỉ có nhân Linux, nơi gần như mọi bản sửa lỗi đều được cấp CVE.  E7 lặp lại trên CVE của các dự án
khác (gần phân bố PrimeVul hơn) để biết kết luận của E5 có riêng cho nhân Linux hay không.

Nguồn (công khai):
  * NVD API 2.0 (services.nvd.nist.gov): CVE theo ngày công bố, lấy các tham chiếu dạng
    github.com/<owner>/<repo>/commit/<sha>; chỉ giữ CVE có đúng MỘT commit GitHub; bỏ kho nhân Linux.
  * GitHub API qua `gh api` (chỉ đọc, kho công khai): nội dung commit và hai phiên bản file.

Luật chọn: trong commit, đúng MỘT file mã C/C++ (.c/.cc/.cpp/.cxx) bị sửa (file test, tài liệu, changelog được
phép đổi kèm; file mã khác thì loại) và mọi dòng thay đổi của file đó nằm trong đúng MỘT hàm.

Hai bước, đều chạy lại được (có cache, mỗi lần dừng sau --max_seconds):
    python thu_nghiem/5g_cham_mu_llm_manh/e7_collect.py nvd --cache <dir>
    python thu_nghiem/5g_cham_mu_llm_manh/e7_collect.py gh  --cache <dir> --out thu_nghiem/5g_cham_mu_llm_manh/e7_pairs.jsonl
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
import urllib.parse
import urllib.request

WINDOWS = {
    "post": ("2026-08-10T00:00:00.000Z", "2026-11-21T00:00:00.000Z"),
    "pre": ("2024-12-15T00:00:00.000Z", "2025-04-10T00:00:00.000Z"),
}
COMMIT_RE = re.compile(r"https?://github\.com/([^/\s]+)/([^/\s]+)/commit/([0-9a-f]{7,40})")
CODE_EXT = (".c", ".cc", ".cpp", ".cxx")
OTHER_CODE_EXT = (".h", ".hh", ".hpp", ".hxx", ".inc", ".py", ".go", ".rs", ".java", ".js", ".ts", ".php", ".rb", ".cs",
                  ".m", ".mm", ".swift", ".kt", ".S", ".s", ".asm", ".pl", ".lua", ".y", ".l")
TESTISH = re.compile(r"(^|/)(tests?|testing|fuzz(ing)?|unittests?|t|regress|examples?|docs?|doc|man)(/|$)", re.I)


# ---------------------------------------------------------------- tìm hàm ở mức cao nhất (C, C++ đơn giản)
def strip_code(src):
    """Thay comment, chuỗi, ký tự và dòng tiền xử lý bằng khoảng trắng; giữ nguyên độ dài và xuống dòng."""
    out = list(src)
    i, n = 0, len(src)
    bol = True
    while i < n:
        c = src[i]
        if bol and c in " \t":
            i += 1
            continue
        if bol and c == "#":                              # dòng tiền xử lý (kể cả nối dòng bằng \)
            while i < n:
                if src[i] == "\n":
                    if i > 0 and src[i - 1] == "\\":
                        i += 1
                        continue
                    break
                out[i] = " "
                i += 1
            continue
        bol = False
        if c == "\n":
            bol = True
            i += 1
        elif c == "/" and i + 1 < n and src[i + 1] == "/":
            while i < n and src[i] != "\n":
                out[i] = " "
                i += 1
        elif c == "/" and i + 1 < n and src[i + 1] == "*":
            j = src.find("*/", i + 2)
            j = n if j < 0 else j + 2
            for k in range(i, j):
                if src[k] != "\n":
                    out[k] = " "
            i = j
        elif c in "\"'":
            q = c
            j = i + 1
            while j < n and src[j] != q and src[j] != "\n":
                j += 2 if src[j] == "\\" else 1
            for k in range(i + 1, min(j, n)):
                if src[k] != "\n":
                    out[k] = " "
            i = min(j, n) + 1
        else:
            i += 1
    return "".join(out)


NOT_FUNC = re.compile(r"^\s*(typedef|class|namespace|template\s*<[^>]*>\s*(class|struct))\b")
TRANSPARENT = re.compile(r"^\s*(namespace\b[^(]*|extern\s*)$")


def spans(src):
    """[(dòng đầu, dòng cuối, tên, header)] của các hàm ở mức cao nhất (0-based, tính cả hai đầu)."""
    s = strip_code(src)
    line_of = [0] * (len(s) + 1)
    ln = 0
    for i, ch in enumerate(s):
        line_of[i] = ln
        if ch == "\n":
            ln += 1
    line_of[len(s)] = ln
    out = []
    depth = 0
    stack = []                     # với mỗi '{' đang mở: True nếu là namespace / extern "C" (trong suốt)
    boundary = 0
    cur = None
    paren = 0
    for i, ch in enumerate(s):
        if ch == "(":
            paren += 1
        elif ch == ")":
            paren = max(0, paren - 1)
        elif ch == "{":
            if depth == 0 and paren == 0:
                header = s[boundary:i]
                hs = " ".join(header.replace('"', " ").split())
                if TRANSPARENT.match(hs) or hs in ("", ):
                    transparent = bool(TRANSPARENT.match(hs))
                    stack.append(transparent)
                    if transparent:
                        boundary = i + 1
                        continue
                    depth += 1
                    continue
                stack.append(False)
                depth += 1
                m = re.search(r"([A-Za-z_~][\w:~]*)\s*\(", hs)
                # phần sau dấu ')' cuối chỉ được là const/noexcept/... hoặc macro thuộc tính viết hoa
                tail = hs[hs.rfind(")") + 1:].split() if ")" in hs else ["?"]
                tail_ok = len(hs) < 600 and all(t in ("const", "noexcept", "override", "final") or re.fullmatch(r"[A-Z_][A-Z0-9_]*", t)
                                                for t in tail)
                eq_outside = "=" in re.sub(r"\([^()]*\)", "", re.sub(r"\([^()]*\)", "", hs))
                if m and tail_ok and not NOT_FUNC.match(hs) and not eq_outside:
                    start = boundary
                    while start < i and s[start] in " \t\r\n":
                        start += 1
                    cur = (line_of[start], m.group(1), hs)
                else:
                    cur = None
            else:
                stack.append(False)
                depth += 1
        elif ch == "}":
            if not stack:
                continue
            transparent = stack.pop()
            if transparent:
                boundary = i + 1
                continue
            depth = max(0, depth - 1)
            if depth == 0:
                if cur is not None:
                    out.append((cur[0], line_of[i], cur[1], cur[2]))
                cur = None
                boundary = i + 1
                paren = 0
        elif ch == ";" and depth == 0 and paren == 0:
            boundary = i + 1
    return out


def find_span(sp, lo, hi):
    for h, e, name, header in sp:
        if lo == hi:
            if h < lo <= e:
                return (h, e, name, header)
        elif h <= lo and hi - 1 <= e:
            return (h, e, name, header)
    return None


def code_only(s):
    return re.sub(r"\s+", "", strip_code(s))


# ---------------------------------------------------------------- bước 1: NVD
def step_nvd(a):
    os.makedirs(a.cache, exist_ok=True)
    t0 = time.time()
    last = 0.0
    for g, (d0, d1) in WINDOWS.items():
        start = 0
        total = None
        while total is None or start < total:
            fp = os.path.join(a.cache, f"nvd_{g}_{start:06d}.json")
            if os.path.exists(fp):
                j = json.load(open(fp, encoding="utf-8"))
            else:
                if time.time() - t0 > a.max_seconds:
                    print(f"dừng vì hết thời gian; chạy lại để tải tiếp ({g}, startIndex {start})")
                    return
                wait = 6.5 - (time.time() - last)
                if wait > 0:
                    time.sleep(wait)
                q = urllib.parse.urlencode({"pubStartDate": d0, "pubEndDate": d1, "resultsPerPage": 2000, "startIndex": start})
                req = urllib.request.Request("https://services.nvd.nist.gov/rest/json/cves/2.0?" + q,
                                             headers={"User-Agent": "research-script"})
                try:
                    with urllib.request.urlopen(req, timeout=90) as r:
                        raw = r.read()
                except Exception as e:
                    print(f"lỗi tải ({g}, {start}): {e}")
                    return
                last = time.time()
                j = json.loads(raw)
                slim = {"totalResults": j.get("totalResults", 0), "items": []}
                for v in j.get("vulnerabilities", []):
                    c = v["cve"]
                    refs = sorted({m.group(0) for r_ in c.get("references", []) for m in [COMMIT_RE.search(r_.get("url", ""))] if m})
                    if not refs:
                        continue
                    desc = next((d["value"] for d in c.get("descriptions", []) if d.get("lang") == "en"), "")
                    cwe = sorted({d["value"] for w in c.get("weaknesses", []) for d in w.get("description", []) if d.get("value", "").startswith("CWE-")})
                    slim["items"].append({"cve": c["id"], "published": c.get("published", "")[:10], "refs": refs, "desc": desc[:400], "cwe": cwe})
                json.dump(slim, open(fp, "w", encoding="utf-8"))
                j = slim
                print(f"   tải {g} startIndex {start}: {len(j['items'])} CVE có commit GitHub / tổng {j['totalResults']}")
            total = j["totalResults"]
            start += 2000
    cands = {}
    for g in WINDOWS:
        lst = []
        for fn in sorted(os.listdir(a.cache)):
            if fn.startswith(f"nvd_{g}_"):
                for it in json.load(open(os.path.join(a.cache, fn), encoding="utf-8"))["items"]:
                    shas = {}
                    for u in it["refs"]:
                        m = COMMIT_RE.search(u)
                        shas[m.group(3)[:12]] = (m.group(1), re.sub(r"\.git$", "", m.group(2)), m.group(3))
                    if len(shas) != 1:
                        continue
                    owner, repo, sha = next(iter(shas.values()))
                    if repo.lower() in ("linux", "linux-stable", "linux-next") or owner.lower() == "torvalds":
                        continue
                    lst.append({"cve": it["cve"], "published": it["published"], "owner": owner, "repo": repo, "sha": sha,
                                "desc": it["desc"], "cwe": it["cwe"]})
        cands[g] = lst
        print(f"nhóm {g}: {len(lst)} CVE có đúng một commit GitHub (ngoài nhân Linux)")
    json.dump(cands, open(os.path.join(a.cache, "candidates.json"), "w", encoding="utf-8"))


# ---------------------------------------------------------------- bước 2: GitHub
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


def step_lang(a):
    """Ngôn ngữ chính của từng kho ứng viên (GraphQL, 60 kho mỗi lần gọi) -> <cache>/repo_lang.json.

    Dùng để bỏ sớm các kho không phải C/C++ thay vì tốn một lần gọi API cho mỗi commit.
    """
    t0 = time.time()
    cands = json.load(open(os.path.join(a.cache, "candidates.json"), encoding="utf-8"))
    path = os.path.join(a.cache, "repo_lang.json")
    lang = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    repos = sorted({f"{c['owner']}/{c['repo']}".lower() for L in cands.values() for c in L})
    todo = [r for r in repos if r not in lang]
    ok_name = re.compile(r"^[A-Za-z0-9_.-]+$")
    for i in range(0, len(todo), 60):
        if time.time() - t0 > a.max_seconds:
            break
        chunk = todo[i:i + 60]
        parts = []
        for j, r in enumerate(chunk):
            o, n = r.split("/", 1)
            if not (ok_name.match(o) and ok_name.match(n)):
                lang[r] = "?"
                continue
            parts.append(f'r{j}: repository(owner: "{o}", name: "{n}") {{ primaryLanguage {{ name }} }}')
        if not parts:
            continue
        p = subprocess.run(["gh", "api", "graphql", "-f", "query=query { " + " ".join(parts) + " }"], capture_output=True)
        try:
            data = json.loads(p.stdout).get("data") or {}
        except Exception:
            data = {}
        for j, r in enumerate(chunk):
            if r in lang:
                continue
            v = data.get(f"r{j}")
            lang[r] = ((v or {}).get("primaryLanguage") or {}).get("name") or ("-" if f"r{j}" in data else "?")
        json.dump(lang, open(path, "w", encoding="utf-8"))
    cnt = {}
    for v in lang.values():
        cnt[v] = cnt.get(v, 0) + 1
    print(f"đã biết ngôn ngữ của {len(lang)}/{len(repos)} kho | {time.time() - t0:.0f}s")
    print("   phân bố:", sorted(cnt.items(), key=lambda x: -x[1])[:14])
    for g, L in cands.items():
        n = sum(1 for c in L if lang.get(f"{c['owner']}/{c['repo']}".lower()) in ("C", "C++"))
        print(f"   nhóm {g}: {n}/{len(L)} ứng viên thuộc kho C/C++")


def step_gh(a):
    t0 = time.time()
    cands = json.load(open(os.path.join(a.cache, "candidates.json"), encoding="utf-8"))
    lp = os.path.join(a.cache, "repo_lang.json")
    if os.path.exists(lp):
        lang = json.load(open(lp, encoding="utf-8"))
        for g in cands:
            cands[g] = [c for c in cands[g] if lang.get(f"{c['owner']}/{c['repo']}".lower()) in ("C", "C++")]
            print(f"nhóm {g}: {len(cands[g])} ứng viên thuộc kho có ngôn ngữ chính là C/C++")
    rng = random.Random(a.seed)
    for g in cands:
        rng.shuffle(cands[g])
    done = {}
    if os.path.exists(a.out):
        for l in open(a.out, encoding="utf-8"):
            if l.strip():
                r = json.loads(l)
                done[r["sha"]] = r
    stat_path = os.path.join(a.cache, "_status.json")
    status = json.load(open(stat_path)) if os.path.exists(stat_path) else {}
    out = open(a.out, "a", encoding="utf-8", newline="\n")
    limits = {"post": (a.post_from, "9999-12-31"), "pre": (a.pre_from, a.pre_to)}

    def process(g, c):
        sha = c["sha"]
        tag = f"{c['owner']}__{c['repo']}__{sha[:16]}"
        raw = gh([f"repos/{c['owner']}/{c['repo']}/commits/{sha}"], os.path.join(a.cache, tag + ".commit.json"))
        if raw is None:
            return "api_fail", None
        try:
            cj = json.loads(raw)
            date = cj["commit"]["author"]["date"][:10]
            cdate = cj["commit"]["committer"]["date"][:10]
        except Exception:
            return "api_fail", None
        lo, hi = limits[g]
        if not (lo <= min(date, cdate) and max(date, cdate) <= hi):
            return "date", None
        files = cj.get("files", [])
        code = []
        for f in files:
            fn = f["filename"]
            if TESTISH.search(fn):
                continue
            if fn.endswith(CODE_EXT):
                code.append(f)
            elif fn.endswith(OTHER_CODE_EXT):
                return "other_code_file", None
        if len(cj.get("parents", [])) != 1 or len(code) != 1 or code[0].get("status") != "modified":
            return "not_single_c_file", None
        path = code[0]["filename"]
        par = cj["parents"][0]["sha"]
        qp = urllib.parse.quote(path)
        post = gh([f"repos/{c['owner']}/{c['repo']}/contents/{qp}?ref={cj['sha']}"], os.path.join(a.cache, tag + ".post.c"), raw=True)
        pre = gh([f"repos/{c['owner']}/{c['repo']}/contents/{qp}?ref={par}"], os.path.join(a.cache, tag + ".pre.c"), raw=True)
        if post is None or pre is None:
            return "content_fail", None
        ta = pre.decode("utf-8", "replace").replace("\r\n", "\n")
        tb = post.decode("utf-8", "replace").replace("\r\n", "\n")
        A, B = ta.split("\n"), tb.split("\n")
        try:
            sa, sb = spans(ta), spans(tb)
        except Exception:
            return "parse_fail", None
        ops = [o for o in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes() if o[0] != "equal"]
        fa = fb = None
        n_del = n_add = 0
        for _, i1, i2, j1, j2 in ops:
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
        return "ok", {"group": g, "cve": c["cve"], "published": c["published"], "project": f"{c['owner']}/{c['repo']}",
                      "sha": cj["sha"], "tag": tag, "date": date, "commit_date": cdate, "path": path, "name": fa[2],
                      "title": cj["commit"]["message"].split("\n")[0][:160], "desc": c["desc"], "cwe": c["cwe"],
                      "n_del": n_del, "n_add": n_add,
                      "kind": "add_only" if n_del == 0 else ("del_only" if n_add == 0 else "modify"),
                      "func_v": fv, "func_f": ff}

    from concurrent.futures import ThreadPoolExecutor
    for g in ("post", "pre"):
        have = sum(1 for r in done.values() if r["group"] == g)
        per_proj = {}
        for r in done.values():
            if r["group"] == g:
                per_proj[r["project"]] = per_proj.get(r["project"], 0) + 1
        todo = [c for c in cands.get(g, []) if c["sha"] not in status]
        k = 0
        with ThreadPoolExecutor(a.workers) as ex:
            while have < a.target and k < len(todo) and time.time() - t0 < a.max_seconds:
                chunk = todo[k:k + a.workers * 2]
                k += len(chunk)
                for c, (st, rec) in zip(chunk, ex.map(lambda c: process(g, c), chunk)):
                    status[c["sha"]] = st
                    if rec is None:
                        continue
                    if rec["sha"] in done:
                        status[c["sha"]] = "duplicate"
                    elif have >= a.target:
                        status[c["sha"]] = "ok_surplus"
                    elif per_proj.get(rec["project"], 0) >= a.max_per_project:
                        status[c["sha"]] = "ok_project_cap"
                    else:
                        out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                        out.flush()
                        done[rec["sha"]] = rec
                        per_proj[rec["project"]] = per_proj.get(rec["project"], 0) + 1
                        have += 1
        print(f"nhóm {g}: đã có {have} cặp; còn {len(todo) - k} ứng viên chưa xét")
    out.close()
    json.dump(status, open(stat_path, "w"))
    cnt = {}
    for v in status.values():
        cnt[v] = cnt.get(v, 0) + 1
    print("trạng thái ứng viên đã xét:", cnt, f"| {time.time() - t0:.0f}s")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["nvd", "lang", "gh"])
    ap.add_argument("--cache", required=True)
    ap.add_argument("--out", default="")
    ap.add_argument("--post_from", default="2026-08-01")
    ap.add_argument("--pre_from", default="2024-11-01")
    ap.add_argument("--pre_to", default="2025-04-30")
    ap.add_argument("--target", type=int, default=45)
    ap.add_argument("--max_per_project", type=int, default=4)
    ap.add_argument("--min_chars", type=int, default=400)
    ap.add_argument("--cap", type=int, default=12000)
    ap.add_argument("--seed", type=int, default=20261125)
    ap.add_argument("--max_seconds", type=int, default=95)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    if a.step == "nvd":
        step_nvd(a)
    elif a.step == "lang":
        step_lang(a)
    else:
        step_gh(a)


if __name__ == "__main__":
    main()
