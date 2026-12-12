"""Roadmap step E0 (thu_nghiem/5l_cong_cu_tinh_phu), part 3: coverage of the patch region, random control, Net (local CPU).

Definitions are fixed in 5l/README.md before the tools ran:
  * patch region on the vulnerable version: hunks of audit_d0_local._line_hunk_geometry (hunks_v; a pure insertion is
    anchored at the vulnerable line where it goes);
  * hit W31: a warned line within 15 lines of a hunk (start - 15 .. end + 15); hit Hunk±2: within 2 lines;
  * coverage = share of pairs with a hit; random control: the same number k of distinct warned lines placed at random
    on the function's non-trivial code lines, 20 seeds; excess = tool - mean(random), bootstrap CI over pairs;
  * function-level use of a tool: score = number of warned lines; Net@t0 (>= 1 warning) and Net@med through
    probe_llm_t1.compute_pair_eval, next to chars_longer / chars_shorter on the same pairs;
  * levels: strict (cppcheck error|warning, semgrep ERROR|WARNING) and all; tools: cppcheck, semgrep, union.
  * gate (main metric): union, level all, W31 excess on all_post_90 or e7_post: >= 30 pass, < 20 on both stop.

    python score_e0.py [--tools <dir with warnings.jsonl>] [--out <dir>]
"""
import argparse
import json
import random
from pathlib import Path

import numpy as np

import paths
from audit_d0_local import _line_hunk_geometry, parse_func_lines
from build_e0_inputs import POST_PAIRS, PV_PAIRS, load_jsonl, pv_pairs
from probe_llm_t1 import compute_pair_eval

GROUPS_POST = ("e7_post", "e5_post", "all_post_90")
GROUPS = GROUPS_POST + ("primevul_test",)
TOOLS = ("cppcheck", "semgrep", "union")
LEVELS = ("all", "strict")
STRICT = {"cppcheck": {"error", "warning"}, "semgrep": {"ERROR", "WARNING"}}
RADII = {"W31": 15, "Hunk±2": 2}
N_SEEDS = 20
GATE_PASS, GATE_STOP = 30.0, 20.0


def load_pairs():
    """-> list of {pair_id, group, func_v, func_f} for the 90 post pairs and the 564 PrimeVul pairs."""
    out = [{"pair_id": p["pair_id"], "group": p["source"], "func_v": p["func_v"], "func_f": p["func_f"]}
           for p in load_jsonl(POST_PAIRS) if p["source"] in ("e5_post", "e7_post")]
    out += [{"pair_id": f"pv_{v['idx']}", "group": "primevul_test", "func_v": v["func"], "func_f": f["func"]}
            for v, f in pv_pairs(load_jsonl(PV_PAIRS))]
    return out


def geometry(pair):
    pv, pf = parse_func_lines(pair["func_v"]), parse_func_lines(pair["func_f"])
    g = _line_hunk_geometry(pair["func_v"], pair["func_f"], pv, pf)
    code_lines = [i for i, k in enumerate(pv["kinds"]) if k is None]
    return [(h["start"], h["end"]) for h in g["hunks_v"]], code_lines, pv["n"]


def warned_lines(warnings, unit, tool, level):
    tools = ("cppcheck", "semgrep") if tool == "union" else (tool,)
    out = set()
    for w in warnings.get(unit, []):
        if w["tool"] not in tools:
            continue
        if level == "strict" and w["severity"] not in STRICT[w["tool"]]:
            continue
        out.add(int(w["func_line"]))
    return out


def hit(lines, hunks, r):
    return any(s - r <= ln <= e + r for ln in lines for s, e in hunks)


def random_hit_rate(k, code_lines, n_lines, hunks, r, seed_base):
    if k == 0:
        return 0.0
    pool = code_lines or list(range(n_lines))
    k = min(k, len(pool))
    hits = 0
    for s in range(N_SEEDS):
        rng = random.Random(seed_base * 1000 + s)
        hits += hit(rng.sample(pool, k), hunks, r)
    return hits / N_SEEDS


def boot_ci(x, rng, B=2000):
    x = np.asarray(x, dtype=np.float64) * 100.0
    bs = [float(x[rng.integers(0, len(x), len(x))].mean()) for _ in range(B)]
    return [round(float(np.percentile(bs, 2.5)), 2), round(float(np.percentile(bs, 97.5)), 2)]


