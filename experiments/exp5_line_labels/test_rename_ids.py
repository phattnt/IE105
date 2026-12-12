"""Tests for rename_ids.py (roadmap step E5, thu_nghiem/5p_doi_ten_dinh_danh).  Stdlib only."""
import re
import unittest

from rename_ids import LEVELS, check_pair, guard_count, rename_pair, sig_texts, tokenize

V = '''static int parse_hdr(Ctx *ctx, const uint8_t *buf, size_t len)
{
    /* read the header */
    int n = ctx->size; // bytes left
#ifdef CONFIG_FOO
    if (n < 0) return AVERROR(EINVAL);
#endif
    memcpy(ctx->data, buf, len);
    av_log(ctx, AV_LOG_ERROR, "bad size %d\\n", n);
    struct node *p = NULL; char c = 'x';
    return 0;
}'''
F = V.replace("    memcpy(ctx->data, buf, len);", "    if (len > ctx->size) /* fix */ return -1;\n    memcpy(ctx->data, buf, len);")


def ids(code):
    return {t for k, t in sig_texts(code) if k == "id"}


class TokenizeTest(unittest.TestCase):
    def test_round_trip(self):
        for code in (V, F, 'a = b/**/c; s = L"x\\"y"; #include <a/b.h>\n', "x = 1e-5 + 0x1Fu + .5f;"):
            self.assertEqual("".join(t[1] for t in tokenize(code)), code)

    def test_include_line_is_one_token(self):
        toks = tokenize("#include <stdio.h>\nint x;")
        self.assertIn(["hdr", " <stdio.h>"], toks)   # rest of the line, kept verbatim

    def test_directive_word_is_keyword_only_after_hash(self):
        toks = tokenize("#define X 1\nint define = 2;")
        self.assertEqual([t for t in toks if t[1] == "define"], [["kw", "define"], ["id", "define"]])


class RenameTest(unittest.TestCase):
    def test_all_levels_pass_the_checks(self):
        for lv in LEVELS:
            nv, nf, _ = rename_pair(V, F, lv, "p1")
            self.assertEqual(check_pair(V, F, nv, nf, lv), [], lv)

    def test_a1_keeps_keywords_std_comments_strings(self):
        nv, nf, _ = rename_pair(V, F, "a1_ten", "p1")
        for kept in ("memcpy", "EINVAL", "uint8_t", "size_t", "NULL", "static", "struct", "return"):
            self.assertIn(kept, nf)
        for gone in ("parse_hdr", "ctx", "buf", "len", "av_log", "AVERROR", "AV_LOG_ERROR", "CONFIG_FOO", "node"):
            self.assertNotIn(gone, ids(nf))
        self.assertIn("/* read the header */", nf)
        self.assertIn('"bad size %d\\n"', nf)

    def test_a2_drops_comments_and_replaces_strings(self):
        nv, nf, info = rename_pair(V, F, "a2_chu", "p1")
        self.assertNotIn("/*", nf)
        self.assertNotIn("//", nf)
        self.assertNotIn("bad size", nf)
        self.assertRegex(nf, r'"s\d+"')
        self.assertIn("memcpy", nf)
        self.assertEqual(info["comments_dropped"], 5)
        self.assertNotIn("\n\n", nf)          # whole-line comments leave no blank line
        self.assertIn(") return -1;", nf)     # inline comment removed without gluing tokens

    def test_a3_renames_std_but_keeps_types(self):
        nv, nf, _ = rename_pair(V, F, "a3_api", "p1")
        self.assertNotIn("memcpy", nf)
        self.assertNotIn("EINVAL", nf)
        for kept in ("uint8_t", "size_t", "NULL", "char", "int"):
            self.assertIn(kept, nf)

    def test_same_mapping_in_both_versions_and_roles(self):
        nv, nf, _ = rename_pair(V, F, "a1_ten", "p1")
        self.assertTrue(re.search(r"\bfn\d+\(", nf))          # function call
        self.assertTrue(re.search(r"\bK\d+\(EINVAL\)", nf))   # all-caps macro
        self.assertTrue(re.search(r"struct T\d+ \*", nf))     # struct tag
        line_v = [l for l in nv.splitlines() if "memcpy" in l][0]
        line_f = [l for l in nf.splitlines() if "memcpy" in l][0]
        self.assertEqual(line_v, line_f)

    def test_deterministic_and_seeded_by_pair(self):
        self.assertEqual(rename_pair(V, F, "a1_ten", "p1"), rename_pair(V, F, "a1_ten", "p1"))
        outs = {rename_pair(V, F, "a1_ten", f"p{k}")[1] for k in range(5)}
        self.assertGreater(len(outs), 1)

    def test_numbers_do_not_follow_first_appearance(self):
        # names that exist only in the fixed version must not all get the highest numbers
        v = "int f(int a){return a;}"
        f = "int f(int a){int z1=0,z2=0,z3=0,z4=0;return a+z1+z2+z3+z4;}"
        nums = []
        for k in range(20):
            nv, nf, _ = rename_pair(v, f, "a1_ten", f"s{k}")
            m = re.search(r"\(int v(\d+)\)", nv)
            nums.append(int(m.group(1)))
        self.assertGreater(len(set(nums)), 1)

    def test_std_qualified_names_kept_at_a1(self):
        v = "void f(){ std::vector<int> vec; vec.push_back(1); }"
        f = "void f(){ std::vector<int> vec; vec.reserve(2); vec.push_back(1); }"
        nv, nf, _ = rename_pair(v, f, "a1_ten", "p")
        self.assertIn("std::vector<int>", nf)
        self.assertNotIn("vec", ids(nf))
        self.assertEqual(check_pair(v, f, nv, nf, "a1_ten"), [])
        nv, nf, _ = rename_pair(v, f, "a3_api", "p")
        self.assertNotIn("std", ids(nf))

    def test_original_name_shaped_like_generated(self):
        v = "int f(int v1, int x){return v1+x;}"
        f = "int f(int v1, int x){if(x<0)return 0;return v1+x;}"
        for lv in LEVELS:
            nv, nf, _ = rename_pair(v, f, lv, "p")
            self.assertEqual(check_pair(v, f, nv, nf, lv), [], lv)

    def test_check_catches_a_broken_copy(self):
        nv, nf, _ = rename_pair(V, F, "a1_ten", "p1")
        broken = nf.replace("memcpy", "fn99", 1)
        self.assertTrue(check_pair(V, F, nv, broken, "a1_ten"))
        self.assertTrue(check_pair(V, F, nv, nf.replace("< 0", "<= 0", 1), "a1_ten"))
        self.assertTrue(check_pair(V, F, nv, nv, "a1_ten"))

    def test_guard_count_ignores_comments_and_strings(self):
        self.assertEqual(guard_count('if (a < b) x = "<"; // if a == b'), 2)
        self.assertEqual(guard_count(F) - guard_count(V), 2)


if __name__ == "__main__":
    unittest.main()
