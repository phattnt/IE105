"""Unit tests for audit_d0_local.py (stdlib only)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

EXP5 = Path(__file__).resolve().parent
sys.path.insert(0, str(EXP5))

import audit_d0_local as d0  # noqa: E402


class PatchKindAndDistanceTest(unittest.TestCase):
    def test_patch_kinds_and_hunks(self):
        v = "void f(int *p) {\n  int a = 1;\n  *p = a;\n}"
        f_add = "void f(int *p) {\n  if (!p) return;\n  int a = 1;\n  *p = a;\n}"
        f_del = "void f(int *p) {\n  int a = 1;\n}"
        f_mod = "void f(int *p) {\n  int a = 2;\n  *p = a;\n}"
        f_triv = "void f(int *q) {\n  // renamed\n  int a = 1;\n  *q = a;\n}"
        f_mix = "void f(int *p) {\n  if (!p) return;\n  int a = 1;\n}"

        self.assertEqual(d0.analyze_pair(v, f_add)["kind_5"], "add_only")
        self.assertEqual(d0.analyze_pair(v, f_del)["kind_5"], "del_only")
        self.assertEqual(d0.analyze_pair(v, f_mod)["kind_5"], "modify_replace_only")
        self.assertEqual(d0.analyze_pair(v, f_triv)["kind_5"], "trivial")
        self.assertEqual(d0.analyze_pair(v, f_mix)["kind_5"], "mixed")

        v2 = "void g(int a, int b) {\n  use(a);\n  mid1();\n  mid2();\n  use(b);\n}"
        f2 = "void g(int a, int b) {\n  if (a < 0) return;\n  use(a);\n  mid1();\n  mid2();\n  if (b < 0) return;\n  use(b);\n}"
        r2 = d0.analyze_pair(v2, f2)
        self.assertEqual(r2["n_hunks"], 2)
        self.assertEqual(r2["span_f"], 5)

    def test_distant_guard_and_backward_slice(self):
        logs = "\n".join(f"    log_header(flag, {i});" for i in range(15))
        func_v = (
            "void copy_packet(char *buf, int len, int flag) {\n"
            "    char dst[64];\n"
            f"{logs}\n"
            "    memcpy(dst, buf, len);\n"
            "}"
        )
        func_f = (
            "void copy_packet(char *buf, int len, int flag) {\n"
            "    char dst[64];\n"
            "    if (len < 0 || len > 64) return;\n"
            f"{logs}\n"
            "    memcpy(dst, buf, len);\n"
            "}"
        )
        rec = d0.analyze_pair(func_v, func_f)
        self.assertTrue(rec["adds_guard"])
        self.assertEqual(rec["primary_guard"]["dist"], 16)
        self.assertFalse(rec["guard_win_keep"][21])
        self.assertTrue(rec["guard_slice_keep"])
        self.assertTrue(rec["slice_covers_patch"])
        self.assertTrue(rec["z3_guard_local"])
        self.assertTrue(rec["z3_both_local"])

        pf = d0.parse_func_lines(func_f)
        sink_line = pf["n"] - 2
        sl = d0.backward_slice(pf, sink_line)
        kept_text = "\n".join(pf["raw"][i] for i in sl["all_lines"])
        self.assertIn("if (len < 0 || len > 64) return;", kept_text)
        self.assertIn("memcpy(dst, buf, len);", kept_text)
        self.assertNotIn("log_header", kept_text)


class SlicerEdgeCasesTest(unittest.TestCase):
    def test_nested_clamping_keeps_condition(self):
        func = (
            "void clamp_copy(char *dst, char *src, int len) {\n"
            "    int extra = 1;\n"
            "    if (len > 64) {\n"
            "        len = 64;\n"
            "    }\n"
            "    extra += 2;\n"
            "    memcpy(dst, src, len);\n"
            "}"
        )
        pf = d0.parse_func_lines(func)
        sl = d0.backward_slice(pf, 6)
        kept = "\n".join(pf["raw"][i] for i in sl["all_lines"])
        self.assertIn("if (len > 64)", kept)
        self.assertIn("len = 64;", kept)
        self.assertNotIn("extra += 2;", kept)


class Z3AndAlignmentTest(unittest.TestCase):
    def test_z3_local_vs_external(self):
        base_v = "void f(struct ctx *c, char *p, int len) {\n  memcpy(p, c->src, len);\n}"
        f_const_param_dst = "void f(struct ctx *c, char *p, int len) {\n  if (len > 64) return;\n  memcpy(p, c->src, len);\n}"
        f_sizeof = "void f(struct ctx *c, char *p, int len) {\n  char buf[32];\n  if (len > sizeof(buf)) return;\n  memcpy(buf, c->src, len);\n}"
        f_field = "void f(struct ctx *c, char *p, int len) {\n  if (len > c->max_len) return;\n  memcpy(p, c->src, len);\n}"
        f_macro = "void f(struct ctx *c, char *p, int len) {\n  if (len > MAX_LIMIT) return;\n  memcpy(p, c->src, len);\n}"
        f_callee = "void f(struct ctx *c, char *p, int len) {\n  if (!valid_len(len)) return;\n  memcpy(p, c->src, len);\n}"

        r1 = d0.analyze_pair(base_v, f_const_param_dst)
        self.assertTrue(r1["z3_guard_local"])
        self.assertFalse(r1["z3_both_local"])

        r2 = d0.analyze_pair("void f(struct ctx *c, int len) {\n  char buf[32];\n  memcpy(buf, c->src, len);\n}", f_sizeof)
        self.assertTrue(r2["z3_guard_local"])
        self.assertTrue(r2["z3_both_local"])

        self.assertFalse(d0.analyze_pair(base_v, f_field)["z3_guard_local"])
        self.assertFalse(d0.analyze_pair(base_v, f_macro)["z3_guard_local"])
        self.assertFalse(d0.analyze_pair(base_v, f_callee)["z3_guard_local"])

    def test_align_duplicate_idx_and_v0_numbering(self):
        pairs = [
            {"pair_k": 0, "idx_v": 100, "idx_f": 101, "func_v": "a\nb", "func_f": "a\nc\nb"},
            {"pair_k": 1, "idx_v": 100, "idx_f": 102, "func_v": "a\nb", "func_f": "a\nc\nb"},
        ]
        score_rows = [
            {"idx": "v0", "target": 1, "func": "a\nb", "line_scores": [0.1, 0.9]},
            {"idx": "f0", "target": 0, "func": "a\nc\nb", "line_scores": [0.1, -0.5, 0.2]},
            {"idx": "f2", "target": 0, "func": "a\nc\nb", "line_scores": [0.1, -0.4, 0.2]},
            {"idx": "v2", "target": 1, "func": "a\nb", "line_scores": [0.2, 0.8]},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            sp = Path(tmp) / "scores.jsonl"
            sp.write_text("\n".join(json.dumps(r) for r in score_rows), encoding="utf-8")
            logs = []
            sv, sf = d0.align_pair_line_scores(pairs, sp, "test_dup", logs.append)
            self.assertEqual(sv, [[0.1, 0.9], [0.2, 0.8]])
            self.assertEqual(sf, [[0.1, -0.5, 0.2], [0.1, -0.4, 0.2]])

    def test_align_post148_scores(self):
        p148 = [{"pair_id": "e7_post_000", "func_v": "a\nb", "func_f": "a\nc\nb"}]
        rows = [
            {"idx": "e7_post_000:v", "line_scores": [0.1, 0.9]},
            {"idx": "e7_post_000:f", "line_scores": [0.1, -0.2, 0.8]},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            sp = Path(tmp) / "extra.jsonl"
            sp.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
            logs = []
            sv, sf = d0.align_post148_scores(p148, sp, logs.append)
            self.assertEqual(sv, [[0.1, 0.9]])
            self.assertEqual(sf, [[0.1, -0.2, 0.8]])

    def test_window_coverage_table(self):
        pairs = [
            {"func_v": "\n".join(f"l{i}" for i in range(15))},
            {"func_v": "\n".join(f"l{i}" for i in range(31))},
            {"func_v": "\n".join(f"l{i}" for i in range(62))},
        ]
        wf = d0.compute_window_coverage({"valid": pairs})
        self.assertEqual(wf["valid"]["median_lines_v"], 31)
        self.assertEqual(wf["valid"]["windows"]["31"]["full_covered_n"], 2)
        self.assertEqual(wf["valid"]["windows"]["31"]["full_covered_pct"], 66.7)
        self.assertEqual(wf["valid"]["windows"]["31"]["median_frac_pct"], 100.0)
        self.assertEqual(wf["valid"]["windows"]["15"]["median_frac_pct"], 48.4)
        md = d0.format_winfrac_md(wf)
        self.assertIn("Phần hàm cửa sổ W=31 phủ", md)


if __name__ == "__main__":
    unittest.main()