def score(tools_dir, seed=0, B=2000):
    pairs = load_pairs()
    warnings = {}
    for w in load_jsonl(Path(tools_dir) / "warnings.jsonl"):
        warnings.setdefault(w["unit"], []).append(w)
    status = load_jsonl(Path(tools_dir) / "file_status.jsonl")
    geo = {p["pair_id"]: geometry(p) for p in pairs}
    groups = {g: [i for i, p in enumerate(pairs) if p["group"] == g or (g == "all_post_90" and p["group"] in ("e5_post", "e7_post"))]
              for g in GROUPS}
    cv = np.array([len(p["func_v"]) for p in pairs], dtype=np.float64)
    cf = np.array([len(p["func_f"]) for p in pairs], dtype=np.float64)
    masks = {g: np.isin(np.arange(len(pairs)), idx) for g, idx in groups.items()}

    rep = {"n": {g: len(v) for g, v in groups.items()}, "coverage": {}, "net": {}, "parse": {}, "warn_counts": {}}
    for tool in TOOLS:
        for level in LEVELS:
            key = f"{tool}|{level}"
            sv = np.zeros(len(pairs))
            sf = np.zeros(len(pairs))
            per_pair = {r: {"tool": [], "rand": []} for r in RADII}
            for i, p in enumerate(pairs):
                hunks, code_lines, n_lines = geo[p["pair_id"]]
                lv = warned_lines(warnings, f"{p['pair_id']}/vuln", tool, level)
                lf = warned_lines(warnings, f"{p['pair_id']}/fixed", tool, level)
                sv[i], sf[i] = len(lv), len(lf)
                for rname, r in RADII.items():
                    per_pair[rname]["tool"].append(float(hit(lv, hunks, r)))
                    per_pair[rname]["rand"].append(random_hit_rate(len(lv), code_lines, n_lines, hunks, r, i))
            rep["coverage"][key] = {}
            for g, idx in groups.items():
                rng = np.random.default_rng(seed)
                cg = {}
                for rname in RADII:
                    t = np.array(per_pair[rname]["tool"])[idx]
                    rr = np.array(per_pair[rname]["rand"])[idx]
                    cg[rname] = {"tool": round(float(t.mean() * 100), 2), "random": round(float(rr.mean() * 100), 2),
                                 "excess": round(float((t - rr).mean() * 100), 2), "excess_ci": boot_ci(t - rr, rng, B)}
                cg["vuln_flagged"] = round(float((sv[idx] > 0).mean() * 100), 2)
                cg["fixed_flagged"] = round(float((sf[idx] > 0).mean() * 100), 2)
                cg["mean_warned_lines_vuln"] = round(float(sv[idx].mean()), 2)
                rep["coverage"][key][g] = cg
            rep["net"][key] = compute_pair_eval(sv, sf, cv, cf, masks, seed=seed, B=B)
    for rule, (a, b) in {"chars_longer": (cv, cf), "chars_shorter": (-cv, -cf)}.items():
        rep["net"][rule] = compute_pair_eval(a, b, cv, cf, masks, seed=seed, B=B)

    for g in GROUPS:
        units = {f"{pairs[i]['pair_id']}/{v}" for i in groups[g] for v in ("vuln", "fixed")}
        rows = [s for s in status if s["unit"] in units]
        cpp = [s for s in rows if s["tool"] == "cppcheck"]
        sg = [s for s in rows if s["tool"] == "semgrep"]
        rep["parse"][g] = {
            "units": len(units),
            "cppcheck_timeout": sum(bool(s.get("timeout")) for s in cpp),
            "cppcheck_analysis_error": sum(bool(s.get("analysis_errors")) for s in cpp),
            "semgrep_not_scanned": sum(not s.get("scanned", True) for s in sg),
            "semgrep_syntax_error": sum("Syntax error" in (s.get("analysis_errors") or []) for s in sg),
            "semgrep_partial_parsing": sum("PartialParsing" in (s.get("analysis_errors") or []) for s in sg),
        }
    gate_vals = {g: rep["coverage"]["union|all"][g]["W31"]["excess"] for g in ("all_post_90", "e7_post")}
    best = max(gate_vals.values())
    verdict = "PASS" if best >= GATE_PASS else ("STOP" if all(v < GATE_STOP for v in gate_vals.values()) else "MIDDLE")
    rep["gate"] = {"metric": "union|all W31 excess_coverage", "values": gate_vals, "pass_at": GATE_PASS,
                   "stop_below_both": GATE_STOP, "verdict": verdict}
    return rep


def _ci(c):
    return f"[{c[0]:+.1f}; {c[1]:+.1f}]" if c else ""


