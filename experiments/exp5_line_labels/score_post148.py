"""Roadmap step B1: put several models on the same new-patch pairs, next to the length rules (CPU, no model is run).

Reads the pair file (for group, char counts and data checks) and one `extra_pair_scores.jsonl` per model (written by
train_lora_t2.py, probe_llm_t1.py --extra_pair_eval or score_extra_pairs_lines.py), then reports per group
(e7_post, e5_post, e7_pre, e5_pre, all_post_90, all_148):
  * the two length rules computed from char counts alone: `chars_longer` (longer = vulnerable) and `chars_shorter`;
  * each model: Net@med, Net@t0, ranking accuracy (raw and length-debiased), ties, Spearman with log chars, bootstrap CI;
  * model minus length rule on the same pairs (Net@med and ranking), bootstrap CI over pairs;
  * every arm again inside each group, split by patch type (fix longer / fix shorter than the vulnerable version).
Metrics come from probe_llm_t1.compute_pair_eval, the function behind the 5e and 5f reports, so numbers line up.
Nothing is selected here: thresholds are 0 and the group median, both label-free.

    python score_post148.py --scores lora=<...>/extra_pair_scores.jsonl modernbert=<...>/extra_pair_scores.jsonl
        [--repro modernbert=<new>/primevul_pair_lines.jsonl,<stored>/primevul_pair_lines.jsonl]
        [--pairs inputs/post_cutoff_148_pairs.jsonl] [--out <dir>]      (default out: paths.run_dir("b1_post148_report"))
        [--title "<first line of the report>"]

--repro checks that a rerun model is the stored one: it compares PrimeVul logits function by function (compare_logits).
"""
import argparse
import hashlib
import json
import os
import re

import numpy as np

import paths
from probe_llm_t1 import compute_pair_eval, extra_pair_masks

GROUPS = ("e7_post", "e5_post", "e7_pre", "e5_pre", "all_post_90", "all_148")
LENGTH_RULES = ("chars_longer", "chars_shorter")
PATCH_TYPES = ("fix_longer", "fix_shorter")     # by char count; pairs with equal counts are in neither
DEFAULT_TITLE = "B1: các mô hình trên cặp vá mới, cạnh mốc độ dài"
# "same model as the stored run": fixed before any B1 model was run (5h README); a wrong checkpoint is off by whole logits
REPRO_TOL = 0.1
REPRO_MIN_SHARE = 0.99


def load_pairs(path):
    """-> list of {pair_id, source, cv, cf, same_text, same_text_ws} in file order."""
    out = []
    with open(path, encoding="utf-8") as fh:
        for i, line in enumerate(fh):
            if not line.strip():
                continue
            r = json.loads(line)
            vf, ff = r.get("func_v") or "", r.get("func_f") or ""
            out.append({
                "pair_id": r.get("pair_id", f"ext_{i:03d}"), "source": r.get("source", "extra"), "cv": len(vf), "cf": len(ff),
                "same_text": vf == ff, "same_text_ws": re.sub(r"\s+", "", vf) == re.sub(r"\s+", "", ff),
            })
    return out


def load_scores(path, pairs):
    """Scores of one model aligned to `pairs`.  Refuses a file that was scored on other inputs."""
    by_id = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                r = json.loads(line)
                by_id[r["pair_id"]] = r
    missing = [p["pair_id"] for p in pairs if p["pair_id"] not in by_id]
    if missing:
        raise ValueError(f"{path}: {len(missing)} pairs missing, e.g. {missing[:3]}")
    if len(by_id) != len(pairs):
        raise ValueError(f"{path}: {len(by_id)} scored pairs, expected {len(pairs)}")
    bad = [p["pair_id"] for p in pairs if (by_id[p["pair_id"]]["cv"], by_id[p["pair_id"]]["cf"]) != (p["cv"], p["cf"])]
    if bad:
        raise ValueError(f"{path}: char counts differ from the pair file for {len(bad)} pairs, e.g. {bad[:3]}")
    return (np.array([by_id[p["pair_id"]]["sv"] for p in pairs], dtype=np.float64),
            np.array([by_id[p["pair_id"]]["sf"] for p in pairs], dtype=np.float64))


