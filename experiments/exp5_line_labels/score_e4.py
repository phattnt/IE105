"""Roadmap step E4 (thu_nghiem/5o_sua_thu_roi_so): score "repair, then compare" and check the pre-set gate (local CPU).

Function score s(f) from run_e4_repair.py (each version of a pair scored on its own).  Tables come from
score_post148.build_report on the e7_post pairs (190, and the 45 / 145 parts), next to the length rules and E1 `cot`
(5m) on the same pairs.  Also: share of functions the model changed (vulnerable vs fixed version) and, for vulnerable
versions it changed, the share whose edit touches the real patch region (within 2 lines of a hunk).
Gate (5o README): Net@med >= +14 on 190 e7_post, CI lower bound > 0, beats both length rules and E1 cot (difference CI
lower bound > 0) -> PASS;  Net@med < +10 -> STOP;  otherwise MIDDLE.

    python score_e4.py [--run e4_repair_s0] [--out <dir>]
"""
import argparse
import difflib
import json
import os
import tempfile
from pathlib import Path

import numpy as np

import paths
import score_post148 as sp
from audit_d0_local import _line_hunk_geometry, parse_func_lines
from build_e1_inputs import DATA_DIR as E1_DATA


def jl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def edited_lines(orig, new):
    a, b = orig.split("\n"), new.split("\n")
    out = set()
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, [x.strip() for x in a], [x.strip() for x in b], autojunk=False).get_opcodes():
        if op != "equal":
            out.update(range(i1, max(i2, i1 + 1)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="e4_repair_s0")
    ap.add_argument("--out", default=str(paths.run_dir("e4_report")))
    ap.add_argument("--B", type=int, default=2000)
    a = ap.parse_args()
    run = paths.run_dir(a.run)
    sc = {r["fid"]: r for r in jl(run / "scores.jsonl")}
    reps = {r["fid"]: r for r in jl(run / "repairs.jsonl")}
    pairs = [p for p in jl(E1_DATA / "pairs_main148.jsonl") if p["source"] == "e7_post"] + jl(E1_DATA / "pairs_ext.jsonl")
    pairs = [p for p in pairs if f"{p['pair_id']}/vuln" in sc and f"{p['pair_id']}/fixed" in sc]
    e1 = {r["fid"]: r["score"] for r in jl(paths.run_dir("e1_cot_s0") / "function_scores.jsonl")}
    slices = {"e7_post_190": pairs, "e7_post_main45": [p for p in pairs if p["pair_id"] in {x["pair_id"] for x in jl(E1_DATA / "pairs_main148.jsonl")}],
              "e7_post_ext145": [p for p in pairs if p["pair_id"] in {x["pair_id"] for x in jl(E1_DATA / "pairs_ext.jsonl")}]}
    # added after the full run (12/12, robustness only, not a gate): 65/145 ext pairs are FFmpeg
    slices["e7_post_190_no_ffmpeg"] = [p for p in slices["e7_post_190"] if p["project"] != "FFmpeg/FFmpeg"]
    slices["e7_post_ext145_no_ffmpeg"] = [p for p in slices["e7_post_ext145"] if p["project"] != "FFmpeg/FFmpeg"]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rep = {"n_pairs_scored": len(pairs), "slices": {}}
    with tempfile.TemporaryDirectory() as tmp:
        for name, rows in slices.items():
            if not rows:
                continue
            pf = os.path.join(tmp, f"{name}.jsonl")
            with open(pf, "w", encoding="utf-8") as fh:
                for p in rows:
                    fh.write(json.dumps(p) + "\n")
            P = sp.load_pairs(pf)
            models = {}
            for mname, getter in (("e4_repair_compare", lambda fid: sc[fid]["score"]), ("e1_cot_s0", lambda fid: e1[fid]),
                                  ("e4_changed_only", lambda fid: 1.0 if sc[fid]["changed"] else 0.0)):
                sf = os.path.join(tmp, f"{name}_{mname}.jsonl")
                with open(sf, "w", encoding="utf-8") as fh:
                    for p in rows:
                        fh.write(json.dumps({"pair_id": p["pair_id"], "sv": getter(f"{p['pair_id']}/vuln"), "sf": getter(f"{p['pair_id']}/fixed"),
                                             "cv": len(p["func_v"]), "cf": len(p["func_f"])}) + "\n")
                models[mname] = sp.load_scores(sf, P)
            r = sp.build_report(P, models, seed=0, B=a.B)
            r["n_pairs"] = len(rows)
            rng = np.random.default_rng(0)
            m = np.ones(len(P), bool)
            n4, _ = sp.per_pair(*[x[m] for x in models["e4_repair_compare"]])
            n1, _ = sp.per_pair(*[x[m] for x in models["e1_cot_s0"]])
            r["e4_minus_e1_cot"] = sp.paired_diff(n4, n1, rng, a.B)
            rep["slices"][name] = r
            (out / f"{name}.md").write_text(sp.format_md(r, {"e4_repair_compare": f"results/{a.run}/scores.jsonl",
                                                              "e1_cot_s0": "5m results/e1_cot_s0/function_scores.jsonl"},
                                                         title=f"E4 (sửa thử rồi so) – lát `{name}`"), encoding="utf-8")
    # behaviour of the repair step
    beh = {}
    for version in ("vuln", "fixed"):
        rows = [sc[f"{p['pair_id']}/{version}"] for p in pairs]
        beh[version] = {"n": len(rows), "changed_pct": round(100 * np.mean([r["changed"] for r in rows]), 1),
                        "extracted_pct": round(100 * np.mean([r["extracted"] for r in rows]), 1)}
    hits = []
    for p in pairs:
        r = sc[f"{p['pair_id']}/vuln"]
        if not r["changed"]:
            continue
        g = _line_hunk_geometry(p["func_v"], p["func_f"], parse_func_lines(p["func_v"]), parse_func_lines(p["func_f"]))
        hunks = [(h["start"], h["end"]) for h in g["hunks_v"]]
        ed = edited_lines(p["func_v"], reps[f"{p['pair_id']}/vuln"]["repair"] or p["func_v"])
        hits.append(any(s - 2 <= x <= e + 2 for x in ed for s, e in hunks))
    beh["vuln_changed_edit_touches_patch_region_pct"] = round(100 * float(np.mean(hits)), 1) if hits else None
    both = [p for p in pairs if sc[f"{p['pair_id']}/vuln"]["changed"] and sc[f"{p['pair_id']}/fixed"]["changed"]]
    if both:
        x = np.array([1.0 if sc[f"{p['pair_id']}/vuln"]["score"] > sc[f"{p['pair_id']}/fixed"]["score"] else 0.0 for p in both])
        beh["both_edited_pairs"] = {"n": len(both), "comparator_ranks_vuln_higher_pct": round(100 * float(x.mean()), 1)}
    for version in ("vuln", "fixed"):
        ch = [sc[f"{p['pair_id']}/{version}"]["score"] for p in pairs if sc[f"{p['pair_id']}/{version}"]["changed"]]
        beh[version]["changed_score_mean"] = round(float(np.mean(ch)), 3) if ch else None
        beh[version]["changed_score_pos_pct"] = round(100 * float(np.mean([c > 0 for c in ch])), 1) if ch else None
    rep["repair_behaviour"] = beh
    main190 = rep["slices"]["e7_post_190"]
    met = main190["metrics"]["e4_repair_compare"]["e7_post"]
    diffs = main190["model_minus_length_rule"]["e4_repair_compare"]["e7_post"]
    vs_e1 = main190["e4_minus_e1_cot"]
    net, ci = met["t_median"]["net"], met["t_median"]["net_ci"]
    passed = net >= 14 and ci[0] > 0 and all(diffs[x]["net_med"]["ci"][0] > 0 for x in sp.LENGTH_RULES) and vs_e1["ci"][0] > 0
    rep["gate"] = {"net_med": net, "net_ci": ci, "minus_length": {x: diffs[x]["net_med"] for x in sp.LENGTH_RULES},
                   "minus_e1_cot": vs_e1, "verdict_190": "PASS" if passed else ("STOP" if net < 10 else "MIDDLE")}
    # extra condition written before the full run (5o README "Lượt đủ"): the 145 ext pairs alone, never looked at before
    ext = rep["slices"].get("e7_post_ext145")
    if ext:
        me = ext["metrics"]["e4_repair_compare"]["e7_post"]["t_median"]
        ext_pass = me["net"] >= 14 and me["net_ci"][0] > 0 and ext["e4_minus_e1_cot"]["ci"][0] > 0
        rep["gate"]["ext145"] = {"net_med": me["net"], "net_ci": me["net_ci"], "minus_e1_cot": ext["e4_minus_e1_cot"],
                                 "verdict": "PASS" if ext_pass else ("STOP" if me["net"] < 10 else "MIDDLE")}
        v190, vext = rep["gate"]["verdict_190"], rep["gate"]["ext145"]["verdict"]
        rep["gate"]["verdict"] = "PASS" if (v190 == "PASS" and vext == "PASS") else ("STOP" if vext == "STOP" else "MIDDLE")
    else:
        rep["gate"]["verdict"] = rep["gate"]["verdict_190"]
    rep["slice_net_med"] = {name: {m: {"net": r["metrics"][m]["e7_post"]["t_median"]["net"], "ci": r["metrics"][m]["e7_post"]["t_median"]["net_ci"]}
                                   for m in r["models"]} | {"n_pairs": r["n_pairs"]} for name, r in rep["slices"].items()}
    (out / "e4_summary.json").write_text(json.dumps({k: v for k, v in rep.items() if k != "slices"}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in rep.items() if k != "slices"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
