"""E7: chấm giám khảo mù trên cặp C/C++ ngoài nhân Linux (sau mốc kiến thức), hai nhánh func / ctx.

Chạy từ exp5_line_labels:
    python thu_nghiem/5g_cham_mu_llm_manh/e7_score.py --out_dir thu_nghiem/5g_cham_mu_llm_manh/e7_out
Đọc e7_pairs.jsonl, e7f_key.json, e7c_key.json và các file e7f_<model>_Bnn.jsonl, e7c_<model>_Bnn.jsonl.

Luật đọc ghi trước (NHAT_KY.md): Net(func) <= +15 -> kết luận E5 không riêng cho nhân Linux; >= +30 -> E5 là đặc thù
nhân Linux.  Net(ctx) - Net(func) >= +20 -> kết luận E6 lặp lại được; <= +10 -> không lặp lại.
"""
import argparse
import json
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from e5_score import boot, changed_region, is_vuln, jl, net_of, pair_stats, pval, rank_of  # noqa: E402


def load(out_dir, prefix, items):
    res, bad = {}, 0
    for fn in sorted(os.listdir(out_dir)):
        if not re.match(r"^" + prefix + r"_[a-z0-9]+_B\d+\.jsonl$", fn):
            continue
        for l in open(os.path.join(out_dir, fn), encoding="utf-8"):
            l = l.strip()
            if not l:
                continue
            try:
                r = json.loads(l)
            except Exception:
                bad += 1
                continue
            if r.get("id") in items:
                res[r["id"]] = r
    return res, bad


