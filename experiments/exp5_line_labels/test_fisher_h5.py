"""Tests for roadmap step B3 (thu_nghiem/5i_khu_thanh_phan_ham): pair_effect, fisher_directions, the Fisher arms of
probe_llm_t1._fit_and_eval_probes on synthetic features, and the h5_* presets.  No model is loaded, torch is not needed.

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

import paths  # noqa: E402
import probe_llm_t1 as t1  # noqa: E402

try:
    import numpy as np
    import scipy  # noqa: F401
    import sklearn  # noqa: F401
except ImportError:  # the scoring machine has all three; a bare CI box may not
    np = None


@unittest.skipIf(np is None, "numpy/scipy/sklearn not installed")
class PairEffectTest(unittest.TestCase):
    def test_known_values(self):
        e = t1.pair_effect([2.0, 4.0, 6.0], [1.0, 3.0, 5.0])
        sd = float(np.std([2.0, 4.0, 6.0]))
        self.assertAlmostEqual(e["d"], 1.0 / sd)
        self.assertAlmostEqual(e["rho"], 1.0)
        self.assertEqual(e["d_z"], 0.0)                       # constant difference: no spread to divide by

    def test_identity_between_d_dz_and_rho(self):
        rng = np.random.default_rng(0)
        base = rng.normal(size=4000)
        sv, sf = base + 0.3 + 0.2 * rng.normal(size=4000), base + 0.2 * rng.normal(size=4000)
        e = t1.pair_effect(sv, sf)
        self.assertAlmostEqual(e["d"], e["d_z"] * (2 * (1 - e["rho"])) ** 0.5, delta=0.01)   # exact when both sds are equal
        self.assertGreater(e["d_z"], 3 * e["d"])              # high correlation hides a consistent pair difference

    def test_weights(self):
        e = t1.pair_effect([1.0, 0.0, 5.0], [0.0, 1.0, 5.0], weights=[1.0, 0.0, 1.0])
        self.assertGreater(e["d"], 0.0)
        self.assertEqual(t1.pair_effect([], []), {"d": 0.0, "rho": 0.0, "d_z": 0.0})


@unittest.skipIf(np is None, "numpy/scipy/sklearn not installed")
class FisherDirectionsTest(unittest.TestCase):
    def test_matches_a_direct_solve(self):
        rng = np.random.default_rng(1)
        X = rng.normal(size=(300, 7)) * np.array([10, 3, 1, 1, 0.5, 0.2, 0.1])
        mu = rng.normal(size=7)
        w_s = rng.uniform(0.5, 2.0, size=300)
        for sample_w in (None, w_s):
            cov = np.cov(X.T, bias=True, aweights=sample_w)
            for lam, w in zip((0.1, 10.0), t1.fisher_directions(X, mu, (0.1, 10.0), sample_w=sample_w)):
                np.testing.assert_allclose(w, np.linalg.solve(cov + lam * np.eye(7), mu), rtol=1e-8, atol=1e-10)

    def test_downweights_the_between_function_direction(self):
        rng = np.random.default_rng(2)
        n = 2000
        z = rng.normal(size=(n, 2)) * np.array([10.0, 0.2])          # dim 0: "which function", large spread
        delta = np.array([0.5, 0.1])                                   # the pair difference lives in both dims
        xv, xf = z + delta + 0.01 * rng.normal(size=(n, 2)), z
        mu = (xv - xf).mean(axis=0)
        w = t1.fisher_directions(np.concatenate([xv, xf]), mu, (1e-3,))[0]
        d_naive = t1.pair_effect(xv @ mu, xf @ mu)["d"]
        d_fisher = t1.pair_effect(xv @ w, xf @ w)["d"]
        self.assertLess(d_naive, 0.1)
        self.assertGreater(d_fisher, 0.4)


def synthetic_problem(seed=0, n_train=120, n_valid=60, n_test=60, n_extra=16, dim=10):
    """Pairs whose difference sits partly in a huge-variance "which function" dim and partly in a quiet dim."""
    rng = np.random.default_rng(seed)
    scale = np.array([20.0] + [1.0] * (dim - 2) + [0.2])
    delta = np.zeros(dim)
    delta[0], delta[-1] = 0.5, 0.3
    splits = {"train_pairs": [], "valid_pairs": [], "test_pairs": [], "extra_train_benign": [], "fulltest_rows": {},
              "manifest": None, "stats": {}}
    idx, rows, chars = [], [], []

    def add(func, x):
        idx.append(len(idx))
        rows.append(x)
        chars.append(len(func))
        return idx[-1]

    def pair(i):
        vul = f"int f{i}(char *p) {{ /* {'x' * rng.integers(5, 200)} */ return p[{i}]; }}"
        fix = vul.replace("return", "if (!p) return 0; return") if i % 4 else vul[:-9] + "; }"   # 1 in 4 fixes is shorter
        z = rng.normal(size=dim) * scale
        return {"v_idx": add(vul, z + delta + 0.05 * rng.normal(size=dim)), "f_idx": add(fix, z), "v_func": vul, "f_func": fix,
                "cv": len(vul), "cf": len(fix), "flaw_lines": [1] if i % 2 else [], "seen_project": bool(i % 3), "project": "proj"}

    for name, n in (("train_pairs", n_train), ("valid_pairs", n_valid), ("test_pairs", n_test)):
        splits[name] = [pair(i) for i in range(n)]
    for i in range(20):
        func = f"void g{i}(void) {{ /* {'y' * i} */ }}"
        splits["extra_train_benign"].append({"idx": add(func, rng.normal(size=dim) * scale), "func": func})
    extra = []
    for i in range(n_extra):
        p = pair(1000 + i)
        extra.append(dict(p, pair_id=f"x{i:02d}", source=("e7_post", "e5_post", "e7_pre", "e5_pre")[i % 4], cve="", commit_date=""))
    X = np.stack(rows)
    layers = [3, 7]
    feat = np.stack([X, X + 0.01 * rng.normal(size=X.shape)], axis=1).astype(np.float32)      # [N, layers, dim]
    chars = np.array(chars, dtype=np.float64)
    feats = {"idx": np.array(idx, dtype=np.int64), "last": feat, "mean": feat[:, ::-1, :].copy(),
             "zero_shot": rng.normal(size=len(idx)), "tok_len": chars / 3.0, "chars": chars,
             "n_lines": np.ones(len(idx)), "layers": layers}
    return splits, feats, extra


@unittest.skipIf(np is None, "numpy/scipy/sklearn not installed")
class FisherArmsTest(unittest.TestCase):
    def test_fisher_only_run_writes_both_arms_and_needs_no_torch(self):
        splits, feats, extra = synthetic_problem()
        with tempfile.TemporaryDirectory() as tmp:
            res, layer_log, fisher_log = t1._fit_and_eval_probes(splits, feats, tmp, seed=0, extra_pairs=extra, fisher=True, lr_sweep=False)
            self.assertEqual(set(res), {"length_only", "tfidf_word", "zero_shot_yesno", "fisher_std", "fisher_len_orth"})
            self.assertEqual(layer_log, [])
            self.assertEqual(len(fisher_log), 2 * 2 * 2 * len(t1.LAM_GRID))            # arms x pools x layers x lam
            self.assertFalse(any(k.startswith("test") for row in fisher_log for k in row))   # the sweep log never reads test
            for arm in ("fisher_std", "fisher_len_orth"):
                cfg = res[arm]["config"]
                self.assertEqual(cfg["valid_d"], max(r["valid_d"] for r in fisher_log if r["arm"] == arm))
                self.assertIn("e7_post", res[arm]["extra_pair_effect"])
                for fname in ("primevul_test_scores.jsonl", "extra_pair_scores.jsonl"):
                    self.assertTrue(os.path.exists(os.path.join(tmp, "scores", arm, fname)), fname)
            # the quiet dim carries a clean signal: the Fisher direction finds it, a length model cannot
            self.assertGreater(res["fisher_std"]["pair_effect"]["d"], 1.0)
            self.assertGreater(res["fisher_std"]["pairs"]["all"]["t_median"]["net"], 40.0)
            self.assertLess(abs(res["length_only"]["pair_effect"]["d"]), 0.5)
            md = t1.format_report_md({
                "telemetry": {"model": "m", "max_len": 1, "layers": [3, 7], "n_unique": 1, "n_cut": 0, "cut_pct": 0, "peak_vram_gb": 0,
                              "extract_secs": 0, "head_equiv_max_diff": 0},
                "split_stats": {"train_filter": {"clean": 1, "dropped_commit": 0, "dropped_hash": 0}, "valid_filter": {"clean": 1},
                                "test_pairs": 1, "test_seen_projects": 1, "test_unseen_projects": 0, "extra_benign_sampled": 0},
                "methods": res, "layer_sweep": layer_log, "fisher_sweep": fisher_log})
            self.assertIn("`fisher_len_orth`", md)
            self.assertIn("## 7. Fisher sweep", md)
            self.assertIn("lam=", md)
            self.assertEqual(md.count("| **x** |"), 2)                                 # one selected config per arm

    def test_default_call_still_returns_no_fisher_rows(self):
        # lr_sweep=False without fisher: baselines only, and the third return value is empty
        splits, feats, _ = synthetic_problem(n_train=40, n_valid=20, n_test=20, n_extra=0)
        with tempfile.TemporaryDirectory() as tmp:
            res, _, fisher_log = t1._fit_and_eval_probes(splits, feats, tmp, seed=0, lr_sweep=False)
        self.assertEqual(set(res), {"length_only", "tfidf_word", "zero_shot_yesno"})
        self.assertEqual(fisher_log, [])


class H5PresetsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("exp5_presets_h5", os.path.join(EXP5, "colab", "presets.py"))
        cls.presets = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.presets)

    FLAGS = {"--fisher", "--no_lr_sweep", "--cache_readonly"}

    def _probe_args(self, name):
        cmd = next(s for s in self.presets.PRESETS[name]["steps"] if "probe_llm_t1.py" in s)
        toks = [t for t in cmd.split()[cmd.split().index("probe_llm_t1.py") + 1:] if t not in self.FLAGS]
        return dict(zip(toks[0::2], toks[1::2])), {t for t in cmd.split() if t in self.FLAGS}

    def test_real_run_uses_the_b1_splits_and_features(self):
        (b1, b1_flags), (h5, h5_flags) = self._probe_args("b1_probe_qwen25_7b"), self._probe_args("h5_fisher_qwen25_7b")
        self.assertEqual(b1_flags, set())
        self.assertEqual(h5_flags, self.FLAGS)
        self.assertEqual({k for k in b1 if b1[k] != h5.get(k)}, {"--out"})          # same data, seed and feature cache
        self.assertEqual(set(h5), set(b1))

    def test_outputs_land_in_5i_and_smoke_stays_out_of_results(self):
        self.assertEqual(self.presets.PRESETS["h5_fisher_qwen25_7b"]["pull"], ["h5_fisher_qwen25_7b"])
        self.assertEqual(paths.experiment_of("h5_fisher_qwen25_7b"), paths.I_FISHER)
        self.assertTrue(all(d.startswith("smoke") for d in self.presets.PRESETS["h5_smoke"]["pull"]))
        _, smoke_flags = self._probe_args("h5_smoke")
        self.assertEqual(smoke_flags, self.FLAGS)                                   # a smoke run must not load the 7B model either

    def test_no_h5_step_reads_an_answer_key(self):
        for name in ("h5_smoke", "h5_fisher_qwen25_7b"):
            steps = " ".join(self.presets.PRESETS[name]["steps"])
            self.assertNotIn("_key", steps)
            self.assertNotIn("changa_keys", steps)


if __name__ == "__main__":
    unittest.main()