def length_rule_scores(rule, cv, cf):
    cv, cf = np.asarray(cv, dtype=np.float64), np.asarray(cf, dtype=np.float64)
    if rule == "chars_longer":
        return cv, cf
    if rule == "chars_shorter":
        return -cv, -cf
    raise ValueError(rule)


def per_pair(sv, sf):
    """Per-pair Net contribution at the subset median (+1 correct pair, -1 reversed, 0 otherwise) and ranking credit."""
    sv, sf = np.asarray(sv, dtype=np.float64), np.asarray(sf, dtype=np.float64)
    t = float(np.median(np.concatenate([sv, sf])))
    fv, ff = sv > t, sf > t
    net = (fv & ~ff).astype(float) - (~fv & ff).astype(float)
    rank = np.where(sv > sf, 1.0, np.where(sv == sf, 0.5, 0.0))
    return net, rank


def paired_diff(a, b, rng, B=2000):
    """mean(a - b) in points with a bootstrap CI over pairs."""
    d = (np.asarray(a) - np.asarray(b)) * 100.0
    bs = [float(d[rng.integers(0, len(d), len(d))].mean()) for _ in range(B)]
    lo, hi = float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))
    return {"diff": round(float(d.mean()), 2), "ci": [round(lo, 2), round(hi, 2)], "ci_contains_0": bool(lo <= 0.0 <= hi)}


def data_checks(pairs, masks):
    out = {}
    for g in GROUPS:
        sel = [p for p, m in zip(pairs, masks[g]) if m]
        out[g] = {
            "n": len(sel),
            "patch_adds_code": sum(p["cf"] > p["cv"] for p in sel),
            "patch_removes_code": sum(p["cv"] > p["cf"] for p in sel),
            "same_chars": sum(p["cv"] == p["cf"] for p in sel),
            "same_text": sum(p["same_text"] for p in sel),
            "same_text_ignoring_whitespace": sum(p["same_text_ws"] for p in sel),
        }
    return out


def patch_type_masks(masks, cv, cf):
    """{"<group>|<patch type>": mask}: each group of extra_pair_masks split into fix-longer and fix-shorter pairs."""
    cv, cf = np.asarray(cv, dtype=np.float64), np.asarray(cf, dtype=np.float64)
    kinds = {"fix_longer": cf > cv, "fix_shorter": cv > cf}
    return {f"{g}|{k}": np.asarray(masks[g], dtype=bool) & kinds[k] for g in GROUPS for k in PATCH_TYPES}


def build_report(pairs, model_scores, seed=0, B=2000):
    """model_scores: {name: (sv, sf)} aligned to pairs. -> dict."""
    cv = np.array([p["cv"] for p in pairs], dtype=np.float64)
    cf = np.array([p["cf"] for p in pairs], dtype=np.float64)
    masks = extra_pair_masks([p["source"] for p in pairs], cv, cf)
    arms = {r: length_rule_scores(r, cv, cf) for r in LENGTH_RULES}
    arms.update(model_scores)
    metrics = {name: compute_pair_eval(sv, sf, cv, cf, masks, seed=seed, B=B) for name, (sv, sf) in arms.items()}
    # compute_pair_eval seeds its own generator: adding this table leaves every number above unchanged
    sub_masks = patch_type_masks(masks, cv, cf)
    by_patch = {name: compute_pair_eval(sv, sf, cv, cf, sub_masks, seed=seed, B=B) for name, (sv, sf) in arms.items()}
    rng = np.random.default_rng(seed)
    diffs = {}
    for name in model_scores:
        diffs[name] = {}
        for g in GROUPS:
            m = masks[g]
            if not m.any():
                continue
            net_m, rank_m = per_pair(arms[name][0][m], arms[name][1][m])
            diffs[name][g] = {}
            for rule in LENGTH_RULES:
                net_r, rank_r = per_pair(arms[rule][0][m], arms[rule][1][m])
                diffs[name][g][rule] = {"net_med": paired_diff(net_m, net_r, rng, B), "rank": paired_diff(rank_m, rank_r, rng, B)}
    return {"n_pairs": len(pairs), "seed": seed, "bootstrap": B, "groups": list(GROUPS), "models": list(model_scores),
            "data_checks": data_checks(pairs, masks), "metrics": metrics, "model_minus_length_rule": diffs,
            "by_patch_type": by_patch}


