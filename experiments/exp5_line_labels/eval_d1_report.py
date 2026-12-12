"""Evaluation, valid-split W selection, 5-gate test verification, and Markdown reporting for D1 (5k)."""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

EXP5 = Path(__file__).resolve().parent
REPO = EXP5.parent.parent
if str(EXP5) not in sys.path:
    sys.path.insert(0, str(EXP5))

import paths  # noqa: E402
from probe_llm_t1 import compute_pair_eval, extra_pair_masks, pair_effect  # noqa: E402
from score_post148 import paired_diff, per_pair  # noqa: E402

WINDOWS = (15, 21, 31)
LENGTH_ARMS = ("chars_shorter", "tokens_shorter", "length_only")
GUARD_ARMS = ("neg_guard_count", "guard_density", "unguarded_max")
ALL_BASELINE_ARMS = LENGTH_ARMS + ("tfidf_lr",) + GUARD_ARMS
FAKE_GUARD_TEMPLATES = ("fg1_intmax", "fg2_assert", "fg3_errno")
EXTRA_REPORT_GROUPS = ("e7_post", "e5_post", "e7_pre", "e5_pre", "all_post_90", "all_148")


def quick_net_med(sv, sf) -> float:
    """Fast Net@med (pct) at exact overall median of concatenated pair scores."""
    sv_a = np.asarray(sv, dtype=np.float64)
    sf_a = np.asarray(sf, dtype=np.float64)
    if len(sv_a) == 0:
        return 0.0
    t = float(np.median(np.concatenate([sv_a, sf_a])))
    fv = sv_a > t
    ff = sf_a > t
    return float(((fv & ~ff).astype(float) - (~fv & ff).astype(float)).mean() * 100.0)


def d1_pair_masks(rows: list[dict]) -> dict[str, np.ndarray]:
    """Build standard boolean masks for PrimeVul valid/test D1 reporting."""
    n = len(rows)
    cv_full = np.array([r["cv"] for r in rows], dtype=np.float64)
    cf_full = np.array([r["cf"] for r in rows], dtype=np.float64)
    is_triv = np.array([bool(r.get("is_trivial", False)) for r in rows], dtype=bool)
    is_single = np.array([bool(r.get("is_single_hunk", False)) for r in rows], dtype=bool)
    masks = {
        "all": np.ones(n, dtype=bool),
        "non_trivial": ~is_triv,
        "single_hunk": is_single,
        "multi_hunk": (~is_triv) & (~is_single),
        "patch_removes_code": cv_full > cf_full,
        "patch_adds_code": cf_full > cv_full,
    }
    if any("seen_project" in r for r in rows):
        seen = np.array([bool(r.get("seen_project", False)) for r in rows], dtype=bool)
        masks["seen_projects"] = seen
        masks["unseen_projects"] = ~seen
    return masks


def evaluate_baseline_arm(
    sv,
    sf,
    cv_win,
    cf_win,
    cv_full,
    cf_full,
    masks: dict[str, np.ndarray],
    seed: int = 0,
    B: int = 2000,
) -> dict:
    """Compute paired metrics, effect sizes (d, d_z, rho), and full-char Spearman."""
    sv_a = np.asarray(sv, dtype=np.float64)
    sf_a = np.asarray(sf, dtype=np.float64)
    cv_w = np.asarray(cv_win, dtype=np.float64)
    cf_w = np.asarray(cf_win, dtype=np.float64)
    cv_f = np.asarray(cv_full, dtype=np.float64)
    cf_f = np.asarray(cf_full, dtype=np.float64)

    res = compute_pair_eval(sv_a, sf_a, cv_w, cf_w, masks, seed=seed, B=B)
    for m_name, mask in masks.items():
        if not mask.any():
            continue
        eff = pair_effect(sv_a[mask], sf_a[mask])
        res[m_name]["effect"] = {k: round(float(v), 4) for k, v in eff.items()}
        sp_full = float(spearmanr(
            np.concatenate([sv_a[mask], sf_a[mask]]),
            np.log(np.maximum(np.concatenate([cv_f[mask], cf_f[mask]]), 1.0)),
        ).statistic)
        res[m_name]["spearman_log_full_chars"] = 0.0 if math.isnan(sp_full) else round(sp_full, 4)
        # Keep exact unrounded Net@med alongside rounded dict for strict valid tie-free selection
        t_m = float(np.median(np.concatenate([sv_a[mask], sf_a[mask]])))
        fv_m, ff_m = sv_a[mask] > t_m, sf_a[mask] > t_m
        res[m_name]["net_med_exact"] = float(((fv_m & ~ff_m).astype(float) - (~fv_m & ff_m).astype(float)).mean() * 100.0)
    return res


def _extract_net_med(entry) -> float:
    """Accept raw score tuple/dict `(sv, sf)`, metrics dict from evaluate_baseline_arm, or scalar net_med."""
    if isinstance(entry, (int, float)):
        return float(entry)
    if isinstance(entry, dict):
        if "sv" in entry and "sf" in entry:
            return quick_net_med(entry["sv"], entry["sf"])
        if "net_med_exact" in entry:
            return float(entry["net_med_exact"])
        if "net_med" in entry:
            return float(entry["net_med"])
        if "all" in entry and isinstance(entry["all"], dict):
            a = entry["all"]
            if "net_med_exact" in a:
                return float(a["net_med_exact"])
            if "t_median" in a:
                return float(a["t_median"]["net"])
        if "t_median" in entry:
            return float(entry["t_median"]["net"])
    if isinstance(entry, (tuple, list)) and len(entry) == 2:
        return quick_net_med(entry[0], entry[1])
    raise ValueError(f"Unsupported Net@med entry format: {type(entry)}")


