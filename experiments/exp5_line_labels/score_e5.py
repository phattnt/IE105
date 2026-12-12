"""Roadmap step E5 (thu_nghiem/5p_doi_ten_dinh_danh): score the renamed side-by-side run against E3's direct (local CPU).

Pair score as in E3 direct: s = (raw[A = vulnerable] - raw[A = fixed]) / 2; correct when s > 0 (tie 0.5).
Levels: goc = E3's e3_direct_s0 on the same 190 e7_post pairs (not rerun); a1_ten, a2_chu, a3_api = e5_direct_s0.
Rules on the same pairs (tie 0.5): "length" = the shorter version is vulnerable (each level's own code);
"checks" = the version with fewer `if` + comparison operators is vulnerable (rename_ids.guard_count; the same at
every level because renaming keeps keywords and operators).
Readings pinned in the 5p README before any score:
  D = acc(previous level) - acc(level), paired bootstrap 95% CI over pairs (2000 resamples, seed 0):
      CI upper < 10 -> "khong dua vao ten"; D >= 20 -> "dua nhieu vao ten"; otherwise "dua mot phan"
  model - rule for each level and both rules: both CI lower bounds > 0 -> "hon luat cau truc don gian",
      otherwise "chua phan biet duoc voi luat"

    python score_e5.py [--run e5_direct_s0] [--out <dir>]
"""
import argparse
import json
from pathlib import Path

import numpy as np

import paths
from build_e1_inputs import DATA_DIR as E1_DATA
from rename_ids import LEVELS, guard_count

ALL = ("goc",) + LEVELS
STEPS = (("D1_ten", "goc", "a1_ten"), ("D2_chu", "a1_ten", "a2_chu"), ("D3_api", "a2_chu", "a3_api"),
         ("goc_minus_a2", "goc", "a2_chu"), ("goc_minus_a3", "goc", "a3_api"))
READING = {"khong": "không dựa vào tên", "nhieu": "dựa nhiều vào tên", "mot_phan": "dựa một phần"}


def jl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def pair_scores(rows, level_of, keep):
    by = {}
    for r in rows:
        if r["pair_id"] in keep:
            by.setdefault((level_of(r), r["pair_id"]), {})["v" if r["a_is_vuln"] else "f"] = r
    out = {}
    for (lv, pid), d in by.items():
        if "v" in d and "f" in d:
            out.setdefault(lv, {})[pid] = {"s": (d["v"]["raw"] - d["f"]["raw"]) / 2, "cv": d["v"]["cv"], "cf": d["v"]["cf"]}
    return out


def correct(s):
    return np.where(s > 0, 1.0, np.where(s == 0, 0.5, 0.0))


def rule(a, b):
    """1 when a < b (the vulnerable version has the smaller value), 0.5 on a tie."""
    return np.where(a < b, 1.0, np.where(a == b, 0.5, 0.0))


