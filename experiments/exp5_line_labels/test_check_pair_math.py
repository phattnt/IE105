"""Kiểm thử các hàm thuần của check_pair_math.py (không đọc file dữ liệu)."""
import math
import random
import unittest

import check_pair_math as m


class TestNormalModel(unittest.TestCase):
    def test_phi(self):
        self.assertAlmostEqual(m.Phi(0.0), 0.5)
        self.assertAlmostEqual(m.Phi(1.96), 0.975, places=3)

    def test_quadrants_no_shift_independent(self):
        pc, pr = m.bvn_quadrants(0.0, 0.0)
        self.assertAlmostEqual(pc, 0.25, places=3)
        self.assertAlmostEqual(pr, 0.25, places=3)

    def test_net_depends_only_on_d(self):
        # P-C - P-R = 2*Phi(d/2) - 1 với mọi rho; độ nhạy thì giảm khi rho tăng
        d = 0.4
        sens = []
        for rho in (0.0, 0.5, 0.9, 0.99):
            pc, pr = m.bvn_quadrants(d, rho)
            self.assertAlmostEqual(pc - pr, 2 * m.Phi(d / 2) - 1, places=3)
            sens.append(pc + pr)
        self.assertEqual(sens, sorted(sens, reverse=True))

    def test_sheppard_at_zero_shift(self):
        for rho in (0.2, 0.8):
            pc, pr = m.bvn_quadrants(0.0, rho)
            self.assertAlmostEqual(pc + pr, math.acos(rho) / math.pi, places=3)

    def test_moments_identity(self):
        rng = random.Random(1)
        ps = []
        for _ in range(4000):
            c = rng.gauss(0, 1)
            ps.append((c + 0.3 + rng.gauss(0, 0.3), c + rng.gauss(0, 0.3)))
        mo = m.moments(ps)
        self.assertAlmostEqual(mo["d"], mo["dz"] * math.sqrt(2 * (1 - mo["rho"])), delta=0.02)
        self.assertGreater(mo["rho"], 0.85)

    def test_pair_values(self):
        net, sens, rank = m.pair_values([(1.0, 0.0), (0.0, 1.0), (1.0, 1.0), (0.0, 0.0)], 0.5)
        self.assertEqual(net, [1.0, -1.0, 0.0, 0.0])
        self.assertEqual(sens, [1.0, 1.0, 0.0, 0.0])
        self.assertEqual(rank, [1.0, 0.0, 0.5, 0.5])


class TestStats(unittest.TestCase):
    def test_ranks_with_ties(self):
        self.assertEqual(m.ranks([10, 20, 20, 5]), [2.0, 3.5, 3.5, 1.0])

    def test_spearman_monotone(self):
        x = [1, 2, 3, 4, 5]
        self.assertAlmostEqual(m.spearman(x, [v ** 3 for v in x]), 1.0)
        self.assertAlmostEqual(m.spearman(x, [-v for v in x]), -1.0)

    def test_ols_slope(self):
        self.assertAlmostEqual(m.ols_slope([0, 1, 2], [1, 3, 5]), 2.0)

    def test_pinsker_never_violated(self):
        r = m.sec_pinsker(2000, 3)
        self.assertEqual(r["violations"], 0)
        self.assertLessEqual(r["max_tv_over_bound"], 1.0 + 1e-9)


class TestEdits(unittest.TestCase):
    def test_add_only(self):
        e = m.edit_stats("a\nb\nc", "a\nif (x)\n  return;\nb\nc")
        self.assertTrue(e["add_only"])
        self.assertEqual(e["first_changed"], 1)
        self.assertEqual(e["changed"], 2)
        self.assertEqual(e["added_f"], {1, 2})
        self.assertEqual(e["same"], {0: 0, 1: 3, 2: 4})

    def test_modified_line(self):
        e = m.edit_stats("a\nb\nc", "a\nB\nc")
        self.assertFalse(e["add_only"])
        self.assertEqual(e["changed"], 2)
        self.assertAlmostEqual(e["frac"], 2 / 6)


class TestAccumulate(unittest.TestCase):
    def test_recovers_floor(self):
        rng = random.Random(0)
        ks = [rng.randint(0, 20) for _ in range(3000)]
        flags = [rng.random() < 1 - (1 - 0.6) * (1 - 0.02) ** k for k in ks]
        fit = m.fit_accumulate(ks, flags, with_floor=True)
        self.assertAlmostEqual(fit["q0"], 0.6, delta=0.08)
        no_floor = m.fit_accumulate(ks, flags, with_floor=False)
        self.assertLess(no_floor["loglik"], fit["loglik"] - 50)

    def test_recovers_pure_accumulation(self):
        rng = random.Random(0)
        ks = [rng.randint(0, 20) for _ in range(3000)]
        flags = [rng.random() < 1 - (1 - 0.1) ** k for k in ks]
        fit = m.fit_accumulate(ks, flags, with_floor=True)
        self.assertLess(fit["q0"], 0.08)
        self.assertAlmostEqual(fit["q"], 0.1, delta=0.03)


if __name__ == "__main__":
    unittest.main()