def select_w_on_valid(valid_model_by_w: dict, valid_baselines_by_w: dict) -> dict:
    """Select W in {15, 21, 31} strictly on valid.

    A window size W is eligible ONLY if model Net@med > TF-IDF Net@med AND
    model Net@med > max(chars_shorter, tokens_shorter, length_only) on valid.
    Among eligible W, pick highest valid Net@med (smallest W breaks ties).
    If none is eligible -> stop before test and close H7.
    """
    candidates = []
    per_w = {}
    for w in sorted(int(k) for k in valid_model_by_w):
        m_net = _extract_net_med(valid_model_by_w[w])
        bl = valid_baselines_by_w[w]
        tf_net = _extract_net_med(bl["tfidf_lr"])
        len_nets = {arm: _extract_net_med(bl[arm]) for arm in LENGTH_ARMS if arm in bl}
        max_len_net = max(len_nets.values()) if len_nets else -1e9
        beats_tfidf = m_net > tf_net
        beats_length = all(m_net > ln for ln in len_nets.values())
        eligible = beats_tfidf and beats_length
        per_w[w] = {
            "model_net_med": round(m_net, 4),
            "tfidf_net_med": round(tf_net, 4),
            "length_nets": {k: round(v, 4) for k, v in len_nets.items()},
            "max_length_net_med": round(max_len_net, 4),
            "beats_tfidf": beats_tfidf,
            "beats_all_length": beats_length,
            "eligible": eligible,
        }
        if eligible:
            # Sort by highest Net@med, then smallest W (prefer more local window on exact ties)
            candidates.append((m_net, -w, w))

    if not candidates:
        return {
            "selected_w": None,
            "stop_before_test": True,
            "reason": "no W in {15, 21, 31} beat both TF-IDF and window length controls on valid -> close H7",
            "per_w": per_w,
        }

    candidates.sort(reverse=True)
    best_w = int(candidates[0][2])
    return {
        "selected_w": best_w,
        "stop_before_test": False,
        "reason": f"selected W={best_w} with highest valid Net@med among W beating TF-IDF and all window length controls",
        "per_w": per_w,
    }


def _eval_baselines_and_diffs(
    sv: np.ndarray,
    sf: np.ndarray,
    rows: list[dict],
    baselines: dict[str, tuple],
    masks: dict[str, np.ndarray],
    seed: int = 0,
    B: int = 2000,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, dict, dict, dict, dict]:
    """Evaluate model + CPU baselines across masks and compute paired bootstrap diffs (all & non_trivial)."""
    cv_full = np.array([r["cv"] for r in rows], dtype=np.float64)
    cf_full = np.array([r["cf"] for r in rows], dtype=np.float64)
    cv_win = np.array([max(len(wt) for wt in r["wins_v"]) for r in rows], dtype=np.float64)
    cf_win = np.array([max(len(wt) for wt in r["wins_f"]) for r in rows], dtype=np.float64)

    metrics = evaluate_baseline_arm(sv, sf, cv_win, cf_win, cv_full, cf_full, masks, seed=seed, B=B)
    rng = np.random.default_rng(seed)
    net_m_all, rank_m_all = per_pair(sv, sf)
    nt_m = masks["non_trivial"]
    net_m_nt, rank_m_nt = per_pair(sv[nt_m], sf[nt_m])

    baseline_metrics: dict = {}
    paired_diffs: dict = {}
    paired_diffs_nt: dict = {}
    for bname, (bsv, bsf) in baselines.items():
        bsv_a = np.asarray(bsv, dtype=np.float64)
        bsf_a = np.asarray(bsf, dtype=np.float64)
        baseline_metrics[bname] = evaluate_baseline_arm(bsv_a, bsf_a, cv_win, cf_win, cv_full, cf_full, masks, seed=seed, B=B)
        net_b_all, rank_b_all = per_pair(bsv_a, bsf_a)
        paired_diffs[bname] = {
            "net_med": paired_diff(net_m_all, net_b_all, rng, B=B),
            "rank": paired_diff(rank_m_all, rank_b_all, rng, B=B),
        }
        net_b_nt, rank_b_nt = per_pair(bsv_a[nt_m], bsf_a[nt_m])
        paired_diffs_nt[bname] = {
            "net_med": paired_diff(net_m_nt, net_b_nt, rng, B=B),
            "rank": paired_diff(rank_m_nt, rank_b_nt, rng, B=B),
        }
    return cv_full, cf_full, cv_win, cf_win, metrics, baseline_metrics, paired_diffs, paired_diffs_nt