def ci(boot):
    return [round(float(np.percentile(boot, 2.5)), 1), round(float(np.percentile(boot, 97.5)), 1)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="e5_direct_s0")
    ap.add_argument("--out", default=str(paths.run_dir("e5_report")))
    ap.add_argument("--B", type=int, default=2000)
    a = ap.parse_args()

    main45 = [p for p in jl(E1_DATA / "pairs_main148.jsonl") if p["source"] == "e7_post"]
    pairs = {p["pair_id"]: p for p in main45 + jl(E1_DATA / "pairs_ext.jsonl")}
    in_main = {p["pair_id"] for p in main45}
    e5_rows = jl(paths.run_dir(a.run) / "scores.jsonl")
    e3_rows = jl(paths.run_dir("e3_direct_s0") / "scores.jsonl")
    sc = pair_scores(e3_rows, lambda r: "goc", set(pairs))
    sc.update(pair_scores(e5_rows, lambda r: r["qid"].split("/")[1], set(pairs)))
    levels = [lv for lv in ALL if lv in sc]
    ids = sorted(set.intersection(*(set(sc[lv]) for lv in levels)))
    n = len(ids)
    gv = np.array([guard_count(pairs[i]["func_v"]) for i in ids])
    gf = np.array([guard_count(pairs[i]["func_f"]) for i in ids])
    G = rule(gv, gf)
    ov = np.array([len(pairs[i]["func_v"]) for i in ids])
    of_ = np.array([len(pairs[i]["func_f"]) for i in ids])
    X = {lv: correct(np.array([sc[lv][i]["s"] for i in ids])) for lv in levels}
    L = {lv: rule(np.array([sc[lv][i]["cv"] for i in ids]), np.array([sc[lv][i]["cf"] for i in ids])) for lv in levels}
    subsets = {"e7_post_190": np.ones(n, bool), "e7_post_ext145": np.array([i not in in_main for i in ids]),
               "e7_post_main45": np.array([i in in_main for i in ids]), "fix_shorter": of_ < ov,
               "checks_rule_wrong_or_tie": G < 1}
    rng = np.random.default_rng(0)
    boot_idx = [rng.integers(0, n, n) for _ in range(a.B)]

    def boot(x):
        return [float(x[b].mean() * 100) for b in boot_idx]

    rep = {"run": a.run, "pairs": n, "levels": {}, "steps": {}, "vs_rules": {}, "subsets": {}, "transitions": {}}
    for lv in levels:
        rows = e3_rows if lv == "goc" else [r for r in e5_rows if r["qid"].split("/")[1] == lv]
        rows = [r for r in rows if r["pair_id"] in pairs]
        follows = (X[lv] == 1) == (G == 1)
        rep["levels"][lv] = {"acc": round(float(X[lv].mean() * 100), 1), "ci": ci(boot(X[lv])),
                             "length_rule": round(float(L[lv].mean() * 100), 1), "checks_rule": round(float(G.mean() * 100), 1),
                             "valid_prob_share": round(100 * float(np.mean([(r["p_a"] + r["p_b"]) >= 0.5 for r in rows])), 2),
                             "position_bias_mean_raw": round(float(np.mean([r["raw"] for r in rows])), 4),
                             "agrees_with_checks_rule_pct": round(100 * float(follows[G != 0.5].mean()), 1)}
        rep["vs_rules"][lv] = {}
        for rname, R in (("length", L[lv]), ("checks", G)):
            d = X[lv] - R
            rep["vs_rules"][lv][rname] = {"diff": round(float(d.mean() * 100), 1), "ci": ci(boot(d))}
        both = all(v["ci"][0] > 0 for v in rep["vs_rules"][lv].values())
        rep["vs_rules"][lv]["reading"] = "hơn luật cấu trúc đơn giản" if both else "chưa phân biệt được với luật"
        rep["subsets"][lv] = {}
        for name, m in subsets.items():
            if m.sum():
                xb = [float(X[lv][m][rng.integers(0, int(m.sum()), int(m.sum()))].mean() * 100) for _ in range(a.B)]
                rep["subsets"][lv][name] = {"n": int(m.sum()), "acc": round(float(X[lv][m].mean() * 100), 1), "ci": ci(xb),
                                            "length_rule": round(float(L[lv][m].mean() * 100), 1),
                                            "checks_rule": round(float(G[m].mean() * 100), 1)}
    for name, lo, hi in STEPS:
        if lo in X and hi in X:
            d = X[lo] - X[hi]
            c = ci(boot(d))
            val = round(float(d.mean() * 100), 1)
            key = "khong" if c[1] < 10 else ("nhieu" if val >= 20 else "mot_phan")
            rep["steps"][name] = {"from": lo, "to": hi, "drop": val, "ci": c, "reading": READING[key]}
            rep["transitions"][name] = {"right_to_wrong": int(((X[lo] == 1) & (X[hi] == 0)).sum()),
                                        "wrong_to_right": int(((X[lo] == 0) & (X[hi] == 1)).sum())}
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "e5_report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")

    M = ["# E5: đổi tên định danh (Qwen3.8-27B INT4, nhánh `direct` của E3)", "",
         "File sinh tự động bởi `score_e5.py`. Không sửa tay.", "",
         f"Run `{a.run}`, {n} cặp `e7_post`. Độ chính xác = % cặp mô hình chỉ đúng bản lỗi (khoảng tin cậy 95%, bootstrap trên cặp). "
         "`goc` là điểm E3 gốc (`e3_direct_s0`) trên cùng cặp. Luật độ dài: bản ngắn hơn là bản lỗi (trên mã của từng mức). "
         "Luật phép kiểm: bản có ít `if` + phép so sánh hơn là bản lỗi. Hoà tính 0,5.", "",
         "## Độ chính xác theo mức", "",
         "| Mức | Độ chính xác [CI] | Luật độ dài | Luật phép kiểm | Mô hình − luật độ dài [CI] | Mô hình − luật phép kiểm [CI] | Đọc | Logprob hợp lệ % | Trùng lựa chọn với luật phép kiểm % |",
         "|---|---:|---:|---:|---:|---:|---|---:|---:|"]
    for lv in levels:
        r, v = rep["levels"][lv], rep["vs_rules"][lv]
        M.append(f"| `{lv}` | {r['acc']} {r['ci']} | {r['length_rule']} | {r['checks_rule']} | {v['length']['diff']} {v['length']['ci']} | "
                 f"{v['checks']['diff']} {v['checks']['ci']} | {v['reading']} | {r['valid_prob_share']} | {r['agrees_with_checks_rule_pct']} |")
    M += ["", "## Mức tụt giữa các mức (điểm %, ghép cặp)", "",
          "| Bước | Từ → đến | Tụt [CI] | Đọc (luật đặt trước) | Đúng → sai | Sai → đúng |", "|---|---|---:|---|---:|---:|"]
    for name, s in rep["steps"].items():
        t = rep["transitions"][name]
        M.append(f"| `{name}` | `{s['from']}` → `{s['to']}` | {s['drop']} {s['ci']} | {s['reading']} | {t['right_to_wrong']} | {t['wrong_to_right']} |")
    M += ["", "Chỉ `D1_ten`, `D2_chu`, `D3_api` có cách đọc đặt trước; hai dòng `goc_minus_*` để tham khảo.", "",
          "## Nhóm con (chỉ mô tả)", "", "| Mức | Nhóm | n | Độ chính xác [CI] | Luật độ dài | Luật phép kiểm |", "|---|---|---:|---:|---:|---:|"]
    for lv in levels:
        for name, r in rep["subsets"][lv].items():
            M.append(f"| `{lv}` | `{name}` | {r['n']} | {r['acc']} {r['ci']} | {r['length_rule']} | {r['checks_rule']} |")
    (out / "e5_report.md").write_text("\n".join(M) + "\n", encoding="utf-8")
    print(json.dumps({"levels": {lv: rep["levels"][lv]["acc"] for lv in levels}, "steps": rep["steps"],
                      "vs_rules": {lv: rep["vs_rules"][lv]["reading"] for lv in levels}}, ensure_ascii=False))


if __name__ == "__main__":
    main()
