"""Roadmap step E1 (thu_nghiem/5m_qwen38_27b_khong_huan_luyen): score the 27B runs on the new-patch pairs (local CPU).

Turns run_e1_qwen.py's per-function scores into pair scores and reports them with score_post148.build_report (the same
tables as 5h), on slices fixed in 5m/README.md before any model output:
  main148            the 148 pairs (gate: e7_post, 45 pairs)
  e7_post_strict39   e7_post pairs committed on/after the Qwen3.8 release (2026-08-14)
  all_post_84        e5_post + e7_post minus the 6 pairs committed before the release
  ext                the 145 checked new e7_post pairs (reported, no gate)
  e7_post_190        e7_post of main148 + ext;  e7_post_190_no_ffmpeg  the same without FFmpeg
Gate (5m/README.md, from DINH_HUONG.md step E1), per branch on main148 e7_post:
  positive: Net@med >= +20, beats chars_longer and chars_shorter (CI of the Net@med difference above 0),
            Net@med > 0 on e7_post_strict39, pair ranking >= 50 on the fix-shorter pairs of all_148
            (and, for cot, the same at seed 1);  stop: every branch Net@med < +10;  otherwise middle.

    python score_e1.py [--runs e1_direct_s0 e1_cot_s0] [--out <dir>]
"""
import argparse
import json
import os
import tempfile
from pathlib import Path

import paths
import score_post148 as sp
from build_e1_inputs import DATA_DIR, QWEN38_RELEASE
from build_e0_inputs import load_jsonl

SLICES = ("main148", "e7_post_strict39", "all_post_84", "ext", "e7_post_190", "e7_post_190_no_ffmpeg")


def slice_pairs(main, ext):
    post = [p for p in main if p["source"] in ("e5_post", "e7_post")]
    e7 = [p for p in main if p["source"] == "e7_post"] + ext
    return {
        "main148": main,
        "e7_post_strict39": [p for p in main if p["source"] == "e7_post" and p["commit_date"] >= QWEN38_RELEASE],
        "all_post_84": [p for p in post if p["commit_date"] >= QWEN38_RELEASE],
        "ext": ext,
        "e7_post_190": e7,
        "e7_post_190_no_ffmpeg": [p for p in e7 if p["project"] != "FFmpeg/FFmpeg"],
    }


def pair_scores(run_dir):
    by = {}
    for r in load_jsonl(Path(run_dir) / "function_scores.jsonl"):
        by.setdefault(r["pair_id"], {})[r["version"]] = r
    return by


def gate(rep_main, rep_strict, branch):
    m = rep_main["metrics"][branch]
    net = m["e7_post"]["t_median"]["net"]
    diffs = rep_main["model_minus_length_rule"][branch]["e7_post"]
    beats = all(diffs[r]["net_med"]["ci"][0] > 0 for r in sp.LENGTH_RULES)
    strict = rep_strict["metrics"][branch]["e7_post"]["t_median"]["net"]
    short = rep_main["by_patch_type"][branch].get("all_148|fix_shorter", {})
    short_ok = short.get("rank_acc", 0.0) >= 50.0
    return {"net_med_e7_post": net, "beats_both_length_rules": beats, "strict39_net_med": strict,
            "fix_shorter_rank_all148": short.get("rank_acc"), "positive_seed0": bool(net >= 20 and beats and strict > 0 and short_ok),
            "below_10": bool(net < 10)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="*", default=["e1_direct_s0", "e1_cot_s0"])
    ap.add_argument("--out", default=str(paths.run_dir("e1_report")))
    ap.add_argument("--B", type=int, default=2000)
    a = ap.parse_args()
    main_pairs = load_jsonl(DATA_DIR / "pairs_main148.jsonl")
    ext = load_jsonl(DATA_DIR / "pairs_ext.jsonl")
    slices = slice_pairs(main_pairs, ext)
    runs = {r: pair_scores(paths.run_dir(r)) for r in a.runs if (paths.run_dir(r) / "function_scores.jsonl").exists()}
    if not runs:
        raise SystemExit("no run with function_scores.jsonl")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    reports, summary = {}, {"slices": {}, "gate": {}}
    with tempfile.TemporaryDirectory() as tmp:
        for sl, rows in slices.items():
            pf = os.path.join(tmp, f"{sl}.jsonl")
            with open(pf, "w", encoding="utf-8") as fh:
                for p in rows:
                    fh.write(json.dumps(p) + "\n")
            pairs = sp.load_pairs(pf)
            model_scores, sources = {}, {}
            for run, by in runs.items():
                missing = [p["pair_id"] for p in rows if set(by.get(p["pair_id"], {})) != {"vuln", "fixed"}]
                if missing:
                    print(f"{run}: {len(missing)} pairs of {sl} not scored, slice skipped for this run")
                    continue
                sf = os.path.join(tmp, f"{sl}_{run}.jsonl")
                with open(sf, "w", encoding="utf-8") as fh:
                    for p in rows:
                        v, f = by[p["pair_id"]]["vuln"], by[p["pair_id"]]["fixed"]
                        fh.write(json.dumps({"pair_id": p["pair_id"], "sv": v["score"], "sf": f["score"],
                                             "cv": len(p["func_v"]), "cf": len(p["func_f"])}) + "\n")
                name = run.replace("e1_", "")
                model_scores[name] = sp.load_scores(sf, pairs)
                sources[name] = f"thu_nghiem/{paths.M_QWEN38_ZERO}/results/{run}/function_scores.jsonl"
            rep = sp.build_report(pairs, model_scores, seed=0, B=a.B)
            reports[sl] = rep
            d = out / sl
            d.mkdir(exist_ok=True)
            (d / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
            (d / "report.md").write_text(sp.format_md(rep, sources, title=f"E1 (Qwen3.8-27B INT4, không huấn luyện) – lát `{sl}`"),
                                         encoding="utf-8")
            summary["slices"][sl] = {"n_pairs": len(rows), "models": list(model_scores)}
    for name in reports["main148"]["models"]:
        summary["gate"][name] = gate(reports["main148"], reports["e7_post_strict39"], name)
    g = summary["gate"]
    summary["verdict"] = ("STOP" if all(v["below_10"] for v in g.values())
                          else "POSITIVE_SEED0" if any(v["positive_seed0"] for v in g.values()) else "MIDDLE")
    (out / "e1_summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
