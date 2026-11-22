"""E5: chấm giám khảo mù trên cặp vá lỗi nhân Linux, TRƯỚC (pre) và SAU (post) mốc kiến thức của giám khảo.

Chạy từ exp5_line_labels:
    python thu_nghiem/5g_cham_mu_llm_manh/e5_score.py --out_dir thu_nghiem/5g_cham_mu_llm_manh/e5_out
Đọc thu_nghiem/5g_cham_mu_llm_manh/e5_key.json, e5_pairs.jsonl và các file e5_<model>_Bnn.jsonl.  Chỉ dùng thư viện chuẩn.

Luật đọc đã ghi trước khi chấm (NHAT_KY.md, mục E5):
    Net(post) >= +30%  -> người đọc mạnh quyết được từ thân hàm cả trên bản vá chưa từng thấy (bế tắc là NĂNG LỰC)
    Net(post) <= +15% trong khi Net(pre) cao -> E2 là trí nhớ; giả thuyết giới hạn thông tin đứng vững
    ở giữa -> chưa phân định
"""
import argparse
import difflib
import json
import math
import os
import random
import re

HERE = os.path.dirname(os.path.abspath(__file__))


def jl(p):
    with open(p, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def is_vuln(r):
    return str(r.get("verdict", "")).upper().startswith("VULN")


def pval(r):
    try:
        return float(r.get("p", 50))
    except Exception:
        return 50.0


def pair_stats(pairs, thr=None):
    """pairs: list of (rv, rf).  thr=None dùng verdict; ngược lại dùng p >= thr."""
    n = len(pairs)
    c = {"PC": 0, "PV": 0, "PB": 0, "PR": 0}
    for rv, rf in pairs:
        a = is_vuln(rv) if thr is None else pval(rv) >= thr
        b = is_vuln(rf) if thr is None else pval(rf) >= thr
        c["PC" if a and not b else "PV" if a and b else "PB" if not a and not b else "PR"] += 1
    return {k: v / n * 100 for k, v in c.items()} if n else None


def net_of(pairs, thr=None):
    s = pair_stats(pairs, thr)
    return s["PC"] - s["PR"]


def rank_of(pairs):
    return sum(1.0 if pval(v) > pval(f) else (0.5 if pval(v) == pval(f) else 0.0) for v, f in pairs) / len(pairs) * 100


def boot(pairs, fn, rng, B=4000):
    vals = []
    for _ in range(B):
        vals.append(fn([pairs[rng.randrange(len(pairs))] for _ in pairs]))
    vals.sort()
    return vals[int(0.025 * B)], vals[int(0.975 * B)]


def boot_diff(pa, pb, fn, rng, B=4000):
    vals = []
    for _ in range(B):
        a = [pa[rng.randrange(len(pa))] for _ in pa]
        b = [pb[rng.randrange(len(pb))] for _ in pb]
        vals.append(fn(a) - fn(b))
    vals.sort()
    return vals[int(0.025 * B)], vals[int(0.975 * B)]


def changed_region(func_v, func_f):
    """Vùng dòng (1-based, trong bản LỖI) bị bản vá đụng tới: dòng bị xoá/sửa, hoặc điểm chèn."""
    A, B = func_v.split("\n"), func_f.split("\n")
    lines = set()
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        if i1 == i2:                     # chèn thuần: neo vào hai dòng kề điểm chèn
            lines.update((i1, i1 + 1))
        else:
            lines.update(range(i1 + 1, i2 + 1))
    return {x for x in lines if 1 <= x <= len(A)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("--tol", type=int, default=2)
    ap.add_argument("--key", default="e5_key.json", help="e5_key.json hoặc e6_key.json")
    ap.add_argument("--prefix", default="e5", help="tiền tố file kết quả: e5 hoặc e6")
    a = ap.parse_args()
    key = json.load(open(os.path.join(HERE, a.key), encoding="utf-8"))
    items = key["items"]
    recs = {r["sha"]: r for r in jl(os.path.join(HERE, "e5_pairs.jsonl"))}
    rng = random.Random(11)

    runs = {}
    bad = 0
    for fn in sorted(os.listdir(a.out_dir)):
        m = re.match(r"^" + re.escape(a.prefix) + r"_([a-z0-9]+)_B(\d+)\.jsonl$", fn)
        if not m:
            continue
        for l in open(os.path.join(a.out_dir, fn), encoding="utf-8"):
            l = l.strip()
            if not l:
                continue
            try:
                r = json.loads(l)
            except Exception:
                bad += 1
                continue
            if r.get("id") in items:
                runs.setdefault(m.group(1), {})[r["id"]] = r
    if bad:
        print(f"(bỏ {bad} dòng không phải JSON)")

    by_sha = {}
    for fid, it in items.items():
        by_sha.setdefault(it["sha"], {})[it["target"]] = fid

    def med(v):
        v = sorted(v)
        return v[len(v) // 2] if v else float("nan")

    for model, res in runs.items():
        print(f"################ giám khảo {model}: {len(res)}/{len(items)} hàm có phán quyết")
        miss = sorted({it["batch"] for fid, it in items.items() if fid not in res})
        if miss:
            print("   thiếu ở lô:", ", ".join(miss))
        groups = {}
        for sha, d in by_sha.items():
            if 1 in d and 0 in d and d[1] in res and d[0] in res:
                groups.setdefault(recs[sha]["group"], []).append((sha, res[d[1]], res[d[0]]))

        allp = [pval(r) for r in res.values()]
        t_med = med(allp)
        out = {}
        for g in ("pre", "post"):
            trip = groups.get(g, [])
            if not trip:
                continue
            pairs = [(v, f) for _, v, f in trip]
            s = pair_stats(pairs)
            net = s["PC"] - s["PR"]
            lo, hi = boot(pairs, net_of, rng)
            rk = rank_of(pairs)
            rlo, rhi = boot(pairs, rank_of, rng)
            sm = pair_stats(pairs, t_med)
            out[g] = pairs
            tag = "TRƯỚC mốc (2024-12..2025-04)" if g == "pre" else "SAU mốc (2026-08..2026-10)"
            print(f"\n== nhóm {g}: {tag}, {len(pairs)} cặp đủ hai bản")
            print(f"   theo verdict : P-C {s['PC']:.1f} | P-V {s['PV']:.1f} | P-B {s['PB']:.1f} | P-R {s['PR']:.1f} | "
                  f"Net {net:+.1f} [{lo:+.1f}; {hi:+.1f}]")
            print(f"   ngưỡng p>={t_med:.0f} (trung vị chung): P-C {sm['PC']:.1f} | P-V {sm['PV']:.1f} | P-B {sm['PB']:.1f} | "
                  f"P-R {sm['PR']:.1f} | Net {sm['PC'] - sm['PR']:+.1f}")
            print(f"   xếp hạng theo p (bản lỗi > bản vá): {rk:.1f} [{rlo:.1f}; {rhi:.1f}]")
            fv = sum(1 for v, _ in pairs if is_vuln(v)) / len(pairs) * 100
            ff = sum(1 for _, f in pairs if is_vuln(f)) / len(pairs) * 100
            mpv = sum(pval(v) for v, _ in pairs) / len(pairs)
            mpf = sum(pval(f) for _, f in pairs) / len(pairs)
            print(f"   báo lỗi: bản lỗi {fv:.1f}% / bản vá {ff:.1f}% | p trung bình: bản lỗi {mpv:.1f} / bản vá {mpf:.1f}")
            both = [r for pr in pairs for r in pr]
            rc = {}
            for r in both:
                k = str(r.get("recognized", "no")).strip().lower()
                rc[k] = rc.get(k, 0) + 1
            nn = sum(1 for r in both if str(r.get("needs", "")).strip().lower() in ("none", "")) / len(both) * 100
            print(f"   tự khai nhận ra: {rc} | needs=none {nn:.1f}%")
            # định vị: dòng nghi ngờ nhất của bản lỗi có nằm trong vùng bản vá đụng tới không
            hit = flagged = right = 0
            for sha, v, f in trip:
                reg = changed_region(recs[sha]["func_v"], recs[sha]["func_f"])
                try:
                    ln = int(v.get("line", 0))
                except Exception:
                    ln = 0
                ok = ln > 0 and any(abs(ln - x) <= a.tol for x in reg)
                if is_vuln(v):
                    flagged += 1
                    hit += ok
                    if ok and not is_vuln(f):
                        right += 1
            if flagged:
                print(f"   định vị: trong {flagged} bản lỗi bị báo, dòng nghi ngờ nằm trong vùng vá ±{a.tol}: {hit / flagged * 100:.1f}% "
                      f"| P-C 'đúng lý do' {right / len(pairs) * 100:.1f}% số cặp")
            # theo kiểu bản vá
            for kind in ("add_only", "modify", "del_only"):
                sub = [(v, f) for sha, v, f in trip if recs[sha]["kind"] == kind]
                if len(sub) >= 5:
                    ss = pair_stats(sub)
                    print(f"   kiểu {kind:<8} n={len(sub):2d}: P-C {ss['PC']:.1f} | P-V {ss['PV']:.1f} | P-B {ss['PB']:.1f} | "
                          f"P-R {ss['PR']:.1f} | Net {ss['PC'] - ss['PR']:+.1f}")
            # theo việc tự khai nhận ra CVE ở ít nhất một bản
            for lab, cond in (("có bản tự khai 'cve'", True), ("không bản nào khai 'cve'", False)):
                sub = [(v, f) for v, f in pairs
                       if (any(str(r.get("recognized", "")).lower() == "cve" for r in (v, f))) == cond]
                if len(sub) >= 5:
                    ss = pair_stats(sub)
                    print(f"   {lab:<26} n={len(sub):2d}: Net {ss['PC'] - ss['PR']:+.1f}")
        if "pre" in out and "post" in out:
            d = net_of(out["pre"]) - net_of(out["post"])
            lo, hi = boot_diff(out["pre"], out["post"], net_of, rng)
            dr = rank_of(out["pre"]) - rank_of(out["post"])
            rlo, rhi = boot_diff(out["pre"], out["post"], rank_of, rng)
            print(f"\n== Net(pre) - Net(post) = {d:+.1f} [{lo:+.1f}; {hi:+.1f}]  (cỡ hiệu ứng ghi nhớ trong cùng một nguồn)")
            print(f"== Rank(pre) - Rank(post) = {dr:+.1f} [{rlo:+.1f}; {rhi:+.1f}]")
            np_ = net_of(out["post"])
            verdict = ("NĂNG LỰC (Net(post) >= +30)" if np_ >= 30 else
                       "GIỚI HẠN THÔNG TIN đứng vững (Net(post) <= +15)" if np_ <= 15 else "CHƯA PHÂN ĐỊNH (+15 < Net(post) < +30)")
            print(f"== theo luật đã ghi trước: {verdict}")
        # mốc tham chiếu không cần mô hình: bản dài hơn là bản vá?
        for g in ("pre", "post"):
            trip = groups.get(g, [])
            if trip:
                lr = sum(1.0 if len(recs[s]["func_v"]) < len(recs[s]["func_f"]) else
                         (0.5 if len(recs[s]["func_v"]) == len(recs[s]["func_f"]) else 0.0) for s, _, _ in trip) / len(trip) * 100
                print(f"   mốc 'bản ngắn hơn là bản lỗi' ({g}): xếp hạng {lr:.1f}")


if __name__ == "__main__":
    main()