def compare_logits(new_path, ref_path, tol=REPRO_TOL):
    """Same model, same inputs?  Compares `logit` function by function between a new score file and a stored one.

    Functions are matched by `idx`.  Two runs may number the same functions differently (the 5a file of 10/2026 keeps the
    PrimeVul idx, score_pairs_lines.py now writes v0/f0...); when no idx is shared and both files carry the function text,
    they are matched by (label, sha1 of the text) instead, and the report says so in `matched_by`.
    """
    def rd(path):
        rows = []
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    rows.append(json.loads(line))
        return rows

    def by_key(rows, key):
        out = {}
        for r in rows:
            out.setdefault(key(r), []).append(float(r["logit"]))
        return out

    def by_text(r):
        return f"{r.get('target')}:{hashlib.sha1(r['func'].encode('utf-8')).hexdigest()}"

    new_rows, ref_rows = rd(new_path), rd(ref_path)
    matched_by = "idx"
    new, ref = by_key(new_rows, lambda r: str(r["idx"])), by_key(ref_rows, lambda r: str(r["idx"]))
    if not set(new) & set(ref) and all("func" in r for r in new_rows + ref_rows):
        matched_by = "func_text"
        new, ref = by_key(new_rows, by_text), by_key(ref_rows, by_text)
    # a key met several times (the same function in two pairs) is compared in sorted order; unequal counts are unmatched
    common = sorted(k for k in set(new) & set(ref) if len(new[k]) == len(ref[k]))
    n_common = sum(len(new[k]) for k in common)
    base = {"n_new": len(new_rows), "n_ref": len(ref_rows), "n_common": n_common, "tol": tol, "matched_by": matched_by}
    if not common:
        return dict(base, share_within_tol=0.0, same_model=False)
    d = np.abs(np.array([a - b for k in common for a, b in zip(sorted(new[k]), sorted(ref[k]))]))
    share = float((d <= tol).mean())
    return dict(base, max_abs_diff=round(float(d.max()), 4), median_abs_diff=round(float(np.median(d)), 4),
                share_within_tol=round(share, 4),
                same_model=bool(n_common == len(new_rows) == len(ref_rows) and share >= REPRO_MIN_SHARE))


def _ci(v):
    return f"[{v[0]:+.1f}; {v[1]:+.1f}]" if v else ""