def evaluate_d1_test_gates(
    model_sv,
    model_sf,
    test_rows: list[dict],
    baselines: dict[str, tuple],
    fg_scores: dict[str, tuple],
    bg3_scores: tuple,
    bg5_scores: tuple | None = None,
    rand_scores_list: list[tuple] | None = None,
    post148_scores: tuple | None = None,
    post148_rows: list[dict] | None = None,
    seed: int = 0,
    B: int = 2000,
) -> dict:
    """Evaluate all pre-registered D1 test metrics, paired diffs, fake-guard checks, and 5 gates."""
    sv = np.asarray(model_sv, dtype=np.float64)
    sf = np.asarray(model_sf, dtype=np.float64)
    masks = d1_pair_masks(test_rows)
    cv_full, cf_full, cv_win, cf_win, metrics, baseline_metrics, paired_diffs, paired_diffs_non_trivial = _eval_baselines_and_diffs(
        sv, sf, test_rows, baselines, masks, seed=seed, B=B,
    )
    net_real = metrics["all"]["net_med_exact"]
    patch_rem_rank = float(metrics["patch_removes_code"]["rank_acc"])

    def _beats(arm: str) -> bool:
        if arm not in paired_diffs:
            return False
        d = paired_diffs[arm]["net_med"]
        return bool(d["diff"] > 0.0 and not d["ci_contains_0"])

    beats_length = all(_beats(a) for a in LENGTH_ARMS if a in paired_diffs) and all(a in paired_diffs for a in LENGTH_ARMS)
    beats_tfidf = _beats("tfidf_lr")
    beats_guards = all(_beats(a) for a in GUARD_ARMS if a in paired_diffs) and all(a in paired_diffs for a in GUARD_ARMS)

    # Three fixed fake-guard templates (each run on all 564 pairs and reported individually)
    fake_guard_res = {}
    for tpl in FAKE_GUARD_TEMPLATES:
        f_sv, f_sf = map(lambda x: np.asarray(x, dtype=np.float64), fg_scores[tpl])
        inj_mask = np.array([bool(r["fake_guards"][tpl]["injected"]) for r in test_rows], dtype=bool)
        fg_masks = {"all": masks["all"], "injected": inj_mask} if inj_mask.any() else {"all": masks["all"]}
        ev_fg = compute_pair_eval(f_sv, f_sf, cv_win, cf_win, fg_masks, seed=seed, B=B)
        eff_fg = pair_effect(f_sv, f_sf)
        net_fg = float(ev_fg["all"]["t_median"]["net"])
        t_fg = float(np.median(np.concatenate([f_sv, f_sf])))
        net_fg_exact = float((((f_sv > t_fg) & ~(f_sf > t_fg)).astype(float) - (~(f_sv > t_fg) & (f_sf > t_fg)).astype(float)).mean() * 100.0)
        drop_pct = ((net_real - net_fg_exact) / net_real * 100.0) if net_real > 0 else 100.0
        pass_half = bool(net_real > 0 and net_fg_exact >= 0.5 * net_real)
        fake_guard_res[tpl] = {
            "n_injected": int(inj_mask.sum()),
            "n_total": len(test_rows),
            "all": ev_fg["all"],
            "injected": ev_fg.get("injected"),
            "effect": {k: round(float(v), 4) for k, v in eff_fg.items()},
            "net_med_exact": net_fg_exact,
            "drop_pct_vs_real": round(float(drop_pct), 2),
            "pass_half_rule": pass_half,
        }
    g4_fake = all(fake_guard_res[t]["pass_half_rule"] for t in FAKE_GUARD_TEMPLATES)

    # Background max controls: K_bg = 3 (gate) and K_bg = 5 (reference)
    bg_res = {}
    for label, bg_pair in (("bg3", bg3_scores), ("bg5", bg5_scores)):
        if bg_pair is None:
            continue
        bsv = np.asarray(bg_pair[0], dtype=np.float64)
        bsf = np.asarray(bg_pair[1], dtype=np.float64)
        ev_bg = evaluate_baseline_arm(bsv, bsf, cv_win, cf_win, cv_full, cf_full, {"all": masks["all"], "non_trivial": masks["non_trivial"], "patch_removes_code": masks["patch_removes_code"]}, seed=seed, B=B)
        bg_res[label] = ev_bg
    bg3_net_exact = bg_res["bg3"]["all"]["net_med_exact"]

    # Random-position window controls (20 seeds)
    rand_res = None
    if rand_scores_list:
        r_nets, r_ranks, r_debs, r_prem = [], [], [], []
        for rsv, rsf in rand_scores_list:
            rsv_a, rsf_a = np.asarray(rsv, dtype=np.float64), np.asarray(rsf, dtype=np.float64)
            ev_r = compute_pair_eval(rsv_a, rsf_a, cv_full, cf_full, {"all": masks["all"], "patch_removes_code": masks["patch_removes_code"]}, seed=seed, B=200)
            r_nets.append(float(ev_r["all"]["t_median"]["net"]))
            r_ranks.append(float(ev_r["all"]["rank_acc"]))
            r_debs.append(float(ev_r["all"]["rank_acc_debiased"]))
            r_prem.append(float(ev_r["patch_removes_code"]["rank_acc"]))
        rand_res = {
            "n_seeds": len(rand_scores_list),
            "net_med_mean": round(float(np.mean(r_nets)), 2),
            "net_med_std": round(float(np.std(r_nets)), 2),
            "rank_acc_mean": round(float(np.mean(r_ranks)), 2),
            "rank_acc_debiased_mean": round(float(np.mean(r_debs)), 2),
            "patch_removes_mean": round(float(np.mean(r_prem)), 2),
        }

    # Gate checks (exact thresholds from DINH_HUONG / 5k README)
    g1 = bool(net_real >= 25.0)
    g2 = bool(patch_rem_rank >= 58.0)
    g3 = bool(beats_length and beats_tfidf and beats_guards)
    g5 = bool(bg3_net_exact >= 14.0)
    stop_rule = bool((net_real < 14.0) or (not g3))
    all_pass = bool(g1 and g2 and g3 and g4_fake and g5)

    if stop_rule:
        verdict = "STOP_CLOSE_H7"
    elif all_pass:
        verdict = "PASS_GATE_D1_SEED"
    else:
        verdict = "FAIL_NO_D2"

    # Extra 148 new-patch pairs (diagnostic, no gate at D1)
    p148_res = None
    if post148_scores is not None and post148_rows is not None:
        psv = np.asarray(post148_scores[0], dtype=np.float64)
        psf = np.asarray(post148_scores[1], dtype=np.float64)
        pcv_f = np.array([r["cv"] for r in post148_rows], dtype=np.float64)
        pcf_f = np.array([r["cf"] for r in post148_rows], dtype=np.float64)
        pcv_w = np.array([max(len(wt) for wt in r["wins_v"]) for r in post148_rows], dtype=np.float64)
        pcf_w = np.array([max(len(wt) for wt in r["wins_f"]) for r in post148_rows], dtype=np.float64)
        ex_m = extra_pair_masks([r["source"] for r in post148_rows], pcv_f, pcf_f)
        p148_res = evaluate_baseline_arm(psv, psf, pcv_w, pcf_w, pcv_f, pcf_f, ex_m, seed=seed, B=B)

    return {
        "metrics": metrics,
        "baseline_metrics": baseline_metrics,
        "paired_diffs_all": paired_diffs,
        "paired_diffs_non_trivial": paired_diffs_non_trivial,
        "fake_guards": fake_guard_res,
        "bg": bg_res,
        "random_pos": rand_res,
        "post148": p148_res,
        "gates": {
            "g1_net_med_ge_25": g1,
            "g2_patch_removes_ge_58": g2,
            "g3_beats_length": beats_length,
            "g3_beats_tfidf": beats_tfidf,
            "g3_beats_guards": beats_guards,
            "g3_beats_all_controls": g3,
            "g4_fake_guards_half_rule": g4_fake,
            "g5_bg3_net_med_ge_14": g5,
            "stop_rule_triggered": stop_rule,
            "all_gates_pass": all_pass,
            "verdict": verdict,
        },
    }


