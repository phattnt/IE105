"""Roadmap step E3 (thu_nghiem/5n_so_cap_canh_nhau): score the side-by-side runs and check the pre-set gate (local CPU).

Pair score s > 0 means the model points at the vulnerable version:
  direct: s = (raw[A = vulnerable] - raw[A = fixed]) / 2   (position bias cancels exactly)
  cot:    one order per pair, balanced; b = mean raw over all cot prompts (label-free); s = sign * (raw - b), sign = +1 if A is vulnerable
Accuracy = share of pairs with s > 0 (ties 0.5), bootstrap CI over pairs.  Reported next to the length rule
"the shorter version is vulnerable" on the same pairs, split by patch type (fix longer / shorter than the vulnerable version).
Gate (5n README): some branch with accuracy >= 75 on the 190 e7_post pairs, CI lower bound > 50, and >= 60 on their fix-shorter
pairs -> PASS (open E4);  every branch <= 60 -> STOP (close H10);  otherwise MIDDLE.

    python score_e3.py [--out <dir>]
"""
import argparse
import json
from pathlib import Path

import numpy as np

import paths
from probe_llm_t1 import compute_pair_eval


def jl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def pair_scores(branch_dir, branch):
    rows = jl(Path(branch_dir) / "scores.jsonl")
    by = {}
    for r in rows:
        by.setdefault(r["pair_id"], []).append(r)
    bias = float(np.mean([r["raw"] for r in rows])) if branch == "cot" else 0.0
    out = {}
    for pid, rs in by.items():
        if branch == "direct":
            va = [r["raw"] for r in rs if r["a_is_vuln"]]
            fa = [r["raw"] for r in rs if not r["a_is_vuln"]]
            if not va or not fa:
                continue
            s = (va[0] - fa[0]) / 2
        else:
            r = rs[0]
            s = (1 if r["a_is_vuln"] else -1) * (r["raw"] - bias)
        out[pid] = {"s": s, "source": rs[0]["source"], "set": rs[0]["set"], "cv": rs[0]["cv"], "cf": rs[0]["cf"]}
    return out, bias, rows


def acc(sv, rng, B=2000):
    x = np.where(sv > 0, 1.0, np.where(sv == 0, 0.5, 0.0))
    bs = [float(x[rng.integers(0, len(x), len(x))].mean() * 100) for _ in range(B)] if len(x) else [0.0]
    return {"n": int(len(x)), "acc": round(float(x.mean() * 100), 1) if len(x) else None,
            "ci": [round(float(np.percentile(bs, 2.5)), 1), round(float(np.percentile(bs, 97.5)), 1)]}


def subsets(ps):
    ids = list(ps)
    src = {i: ps[i]["source"] for i in ids}
    cv = {i: ps[i]["cv"] for i in ids}
    cf = {i: ps[i]["cf"] for i in ids}
    e7 = [i for i in ids if src[i] == "e7_post"]
    return {
        "e7_post_190": e7,
        "e7_post_main45": [i for i in e7 if ps[i]["set"] == "main148"],
        "e7_post_ext145": [i for i in e7 if ps[i]["set"] == "ext"],
        "e7_post_fix_shorter": [i for i in e7 if cf[i] < cv[i]],
        "e7_post_fix_longer": [i for i in e7 if cf[i] > cv[i]],
        "e5_post_45": [i for i in ids if src[i] == "e5_post"],
        "all_post_fix_shorter": [i for i in ids if cf[i] < cv[i]],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(paths.run_dir("e3_report")))
    ap.add_argument("--runs", nargs="*", default=["e3_direct_s0", "e3_cot_s0"])
    a = ap.parse_args()
    rep = {"branches": {}}
    for run in a.runs:
        d = paths.run_dir(run)
        if not (d / "scores.jsonl").exists():
            continue
        branch = run.split("_")[1]
        ps, bias, rows = pair_scores(d, branch)
        rng = np.random.default_rng(0)
        res = {"position_bias_mean_raw": round(bias, 4) if branch == "cot" else
               round(float(np.mean([r["raw"] for r in rows])), 4),
               "valid_prob_share": round(100 * float(np.mean([(r["p_a"] + r["p_b"]) >= 0.5 for r in rows])), 2)}
        for name, ids in subsets(ps).items():
            sv = np.array([ps[i]["s"] for i in ids])
            L = np.array([1.0 if ps[i]["cv"] < ps[i]["cf"] else (0.5 if ps[i]["cv"] == ps[i]["cf"] else 0.0) for i in ids])
            r = acc(sv, rng)
            r["length_rule_shorter_is_vuln"] = round(float(L.mean() * 100), 1) if len(L) else None
            res[name] = r
        ids = subsets(ps)["e7_post_190"]
        if ids:
            sv = np.array([ps[i]["s"] for i in ids]) / 2
            cv = np.array([ps[i]["cv"] for i in ids], float)
            cf = np.array([ps[i]["cf"] for i in ids], float)
            m = compute_pair_eval(sv, -sv, cv, cf, {"e7_post_190": np.ones(len(ids), bool)}, seed=0, B=1000)["e7_post_190"]
            res["e7_post_190"]["rank_acc_length_debiased"] = m["rank_acc_debiased"]
        rep["branches"][branch] = res
    g = {}
    for b, res in rep["branches"].items():
        e = res.get("e7_post_190", {})
        fs = res.get("e7_post_fix_shorter", {})
        g[b] = {"acc": e.get("acc"), "ci_low": (e.get("ci") or [0])[0], "fix_shorter_acc": fs.get("acc"),
                "pass": bool(e.get("acc") is not None and e["acc"] >= 75 and e["ci"][0] > 50 and (fs.get("acc") or 0) >= 60),
                "le_60": bool(e.get("acc") is not None and e["acc"] <= 60)}
    rep["gate"] = g
    rep["verdict"] = "PASS" if any(v["pass"] for v in g.values()) else ("STOP" if g and all(v["le_60"] for v in g.values()) else "MIDDLE")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "e3_report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
    L = ["# E3: trần so sánh cặp (Qwen3.8-27B INT4 thấy cả hai bản)", "",
         "File sinh tự động bởi `score_e3.py`. Không sửa tay.", "",
         "Độ chính xác = % cặp mô hình chỉ đúng bản lỗi (khoảng tin cậy 95%, bootstrap trên cặp). Cột cuối: luật \"bản ngắn hơn là bản lỗi\" trên cùng cặp.", "",
         "| Nhánh | Bộ cặp | n | Độ chính xác [CI] | Luật độ dài |", "|---|---|---:|---:|---:|"]
    for b, res in rep["branches"].items():
        for name, r in res.items():
            if isinstance(r, dict) and "acc" in r and r["n"]:
                L.append(f"| `{b}` | `{name}` | {r['n']} | {r['acc']} {r['ci']} | {r['length_rule_shorter_is_vuln']} |")
        L.append(f"| `{b}` | thiên vị vị trí (TB điểm thô) | | {res['position_bias_mean_raw']} | |")
        if "rank_acc_length_debiased" in res.get("e7_post_190", {}):
            L.append(f"| `{b}` | `e7_post_190`, xếp hạng khử độ dài | | {res['e7_post_190']['rank_acc_length_debiased']} | |")
    L += ["", f"**Kiểm cổng: `{rep['verdict']}`** – " + json.dumps(g, ensure_ascii=False)]
    (out / "e3_report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(json.dumps({"gate": g, "verdict": rep["verdict"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