def format_md(rep, meta):
    L = ["# E0: công cụ tĩnh phủ chỗ sửa tới đâu", "",
         "File sinh tự động bởi `score_e0.py`. Không sửa tay; sửa script rồi chạy lại.", "",
         f"- Cppcheck: `{meta.get('cppcheck_version', '?')}`; Semgrep: `{meta.get('semgrep_version', '?')}`; "
         f"luật `c/lang` @ `{meta.get('rules_commit_expected', '?')[:12]}`.",
         f"- Số cặp: " + ", ".join(f"`{g}` {n}" for g, n in rep["n"].items()) + ".",
         "- Độ phủ = % cặp có cảnh báo trúng vùng sửa của bản lỗi. Ngẫu nhiên = cùng số dòng bị cảnh báo, đặt ngẫu nhiên "
         "trên dòng mã của hàm (20 hạt giống). Khoảng tin cậy 95% bootstrap 2.000 lần trên cặp.", "",
         "## 1. Kiểm cổng (đặt trước)", "",
         f"Chỉ số chính: `{rep['gate']['metric'].replace('|', '/')}`. Qua nếu ≥ {GATE_PASS:.0f} ở `all_post_90` hoặc `e7_post`; "
         f"dừng nếu < {GATE_STOP:.0f} ở cả hai.", "",
         "| Nhóm | excess W31 (điểm %) | CI 95% |", "|---|---:|---|"]
    for g, v in rep["gate"]["values"].items():
        L.append(f"| `{g}` | {v:+.2f} | {_ci(rep['coverage']['union|all'][g]['W31']['excess_ci'])} |")
    L += ["", f"**Kết luận cổng: `{rep['gate']['verdict']}`.**", "",
          "## 2. Độ phủ theo công cụ, mức và nhóm", "",
          "| Công cụ / mức | Nhóm | Hàm lỗi bị báo | Hàm vá bị báo | W31 công cụ | W31 ngẫu nhiên | W31 excess [CI] | Hunk±2 công cụ | Hunk±2 ngẫu nhiên | Hunk±2 excess [CI] |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for key, by_g in rep["coverage"].items():
        for g, c in by_g.items():
            w, h = c["W31"], c["Hunk±2"]
            L.append(f"| `{key.replace('|', '/')}` | `{g}` | {c['vuln_flagged']:.1f} | {c['fixed_flagged']:.1f} | {w['tool']:.1f} | "
                     f"{w['random']:.1f} | {w['excess']:+.1f} {_ci(w['excess_ci'])} | {h['tool']:.1f} | {h['random']:.1f} | "
                     f"{h['excess']:+.1f} {_ci(h['excess_ci'])} |")
    L += ["", "## 3. Công cụ làm bộ phán mức hàm (điểm = số dòng bị cảnh báo), cạnh luật độ dài", "",
          "`t0` = báo lỗi khi có ≥ 1 cảnh báo. `med` = ngưỡng trung vị (thường cũng là 0 vì đa số hàm không có cảnh báo). "
          "Với hai luật độ dài, cột P-C..P-R là của ngưỡng trung vị.", "",
          "| Nhánh | Nhóm | n | P-C | P-V | P-B | P-R | Net@t0 [CI] | Net@med [CI] | Xếp hạng cặp |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for key, by_g in rep["net"].items():
        for g in GROUPS:
            m = by_g.get(g, {})
            if not m.get("n"):
                continue
            t0, tm = m["t0"], m["t_median"]
            if key.startswith("chars_"):          # a length rule has no "0" threshold: show the median split only
                L.append(f"| `{key}` | `{g}` | {m['n']} | {tm['P-C']:.1f} | {tm['P-V']:.1f} | {tm['P-B']:.1f} | {tm['P-R']:.1f} | "
                         f"– | {tm['net']:+.1f} {_ci(tm.get('net_ci'))} | {m['rank_acc']:.1f} |")
                continue
            L.append(f"| `{key.replace('|', '/')}` | `{g}` | {m['n']} | {t0['P-C']:.1f} | {t0['P-V']:.1f} | {t0['P-B']:.1f} | {t0['P-R']:.1f} | "
                     f"{t0['net']:+.1f} {_ci(t0.get('net_ci'))} | {tm['net']:+.1f} {_ci(tm.get('net_ci'))} | {m['rank_acc']:.1f} |")
    L += ["", "## 4. Lỗi phân tích theo nhóm (số file, mỗi cặp 2 file)", "",
          "Semgrep không quét file `.cpp`/`.cc` (luật `c/lang` chỉ khai báo C). `PartialParsing` = quét được nhưng bỏ qua "
          "một đoạn; `Syntax error` = không phân tích được file.", "",
          "| Nhóm | File | Cppcheck quá giờ | Cppcheck báo lỗi phân tích | Semgrep không quét | Semgrep Syntax error | Semgrep PartialParsing |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    for g, p in rep["parse"].items():
        L.append(f"| `{g}` | {p['units']} | {p['cppcheck_timeout']} | {p['cppcheck_analysis_error']} | "
                 f"{p['semgrep_not_scanned']} | {p['semgrep_syntax_error']} | {p['semgrep_partial_parsing']} |")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tools", default=str(paths.run_dir("e0_tools")))
    ap.add_argument("--out", default=str(paths.run_dir("e0_report")))
    ap.add_argument("--B", type=int, default=2000)
    a = ap.parse_args()
    rep = score(a.tools, B=a.B)
    meta_p = Path(a.tools) / "tool_meta.json"
    meta = json.loads(meta_p.read_text(encoding="utf-8")) if meta_p.exists() else {}
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "e0_report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
    (out / "e0_report.md").write_text(format_md(rep, meta), encoding="utf-8")
    print(json.dumps(rep["gate"], ensure_ascii=False))


if __name__ == "__main__":
    main()