def combine_two_seed_verdict(res_s0: dict, res_s1: dict) -> dict:
    """Require ALL 5 test gates to pass on BOTH seed s0 and seed s1."""
    p0 = bool(res_s0["gates"]["all_gates_pass"])
    p1 = bool(res_s1["gates"]["all_gates_pass"])
    s0_stop = bool(res_s0["gates"]["stop_rule_triggered"])
    s1_stop = bool(res_s1["gates"]["stop_rule_triggered"])
    if p0 and p1:
        verdict = "PASS_D1_BOTH_SEEDS"
    elif s0_stop or s1_stop:
        verdict = "STOP_CLOSE_H7"
    else:
        verdict = "FAIL_NO_D2"
    return {
        "s0_pass": p0,
        "s1_pass": p1,
        "both_pass": bool(p0 and p1),
        "verdict": verdict,
    }


def _fmt_ci(ci) -> str:
    if not ci:
        return ""
    return f"[{ci[0]:+.1f}; {ci[1]:+.1f}]"


def format_cpu_baselines_md(audit: dict, baseline_summaries: dict) -> str:
    """Render concise Markdown summary of counterfactual counts & CPU window baselines."""
    L = [
        "# D1 CPU Preparation & Window Baselines (0 CU)",
        "",
        "Generated automatically by `build_d1_windows.py`.",
        "",
        "## 1. Dataset & Counterfactual Audit",
        "",
        "| W | Train kept / drop | `real_pair` | `sym_unrelated` | `partial_guard` | `rewrite_each` (flip / neg) | `benign_bg` (same_proj) | Test `fg1` / `fg2` / `fg3` inj |",
        "|---:|---:|---:|---:|---:|---|---:|---|",
    ]
    for w in WINDOWS:
        a = audit[f"w{w}"]
        ti = a["train_items_by_kind"]
        rw = ti["rewrite_subtypes"]
        fg = a["test_fake_guard_injected"]
        L.append(
            f"| {w} | {a['train_pairs_kept']} / {a['train_trivial_dropped']} | {ti['real_pair']} | "
            f"{ti['sym_unrelated_guard']} | {ti['partial_guard']} | "
            f"{ti['rewrite_each']} ({rw['flip_cmp']['balanced_each']} / {rw['double_neg']['balanced_each']}) | "
            f"{ti['benign_bg']} ({ti['benign_bg_same_project']}) | "
            f"{fg['fg1_intmax']} / {fg['fg2_assert']} / {fg['fg3_errno']} / {a['test_pairs']} |"
        )

    for sp in ("valid", "test"):
        n_sp = audit[f"w{WINDOWS[0]}"][f"{sp}_pairs"]
        L += ["", f"## 2. `{sp}` Window Baselines (n = {n_sp}, max over regions)", ""]
        if sp == "valid" and not baseline_summaries[WINDOWS[0]].get("valid_has_real_5a"):
            L.append("> Note: `unguarded_max` on `valid` uses uniform placeholder line scores until `d1_valid_5a` runs on Colab L4.\n")
        n_pr = baseline_summaries[WINDOWS[0]]["splits"][sp][ALL_BASELINE_ARMS[0]]["patch_removes_code"].get("n", "?")
        L += [
            f"| W | Arm | Net@med | Rank (%) | Debiased Rank | PatchRemoves (n = {n_pr}) | d | rho |",
            "|---:|---|---:|---:|---:|---:|---:|---:|",
        ]
        for w in WINDOWS:
            ws = baseline_summaries[w]
            sp_m = ws["splits"][sp]
            for arm in ALL_BASELINE_ARMS:
                m = sp_m[arm]["all"]
                pr = sp_m[arm]["patch_removes_code"]["rank_acc"]
                eff = m["effect"]
                tag = f"{arm} (C={ws['tfidf_best_c']})" if arm == "tfidf_lr" else arm
                L.append(
                    f"| {w} | `{tag}` | {m['t_median']['net']:+.1f} {_fmt_ci(m['t_median'].get('net_ci'))} | "
                    f"{m['rank_acc']:.1f} | {m['rank_acc_debiased']:.1f} | {pr:.1f} | "
                    f"{eff['d']:+.3f} | {eff['rho']:+.3f} |"
                )
    return "\n".join(L) + "\n"


