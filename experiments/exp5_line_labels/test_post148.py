"""Tests for roadmap step B1 (thu_nghiem/5h_do_tren_cap_va_moi): the extra-pair helpers of probe_llm_t1.py,
score_extra_pairs_lines.py, score_post148.py and the b1_* presets.  No model is loaded.

    python -m unittest discover -s experiments/exp5_line_labels -p "test_*.py"
"""
import importlib.util
import json
import os
import sys
import tempfile
import unittest

EXP5 = os.path.dirname(os.path.abspath(__file__))
if EXP5 not in sys.path:
    sys.path.insert(0, EXP5)

import probe_llm_t1 as t1  # noqa: E402
import score_extra_pairs_lines as sx  # noqa: E402

try:
    import numpy as np
    import scipy  # noqa: F401
    import score_post148 as sp
except ImportError:  # the scoring machine always has both; a bare CI box may not
    np = None

SOURCES = ("e7_post", "e5_post", "e7_pre", "e5_pre")


def write_pairs(path, n=8, longer_fix=True):
    """n pairs, sources cycling over the four groups; the fixed version is longer unless longer_fix is False."""
    with open(path, "w", encoding="utf-8") as fh:
        for i in range(n):
            # functions differ a lot in length across pairs, as real ones do: a length threshold cannot split a pair
            vul = f"int f{i}(char *p) {{\n  /* {'x' * (40 * i)} */\n  return p[{i}];\n}}"
            fix = vul.replace("return", "if (!p) return 0;\n  return") if longer_fix else vul[: -4 - i % 3]
            fh.write(json.dumps({"pair_id": f"p{i:02d}", "source": SOURCES[i % 4], "cve": f"CVE-X-{i}", "project": "proj",
                                 "commit_date": "2026-09-01", "func_v": vul, "func_f": fix}) + "\n")


def write_scores(path, pairs, sv, sf, drop=0, char_shift=0):
    with open(path, "w", encoding="utf-8") as fh:
        for p, a, b in list(zip(pairs, sv, sf))[drop:]:
            fh.write(json.dumps({"pair_id": p["pair_id"], "source": p["source"], "sv": float(a), "sf": float(b),
                                 "cv": p["cv"] + char_shift, "cf": p["cf"]}) + "\n")


class ExtraPairHelpersTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.pairs_path = os.path.join(self.tmp.name, "pairs.jsonl")
        write_pairs(self.pairs_path)

    def tearDown(self):
        self.tmp.cleanup()

    def test_load_extra_pairs_ids_are_negative_and_unique(self):
        pairs = t1.load_extra_pairs(self.pairs_path)
        self.assertEqual(len(pairs), 8)
        ids = [p["v_idx"] for p in pairs] + [p["f_idx"] for p in pairs]
        self.assertEqual(len(set(ids)), 16)
        self.assertTrue(all(i < 0 for i in ids))          # PrimeVul idx are >= 0, so no collision
        self.assertEqual((pairs[0]["cv"], pairs[0]["cf"]), (len(pairs[0]["v_func"]), len(pairs[0]["f_func"])))
        self.assertEqual(len(t1.load_extra_pairs(self.pairs_path, limit=3)), 3)
        self.assertEqual(t1.load_extra_pairs(os.path.join(self.tmp.name, "missing.jsonl")), [])
        self.assertEqual(t1.load_extra_pairs(None), [])

    def test_pairs_to_rows_carry_code_only(self):
        pairs = t1.load_extra_pairs(self.pairs_path)
        rows = sx.pairs_to_rows(pairs)
        self.assertEqual(len(rows), 16)
        self.assertEqual([r["idx"] for r in rows[:2]], ["p00:v", "p00:f"])
        self.assertEqual(rows[0]["func"], pairs[0]["v_func"])
        self.assertEqual(rows[1]["func"], pairs[0]["f_func"])
        for r in rows:
            self.assertEqual(set(r), {"idx", "func", "n_lines", "flaw_lines"})   # no label, CVE, project or twin
            self.assertEqual(r["flaw_lines"], [])

    @unittest.skipIf(np is None, "numpy/scipy not installed")
    def test_extra_pair_masks_groups(self):
        pairs = t1.load_extra_pairs(self.pairs_path)
        m = t1.extra_pair_masks([p["source"] for p in pairs], [p["cv"] for p in pairs], [p["cf"] for p in pairs])
        self.assertEqual(set(m), set(t1.EXTRA_GROUPS))
        self.assertEqual(int(m["all_148"].sum()), 8)
        self.assertEqual(int(m["all_post_90"].sum()), 4)
        for g in SOURCES:
            self.assertEqual(int(m[g].sum()), 2)
        self.assertEqual(int(m["patch_removes_code"].sum()), 0)

    @unittest.skipIf(np is None, "numpy/scipy not installed")
    def test_merge_features_appends_and_guards(self):
        def feats(ids, layers=(13, 27)):
            n = len(ids)
            return {"idx": np.array(ids, dtype=np.int64), "last": np.ones((n, 2, 4)), "mean": np.zeros((n, 2, 4)),
                    "zero_shot": np.zeros(n), "tok_len": np.arange(n), "cut": np.zeros(n, dtype=bool),
                    "chars": np.arange(n), "n_lines": np.arange(n), "layers": list(layers), "telemetry": {"n_unique": n}}
        a, b = feats([5, 6, 7]), feats([-1, -2])
        out = t1.merge_features(a, b)
        self.assertEqual(out["idx"].tolist(), [5, 6, 7, -1, -2])
        self.assertEqual(out["last"].shape, (5, 2, 4))
        self.assertTrue(np.array_equal(out["mean"][:3], a["mean"]))      # first pass untouched
        self.assertEqual(out["telemetry"]["extra"], {"n_unique": 2})
        with self.assertRaises(ValueError):
            t1.merge_features(a, feats([7, -1]))
        with self.assertRaises(ValueError):
            t1.merge_features(a, feats([-1], layers=(13, 19)))

    def test_smoke_subset_is_small_and_has_no_fulltest(self):
        mk = lambda n: [{"v_idx": 2 * i, "f_idx": 2 * i + 1} for i in range(n)]
        splits = {"train_pairs": mk(100), "valid_pairs": mk(30), "test_pairs": mk(7),
                  "extra_train_benign": [{"idx": 1000 + i} for i in range(50)], "fulltest_rows": {1: {}},
                  "manifest": {"x": 1}, "stats": {"n_train": 100}}
        out = t1.smoke_subset(splits, 10)
        self.assertEqual([len(out[k]) for k in ("train_pairs", "valid_pairs", "test_pairs")], [10, 10, 7])
        self.assertEqual(len(out["extra_train_benign"]), 10)
        self.assertEqual(out["fulltest_rows"], {})
        self.assertIsNone(out["manifest"])
        self.assertEqual(out["stats"]["smoke_pairs"], 10)
        self.assertEqual(len(splits["train_pairs"]), 100)                # input not modified


