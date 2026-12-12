"""Thu THÊM cặp hàm (bản lỗi / bản vá) trước và sau mốc kiến thức, đúng luật chọn của 5g, bỏ các mức trần.

Vì sao: bộ 148 cặp (`inputs/post_cutoff_148_pairs.jsonl`) có bản vá DÀI hơn bản lỗi ở 129/148 cặp, nên một mô hình
chỉ nhận ra "mã mới thêm" cũng được điểm cao.  5g dừng ở 45 cặp mỗi nhóm (và 4 cặp mỗi dự án ở E7) trong khi bể
ứng viên lớn hơn.  Script này xét HẾT bể ứng viên đó và giữ mọi cặp qua luật lọc (bản vá dài hơn, bằng, ngắn hơn),
trừ các cặp đã nằm trong bộ 148.  Không chọn tay, không nhìn điểm của mô hình nào.

Nguồn và luật lọc: y như `thu_nghiem/5g_cham_mu_llm_manh/e5_collect.py` (nhân Linux) và `e7_collect.py` (dự án
khác); các hàm tách hàm (`spans`, `find_span`, `code_only`) và hằng số được import từ hai file đó.
  e5: CVE của nhân Linux (vulns.git) có đúng một file .c; commit sửa đúng một file, mọi dòng đổi trong một hàm.
      post: CVE năm 2026, bản sửa vào mainline >= 7.3, ngày tác giả và ngày commit >= 2026-08-01.
      pre : CVE năm 2025, bản sửa vào mainline 6.13..6.15, ngày tác giả trong 2024-11-01..2025-04-30,
            ngày commit <= 2025-04-30.
  e7: CVE trên NVD có đúng một commit GitHub, kho không phải nhân Linux, ngôn ngữ chính C/C++; commit sửa đúng
      một file .c/.cc/.cpp/.cxx (file test/tài liệu được đổi kèm), mọi dòng đổi trong một hàm.
      post: CVE công bố 2026-08-10..2026-11-21, ngày tác giả và ngày commit >= 2026-08-01.
      pre : CVE công bố 2024-12-15..2025-04-10, ngày tác giả và ngày commit trong 2024-11-01..2025-04-30.
  chung: hai bản của hàm đều dài 400..12000 ký tự; bỏ thay đổi chỉ-comment / chỉ-khoảng-trắng.

Khác 5g (cố ý):
  * không có trần 45 cặp mỗi nhóm, không có trần 4 cặp mỗi dự án (file tóm tắt ghi số cặp nếu áp lại trần dự án);
  * thứ tự xét vẫn là thứ tự xáo trộn theo hạt giống của 5g (e5: 20261121, e7: 20261125) để chạy lại ra cùng file;
  * bỏ cặp trùng với bộ 148 (cùng sha, hoặc cùng CVE + tên hàm, hoặc cùng hai thân hàm) và trùng lẫn nhau.

Cache (vùng không commit): `colab/work/pairs_cache/{e5,e7}/`.  Trả lời thô của GitHub được lưu ở đó nên chạy lại
không tốn mạng.  Danh sách ứng viên: `e5/candidates.json` (dựng từ `--vulns`, một bản clone của
https://git.kernel.org/pub/scm/linux/security/vulns.git) và `e7/candidates.json` + `e7/repo_lang.json` (nếu thiếu
thì tự gọi bước `nvd` và `lang` của `e7_collect.py`; NVD không khoá: 1 lần gọi mỗi 6,5 giây).

Đầu ra:
  inputs/post_cutoff_more_pairs.jsonl          cùng khoá với bộ 148; pair_id đánh số nối tiếp bộ 148
  inputs/post_cutoff_more_pairs_summary.json   bể ứng viên, trạng thái từng bước lọc, bảng dài hơn/bằng/ngắn hơn
`complete` trong file tóm tắt là false nếu còn ứng viên chưa xét (hết thời gian, hết hạn mức API, lỗi mạng);
khi đó chạy lại cùng lệnh để xét tiếp.  Xét hết bể cần khoảng 9.000-10.000 lần gọi GitHub trong khi hạn mức là
5.000 lần mỗi giờ, nên phải chạy ít nhất hai lần cách nhau một giờ.  Thứ tự xét: e7_post, e7_pre, e5_pre, e5_post;
phần đã xét của mỗi nhóm luôn là một đoạn đầu của thứ tự xáo trộn (tức một mẫu ngẫu nhiên của bể), và file đầu ra
được ghi lại toàn bộ sau mỗi lần chạy (pair_id của cặp cũ không đổi khi xét thêm).

Ví dụ (chạy từ experiments/exp5_line_labels, cần lệnh `gh` đã đăng nhập; chỉ thư viện chuẩn):
    python collect_more_post_pairs.py --vulns <thư mục clone vulns.git>
    python collect_more_post_pairs.py --offline        # chỉ đếm từ cache, không gọi mạng
"""
import argparse
import collections
import difflib
import json
import os
import random
import re
import subprocess
import sys
import threading
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
G5 = os.path.join(HERE, "thu_nghiem", "5g_cham_mu_llm_manh")
sys.path.insert(0, G5)
sys.dont_write_bytecode = True      # không sinh __pycache__ trong thư mục 5g