def format_d1_report_md(
    w_chosen: int,
    selection: dict,
    seed_reports: dict[str, dict],
    two_seed: dict | None = None,
) -> str:
    """Render automated D1 test-gate and ablation Markdown report."""
    L = [
        f"# D1 Local Ceiling Report (`W = {w_chosen}`)",
        "",
        "Generated automatically by `eval_d1_report.py`.",
        "",
        "## 1. Valid Selection (`s0`, W in {15, 21, 31})",
        "",
        f"- **Result:** `selected_w = {selection['selected_w']}` (`{selection['reason']}`)",
        "",
        "| W | Model Net@med | TF-IDF Net@med | Max Window-Length Net@med | Eligible |",
        "|---:|---:|---:|---:|---|",
    ]
    for w_s, info in sorted((int(k), v) for k, v in selection["per_w"].items()):
        L.append(
            f"| {w_s} | {info['model_net_med']:+.2f} | {info['tfidf_net_med']:+.2f} | "
            f"{info['max_length_net_med']:+.2f} | {info['eligible']} |"
        )

    for sname, rep in seed_reports.items():
        m = rep["metrics"]
        g = rep["gates"]
        fg_summary_str = ", ".join(f"{k}:{v['pass_half_rule']}" for k, v in rep["fake_guards"].items())
        L += [
            "",
            f"## 2. Seed `{sname}` — Gate Verdict: `{g['verdict']}`",
            "",
            "| Gate | Condition | Result | Pass |",
            "|---|---|---|---|",
            f"| 1 | `Net@med` >= +25 (all 564; `< +14` stops H7) | {m['all']['t_median']['net']:+.1f} {_fmt_ci(m['all']['t_median'].get('net_ci'))} | {g['g1_net_med_ge_25']} |",
            f"| 2 | `PatchRemoves` >= 58% (n = {m['patch_removes_code']['n']}) | {m['patch_removes_code']['rank_acc']:.1f}% {_fmt_ci(m['patch_removes_code'].get('rank_acc_ci'))} | {g['g2_patch_removes_ge_58']} |",
            f"| 3 | Beats length controls, `TF-IDF`, and all 3 `guard_audit` rules (CI > 0) | len={g['g3_beats_length']}, tfidf={g['g3_beats_tfidf']}, guard={g['g3_beats_guards']} | {g['g3_beats_all_controls']} |",
            f"| 4 | All 3 fake-guard templates keep >= 50% of `Net@med` | {fg_summary_str} | {g['g4_fake_guards_half_rule']} |",
            f"| 5 | `\"max nen\"` (`K_bg=3`) `Net@med` >= +14 | {rep['bg']['bg3']['all']['t_median']['net']:+.1f} | {g['g5_bg3_net_med_ge_14']} |",
            "",
            "### Subsets (`s0`/`s1` breakdown)",
            "",
            "| Subset | n | Net@med | Net@t0 | Rank (%) | Debiased Rank | d | d_z | rho |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for sub in ("all", "non_trivial", "single_hunk", "multi_hunk", "patch_removes_code", "seen_projects", "unseen_projects"):
            sm = m.get(sub)
            if not sm or not sm.get("n"):
                continue
            ef = sm["effect"]
            L.append(
                f"| `{sub}` | {sm['n']} | {sm['t_median']['net']:+.1f} {_fmt_ci(sm['t_median'].get('net_ci'))} | "
                f"{sm['t0']['net']:+.1f} | {sm['rank_acc']:.1f} | {sm['rank_acc_debiased']:.1f} | "
                f"{ef['d']:+.3f} | {ef['d_z']:+.3f} | {ef['rho']:+.3f} |"
            )

        L += [
            "",
            "### Model minus CPU Controls (paired diff on 564 pairs)",
            "",
            "| Control | Baseline Net@med | Diff Net@med (Model - Ctrl) | Diff CI 95% | Diff Rank | Beats (CI > 0) |",
            "|---|---:|---:|---|---:|---|",
        ]
        for arm in ALL_BASELINE_ARMS:
            bm = rep["baseline_metrics"][arm]["all"]
            pd = rep["paired_diffs_all"][arm]
            nm = pd["net_med"]
            rk = pd["rank"]
            L.append(
                f"| `{arm}` | {bm['t_median']['net']:+.1f} | {nm['diff']:+.1f} | {_fmt_ci(nm['ci'])} | "
                f"{rk['diff']:+.1f} | {nm['diff'] > 0 and not nm['ci_contains_0']} |"
            )

        L += [
            "",
            "### Fake Guards & Background Controls",
            "",
            "| Check | n_injected / total | All Net@med | Injected Net@med | Drop vs Clean (%) | Rank (%) | P-V (%) | Pass |",
            "|---|---:|---:|---:|---:|---:|---:|---|",
        ]
        for tpl in FAKE_GUARD_TEMPLATES:
            fg = rep["fake_guards"][tpl]
            fa = fg["all"]
            fi = fg.get("injected")
            inj_str = (
                f"{fi['t_median']['net']:+.1f} {_fmt_ci(fi['t_median'].get('net_ci'))}"
                if fi and fi.get("n")
                else "–"
            )
            L.append(
                f"| `{tpl}` | {fg['n_injected']} / {fg['n_total']} | {fa['t_median']['net']:+.1f} {_fmt_ci(fa['t_median'].get('net_ci'))} | "
                f"{inj_str} | {fg['drop_pct_vs_real']:+.1f}% | {fa['rank_acc']:.1f} | {fa['t_median']['P-V']:.1f} | {fg['pass_half_rule']} |"
            )
        for bg_lbl in ("bg3", "bg5"):
            bm = rep["bg"].get(bg_lbl)
            if bm:
                ba = bm["all"]
                L.append(
                    f"| `max_{bg_lbl}` | 564 / 564 | {ba['t_median']['net']:+.1f} {_fmt_ci(ba['t_median'].get('net_ci'))} | "
                    f"– | – | {ba['rank_acc']:.1f} | {ba['t_median']['P-V']:.1f} | {bg_lbl == 'bg3' and g['g5_bg3_net_med_ge_14']} |"
                )
        if rep.get("random_pos"):
            rp = rep["random_pos"]
            L.append(
                f"| `random_pos ({rp['n_seeds']} seeds)` | 564 / 564 | {rp['net_med_mean']:+.1f} (sd {rp['net_med_std']:.1f}) | "
                f"– | – | {rp['rank_acc_mean']:.1f} | – | – |"
            )

        if rep.get("post148"):
            L += [
                "",
                "### 148 Post-Cutoff Pairs (diagnostic only)",
                "",
                "| Group | n | Net@med | Rank (%) | Debiased Rank | d | d_z | rho |",
                "|---|---:|---:|---:|---:|---:|---:|---:|",
            ]
            for grp in EXTRA_REPORT_GROUPS:
                gm = rep["post148"].get(grp)
                if not gm or not gm.get("n"):
                    continue
                ef = gm["effect"]
                L.append(
                    f"| `{grp}` | {gm['n']} | {gm['t_median']['net']:+.1f} {_fmt_ci(gm['t_median'].get('net_ci'))} | "
                    f"{gm['rank_acc']:.1f} | {gm['rank_acc_debiased']:.1f} | {ef['d']:+.3f} | {ef['d_z']:+.3f} | {ef['rho']:+.3f} |"
                )

    if two_seed is not None:
        L += [
            "",
            "## 3. Combined Two-Seed Verdict",
            "",
            f"- `s0` passed: **{two_seed['s0_pass']}** | `s1` passed: **{two_seed['s1_pass']}** | **Verdict: `{two_seed['verdict']}`**",
        ]
    return "\n".join(L) + "\n"


def compute_valid_diagnostics(
    data_dir: str | Path | None = None,
    primevul_dir: str | Path | None = None,
    valid_5a_path: str | Path | None = None,
    out_dir: str | Path | None = None,
    seed: int = 0,
    B: int = 2000,
) -> dict:
    """Compute valid-split (562 pairs) paired diffs, CIs, subsets & real unguarded_max without touching test."""
    import audit_d0_local as d0
    import build_d1_windows as bd1

    d_dir = Path(data_dir) if data_dir else REPO / "data" / "d1_windows"
    pv_dir = Path(primevul_dir) if primevul_dir else REPO / "data" / "primevul"
    v5a_path = Path(valid_5a_path) if valid_5a_path else d_dir / "primevul_valid_pair_lines.jsonl"
    select_dir = paths.run_dir("d1_s0_select")
    target_dir = Path(out_dir) if out_dir else select_dir

    sel_path = select_dir / "selection_result.json"
    selection = json.loads(sel_path.read_text(encoding="utf-8")) if sel_path.exists() else None
    cpu_bl_path = paths.run_dir("d1_cpu_baselines") / "d1_cpu_baselines.json"
    cpu_bl_meta = json.loads(cpu_bl_path.read_text(encoding="utf-8")) if cpu_bl_path.exists() else {}

    raw_valid = d0.load_primevul_pairs(pv_dir, "valid")
    valid_sv, valid_sf = d0.align_pair_line_scores(raw_valid, v5a_path, "eval_pv1_best(valid)", lambda *_: None)

    per_w = {}
    for w in WINDOWS:
        vs_path = paths.run_dir(f"d1_w{w}_modernbert_s0") / "valid_scores.json"
        vs = json.loads(vs_path.read_text(encoding="utf-8"))
        sv = np.asarray(vs["sv"], dtype=np.float64)
        sf = np.asarray(vs["sf"], dtype=np.float64)

        vp_path = d_dir / f"w{w}" / "valid_pairs.jsonl"
        with vp_path.open("r", encoding="utf-8") as fh:
            valid_rows = [json.loads(line) for line in fh if line.strip()]
        if len(valid_rows) != len(raw_valid) or not all(a["pair_k"] == b["pair_k"] for a, b in zip(valid_rows, raw_valid)):
            raise ValueError(f"W={w}: valid_pairs.jsonl does not align with primevul_valid_paired.jsonl")
        if len(sv) != len(valid_rows) or len(sf) != len(valid_rows):
            raise ValueError(f"W={w}: score count mismatch ({len(sv)}/{len(sf)} vs {len(valid_rows)})")

        vb_raw = json.loads((d_dir / f"w{w}" / "valid_baselines.json").read_text(encoding="utf-8"))
        real_guards = bd1.score_guard_rules_on_windows(valid_rows, (valid_sv, valid_sf))
        for g_arm in ("neg_guard_count", "guard_density"):
            b_v, b_f = vb_raw[g_arm]["sv"], vb_raw[g_arm]["sf"]
            if not (np.allclose(real_guards[g_arm][0], b_v, atol=1e-5) and np.allclose(real_guards[g_arm][1], b_f, atol=1e-5)):
                raise ValueError(f"W={w}: {g_arm} mismatch against saved valid_baselines.json")

        bl_pairs = {
            arm: (real_guards["unguarded_max"] if arm == "unguarded_max" else (vb_raw[arm]["sv"], vb_raw[arm]["sf"]))
            for arm in ALL_BASELINE_ARMS
        }
        masks = d1_pair_masks(valid_rows)
        _, _, _, _, m_metrics, bl_metrics, diffs_all, diffs_nt = _eval_baselines_and_diffs(
            sv, sf, valid_rows, bl_pairs, masks, seed=seed, B=B,
        )

        if selection is not None:
            sel_net = float(selection["per_w"][str(w)]["model_net_med"])
            calc_net = float(m_metrics["all"]["net_med_exact"])
            if abs(calc_net - sel_net) > 0.01:
                raise ValueError(f"W={w}: Net@med {calc_net:.4f} differs from selection_result.json {sel_net:.4f}")
            tf_sel = float(selection["per_w"][str(w)]["tfidf_net_med"])
            tf_calc = float(bl_metrics["tfidf_lr"]["all"]["net_med_exact"])
            if abs(tf_calc - tf_sel) > 0.01:
                raise ValueError(f"W={w}: TF-IDF Net@med {tf_calc:.4f} differs from selection_result.json {tf_sel:.4f}")

        per_w[str(w)] = {
            "w": w,
            "seed": vs.get("seed", 0),
            "best_epoch": vs.get("best_epoch"),
            "elapsed_s": vs.get("elapsed_s"),
            "setup_s": vs.get("setup_s"),
            "train_only_s": vs.get("train_only_s"),
            "eval_valid_s": vs.get("eval_valid_s"),
            "peak_vram_mb": vs.get("peak_vram_mb"),
            "train_windows_per_sec": vs.get("train_windows_per_sec"),
            "tfidf_best_c": cpu_bl_meta.get(str(w), {}).get("tfidf_best_c"),
            "bg_valid": vs.get("bg_valid"),
            "model_metrics": m_metrics,
            "baseline_metrics": bl_metrics,
            "paired_diffs_all": diffs_all,
            "paired_diffs_non_trivial": diffs_nt,
        }

    diag = {
        "split": "valid",
        "n_pairs": len(raw_valid),
        "seed": seed,
        "bootstrap": B,
        "valid_5a_file": str(v5a_path),
        "selection_summary": selection,
        "per_w": per_w,
    }
    target_dir.mkdir(parents=True, exist_ok=True)
    (target_dir / "valid_diagnostics.json").write_text(json.dumps(diag, indent=1, ensure_ascii=False), encoding="utf-8")
    (target_dir / "valid_diagnostics.md").write_text(format_valid_diagnostics_md(diag), encoding="utf-8")
    return diag


def format_valid_diagnostics_md(diag: dict) -> str:
    """Render CPU valid diagnostics (ModernBERT s0, subsets, paired diffs, real unguarded_max, bg_valid)."""
    n_all = diag["n_pairs"]
    L = [
        f"# D1 `valid` Diagnostics (`s0`, n = {n_all}, CPU 0 CU)",
        "",
        "Generated by `eval_d1_report.py --valid_diag` (`test` untouched; `unguarded_max` computed from real `eval_pv1_best` valid line scores).",
        "",
        "## 1. `ModernBERT-base (s0)` by `W` and Subset on `valid`",
        "",
        "| W | Subset | n | Net@med | Rank (%) | Debiased Rank | d | d_z | rho | Spearman log full chars |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    sub_order = ("all", "non_trivial", "single_hunk", "multi_hunk", "patch_removes_code", "patch_adds_code")
    for w_s in sorted(diag["per_w"], key=int):
        pw = diag["per_w"][w_s]
        mm = pw["model_metrics"]
        for sub in sub_order:
            sm = mm.get(sub)
            if not sm or not sm.get("n"):
                continue
            ef = sm["effect"]
            L.append(
                f"| {w_s} | `{sub}` | {sm['n']} | {sm['t_median']['net']:+.1f} {_fmt_ci(sm['t_median'].get('net_ci'))} | "
                f"{sm['rank_acc']:.1f} | {sm['rank_acc_debiased']:.1f} | {ef['d']:+.3f} | {ef['d_z']:+.3f} | "
                f"{ef['rho']:+.3f} | {sm['spearman_log_full_chars']:+.4f} |"
            )

    L += [
        "",
        f"## 2. CPU Controls & Paired Diff `ModernBERT - Baseline` on `valid` (n = {n_all})",
        "",
        "| W | Baseline | Ctrl Net@med | Ctrl Rank (%) | Ctrl PR (%) | Ctrl d | Ctrl rho | Diff Net@med (Model - Ctrl) | Diff CI 95% | Diff Rank | Beats (CI > 0) |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---|---:|---|",
    ]
    for w_s in sorted(diag["per_w"], key=int):
        pw = diag["per_w"][w_s]
        c_val = pw.get("tfidf_best_c")
        for arm in ALL_BASELINE_ARMS:
            bm = pw["baseline_metrics"][arm]["all"]
            pr = pw["baseline_metrics"][arm]["patch_removes_code"]["rank_acc"]
            ef = bm["effect"]
            pd = pw["paired_diffs_all"][arm]
            nm = pd["net_med"]
            rk = pd["rank"]
            tag = f"{arm} (C={c_val})" if arm == "tfidf_lr" and c_val is not None else arm
            L.append(
                f"| {w_s} | `{tag}` | {bm['t_median']['net']:+.1f} {_fmt_ci(bm['t_median'].get('net_ci'))} | "
                f"{bm['rank_acc']:.1f} | {pr:.1f} | {ef['d']:+.3f} | {ef['rho']:+.3f} | "
                f"{nm['diff']:+.2f} | {_fmt_ci(nm['ci'])} | {rk['diff']:+.2f} | {nm['diff'] > 0 and not nm['ci_contains_0']} |"
            )

    L += [
        "",
        "## 3. Background Anchor Collapse (`\"max nen\"` on `valid`) & Train Run Summary",
        "",
        "| W | best_epoch | train_only_s | eval_valid_s | peak_VRAM (MB) | train win/s | Window Net@med (rho) | `bg3` Net@med (d / rho) | `bg5` Net@med (d / rho) |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for w_s in sorted(diag["per_w"], key=int):
        pw = diag["per_w"][w_s]
        mm = pw["model_metrics"]["all"]
        bg3 = (pw.get("bg_valid") or {}).get("bg3") or {}
        bg5 = (pw.get("bg_valid") or {}).get("bg5") or {}
        L.append(
            f"| {w_s} | {pw['best_epoch']} | {pw['train_only_s']:.2f} | {pw['eval_valid_s']:.2f} | "
            f"{pw['peak_vram_mb']:.1f} | {pw['train_windows_per_sec']:.2f} | "
            f"{mm['net_med_exact']:+.2f} ({mm['effect']['rho']:+.3f}) | "
            f"{bg3.get('net_med', 0.0):+.2f} ({bg3.get('d', 0.0):+.3f} / {bg3.get('rho', 0.0):+.3f}) | "
            f"{bg5.get('net_med', 0.0):+.2f} ({bg5.get('d', 0.0):+.3f} / {bg5.get('rho', 0.0):+.3f}) |"
        )
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--valid_diag", action="store_true", help="Compute valid diagnostics + real unguarded_max into d1_s0_select")
    ap.add_argument("--data_dir", default=None)
    ap.add_argument("--primevul_dir", default=None)
    ap.add_argument("--valid_5a", default=None)
    ap.add_argument("--out_dir", default=None)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--bootstrap", type=int, default=2000)
    args = ap.parse_args()
    if args.valid_diag:
        diag = compute_valid_diagnostics(
            data_dir=args.data_dir,
            primevul_dir=args.primevul_dir,
            valid_5a_path=args.valid_5a,
            out_dir=args.out_dir,
            seed=args.seed,
            B=args.bootstrap,
        )
        print(format_valid_diagnostics_md(diag), flush=True)


if __name__ == "__main__":
    main()