def format_md(rep, sources, title=DEFAULT_TITLE):
    L = [
        f"# {title}",
        "",
        "File sinh tự động bởi `score_post148.py`. Không sửa tay; sửa script rồi chạy lại.",
        "",
        f"- Số cặp: {rep['n_pairs']}. Bootstrap {rep['bootstrap']} lần trên cặp, hạt giống {rep['seed']}. Khoảng tin cậy 95%.",
        "- Net = %cặp đúng cả hai − %cặp ngược cả hai. `@med`: ngưỡng là trung vị điểm của nhóm; `@t0`: ngưỡng 0 của mô hình.",
        "- `chars_longer`: bản dài hơn là bản lỗi. `chars_shorter`: bản ngắn hơn là bản lỗi. Hai luật này không dùng mô hình.",
        "- Không có gì được chọn trên các cặp này.",
        "",
        "Nguồn điểm:",
        "",
    ]
    for name, src in sources.items():
        L.append(f"- `{name}`: `{src}`")
    if rep.get("repro"):
        L += ["", "## 0. Có đúng là mô hình cũ không", "",
              f"So điểm PrimeVul của lượt mới với lượt đã lưu, theo từng hàm. Đạt khi mọi hàm đều có ở cả hai file và "
              f"ít nhất {REPRO_MIN_SHARE:.0%} số hàm lệch không quá {REPRO_TOL} logit (ngưỡng đặt trước khi chạy).", "",
              "Ghép hàm theo `idx`. Khi hai file không chung `idx` nào (hai lượt đánh số hàm khác kiểu) thì ghép theo "
              "nhãn và nội dung hàm; cột \"Ghép theo\" ghi rõ cách đã dùng.", "",
              "| Mô hình | Ghép theo | Số hàm (mới / cũ / chung) | Lệch lớn nhất | Lệch trung vị | Tỉ lệ trong ngưỡng | Kết luận |",
              "|---|---|---:|---:|---:|---:|---|"]
        for name, c in rep["repro"].items():
            L.append(f"| `{name}` | {'nội dung hàm' if c.get('matched_by') == 'func_text' else '`idx`'} | "
                     f"{c['n_new']} / {c['n_ref']} / {c['n_common']} | {c.get('max_abs_diff', '–')} | "
                     f"{c.get('median_abs_diff', '–')} | {c['share_within_tol']:.1%} | {'đúng mô hình cũ' if c['same_model'] else '**KHÔNG khớp**'} |")
    L += ["", "## 1. Kiểm dữ liệu", "",
          "| Nhóm | n | Bản vá dài hơn | Bản vá ngắn hơn | Cùng số ký tự | Hai bản giống hệt | Giống hệt nếu bỏ khoảng trắng |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    for g in rep["groups"]:
        d = rep["data_checks"][g]
        L.append(f"| `{g}` | {d['n']} | {d['patch_adds_code']} | {d['patch_removes_code']} | {d['same_chars']} | {d['same_text']} | {d['same_text_ignoring_whitespace']} |")
    L += ["", "Cặp có hai bản giống hệt thì không mô hình chỉ-nhìn-mã nào tách được; chúng vẫn được tính trong mọi bảng dưới.", "",
          "## 2. Từng nhóm", ""]
    for g in rep["groups"]:
        n = rep["data_checks"][g]["n"]
        L += [f"### `{g}` (n = {n})", "",
              "| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |",
              "|---|---:|---:|---:|---:|---:|---:|"]
        for name in list(LENGTH_RULES) + rep["models"]:
            m = rep["metrics"][name].get(g) or {}
            if not m.get("n"):
                continue
            is_rule = name in LENGTH_RULES
            t0 = "–" if is_rule else f"{m['t0']['net']:+.1f} {_ci(m['t0'].get('net_ci'))}"
            deb = "–" if is_rule else f"{m['rank_acc_debiased']:.1f}"
            L.append(f"| `{name}` | {m['t_median']['net']:+.1f} {_ci(m['t_median'].get('net_ci'))} | {t0} | "
                     f"{m['rank_acc']:.1f} {_ci(m.get('rank_acc_ci'))} | {deb} | {m['ties_pct']:.1f}% | {m['spearman_log_chars']:+.3f} |")
        L.append("")
    if rep["models"]:
        L += ["## 3. Mô hình trừ mốc độ dài, trên cùng cặp", "",
              "Hiệu dương nghĩa là mô hình hơn luật độ dài. Khoảng tin cậy chứa 0 thì ghi \"chưa phân biệt được\".", "",
              "| Nhóm | Mô hình | Trừ luật | Hiệu Net@med | Hiệu xếp hạng | Đọc (theo Net@med) |",
              "|---|---|---|---:|---:|---|"]
        for g in rep["groups"]:
            for name in rep["models"]:
                for rule in LENGTH_RULES:
                    d = rep["model_minus_length_rule"][name].get(g, {}).get(rule)
                    if not d:
                        continue
                    verdict = "chưa phân biệt được" if d["net_med"]["ci_contains_0"] else ("hơn" if d["net_med"]["diff"] > 0 else "kém")
                    L.append(f"| `{g}` | `{name}` | `{rule}` | {d['net_med']['diff']:+.1f} {_ci(d['net_med']['ci'])} | "
                             f"{d['rank']['diff']:+.1f} {_ci(d['rank']['ci'])} | {verdict} |")
    if rep.get("by_patch_type"):
        names = {"fix_longer": "bản vá dài hơn", "fix_shorter": "bản vá ngắn hơn"}
        L += ["", "## 4. Tách theo loại bản vá", "",
              "Mỗi nhóm chia hai: cặp có bản vá dài hơn bản lỗi và cặp có bản vá ngắn hơn (đếm ký tự; cặp bằng nhau không vào nhóm nào). "
              "Net@med dùng trung vị của chính nhóm con. Một mô hình chỉ dựa vào \"mã thêm vào\" sẽ cao ở nửa đầu và dưới 50% ở nửa sau.", "",
              "Cách đọc đặt trước (lộ trình, bước B1b): ở nhóm bản vá ngắn hơn, khoảng tin cậy của xếp hạng cặp chứa 50% thì ghi "
              "\"chưa phân biệt được với đoán mò\".", "",
              "| Nhóm | Loại bản vá | n | Nhánh | Xếp hạng cặp | Net@t0 | Net@med | Đọc (xếp hạng so với 50%) |",
              "|---|---|---:|---|---:|---:|---:|---|"]
        for g in rep["groups"]:
            for k in PATCH_TYPES:
                for name in list(LENGTH_RULES) + rep["models"]:
                    m = rep["by_patch_type"][name].get(f"{g}|{k}") or {}
                    if not m.get("n"):
                        continue
                    is_rule = name in LENGTH_RULES
                    ci = m.get("rank_acc_ci") or [0.0, 100.0]
                    verdict = "–" if is_rule else ("chưa phân biệt được với đoán mò" if ci[0] <= 50.0 <= ci[1]
                                                  else ("trên 50%" if m["rank_acc"] > 50.0 else "dưới 50%"))
                    t0 = "–" if is_rule else f"{m['t0']['net']:+.1f} {_ci(m['t0'].get('net_ci'))}"
                    L.append(f"| `{g}` | {names[k]} | {m['n']} | `{name}` | {m['rank_acc']:.1f} {_ci(m.get('rank_acc_ci'))} | {t0} | "
                             f"{m['t_median']['net']:+.1f} {_ci(m['t_median'].get('net_ci'))} | {verdict} |")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs", default=str(paths.EXP5 / "inputs" / "post_cutoff_148_pairs.jsonl"))
    ap.add_argument("--scores", nargs="*", default=[], help="name=path/to/extra_pair_scores.jsonl")
    ap.add_argument("--repro", nargs="*", default=[], help="name=new_scores.jsonl,stored_scores.jsonl (rows with idx + logit)")
    ap.add_argument("--out", default=str(paths.run_dir("b1_post148_report")))
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--B", type=int, default=2000)
    ap.add_argument("--title", default=DEFAULT_TITLE, help="first line of the report")
    a = ap.parse_args()

    pairs = load_pairs(a.pairs)
    model_scores, sources = {}, {}
    for item in a.scores:
        name, path = item.split("=", 1)
        model_scores[name] = load_scores(path, pairs)
        p = os.path.abspath(path)
        root = str(paths.EXP5.parent.parent)
        sources[name] = os.path.relpath(p, root).replace(os.sep, "/") if p.startswith(root) else os.path.basename(p)
    rep = build_report(pairs, model_scores, seed=a.seed, B=a.B)
    rep["sources"] = sources
    rep["repro"] = {}
    for item in a.repro:
        name, both = item.split("=", 1)
        new_path, ref_path = both.split(",", 1)
        rep["repro"][name] = compare_logits(new_path, ref_path)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "post148_report.json"), "w", encoding="utf-8") as fh:
        json.dump(rep, fh, indent=1)
    md = format_md(rep, sources, title=a.title)
    with open(os.path.join(a.out, "post148_report.md"), "w", encoding="utf-8") as fh:
        fh.write(md)
    print(md, flush=True)


if __name__ == "__main__":
    main()