import e5_collect as e5  # noqa: E402
import e7_collect as e7  # noqa: E402

E5_REPO = e5.REPO
E5_SEED = 20261121          # mặc định --seed của e5_collect.py
E7_SEED = 20261125          # mặc định --seed của e7_collect.py
SOURCES = ("e5_pre", "e5_post", "e7_pre", "e7_post")     # thứ tự của bộ 148
KEYS = ("pair_id", "source", "cve", "project", "commit_date", "sha", "path", "name", "kind", "func_v", "func_f")
OK = "ok"
NOT_EXAMINED = "not_examined"
TRANSIENT = ("api_fail", "content_fail", NOT_EXAMINED)


def load_jsonl(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def length_class(fv, ff):
    """Bản vá so với bản lỗi, theo số ký tự."""
    return "longer" if len(ff) > len(fv) else ("equal" if len(ff) == len(fv) else "shorter")


# ---------------------------------------------------------------- gọi GitHub có cache, có đếm hạn mức
class Net:
    def __init__(self, offline, max_calls, deadline):
        self.offline = offline
        self.left = max_calls
        self.deadline = deadline
        self.calls = 0
        self.stop = False            # bật khi GitHub báo hết hạn mức
        self.lock = threading.Lock()

    def gh(self, args, cache_path, raw=False, start=False):
        """Như `gh()` của 5g (cùng tên file cache) nhưng trả thêm lý do khi hỏng.

        Trả (bytes, None) khi có dữ liệu; (None, "gone") khi GitHub trả 404/422 (commit hoặc file không còn),
        lỗi này được ghi vào `<cache_path>.gone` để không gọi lại; (None, "skip") khi offline / hết hạn mức /
        hết giờ; (None, "fail") cho lỗi tạm thời khác.  Hạn mức và giờ chỉ chặn lần gọi ĐẦU của một ứng viên
        (`start=True`): ứng viên đã bắt đầu thì được xét cho xong, nên phần đã xét luôn là một đoạn đầu của
        thứ tự xáo trộn.
        """
        if os.path.exists(cache_path):
            with open(cache_path, "rb") as fh:
                return fh.read(), None
        if os.path.exists(cache_path + ".gone"):
            return None, "gone"
        with self.lock:
            if self.offline or self.stop or (start and (self.left <= 0 or time.time() > self.deadline)):
                return None, "skip"
            self.left -= 1
            self.calls += 1
        cmd = ["gh", "api"]
        if raw:
            cmd += ["-H", "Accept: application/vnd.github.raw"]
        p = subprocess.run(cmd + args, capture_output=True)
        if p.returncode != 0:
            msg = (p.stderr or b"").decode("utf-8", "replace") + (p.stdout or b"")[:300].decode("utf-8", "replace")
            if re.search(r"HTTP (404|422)", msg):
                with open(cache_path + ".gone", "w", encoding="utf-8") as fh:
                    fh.write(msg.strip()[:500])
                return None, "gone"
            if re.search(r"rate limit", msg, re.I):
                self.stop = True             # dừng hẳn, lần chạy sau xét tiếp
            return None, "fail"
        with open(cache_path, "wb") as fh:
            fh.write(p.stdout)
        return p.stdout, None


def single_function_pair(A, B, sa, sb, find_span):
    """Phần chung của e5/e7: mọi khối thay đổi phải nằm trong đúng một hàm cùng tên ở hai bản."""
    ops = [o for o in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes() if o[0] != "equal"]
    fa = fb = None
    n_del = n_add = 0
    for _, i1, i2, j1, j2 in ops:
        xa, xb = find_span(sa, i1, i2), find_span(sb, j1, j2)
        if xa is None or xb is None or (fa and xa != fa) or (fb and xb != fb):
            return None
        fa, fb = xa, xb
        n_del += i2 - i1
        n_add += j2 - j1
    if fa is None or fa[2] != fb[2]:
        return None
    fv = "\n".join(A[fa[0]:fa[1] + 1])
    ff = "\n".join(B[fb[0]:fb[1] + 1])
    kind = "add_only" if n_del == 0 else ("del_only" if n_add == 0 else "modify")
    return fa[2], fv, ff, kind


# ---------------------------------------------------------------- e5: nhân Linux
def e5_candidates_from_vulns(vulns):
    """Chép nguyên luật `candidates()` trong e5_collect.py (CVE có đúng một file .c, đúng dải phiên bản sửa)."""
    def candidates(year, ver_ok):
        d = os.path.join(vulns, "cve", "published", str(year))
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
            res.append({"cve": fn[:-5], "sha": sha, "path": files[0], "fixver": fixver})
        return res

    def major_minor(v):
        m = re.match(r"(\d+)\.(\d+)", v)
        return (int(m.group(1)), int(m.group(2))) if m else (0, 0)

    head = ""
    p = subprocess.run(["git", "-C", vulns, "log", "-1", "--format=%H %cI"], capture_output=True)
    if p.returncode == 0:
        head = p.stdout.decode("utf-8", "replace").strip()
    return {"vulns_head": head,
            "post": candidates(2026, lambda v: major_minor(v) >= (7, 3)),
            "pre": candidates(2025, lambda v: (6, 13) <= major_minor(v) <= (6, 15))}


def e5_process(net, a, cache, g, c):
    sha = c["sha"]
    raw, err = net.gh([f"repos/{E5_REPO}/commits/{sha}"], os.path.join(cache, sha + ".commit.json"),
                      start=True)
    if raw is None:
        return {"gone": "api_gone", "skip": NOT_EXAMINED}.get(err, "api_fail"), None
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
    post, e1 = net.gh([f"repos/{E5_REPO}/contents/{path}?ref={sha}"], os.path.join(cache, sha + ".post.c"), raw=True)
    pre, e2 = net.gh([f"repos/{E5_REPO}/contents/{path}?ref={par}"], os.path.join(cache, sha + ".pre.c"), raw=True)
    if post is None or pre is None:
        errs = {e1, e2}
        return ("content_gone" if "gone" in errs else NOT_EXAMINED if "skip" in errs else "content_fail"), None
    A = pre.decode("utf-8", "replace").split("\n")
    B = post.decode("utf-8", "replace").split("\n")
    got = single_function_pair(A, B, e5.spans(A), e5.spans(B), e5.find_span)
    if got is None:
        return "not_single_function", None
    name, fv, ff, kind = got
    if e5.code_only(fv) == e5.code_only(ff):
        return "comment_only", None
    if not (a.min_chars <= len(fv) <= a.cap and a.min_chars <= len(ff) <= a.cap):
        return "length", None
    return OK, {"cve": c["cve"], "project": E5_REPO, "date": date, "commit_date": cdate, "sha": sha, "path": path,
                "name": name, "kind": kind, "func_v": fv, "func_f": ff}


# ---------------------------------------------------------------- e7: dự án khác
def e7_process(net, a, cache, g, c):
    sha = c["sha"]
    tag = f"{c['owner']}__{c['repo']}__{sha[:16]}"
    raw, err = net.gh([f"repos/{c['owner']}/{c['repo']}/commits/{sha}"], os.path.join(cache, tag + ".commit.json"),
                      start=True)
    if raw is None:
        return {"gone": "api_gone", "skip": NOT_EXAMINED}.get(err, "api_fail"), None
    try:
        cj = json.loads(raw)
        date = cj["commit"]["author"]["date"][:10]
        cdate = cj["commit"]["committer"]["date"][:10]
    except Exception:
        return "api_bad_json", None
    lo, hi = (a.post_from, "9999-12-31") if g == "post" else (a.pre_from, a.pre_to)
    if not (lo <= min(date, cdate) and max(date, cdate) <= hi):
        return "date", None
    code = []
    for f in cj.get("files", []):
        fn = f["filename"]
        if e7.TESTISH.search(fn):
            continue
        if fn.endswith(e7.CODE_EXT):
            code.append(f)
        elif fn.endswith(e7.OTHER_CODE_EXT):
            return "other_code_file", None
    if len(cj.get("parents", [])) != 1 or len(code) != 1 or code[0].get("status") != "modified":
        return "not_single_c_file", None
    path = code[0]["filename"]
    par = cj["parents"][0]["sha"]
    qp = urllib.parse.quote(path)
    base = f"repos/{c['owner']}/{c['repo']}/contents/{qp}?ref="
    post, e1 = net.gh([base + cj["sha"]], os.path.join(cache, tag + ".post.c"), raw=True)
    pre, e2 = net.gh([base + par], os.path.join(cache, tag + ".pre.c"), raw=True)
    if post is None or pre is None:
        errs = {e1, e2}
        return ("content_gone" if "gone" in errs else NOT_EXAMINED if "skip" in errs else "content_fail"), None
    ta = pre.decode("utf-8", "replace").replace("\r\n", "\n")
    tb = post.decode("utf-8", "replace").replace("\r\n", "\n")
    try:
        sa, sb = e7.spans(ta), e7.spans(tb)
    except Exception:
        return "parse_fail", None
    got = single_function_pair(ta.split("\n"), tb.split("\n"), sa, sb, e7.find_span)
    if got is None:
        return "not_single_function", None
    name, fv, ff, kind = got
    if e7.code_only(fv) == e7.code_only(ff):
        return "comment_only", None
    if not (a.min_chars <= len(fv) <= a.cap and a.min_chars <= len(ff) <= a.cap):
        return "length", None
    return OK, {"cve": c["cve"], "project": f"{c['owner']}/{c['repo']}", "date": date, "commit_date": cdate,
                "sha": cj["sha"], "path": path, "name": name, "kind": kind, "func_v": fv, "func_f": ff}


# ---------------------------------------------------------------- chính
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--cache", default=os.path.join(HERE, "colab", "work", "pairs_cache"))
    ap.add_argument("--vulns", default="", help="bản clone vulns.git; chỉ cần khi chưa có <cache>/e5/candidates.json")
    ap.add_argument("--base", default=os.path.join(HERE, "inputs", "post_cutoff_148_pairs.jsonl"))
    ap.add_argument("--out", default=os.path.join(HERE, "inputs", "post_cutoff_more_pairs.jsonl"))
    ap.add_argument("--summary", default=os.path.join(HERE, "inputs", "post_cutoff_more_pairs_summary.json"))
    ap.add_argument("--post_from", default="2026-08-01")
    ap.add_argument("--pre_from", default="2024-11-01")
    ap.add_argument("--pre_to", default="2025-04-30")
    ap.add_argument("--min_chars", type=int, default=400)
    ap.add_argument("--cap", type=int, default=12000)
    ap.add_argument("--project_cap", type=int, default=4, help="chỉ để ĐẾM trong file tóm tắt (trần dự án của 5g)")
    ap.add_argument("--max_api_calls", type=int, default=4500, help="số lần gọi GitHub tối đa trong một lần chạy")
    ap.add_argument("--max_seconds", type=int, default=2400)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--offline", action="store_true", help="không gọi mạng, chỉ dùng cache")
    a = ap.parse_args()
    t0 = time.time()
    c5, c7 = os.path.join(a.cache, "e5"), os.path.join(a.cache, "e7")
    os.makedirs(c5, exist_ok=True)
    os.makedirs(c7, exist_ok=True)

    # 1) danh sách ứng viên, đúng thứ tự xáo trộn của 5g
    p5 = os.path.join(c5, "candidates.json")
    if not os.path.exists(p5):
        if not a.vulns:
            sys.exit(f"thiếu {p5}; chạy lại với --vulns <bản clone vulns.git> để dựng danh sách ứng viên e5")
        json.dump(e5_candidates_from_vulns(a.vulns), open(p5, "w", encoding="utf-8"))
    j5 = json.load(open(p5, encoding="utf-8"))
    cand5 = {"post": list(j5["post"]), "pre": list(j5["pre"])}
    rng = random.Random(E5_SEED)
    for g in cand5:                                         # thứ tự post rồi pre, như e5_collect.py
        rng.shuffle(cand5[g])

    p7, pl = os.path.join(c7, "candidates.json"), os.path.join(c7, "repo_lang.json")
    if not a.offline and not os.path.exists(p7):
        e7.step_nvd(argparse.Namespace(cache=c7, max_seconds=a.max_seconds))
    if not a.offline and os.path.exists(p7) and not os.path.exists(pl):
        e7.step_lang(argparse.Namespace(cache=c7, max_seconds=a.max_seconds))
    if not (os.path.exists(p7) and os.path.exists(pl)):
        sys.exit(f"thiếu {p7} hoặc {pl}; chạy lại (không --offline) để tải danh sách CVE từ NVD")
    j7 = json.load(open(p7, encoding="utf-8"))
    lang = json.load(open(pl, encoding="utf-8"))
    n7_all = {g: len(j7[g]) for g in j7}
    cand7 = {g: [c for c in j7[g] if lang.get(f"{c['owner']}/{c['repo']}".lower()) in ("C", "C++")] for g in j7}
    rng = random.Random(E7_SEED)
    for g in cand7:                                         # thứ tự khoá của candidates.json (post, pre)
        rng.shuffle(cand7[g])

    # 2) xét mọi ứng viên
    budget = a.max_api_calls
    if not a.offline:
        p = subprocess.run(["gh", "api", "rate_limit", "--jq", ".resources.core.remaining"], capture_output=True)
        try:
            budget = min(budget, int(p.stdout.decode().strip()) - 150)
        except ValueError:
            sys.exit("không đọc được hạn mức GitHub (`gh api rate_limit`); kiểm tra `gh auth status`")
        print(f"hạn mức GitHub cho lần chạy này: {budget} lần gọi", flush=True)
    net = Net(a.offline, budget, t0 + a.max_seconds)
    # nhóm rẻ trước, nhóm lớn nhất (e5_post) sau cùng: nếu hết hạn mức thì chỉ nhóm cuối còn dở
    jobs = [("e7_" + g, cand7[g], lambda c, g=g: e7_process(net, a, c7, g, c)) for g in ("post", "pre")]
    jobs += [("e5_" + g, cand5[g], lambda c, g=g: e5_process(net, a, c5, g, c)) for g in ("pre", "post")]
    results = {}
    with ThreadPoolExecutor(a.workers) as ex:
        for src, cands, fn in jobs:
            res = []
            for i, r in enumerate(ex.map(fn, cands), 1):
                res.append(r)
                if i % 200 == 0:
                    print(f"   {src}: {i}/{len(cands)} | đạt {sum(1 for st, _ in res if st == OK)} | "
                          f"gọi GitHub {net.calls} | {time.time() - t0:.0f}s", flush=True)
            results[src] = list(zip(cands, res))
            cnt = collections.Counter(st for st, _ in res)
            print(f"{src}: {len(cands)} ứng viên -> {dict(cnt)} | gọi GitHub {net.calls} | {time.time() - t0:.0f}s", flush=True)

    # 3) bỏ trùng với bộ 148 và trùng lẫn nhau; kiểm lại rằng luật ở đây dựng lại đúng các cặp của bộ 148
    base = load_jsonl(a.base)
    base_by_sha = {r["sha"]: r for r in base}
    base_cve_name = {(r["cve"], r["name"]) for r in base}
    seen_text = {(r["func_v"], r["func_f"]) for r in base}
    seen_sha = set()
    base_n = collections.Counter(r["source"] for r in base)
    base_proj = collections.Counter((r["source"], r["project"].lower()) for r in base)
    rows, status, summary_src = [], {}, {}
    reproduced, mismatched = set(), []
    for src in SOURCES:
        kept = []
        st_cnt = collections.Counter()
        capped = 0
        proj_n = collections.Counter({p: n for (s, p), n in base_proj.items() if s == src})
        for c, (st, rec) in results[src]:
            if rec is not None:
                b = base_by_sha.get(rec["sha"])
                if b is not None:
                    st = "in_148"
                    if b["source"] == src and (b["func_v"], b["func_f"]) == (rec["func_v"], rec["func_f"]):
                        reproduced.add(b["pair_id"])
                    else:
                        mismatched.append(b["pair_id"])
                elif rec["sha"] in seen_sha:
                    st = "dup_sha"
                elif (rec["cve"], rec["name"]) in base_cve_name:
                    st = "dup_cve_name_148"
                elif (rec["func_v"], rec["func_f"]) in seen_text:
                    st = "dup_text"
                else:
                    seen_sha.add(rec["sha"])
                    seen_text.add((rec["func_v"], rec["func_f"]))
                    kept.append(rec)
                    if proj_n[rec["project"].lower()] < a.project_cap:
                        proj_n[rec["project"].lower()] += 1
                        capped += 1
            st_cnt[st] += 1
            status[f"{src}|{c['cve']}|{c['sha']}"] = st
        for i, rec in enumerate(kept):
            row = {"pair_id": f"{src}_{base_n[src] + i:03d}", "source": src}
            row.update({k: rec[k] for k in KEYS[2:]})
            rows.append(row)
        lc = collections.Counter(length_class(r["func_v"], r["func_f"]) for r in kept)
        sts = [st for _, (st, _) in results[src]]
        n_exam = sum(1 for st in sts if st not in TRANSIENT)
        prefix = next((i for i, st in enumerate(sts) if st in TRANSIENT), len(sts))
        summary_src[src] = {
            "candidates": len(results[src]),
            "candidates_examined": n_exam,
            "examined_is_prefix_of_seeded_order": prefix == n_exam,
            "status": dict(sorted(st_cnt.items())),
            "new_pairs": len(kept),
            "fix_vs_vuln_chars": {k: lc.get(k, 0) for k in ("longer", "equal", "shorter")},
            "kind": dict(collections.Counter(r["kind"] for r in kept)),
            "commit_date_min": min((r["commit_date"] for r in kept), default=""),
            "commit_date_max": max((r["commit_date"] for r in kept), default=""),
            "author_date_min": min((r["date"] for r in kept), default=""),
            "author_date_max": max((r["date"] for r in kept), default=""),
            "projects": len({r["project"].lower() for r in kept}),
            f"new_pairs_if_project_cap_{a.project_cap}_incl_148": capped if src.startswith("e7") else None,
            "in_148_file": base_n[src],
        }

    # 4) tự kiểm trước khi ghi
    lo_hi = {"pre": (a.pre_from, a.pre_to), "post": (a.post_from, "9999-12-31")}
    problems = []
    if len({r["pair_id"] for r in rows} | {r["pair_id"] for r in base}) != len(rows) + len(base):
        problems.append("pair_id trùng")
    for r in rows:
        lo, hi = lo_hi[r["source"].split("_")[1]]
        if set(r) != set(KEYS):
            problems.append(f"{r['pair_id']}: sai khoá")
        if not r["func_v"].strip() or not r["func_f"].strip():
            problems.append(f"{r['pair_id']}: thiếu thân hàm")
        if r["func_v"] == r["func_f"]:
            problems.append(f"{r['pair_id']}: hai bản giống hệt")
        if not (lo <= r["commit_date"] <= hi):
            problems.append(f"{r['pair_id']}: ngày commit {r['commit_date']} ngoài cửa sổ")
        if r["sha"] in base_by_sha or (r["cve"], r["name"]) in base_cve_name:
            problems.append(f"{r['pair_id']}: trùng bộ 148")
    # cùng một thân hàm là "bản vá" của cặp này và "bản lỗi" của cặp khác (hàm bị vá hai lần liên tiếp): nhãn
    # mâu thuẫn; chỉ GHI LẠI, không bỏ (không chọn tay).  Tính trên cả bộ 148 lẫn cặp mới.
    as_v, as_f, by_func = {}, {}, collections.defaultdict(list)
    for r in base + rows:
        as_v[r["func_v"]] = r["pair_id"]
        as_f[r["func_f"]] = r["pair_id"]
        by_func[(r["project"].lower(), r["path"], r["name"])].append(r["pair_id"])
    conflicts = sorted([as_f[t], as_v[t]] for t in as_v if t in as_f)
    repeated = sorted(v for v in by_func.values() if len(v) > 1)
    left = sum(n for s in summary_src.values() for k, n in s["status"].items() if k in TRANSIENT)
    not_reproduced = sorted({r["pair_id"] for r in base} - reproduced)

    with open(a.out, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    json.dump(status, open(os.path.join(a.cache, "more_status.json"), "w", encoding="utf-8"), indent=0)
    tot = collections.Counter()
    for s in summary_src.values():
        tot.update(s["fix_vs_vuln_chars"])
    summary = {
        "script": "collect_more_post_pairs.py",
        "generated": time.strftime("%Y-%m-%d %H:%M:%S"),
        "complete": left == 0,
        "candidates_not_examined_or_failed": left,
        "rules": {"post_from": a.post_from, "pre_from": a.pre_from, "pre_to": a.pre_to, "min_chars": a.min_chars,
                  "cap_chars": a.cap, "e5_fixver": {"post": ">=7.3 (CVE 2026)", "pre": "6.13..6.15 (CVE 2025)"},
                  "e7_nvd_published": e7.WINDOWS, "e5_seed": E5_SEED, "e7_seed": E7_SEED,
                  "group_cap": None, "project_cap": None},
        "vulns_head": j5.get("vulns_head", ""),
        "e7_nvd_candidates_before_language_filter": n7_all,
        "base_file": os.path.basename(a.base),
        "base_pairs_reproduced_identically": len(reproduced),
        "base_pairs_not_reproduced": not_reproduced,
        "base_pairs_text_mismatch": sorted(set(mismatched)),
        "out_file": os.path.basename(a.out),
        "out_rows": len(rows),
        "out_fix_vs_vuln_chars": dict(tot),
        "by_source": summary_src,
        "same_text_fixed_in_one_pair_vulnerable_in_another": conflicts,
        "functions_with_more_than_one_pair": repeated,
        "self_check_problems": problems,
        "github_calls_this_run": net.calls,
    }
    json.dump(summary, open(a.summary, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print(f"\nghi {len(rows)} cặp mới -> {a.out}")
    print(f"{'nguồn':8s} {'ứng viên':>8s} {'đã xét':>7s} {'mới':>5s} {'dài hơn':>8s} {'bằng':>5s} {'ngắn hơn':>8s} {'dự án':>6s}  ngày commit")
    for src in SOURCES:
        s = summary_src[src]
        f = s["fix_vs_vuln_chars"]
        print(f"{src:8s} {s['candidates']:8d} {s['candidates_examined']:7d} {s['new_pairs']:5d} {f['longer']:8d} {f['equal']:5d} {f['shorter']:8d} "
              f"{s['projects']:6d}  {s['commit_date_min']}..{s['commit_date_max']}")
    print(f"bộ 148 dựng lại y nguyên: {len(reproduced)}/{len(base)}; lệch văn bản: {len(set(mismatched))}")
    print(f"thân hàm vừa là bản vá của cặp này vừa là bản lỗi của cặp khác: {len(conflicts)}; "
          f"hàm có hơn một cặp: {len(repeated)}")
    print(f"chưa xét / lỗi tạm thời: {left} ({'ĐỦ' if left == 0 else 'CHƯA ĐỦ, chạy lại để xét tiếp'}) | "
          f"gọi GitHub {net.calls} | {time.time() - t0:.0f}s")
    if problems:
        print("TỰ KIỂM HỎNG:", problems[:10])
        sys.exit(1)


if __name__ == "__main__":
    main()
