"""E2b: chấm giám khảo trên hàm ngoài cặp (U = lỗi lẻ, Bn = lành ngẫu nhiên, Bm = lành khớp độ dài với U).

Chạy từ exp5_line_labels:
    python thu_nghiem/5g_cham_mu_llm_manh/e2b_score.py --out_dir <thư mục chứa full_<model>_Bnn.jsonl>
Chỉ dùng thư viện chuẩn.
"""
import argparse
import json
import math
import os
import random
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))  # experiments/exp5_line_labels
import sys  # noqa: E402
sys.path.insert(0, ROOT)
import paths  # noqa: E402  (run name -> thu_nghiem/<experiment>/results)


def jl(p):
    with open(p, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def auc(pos, neg):
    if not pos or not neg:
        return float("nan")
    w = 0.0
    for a in pos:
        for b in neg:
            w += 1.0 if a > b else (0.5 if a == b else 0.0)
    return w / (len(pos) * len(neg))


def boot_auc(pos, neg, rng, B=2000):
    vals = []
    for _ in range(B):
        p = [pos[rng.randrange(len(pos))] for _ in pos]
        n = [neg[rng.randrange(len(neg))] for _ in neg]
        vals.append(auc(p, n))
    vals.sort()
    return vals[int(0.025 * B)], vals[int(0.975 * B)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out_dir", required=True)
    a = ap.parse_args()
    key = json.load(open(os.path.join(HERE, "e2b_key.json"), encoding="utf-8"))
    items = key["items"]
    rng = random.Random(7)

    runs = {}
    for fn in sorted(os.listdir(a.out_dir)):
        m = re.match(r"^full_([a-z0-9]+)_B(\d+)\.jsonl$", fn)
        if not m:
            continue
        for l in open(os.path.join(a.out_dir, fn), encoding="utf-8"):
            l = l.strip()
            if not l:
                continue
            try:
                r = json.loads(l)
            except Exception:
                continue
            if r.get("id") in items:
                runs.setdefault(m.group(1), {})[r["id"]] = r
    by_idx = {v["idx"]: (k, v) for k, v in items.items()}

    # điểm đã lưu của dự án trên cùng các hàm
    saved = {}
    base = paths.run_path("gd3_1_probe_qwen25_7b", "scores")
    for arm in ("probe_mixed_benign", "zero_shot_yesno", "mlp_len_orth", "probe_len_orth", "length_only"):
        fp = os.path.join(base, arm, "fulltest_scores.jsonl")
        if os.path.exists(fp):
            saved["q25_" + arm] = {r["idx"]: r["logit"] for r in jl(fp)}
    fp = paths.run_path("eval_pv1_best", "primevul_test_scores.jsonl")
    if os.path.exists(fp):
        saved["modernbert_pv1"] = {r["idx"]: r["logit"] for r in jl(fp)}

    def report(name, score_of):
        g = {"U": [], "Bn": [], "Bm": []}
        pairs = []
        for fid, it in items.items():
            s = score_of(fid, it)
            if s is None:
                continue
            g[it["group"]].append(s)
        for fid, it in items.items():
            if it["group"] == "Bm":
                su = score_of(by_idx[it["match"]][0], by_idx[it["match"]][1])
                sb = score_of(fid, it)
                if su is not None and sb is not None:
                    pairs.append((su, sb))
        if not g["U"] or not g["Bn"]:
            return
        a_nat = auc(g["U"], g["Bn"])
        a_mat = auc(g["U"], g["Bm"])
        lo1, hi1 = boot_auc(g["U"], g["Bn"], rng)
        lo2, hi2 = boot_auc(g["U"], g["Bm"], rng)
        win = sum(1.0 if u > b else (0.5 if u == b else 0.0) for u, b in pairs) / len(pairs) * 100 if pairs else float("nan")
        print(f"   {name:<22} n(U/Bn/Bm)={len(g['U'])}/{len(g['Bn'])}/{len(g['Bm'])} | ROC U-vs-Bn {a_nat:.3f} [{lo1:.3f};{hi1:.3f}] | "
              f"ROC U-vs-Bm (khớp độ dài) {a_mat:.3f} [{lo2:.3f};{hi2:.3f}] | thắng theo đôi khớp {win:.1f}%")

    print("################ Luật và mô hình đã lưu trên CÙNG mẫu")
    report("log(chars)", lambda fid, it: math.log(max(it["chars"], 1)))
    for nm, sc in saved.items():
        sign = -1.0 if nm == "q25_length_only" else 1.0
        report(nm, lambda fid, it, sc=sc, sign=sign: (sign * sc[it["idx"]] if it["idx"] in sc else None))

    for model, res in runs.items():
        print(f"\n################ giám khảo {model}: {len(res)}/{len(items)} hàm có phán quyết")
        miss = sorted({it["batch"] for fid, it in items.items() if fid not in res})
        if miss:
            print("   thiếu ở lô:", ", ".join(miss))
        report(f"p của {model}", lambda fid, it: (float(res[fid].get("p", 50)) if fid in res else None))
        for grp, label in (("U", "hàm lỗi lẻ"), ("Bn", "lành ngẫu nhiên"), ("Bm", "lành khớp độ dài")):
            rr = [res[fid] for fid, it in items.items() if it["group"] == grp and fid in res]
            if not rr:
                continue
            flag = sum(1 for r in rr if str(r.get("verdict", "")).upper().startswith("VULN")) / len(rr) * 100
            mp = sum(float(r.get("p", 50)) for r in rr) / len(rr)
            rec = sum(1 for r in rr if str(r.get("recognized", "no")).lower() == "cve") / len(rr) * 100
            nn = sum(1 for r in rr if str(r.get("needs", "")).strip().lower() in ("none", "")) / len(rr) * 100
            print(f"   {label:<18} n={len(rr):3d} | báo lỗi {flag:5.1f}% | p trung bình {mp:5.1f} | tự nhận 'nhớ CVE' {rec:5.1f}% | needs=none {nn:5.1f}%")
        # theo ngưỡng p: recall trên U tại mức báo nhầm trên Bn
        U = sorted((float(res[f].get("p", 50)) for f, it in items.items() if it["group"] == "U" and f in res), reverse=True)
        Bn = sorted((float(res[f].get("p", 50)) for f, it in items.items() if it["group"] == "Bn" and f in res), reverse=True)
        if U and Bn:
            for t in (90, 80, 70, 60, 50):
                print(f"   ngưỡng p>={t}: báo {sum(1 for x in U if x >= t) / len(U) * 100:5.1f}% hàm lỗi lẻ, "
                      f"{sum(1 for x in Bn if x >= t) / len(Bn) * 100:5.1f}% hàm lành ngẫu nhiên")


if __name__ == "__main__":
    main()