def cls(v, f):
    a, b = is_vuln(v), is_vuln(f)
    return "PC" if a and not b else "PV" if a and b else "PB" if not a and not b else "PR"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("--tol", type=int, default=2)
    a = ap.parse_args()
    recs = {r["sha"]: r for r in jl(os.path.join(HERE, "e7_pairs.jsonl"))}
    rng = random.Random(17)
    arms = {}
    for arm, prefix, label in (("func", "e7f", "chỉ thân hàm"), ("ctx", "e7c", "thân hàm + ngữ cảnh cùng file")):
        kp = os.path.join(HERE, prefix + "_key.json")
        if not os.path.exists(kp):
            continue
        items = json.load(open(kp, encoding="utf-8"))["items"]
        res, bad = load(a.out_dir, prefix, items)
        by = {}
        for fid, it in items.items():
            by.setdefault(it["sha"], {})[it["target"]] = fid
        trip = {s: (res[d[1]], res[d[0]]) for s, d in by.items() if d.get(1) in res and d.get(0) in res}
        print(f"################ nhánh {arm} ({label}): {len(res)}/{len(items)} hàm có phán quyết, {len(trip)} cặp đủ hai bản"
              + (f", bỏ {bad} dòng hỏng" if bad else ""))
        miss = sorted({it["batch"] for fid, it in items.items() if fid not in res})
        if miss:
            print("   thiếu ở lô:", ", ".join(miss))
        if not trip:
            continue
        arms[arm] = (trip, items, by)
        pairs = list(trip.values())
        s = pair_stats(pairs)
        lo, hi = boot(pairs, net_of, rng)
        rlo, rhi = boot(pairs, rank_of, rng)
        n = len(pairs)
        print(f"   P-C {s['PC']:.1f} | P-V {s['PV']:.1f} | P-B {s['PB']:.1f} | P-R {s['PR']:.1f} | Net {s['PC'] - s['PR']:+.1f} [{lo:+.1f}; {hi:+.1f}]")
        print(f"   xếp hạng theo p: {rank_of(pairs):.1f} [{rlo:.1f}; {rhi:.1f}] | báo lỗi: bản lỗi {sum(is_vuln(v) for v, _ in pairs) / n * 100:.1f}% / "
              f"bản vá {sum(is_vuln(f) for _, f in pairs) / n * 100:.1f}% | p trung bình: {sum(pval(v) for v, _ in pairs) / n:.1f} / {sum(pval(f) for _, f in pairs) / n:.1f}")
        both = [r for pr in pairs for r in pr]
        rc = {}
        for r in both:
            k = str(r.get("recognized", "no")).strip().lower()
            rc[k] = rc.get(k, 0) + 1
        print(f"   tự khai nhận ra: {rc} | needs=none {sum(str(r.get('needs', '')).strip().lower() in ('none', '') for r in both) / len(both) * 100:.1f}%")
        flagged = hit = 0
        for sha, (v, f) in trip.items():
            if not is_vuln(v):
                continue
            flagged += 1
            reg = changed_region(recs[sha]["func_v"], recs[sha]["func_f"])
            try:
                ln = int(v.get("line", 0))
            except Exception:
                ln = 0
            hit += ln > 0 and any(abs(ln - x) <= a.tol for x in reg)
        if flagged:
            print(f"   định vị: {hit}/{flagged} bản lỗi bị báo có dòng nghi ngờ nằm trong vùng vá ±{a.tol}")
        lr = sum(1.0 if len(recs[s_]["func_v"]) < len(recs[s_]["func_f"]) else 0.5 if len(recs[s_]["func_v"]) == len(recs[s_]["func_f"]) else 0.0
                 for s_ in trip) / n * 100
        print(f"   mốc 'bản ngắn hơn là bản lỗi': xếp hạng {lr:.1f}")
        if arm == "ctx":
            for lab, cond in (("có ngữ cảnh", True), ("không có ngữ cảnh", False)):
                sub = [trip[s_] for s_, d in by.items() if s_ in trip and (items[d[1]]["ctx_lines"] > 0) == cond]
                if sub:
                    ss = pair_stats(sub)
                    print(f"   cặp {lab:<18} n={len(sub):2d}: P-C {ss['PC']:.1f} | Net {ss['PC'] - ss['PR']:+.1f}")
        np_ = s["PC"] - s["PR"]
        if arm == "func":
            print("== luật ghi trước: " + ("kết luận E5 KHÔNG riêng cho nhân Linux (Net <= +15)" if np_ <= 15 else
                                           "E5 là đặc thù nhân Linux (Net >= +30)" if np_ >= 30 else "CHƯA PHÂN ĐỊNH (+15 < Net < +30)"))
        print("   các bản bị báo lỗi (đọc tay lý do so với tên bản vá):")
        for sha, (v, f) in trip.items():
            r = recs[sha]
            if is_vuln(v):
                print(f"     [{cls(v, f)}] {r['cve']} {r['project']} {r['name']} | vá: {r['title'][:70]}\n          bản LỖI p={pval(v):.0f} nhận ra={v.get('recognized')}: {str(v.get('why'))[:170]}")
            if is_vuln(f):
                print(f"     [{cls(v, f)}] {r['cve']} {r['project']} {r['name']} | vá: {r['title'][:70]}\n          bản VÁ bị báo p={pval(f):.0f}: {str(f.get('why'))[:170]}")
    if "func" in arms and "ctx" in arms:
        tf, tc = arms["func"][0], arms["ctx"][0]
        common = [s for s in tf if s in tc]
        pf, pc = [tf[s] for s in common], [tc[s] for s in common]
        d = net_of(pc) - net_of(pf)
        vals, rv = [], []
        for _ in range(4000):
            idx = [rng.randrange(len(common)) for _ in common]
            vals.append(net_of([pc[i] for i in idx]) - net_of([pf[i] for i in idx]))
            rv.append(rank_of([pc[i] for i in idx]) - rank_of([pf[i] for i in idx]))
        vals.sort()
        rv.sort()
        print(f"\n################ so hai nhánh trên {len(common)} cặp chung")
        print(f"== Net(ctx) − Net(func) = {d:+.1f} [{vals[100]:+.1f}; {vals[3900]:+.1f}]")
        print(f"== Rank(ctx) − Rank(func) = {rank_of(pc) - rank_of(pf):+.1f} [{rv[100]:+.1f}; {rv[3900]:+.1f}]")
        print("== luật ghi trước: " + ("kết luận E6 LẶP LẠI được (>= +20)" if d >= 20 else "KHÔNG lặp lại (<= +10)" if d <= 10 else "CHƯA PHÂN ĐỊNH"))
        tr = {}
        for s in common:
            k = cls(*tf[s]) + "→" + cls(*tc[s])
            tr[k] = tr.get(k, 0) + 1
        print("   chuyển trạng thái func → ctx:", ", ".join(f"{k}: {v}" for k, v in sorted(tr.items(), key=lambda x: -x[1])))


if __name__ == "__main__":
    main()
