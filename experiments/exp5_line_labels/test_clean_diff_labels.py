import unittest

from clean_diff_labels import (
    baseline_line_scores,
    diff_flaw_lines_clean,
    diverse_topk_order,
    first_hit_ranks,
    secvul_flaw_lines_fixed,
    variable_collar_lines,
)


class CleanDiffLabelsTest(unittest.TestCase):
    def test_prevents_early_duplicate_stealing(self):
        # Line 2 has an unchanged "return -1;"; line 6 has the changed "return -1;".
        vul = "\n".join([
            "int f(int a, int b) {",
            "  if (a < 0)",
            "    return -1;",
            "  int x = a + b;",
            "  if (b > 10)",
            "    return -1;",
            "  return x;",
            "}",
        ])
        fix = "\n".join([
            "int f(int a, int b) {",
            "  if (a < 0)",
            "    return -1;",
            "  int x = a + b;",
            "  if (b > 10)",
            "    return -2;",
            "  return x;",
            "}",
        ])
        fl, missed = secvul_flaw_lines_fixed(vul, ["return -1;"], fix_func=fix, drop_trivial=True)
        self.assertEqual(missed, 0)
        self.assertEqual(fl, [5])

    def test_trims_compound_block_spillover_to_true_diff(self):
        # SecVulEval changed_statements sometimes gives an outer `if (...) { ... }` block
        # when only one inner statement changed in the patch.
        vul = "\n".join([
            "void g(char *dst, const char *src, int n) {",
            "  if (n > 0) {",
            "    int tmp = n;",
            "    strcpy(dst, src);",
            "    log_done(tmp);",
            "  }",
            "}",
        ])
        fix = "\n".join([
            "void g(char *dst, const char *src, int n) {",
            "  if (n > 0) {",
            "    int tmp = n;",
            "    strncpy(dst, src, n);",
            "    log_done(tmp);",
            "  }",
            "}",
        ])
        stmt = "if (n > 0) {\n    int tmp = n;\n    strcpy(dst, src);\n    log_done(tmp);\n  }"
        fl, _ = secvul_flaw_lines_fixed(vul, [stmt], fix_func=fix, drop_trivial=True)
        self.assertEqual(fl, [3])

    def test_diff_flaw_lines_clean_drops_trivial_comments_and_braces(self):
        vul = "\n".join([
            "void h(int *p) {",
            "  /* old comment",
            "     still comment */",
            "  {",
            "    *p = 1;",
            "  }",
            "}",
        ])
        fix = "\n".join([
            "void h(int *p) {",
            "  if (!p) return;",
            "  *p = 2;",
            "}",
        ])
        self.assertEqual(diff_flaw_lines_clean(vul, fix, drop_trivial=True), [4])

    def test_variable_collar_lines_finds_guard_sink_partner(self):
        func = "\n".join([
            "void k(char *buf, int len, int unrelated) {",  # 0
            "  unrelated++;",                              # 1 (no shared var with flaw)
            "  if (len > 0) {",                            # 2 (shares len with flaw line 3)
            "    pop_n(len * 2);",                         # 3 <- flaw line
            "  }",                                         # 4 (trivial brace)
            "  use_other(unrelated);",                     # 5
            "}",                                           # 6
        ])
        self.assertEqual(variable_collar_lines(func, [3], radius=2), [2])

    def test_diverse_topk_order_masks_trivial_and_spreads_regions(self):
        func = "\n".join([
            "int f(int a) {",    # 0
            "  if (a > 0) {",    # 1 (score 9.0)
            "    foo(a);",       # 2 (score 8.5, within radius 2 of line 1)
            "    bar(a);",       # 3 (score 8.0, within radius 2 of line 1)
            "  }",               # 4 (score 9.5, trivial -> pushed to bottom)
            "  baz(a);",         # 5 (score 6.0, outside radius 2 of line 1)
            "}",                 # 6
        ])
        scores = [1.0, 9.0, 8.5, 8.0, 9.5, 6.0, 0.5]
        order = diverse_topk_order(func, scores, radius=2, mask_trivial=True)
        self.assertEqual(order[:2], [1, 5])
        self.assertEqual(set(order[-2:]), {4, 6})

    def test_baseline_line_scores_and_first_hit_ranks(self):
        func = "int f() {\n  call_a_long_function_name(x, y, z);\n  y++;\n}"
        self.assertEqual(baseline_line_scores(func, "longest"), [9.0, 35.0, 4.0, 1.0])
        r1 = baseline_line_scores(func, "random", seed="3:17")
        self.assertEqual(r1, baseline_line_scores(func, "random", seed="3:17"))
        self.assertNotEqual(r1, baseline_line_scores(func, "random", seed="4:17"))
        self.assertEqual(len(r1), 4)
        with self.assertRaises(ValueError):
            baseline_line_scores(func, "anchor")

        # order ranks line 9 first, then 0, 5, 2; the flaw is line 3
        self.assertEqual(first_hit_ranks([9, 0, 5, 2, 3], [3], tol=2), (4, 2))
        self.assertEqual(first_hit_ranks([9, 0], [3], tol=2), (2, 2))
        self.assertEqual(first_hit_ranks([3, 9], [3, 30], tol=2), (0, 0))

    def test_nms_lifts_hunk_recall_of_a_model_free_control(self):
        # Three long lines sit together at the top; the flaw (line 12) is a shorter line far below.
        # Raw `longest` spends its top-3 on the cluster, `longest`+NMS reaches the flaw hunk at rank 2.
        # So Hunk±2 gains from NMS are not evidence about the scorer: compare model+NMS with control+NMS.
        body = ["  very_long_call_number_one(alpha, beta, gamma, delta);",
                "  very_long_call_number_two(alpha, beta, gamma, delta);",
                "  very_long_call_number_three(alpha, beta, gamma, delta);"]
        body += [f"  s{i} = {i};" for i in range(8)]
        body += ["  buf[len] = value_of(src);"]
        func = "\n".join(["void g(char *buf, int len) {"] + body + ["}"])
        flaw = [12]
        sc = baseline_line_scores(func, "longest")
        raw_order = sorted(range(len(sc)), key=lambda i: (-sc[i], i))
        nms_order = diverse_topk_order(func, sc, radius=3, mask_trivial=True)
        self.assertEqual(set(raw_order[:3]), {1, 2, 3})
        self.assertGreaterEqual(first_hit_ranks(raw_order, flaw, tol=2)[1], 3)
        self.assertLess(first_hit_ranks(nms_order, flaw, tol=2)[1], 3)


if __name__ == "__main__":
    unittest.main()
