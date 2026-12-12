"""CPU unit tests for D1 local verification scripts (5k_kiem_tai_cho_tran)."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

EXP5 = Path(__file__).resolve().parent
COLAB = EXP5 / "colab"
for p in (EXP5, COLAB):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import build_d1_windows as bd1  # noqa: E402
import eval_d1_report as ed1  # noqa: E402
import score_pairs_lines as spl  # noqa: E402


def _long_c_pair(gap: int = 12):
    """Build a synthetic pair with 2 hunks separated by `gap` filler lines."""
    filler = [f"    acc += step_{k};" for k in range(gap)]
    head = [
        "int process_buf(char *buf, int len, int tag, int unused_flag) {",
        "    int acc = 0;",
        "    memcpy(dst, buf, len);",  # line 2 (hunk 1)
    ]
    mid = filler + [
        "    use_extra(tag);",  # hunk 2 near line 3 + gap
    ]
    tail = [
        "    return acc;",
        "}",
    ]
    fv = "\n".join(head + mid + tail)

    head_f = [
        "int process_buf(char *buf, int len, int tag, int unused_flag) {",
        "    int acc = 0;",
        "    if (len < 0) return -1;",
        "    memcpy(dst, buf, len);",
    ]
    mid_f = filler + [
        "    if (tag == 0) return -1;",
        "    use_extra(tag);",
    ]
    ff = "\n".join(head_f + mid_f + tail)
    return fv, ff


class TestD1Local(unittest.TestCase):
    def test_region_merging_and_trivial_pair_handling(self):
        fv, ff = _long_c_pair(gap=12)
        # Gap = 12: W=15 has 15//2=7 -> 2 regions; W=31 has 31//2=15 -> merged to 1 region
        r15 = bd1.extract_pair_regions(fv, ff, w=15)
        r31 = bd1.extract_pair_regions(fv, ff, w=31)
        self.assertFalse(r15["is_trivial"])
        self.assertFalse(r15["is_single_hunk"])
        self.assertEqual(len(r15["regions"]), 2)
        self.assertEqual(len(r31["regions"]), 1)
        for rg in r15["regions"]:
            self.assertLessEqual(rg["win_v"].count("\n") + 1, 15)
            self.assertLessEqual(rg["win_f"].count("\n") + 1, 15)

        # Single hunk flag
        sv = "int f(int *p) {\n    return *p;\n}"
        sf = "int f(int *p) {\n    if (!p) return -1;\n    return *p;\n}"
        rs = bd1.extract_pair_regions(sv, sf, w=15)
        self.assertTrue(rs["is_single_hunk"])
        self.assertFalse(rs["is_trivial"])

        # Trivial pair (comment/brace-only diff): Method A fallback gives 1 region + is_trivial=True
        tv = "int g(int x) {\n    // old\n    return x;\n}"
        tf = "int g(int x) {\n    // new comment\n    return x;\n}"
        rt = bd1.extract_pair_regions(tv, tf, w=15)
        self.assertTrue(rt["is_trivial"])
        self.assertFalse(rt["is_single_hunk"])
        self.assertEqual(len(rt["regions"]), 1)

        # Trivial whitespace/brace-style change with non-zero raw lines (patch_taxonomy == trivial)
        wv = "int h(int x) {\n    if (x) foo(x);\n    return x;\n}"
        wf = "int h(int x) {\n    if(x)foo(x);\n    return x;\n}"
        rw = bd1.extract_pair_regions(wv, wf, w=15)
        self.assertTrue(rw["is_trivial"])
        self.assertEqual(len(rw["regions"]), 1)

    def test_unrelated_vars_excludes_diff_and_3line_collar(self):
        lines_v = [
            "int foo(int p_diff, int p_collar, int p_far_ok, double p_flt) {",
            "    int loc_near = 1;",
            "    int loc_ok = 2;",
            "    // padding 1",
            "    // padding 2",
            "    // padding 3",
            "    use(loc_near);",     # line 6: within 3 lines above hunk at line 9
            "    use(p_collar);",     # line 7: within 2 lines above hunk
            "    int pad_var = 0;",
            "    memcpy(out, in, p_diff);",  # line 9: hunk line
            "    return loc_ok + pad_var;",
            "}",
        ]
        lines_f = list(lines_v)
        lines_f.insert(9, "    if (p_diff < 0) return -1;")
        fv = "\n".join(lines_v)
        ff = "\n".join(lines_f)

        info = bd1.find_unrelated_vars(fv, ff)
        names = {x["name"] for x in info["vars_both"]}
        self.assertNotIn("p_diff", names)
        self.assertNotIn("p_collar", names)
        self.assertNotIn("loc_near", names)
        self.assertNotIn("pad_var", names)
        self.assertNotIn("p_flt", names)
        self.assertIn("p_far_ok", names)
        self.assertIn("p_flt", info["float_vars"])

    def test_infer_return_stmt(self):
        self.assertEqual(bd1.infer_return_stmt("static void foo(int a) {\n    return;\n}"), "return;")
        self.assertEqual(bd1.infer_return_stmt("const char *bar(void) {\n    return NULL;\n}"), "return NULL;")
        self.assertEqual(bd1.infer_return_stmt("void *baz(int x) {\n    return NULL;\n}"), "return NULL;")
        self.assertEqual(bd1.infer_return_stmt("bool check(int x) {\n    return true;\n}"), "return false;")
        self.assertEqual(bd1.infer_return_stmt("size_t get_len(void) {\n    return 0;\n}"), "return 0;")
        self.assertEqual(bd1.infer_return_stmt("static inline int calc(int a) {\n    return a;\n}"), "return -1;")
        self.assertIsNone(bd1.infer_return_stmt("struct my_ctx make_ctx(int x) {\n    struct my_ctx c; return c;\n}"))
        # Body fallbacks when signature is a typedef/macro/C++ Status
        self.assertEqual(
            bd1.infer_return_stmt("Status Eval(int x) {\n    if (x < 0) {\n        return Status::Cancelled();\n    }\n    return Status::OK();\n}"),
            "return Status::Cancelled();",
        )
        self.assertEqual(
            bd1.infer_return_stmt("MagickBooleanType ReadImg(int x) {\n    if (!x) {\n        return MagickFalse;\n    }\n    return MagickTrue;\n}"),
            "return MagickFalse;",
        )
        self.assertEqual(
            bd1.infer_return_stmt("pj_status_t PJ_DEF(int x) {\n    if (!x) {\n        return -EINVAL;\n    }\n    return 0;\n}"),
            "return 0;",
        )

    def test_pick_var_and_insert_pos_after_local_decl(self):
        lines = [
            "Status DoWork(int hunk_arg) {",
            "    work(hunk_arg);",       # line 1: hunk center above
            "    noop1();",              # line 2
            "    noop2();",              # line 3
            "    noop3();",              # line 4
            "    noop4();",              # line 5: > 3 lines away from hunk
            "    int late_local = 0;",   # line 6: unrelated local var inside W=15 window [0, 10)
            "    finalize();",           # line 7: valid statement AFTER late_local
            "    return Status::OK();",
            "}",
        ]
        f_lines = list(lines)
        f_lines.insert(1, "    if (hunk_arg < 0) return Status::OK();")
        fv, ff = "\n".join(lines), "\n".join(f_lines)
        parsed = bd1._preparse_pair({"pair_k": 0, "idx_v": 1, "idx_f": 2, "func_v": fv, "func_f": ff, "project": "p"})
        reg = bd1.extract_pair_regions(fv, ff, w=15, pv=parsed["pv"], pf=parsed["pf"], geom=parsed["geom"])
        cand, ins = bd1._pick_var_and_insert_pos(
            parsed["pv"], reg["regions"][0]["span_v"], reg["regions"][0]["center_v"], parsed["unrel"]["vars_v"]
        )
        self.assertIsNotNone(cand)
        self.assertEqual(cand["name"], "late_local")
        self.assertEqual(ins, 7)
        fgs = bd1.inject_fake_guards_for_pair(parsed, reg, w=15)
        self.assertTrue(fgs["fg1_intmax"]["injected"])
        self.assertIn("Status::OK()", fgs["fg1_intmax"]["wins_v"][0])

    def test_rewrite_condition_safe_blocks_unsafe_c_transforms(self):
        # Never reorder && or || (short-circuit safety!)
        self.assertEqual(bd1.rewrite_condition_safe("    if (p != NULL && p->len > 0)", set()), [])
        self.assertEqual(bd1.rewrite_condition_safe("    if (a < 0 || b < 0)", set()), [])
        # Block calls, ++/--, single assignment =
        self.assertEqual(bd1.rewrite_condition_safe("    if (get_len(p) < n)", set()), [])
        self.assertEqual(bd1.rewrite_condition_safe("    if (i++ < n)", set()), [])
        self.assertEqual(bd1.rewrite_condition_safe("    if ((r = fn()) < 0)", set()), [])
        # Block double-neg !(a >= b) on float vars or literals (NaN difference!)
        rw_flt = bd1.rewrite_condition_safe("    if (x < threshold)", {"x"})
        subtypes_flt = {st for st, _ in rw_flt}
        self.assertIn("flip_cmp", subtypes_flt)
        self.assertNotIn("double_neg", subtypes_flt)

        rw_lit = bd1.rewrite_condition_safe("    if (val < 1.5)", set())
        self.assertNotIn("double_neg", {st for st, _ in rw_lit})

        # Allow safe integer comparison both Yoda flip and double_neg, plus unwrap
        rw_int = bd1.rewrite_condition_safe("    if (p->len < max_len)", set())
        rw_map = dict(rw_int)
        self.assertEqual(rw_map["flip_cmp"], "    if (max_len > p->len)")
        self.assertEqual(rw_map["double_neg"], "    if (!(p->len >= max_len))")
        unw = dict(bd1.rewrite_condition_safe("    if (!(p->len >= max_len))", set()))
        self.assertEqual(unw["double_neg"], "    if (p->len < max_len)")

    def test_symmetric_guard_and_fake_guard_templates(self):
        fv = "\n".join([
            "int copy_data(char *dst, char *src, int n, int side_flag) {",
            "    int tmp = 0;",
            "    // sep 1",
            "    // sep 2",
            "    // sep 3",
            "    // sep 4",
            "    memcpy(dst, src, n);",
            "    return tmp;",
            "}",
        ])
        ff = fv.replace("    memcpy(dst, src, n);", "    if (n < 0) return -1;\n    memcpy(dst, src, n);")
        parsed = bd1._preparse_pair({"pair_k": 0, "idx_v": 1, "idx_f": 2, "func_v": fv, "func_f": ff, "project": "p"})
        reg = bd1.extract_pair_regions(fv, ff, w=15, pv=parsed["pv"], pf=parsed["pf"], geom=parsed["geom"])

        # Fake guards inject all 3 templates cleanly with return -1;
        fgs = bd1.inject_fake_guards_for_pair(parsed, reg, w=15)
        self.assertTrue(fgs["fg1_intmax"]["injected"])
        self.assertTrue(fgs["fg2_assert"]["injected"])
        self.assertTrue(fgs["fg3_errno"]["injected"])
        self.assertIn("INT_MAX) { return -1; }", fgs["fg1_intmax"]["wins_v"][0])
        self.assertIn("assert(side_flag != 0);", fgs["fg2_assert"]["wins_v"][0])
        self.assertIn("errno = EINVAL; return -1;", fgs["fg3_errno"]["wins_v"][0])

        # Struct return -> ret_stmt=None: fg1 and fg3 skip cleanly, fg2 assert still injects
        fv_st = fv.replace("int copy_data(", "struct S copy_data(").replace("    return tmp;", "    return out;")
        ff_st = ff.replace("int copy_data(", "struct S copy_data(").replace("    return tmp;", "    return out;")
        parsed_st = bd1._preparse_pair({"pair_k": 1, "idx_v": 3, "idx_f": 4, "func_v": fv_st, "func_f": ff_st, "project": "p"})
        reg_st = bd1.extract_pair_regions(fv_st, ff_st, w=15, pv=parsed_st["pv"], pf=parsed_st["pf"], geom=parsed_st["geom"])
        fgs_st = bd1.inject_fake_guards_for_pair(parsed_st, reg_st, w=15)
        self.assertFalse(fgs_st["fg1_intmax"]["injected"])
        self.assertTrue(fgs_st["fg2_assert"]["injected"])
        self.assertFalse(fgs_st["fg3_errno"]["injected"])

    def test_select_w_on_valid_rules(self):
        bl = {
            w: {
                "tfidf_lr": 18.0,
                "chars_shorter": 10.0,
                "tokens_shorter": 12.0,
                "length_only": 15.0,
            }
            for w in (15, 21, 31)
        }
        # None beats BOTH TF-IDF (18) and max length (15) -> stop_before_test=True
        stop = ed1.select_w_on_valid({15: 17.5, 21: 18.0, 31: 16.0}, bl)
        self.assertIsNone(stop["selected_w"])
        self.assertTrue(stop["stop_before_test"])

        # Beats TF-IDF (14) if lowered, but fails length_only (22) -> stop
        bl2 = {w: {"tfidf_lr": 14.0, "chars_shorter": 10.0, "tokens_shorter": 12.0, "length_only": 22.0} for w in (15, 21, 31)}
        stop2 = ed1.select_w_on_valid({15: 20.0, 21: 21.5, 31: 22.0}, bl2)
        self.assertIsNone(stop2["selected_w"])
        self.assertTrue(stop2["stop_before_test"])

        # Pick highest eligible; tie goes to smaller W
        pick = ed1.select_w_on_valid({15: 25.0, 21: 25.0, 31: 22.0}, bl)
        self.assertEqual(pick["selected_w"], 15)
        self.assertFalse(pick["stop_before_test"])
        pick2 = ed1.select_w_on_valid({15: 21.0, 21: 28.0, 31: 26.0}, bl)
        self.assertEqual(pick2["selected_w"], 21)

    def test_evaluate_d1_test_gates_and_two_seed_rule(self):
        n = 100
        # 80 add-code pairs (cv < cf) + 20 patch_removes pairs (cv > cf)
        rows = []
        for i in range(n):
            is_rem = i >= 80
            cv_f = 200 if is_rem else 150
            cf_f = 150 if is_rem else 220
            rows.append({
                "pair_k": i,
                "is_trivial": i < 3,
                "is_single_hunk": i < 60,
                "cv": cv_f,
                "cf": cf_f,
                "seen_project": i < 75,
                "wins_v": ["x" * 100],
                "wins_f": ["y" * 110],
                "fake_guards": {t: {"injected": True} for t in bd1.FAKE_GUARD_TEMPLATES},
            })

        # Construct strong model scores: sv > sf almost everywhere (+1 vs -1), Net@med >> +25, PatchRemoves >> 58%
        sv_strong = np.full(n, 2.0)
        sf_strong = np.full(n, -2.0)
        # Reversed in 5 pairs -> Net@med = 95 - 5 = +90
        sv_strong[:5] = -2.0
        sf_strong[:5] = 2.0

        # Weak controls: reverse on half or match length (negative on patch_removes)
        sv_weak = np.array([(-1.0 if i >= 80 else 0.5) * ((-1) ** i) for i in range(n)], dtype=np.float64)
        sf_weak = -sv_weak
        baselines = {arm: (sv_weak, sf_weak) for arm in ed1.ALL_BASELINE_ARMS}
        fg_ok = {t: (sv_strong.copy(), sf_strong.copy()) for t in bd1.FAKE_GUARD_TEMPLATES}

        rep_pass = ed1.evaluate_d1_test_gates(
            sv_strong, sf_strong, rows, baselines, fg_scores=fg_ok, bg3_scores=(sv_strong, sf_strong), B=200,
        )
        self.assertTrue(rep_pass["gates"]["all_gates_pass"])
        self.assertEqual(rep_pass["gates"]["verdict"], "PASS_GATE_D1_SEED")

        # Fail if just ONE fake-guard template drops Net@med by > 50%
        fg_bad = dict(fg_ok)
        fg_bad["fg3_errno"] = (sv_weak.copy(), sf_weak.copy())
        rep_fg_fail = ed1.evaluate_d1_test_gates(
            sv_strong, sf_strong, rows, baselines, fg_scores=fg_bad, bg3_scores=(sv_strong, sf_strong), B=200,
        )
        self.assertFalse(rep_fg_fail["gates"]["g4_fake_guards_half_rule"])
        self.assertFalse(rep_fg_fail["gates"]["all_gates_pass"])

        # Fail if length baseline equals model (CI contains 0) -> gate 3 & stop rule trigger
        bl_tie = dict(baselines)
        bl_tie["chars_shorter"] = (sv_strong.copy(), sf_strong.copy())
        rep_len_fail = ed1.evaluate_d1_test_gates(
            sv_strong, sf_strong, rows, bl_tie, fg_scores=fg_ok, bg3_scores=(sv_strong, sf_strong), B=200,
        )
        self.assertFalse(rep_len_fail["gates"]["g3_beats_length"])
        self.assertEqual(rep_len_fail["gates"]["verdict"], "STOP_CLOSE_H7")

        # Two-seed rule requires BOTH s0 and s1 to pass
        both_ok = ed1.combine_two_seed_verdict(rep_pass, rep_pass)
        self.assertTrue(both_ok["both_pass"])
        self.assertEqual(both_ok["verdict"], "PASS_D1_BOTH_SEEDS")
        s1_fail = ed1.combine_two_seed_verdict(rep_pass, rep_fg_fail)
        self.assertFalse(s1_fail["both_pass"])
        self.assertEqual(s1_fail["verdict"], "FAIL_NO_D2")

    def test_valid_pair_rows_and_presets(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "primevul_valid_paired.jsonl"
            p.write_text(
                json.dumps({"idx": 10, "target": 1, "commit_id": "c1", "func": "int a(){}"}) + "\n"
                + json.dumps({"idx": 11, "target": 0, "commit_id": "c1", "func": "int a(){return 0;}"}) + "\n",
                encoding="utf-8",
            )
            rows = spl.valid_pair_rows(td)
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]["idx"], 10)
            self.assertEqual(rows[0]["pair_idx"], 11)
            self.assertEqual(rows[0]["flaw_lines"], [])
            self.assertEqual(rows[1]["flaw_lines"], [])

        import presets
        for pname in ("d1_valid_5a", "d1_smoke", "d1_s0", "d1_s1"):
            self.assertIn(pname, presets.PRESETS)

    def test_chunk_by_max_tokens(self):
        import train_d1_local as td1
        items = [{"len": l, "id": i} for i, l in enumerate([50, 100, 120, 400, 500, 500, 60, 70])]
        chunks = td1.chunk_by_max_tokens(items, lambda x: x["len"], max_tokens=1000)
        flat = [x["id"] for c in chunks for x in c]
        self.assertEqual(flat, list(range(len(items))))
        for c in chunks:
            self.assertGreaterEqual(len(c), 1)
            self.assertLessEqual(len(c) * max(x["len"] for x in c), 1000)


if __name__ == "__main__":
    unittest.main()