@unittest.skipIf(np is None, "numpy/scipy not installed")
class ScorePost148Test(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.pairs_path = os.path.join(self.tmp.name, "pairs.jsonl")
        write_pairs(self.pairs_path, n=16)
        self.pairs = sp.load_pairs(self.pairs_path)

    def tearDown(self):
        self.tmp.cleanup()

    def test_length_rules_mirror_each_other(self):
        rep = sp.build_report(self.pairs, {}, B=50)
        for g in ("e7_post", "all_148"):
            self.assertEqual(rep["data_checks"][g]["patch_adds_code"], rep["data_checks"][g]["n"])
            self.assertEqual(rep["metrics"]["chars_shorter"][g]["rank_acc"], 100.0)   # every fix is longer here
            self.assertEqual(rep["metrics"]["chars_longer"][g]["rank_acc"], 0.0)
        self.assertEqual(rep["data_checks"]["all_148"]["same_text"], 0)

    def test_perfect_model_beats_length_rule_on_net(self):
        n = len(self.pairs)
        sv, sf = np.full(n, 2.0) + np.arange(n) * 0.01, np.full(n, -2.0) - np.arange(n) * 0.01
        rep = sp.build_report(self.pairs, {"oracle": (sv, sf)}, B=200)
        m = rep["metrics"]["oracle"]["e7_post"]
        self.assertEqual(m["t_median"]["net"], 100.0)
        self.assertEqual(m["rank_acc"], 100.0)
        d = rep["model_minus_length_rule"]["oracle"]["e7_post"]["chars_shorter"]
        self.assertGreater(d["net_med"]["diff"], 0)
        self.assertEqual(d["rank"]["diff"], 0.0)                 # both rank every pair correctly
        md = sp.format_md(rep, {"oracle": "x/extra_pair_scores.jsonl"})
        self.assertIn("`oracle`", md)
        self.assertIn("## 3.", md)

    def test_patch_type_split_exposes_an_added_code_shortcut(self):
        mixed = os.path.join(self.tmp.name, "mixed.jsonl")
        write_pairs(mixed, n=16)                                   # every fix longer ...
        with open(mixed, encoding="utf-8") as fh:
            rows = [json.loads(x) for x in fh]
        for r in rows[:6]:                                         # ... except the first six pairs
            r["func_f"] = r["func_v"][:-6]
        with open(mixed, "w", encoding="utf-8") as fh:
            fh.writelines(json.dumps(r) + "\n" for r in rows)
        pairs = sp.load_pairs(mixed)
        cv, cf = np.array([p["cv"] for p in pairs], float), np.array([p["cf"] for p in pairs], float)
        rep_ = sp.build_report(pairs, {"shortcut": (-cv, -cf)}, B=50)   # "the shorter version is the vulnerable one"
        bp = rep_["by_patch_type"]["shortcut"]
        self.assertEqual(bp["all_148|fix_longer"]["n"], 10)
        self.assertEqual(bp["all_148|fix_shorter"]["n"], 6)
        self.assertEqual(bp["all_148|fix_longer"]["rank_acc"], 100.0)
        self.assertEqual(bp["all_148|fix_shorter"]["rank_acc"], 0.0)
        md = sp.format_md(rep_, {"shortcut": "x"}, title="T")
        self.assertTrue(md.startswith("# T\n"))
        self.assertIn("## 4. Tách theo loại bản vá", md)
        self.assertIn("dưới 50%", md)

    def test_load_scores_refuses_other_inputs(self):
        n = len(self.pairs)
        ok = os.path.join(self.tmp.name, "ok.jsonl")
        write_scores(ok, self.pairs, np.ones(n), np.zeros(n))
        sv, sf = sp.load_scores(ok, self.pairs)
        self.assertEqual((sv.tolist(), sf.tolist()), ([1.0] * n, [0.0] * n))
        short = os.path.join(self.tmp.name, "short.jsonl")
        write_scores(short, self.pairs, np.ones(n), np.zeros(n), drop=2)
        with self.assertRaises(ValueError):
            sp.load_scores(short, self.pairs)
        other = os.path.join(self.tmp.name, "other.jsonl")
        write_scores(other, self.pairs, np.ones(n), np.zeros(n), char_shift=1)     # scored on different text
        with self.assertRaises(ValueError):
            sp.load_scores(other, self.pairs)

    def test_compare_logits_tells_same_model_from_another(self):
        def wr(name, logits, start=0):
            path = os.path.join(self.tmp.name, name)
            with open(path, "w", encoding="utf-8") as fh:
                for i, x in enumerate(logits):
                    fh.write(json.dumps({"idx": f"v{start + i}", "logit": x}) + "\n")
            return path
        base = [0.1 * i - 5 for i in range(200)]
        ref = wr("ref.jsonl", base)
        same = sp.compare_logits(wr("same.jsonl", [x + 0.01 for x in base]), ref)
        self.assertTrue(same["same_model"])
        self.assertEqual(same["n_common"], 200)
        self.assertFalse(sp.compare_logits(wr("off.jsonl", [x + 1.0 for x in base]), ref)["same_model"])
        self.assertFalse(sp.compare_logits(wr("part.jsonl", base[:150]), ref)["same_model"])      # functions missing
        self.assertFalse(sp.compare_logits(wr("none.jsonl", base, start=1000), ref)["same_model"])
        self.assertIn("đúng mô hình cũ", sp.format_md(dict(sp.build_report(self.pairs, {}, B=20), repro={"m": same}), {}))

    def test_compare_logits_matches_by_function_text_when_idx_schemes_differ(self):
        def wr(name, logits, idx, funcs=None):
            path = os.path.join(self.tmp.name, name)
            with open(path, "w", encoding="utf-8") as fh:
                for i, x in enumerate(logits):
                    row = {"idx": idx(i), "target": i % 2, "logit": x}
                    if funcs is not None:
                        row["func"] = funcs[i]
                    fh.write(json.dumps(row) + "\n")
            return path
        funcs = [f"int f{i}(void) {{ return {i}; }}" for i in range(198)] + ["int twin(void);", "int twin2(void);"]
        funcs[196] = funcs[194]                     # the same function met twice with the same label
        base = [0.1 * i - 5 for i in range(200)]
        ref = wr("ref_t.jsonl", base, lambda i: 5000 + i, funcs)
        same = sp.compare_logits(wr("same_t.jsonl", [x + 0.01 for x in base], lambda i: f"v{i}", funcs), ref)
        self.assertEqual((same["matched_by"], same["n_common"], same["same_model"]), ("func_text", 200, True))
        off = sp.compare_logits(wr("off_t.jsonl", [x + 1.0 for x in base], lambda i: f"v{i}", funcs), ref)
        self.assertFalse(off["same_model"])
        other = sp.compare_logits(wr("oth_t.jsonl", base, lambda i: f"v{i}", [f + " " for f in funcs]), ref)
        self.assertEqual((other["n_common"], other["same_model"]), (0, False))       # other text: nothing to compare
        notext = sp.compare_logits(wr("nt.jsonl", base, lambda i: f"v{i}"), ref)     # no text to fall back on
        self.assertEqual((notext["matched_by"], notext["same_model"]), ("idx", False))
        md = sp.format_md(dict(sp.build_report(self.pairs, {}, B=20), repro={"m": same}), {})
        self.assertIn("nội dung hàm", md)


class B1PresetsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("exp5_presets_b1", os.path.join(EXP5, "colab", "presets.py"))
        cls.presets = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.presets)

    def _probe_args(self, name):
        cmd = next(s for s in self.presets.PRESETS[name]["steps"] if "probe_llm_t1.py" in s)
        toks = cmd.split()[cmd.split().index("probe_llm_t1.py") + 1:]
        return dict(zip(toks[0::2], toks[1::2]))

    def test_probe_rerun_differs_from_5e_only_by_paths_and_extra_pairs(self):
        old, new = self._probe_args("gd3_1_probe_qwen25_7b"), self._probe_args("b1_probe_qwen25_7b")
        self.assertEqual(set(new) - set(old), {"--extra_pair_eval"})
        differ = {k for k in old if old[k] != new[k]}
        self.assertEqual(differ, {"--out", "--cache_npz"})        # own output dir, own feature cache; nothing else

    def test_outputs_land_in_5h_and_smoke_stays_out_of_results(self):
        import paths
        for name in ("b1_modernbert_pv1", "b1_probe_qwen25_7b"):
            for d in self.presets.PRESETS[name]["pull"]:
                self.assertEqual(paths.experiment_of(d), paths.H_NEWPAIRS, d)
        for d in self.presets.PRESETS["b1_smoke"]["pull"]:
            self.assertTrue(d.startswith("smoke"), d)             # colabctl pulls smoke* dirs to colab/work/smoke/
        steps = " ".join(self.presets.PRESETS["b1_smoke"]["steps"])
        self.assertIn("--limit", steps)
        self.assertIn("--smoke_pairs", steps)

    def test_no_b1_step_reads_an_answer_key_or_trains(self):
        for name in ("b1_smoke", "b1_modernbert_pv1", "b1_probe_qwen25_7b"):
            steps = " ".join(self.presets.PRESETS[name]["steps"])
            self.assertNotIn("_key", steps)
            self.assertNotIn("train_lines.py", steps)
            self.assertNotIn("train_lora_t2.py", steps)


if __name__ == "__main__":
    unittest.main()
