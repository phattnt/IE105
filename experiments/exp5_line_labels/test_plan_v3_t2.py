"""Pure-stdlib unit tests for Plan v3 Tier 2 Paired Anti-Shortcut QLoRA helpers."""
import ast
import importlib.util
import json
import math
import os
import random
import sys
import tempfile
import unittest

EXP5 = os.path.dirname(os.path.abspath(__file__))
if EXP5 not in sys.path:
    sys.path.insert(0, EXP5)

import train_lora_t2 as t2  # noqa: E402


class PlanV3T2Test(unittest.TestCase):
    def test_sample_length_matched_benigns_matches_skewed_distribution_and_sparse_tail(self):
        rng = random.Random(7)
        # Skewed target pairs around ~2000-4000 chars
        train_pairs = [
            {"cv": 1500 + (i % 5) * 300, "cf": 1800 + (i % 7) * 350}
            for i in range(60)
        ]
        # Benign pool dominated by short functions (100-400 chars), plus sparse long ones (1600-3800)
        pool = []
        for i in range(300):
            c = 120 + (i % 20) * 15
            pool.append({"idx": i, "func": "x" * c, "chars": c})
        for j in range(90):
            c = 1550 + j * 25
            pool.append({"idx": 1000 + j, "func": "x" * c, "chars": c})

        sel, stats = t2.sample_length_matched_benigns(
            train_pairs, pool, n_total=100, matched_frac=0.80, n_bins=10, seed=42,
        )
        self.assertEqual(len(sel), 100)
        self.assertEqual(len({r["idx"] for r in sel}), 100)
        self.assertEqual(stats["matched"], 80)
        self.assertEqual(stats["random"], 20)
        # Median should be pulled strongly toward the longer pair regime (>1500 vs pool's ~280)
        self.assertGreater(stats["benign_median_chars"], 1400)

        # Sparse edge case: request more than pool or sparse single extreme bin -> still zero dupes
        sel_sparse, st_sp = t2.sample_length_matched_benigns(
            train_pairs, pool[:25], n_total=50, matched_frac=0.80, n_bins=20, seed=0,
        )
        self.assertEqual(len(sel_sparse), 25)
        self.assertEqual(len({r["idx"] for r in sel_sparse}), 25)
        self.assertEqual(st_sp["selected"], 25)

    def test_compute_pair_length_weights_balances_mass_and_clips(self):
        # 18 add pairs (cf > cv), 2 rem pairs (cv > cf), 1 equal pair -> rare weights hit max_weight=4.0 clip
        pairs = (
            [{"cv": 100, "cf": 150} for _ in range(18)]
            + [{"cv": 200, "cf": 120} for _ in range(2)]
            + [{"cv": 100, "cf": 100}]
        )
        w = t2.compute_pair_length_weights(pairs, max_weight=4.0)
        self.assertEqual(len(w), len(pairs))
        self.assertTrue(all(0.1 <= wi <= 4.0 for wi in w))
        self.assertEqual(w[18], 4.0)
        self.assertEqual(w[19], 4.0)

        # Realistic ~PrimeVul ratio (10:2 = 5:1, within clip): exact mean=1.0 and 50/50 add/rem mass
        pairs_bal = [{"cv": 100, "cf": 150} for _ in range(10)] + [{"cv": 200, "cf": 120} for _ in range(2)]
        wb = t2.compute_pair_length_weights(pairs_bal, max_weight=4.0)
        self.assertAlmostEqual(sum(wb) / len(wb), 1.0, places=6)
        self.assertAlmostEqual(sum(wb[:10]), sum(wb[10:]), places=6)

    def test_load_valid_extra_benigns_excludes_test_leakage(self):
        with tempfile.TemporaryDirectory() as tmp:
            valid_pairs = [{"v_idx": 1, "f_idx": 2, "commit_id": "cv1", "v_func": "v1", "f_func": "f1"}]
            test_pairs = [{"v_idx": 10, "f_idx": 11, "commit_id": "ct1", "v_func": "vt1", "f_func": "void ft() { return; }"}]
            rows_test = [{"idx": 10, "target": 1, "commit_id": "ct1", "func": "vt1"},
                         {"idx": 11, "target": 0, "commit_id": "ct1", "func": "void ft() { return; }"}]
            rows_valid = [
                {"idx": 2, "target": 0, "commit_id": "cv1", "func": "f1"},  # already in valid_pairs
                {"idx": 20, "target": 0, "commit_id": "ct1", "func": "other"},  # commit leaked into test
                {"idx": 21, "target": 0, "commit_id": "c_ok1", "func": "void ft(){return;}"},  # text_hash leaked into test
                {"idx": 22, "target": 1, "commit_id": "c_ok2", "func": "vul"},  # target != 0
                {"idx": 23, "target": 0, "commit_id": "c_clean", "project": "p1", "func": "int safe() { return 1; }"},
            ]
            for fn, rs in (("primevul_test.jsonl", rows_test), ("primevul_valid.jsonl", rows_valid)):
                with open(os.path.join(tmp, fn), "w", encoding="utf-8") as fh:
                    for r in rs:
                        fh.write(json.dumps(r) + "\n")

            got = t2.load_valid_extra_benigns(tmp, valid_pairs, test_pairs, n_sample=10, seed=0)
            self.assertEqual([r["idx"] for r in got], [23])

    def test_build_manual40_and_taxonomy_masks_real_files_exact_40_match(self):
        tax_path = os.path.join(EXP5, "results", "patch_taxonomy", "test_pairs.jsonl")
        man40_path = os.path.join(EXP5, "results", "patch_taxonomy", "manual_labels_test40.json")
        tax_rows = t2.load_jsonl(tax_path)
        fake_test_pairs = [{"v_idx": r["idx"], "project": r["project"]} for r in tax_rows]

        masks, info = t2.build_manual40_and_taxonomy_masks(
            fake_test_pairs, manual40_path=man40_path, taxonomy_path=tax_path,
        )
        self.assertEqual(info["manual40_matched"], 40)
        self.assertEqual(info["taxonomy_matched"], 564)
        self.assertEqual(sum(masks["manual40_local"]), 15)
        self.assertEqual(sum(masks["manual40_outside"]), 14)
        self.assertEqual(sum(masks["manual40_not_a_to_b"]), 11)
        self.assertEqual(sum(masks["tax_local_ab"]), 58)
        self.assertEqual(sum(masks["tax_out_ab"]), 296)
        self.assertEqual(sum(masks["tax_not_a_to_b"]), 210)

    def test_composite_val_gate_and_report_formatting(self):
        self.assertAlmostEqual(t2.compute_t2_composite_val(75.0, 0.71), 0.73, places=6)
        dummy_pairs = {
            "all": {"rank_acc": 80.0, "rank_acc_debiased": 79.0, "ties_pct": 0.2, "spearman_log_chars": 0.11,
                    "t0": {"net": 15.2}, "t_median": {"net": 16.0}},
            "length_matched_balanced": {"rank_acc": 74.0},
            "length_matched_5pct": {"rank_acc": 75.0},
            "patch_removes_code": {"rank_acc": 63.1},
            "seen_projects": {"rank_acc": 80.5},
            "unseen_projects": {"rank_acc": 78.0},
            "changed": {"rank_acc": 79.0},
            "add_only": {"rank_acc": 81.5},
        }
        dummy_full = {
            "roc_auc": 0.72, "debiased_roc_auc": 0.69, "auprc": 0.12,
            "vds_fnr_at_05pct_fpr": 88.0, "recall_at_05pct_fpr": 12.0,
            "actual_fpr_pct": 0.48, "spearman_log_chars": 0.15,
        }
        gate = t2.evaluate_t2_gate(dummy_pairs, dummy_full)
        self.assertEqual(gate["verdict"], "PASS_T2_GATE")
        md = t2.format_t2_report_md({
            "telemetry": {"model": "Q7B", "lora_r": 16, "lora_alpha": 32, "mid_layer": 13, "last_layer": 27, "max_len": 2048, "trainable_params": 40, "peak_vram_gb": 17.5, "train_secs": 100.0},
            "split_stats": {"train_pairs": 4347, "train_add": 3574, "train_rem": 637, "valid_pairs": 562, "valid_benign": 1000},
            "benign_stats": {"selected": 4347, "matched": 3478, "random": 869, "pair_median_chars": 2100, "benign_median_chars": 2050},
            "curve": [{"epoch": 0.5, "pairs_done": 2174, "train_loss": 0.91, "val_bal_rank": 73.0, "val_rem_rank": 62.0, "val_debias_roc": 0.66, "val_net_med": 12.0, "val_composite": 0.695}],
            "test_pairs": dummy_pairs,
            "test_fulltest": dummy_full,
            "gate": gate,
        })
        self.assertIn("PASS_T2_GATE", md)
        self.assertIn("lora_nohint", md)

    def test_pair_benigns_by_length_aligns_and_handles_smaller_pool(self):
        pair_lens = [100, 900, 200, 1500, 400, 1800, 300, 1100]
        benign_lens = [1810, 105, 410, 915, 195, 1490, 290, 1095]
        matched = t2.pair_benigns_by_length(pair_lens, benign_lens, window=2, seed=42)
        self.assertEqual(len(matched), len(pair_lens))
        self.assertEqual(set(matched), set(range(len(benign_lens))))
        # Even with window=2, shortest pair (100) should map close to shortest benigns (<300), longest (1800) to longest (>1400)
        self.assertLess(benign_lens[matched[0]], 300)
        self.assertGreater(benign_lens[matched[5]], 1400)

        # M < N cyclic length alignment should cover all M benigns and preserve ordering roughly
        small_b = [120, 1000, 1750]
        matched_sm = t2.pair_benigns_by_length(pair_lens, small_b, window=1, seed=0)
        self.assertEqual(len(matched_sm), len(pair_lens))
        self.assertEqual(set(matched_sm), {0, 1, 2})
        self.assertEqual(matched_sm[0], 0)
        self.assertEqual(matched_sm[5], 2)

    def test_build_length_bucketed_batches_packs_and_covers_all(self):
        # 6 short (<=512), 3 mid (513..1024), 2 long (>1024)
        items = [
            (0, 100), (1, 300), (2, 512), (3, 250), (4, 480), (5, 511),
            (6, 513), (7, 800), (8, 1024),
            (9, 1025), (10, 2048),
        ]
        b1 = t2.build_length_bucketed_batches(items, seed=42)
        b2 = t2.build_length_bucketed_batches(items, seed=42)
        self.assertEqual(b1, b2)
        flat = [pi for mb in b1 for pi in mb]
        self.assertEqual(sorted(flat), list(range(len(items))))
        len_map = dict(items)
        for mb in b1:
            max_l = max(len_map[pi] for pi in mb)
            if max_l <= 512:
                self.assertLessEqual(len(mb), 4)
            elif max_l <= 1024:
                self.assertLessEqual(len(mb), 2)
            else:
                self.assertEqual(len(mb), 1)

    def test_head_only_control_freezes_lora_and_keeps_head_schedule(self):
        self.assertEqual(t2.t2_arm_name(False), "lora_nohint")
        self.assertEqual(t2.t2_arm_name(True), "head_only")

        # Full-run shape: 2 epochs x 4347 pairs / grad_accum 16, 400 warmup pairs
        total, warm = math.ceil(2 * 4347 / 16), math.ceil(400 / 16)
        for step in range(total):
            self.assertEqual(t2.t2_lora_lr_factor(step, total, warm, head_only=True), 0.0)
            self.assertTrue(t2.t2_backbone_frozen(step, warm, head_only=True))
            self.assertEqual(t2.t2_backbone_frozen(step, warm, head_only=False), step < warm)
            self.assertEqual(t2.t2_lora_lr_factor(step, total, warm) > 0.0, step >= warm)
            f_head = t2.t2_head_lr_factor(step, total, warm)
            self.assertGreaterEqual(f_head, 0.10 if step >= warm // 2 else 1.0 / (warm // 2))
            self.assertLessEqual(f_head, 1.0)
        self.assertAlmostEqual(t2.t2_head_lr_factor(warm // 2 - 1, total, warm), 1.0)
        self.assertAlmostEqual(t2.t2_lora_lr_factor(total - 1, total, warm), 0.05, places=2)

        # Sanity V2 shape (200 pairs, grad_accum 16, 64 warmup pairs): 13 steps = 4 head-only + 9 LoRA
        total_s, warm_s = math.ceil(200 / 16), math.ceil(64 / 16)
        self.assertEqual((total_s, warm_s), (13, 4))
        self.assertEqual(sum(t2.t2_lora_lr_factor(s, total_s, warm_s) > 0 for s in range(total_s)), 9)

    def test_head_only_report_uses_its_own_arm_label(self):
        base = {
            "split_stats": {}, "benign_stats": {},
            "curve": [{"epoch": 1.0, "pairs_done": 200, "train_loss": 2.1, "val_bal_rank": 56.0, "val_rem_rank": 46.2,
                       "val_rem_n": 13, "val_debias_roc": 0.54, "val_net_med": 1.0, "val_composite": 0.55}],
            "test_pairs": {
                k: {"rank_acc": 70.0, "rank_acc_debiased": 69.0, "ties_pct": 0.0, "spearman_log_chars": 0.1,
                    "t0": {"net": 5.0}, "t_median": {"net": 6.0}}
                for k in ("all", "length_matched_balanced", "length_matched_5pct", "patch_removes_code",
                          "seen_projects", "unseen_projects", "changed", "add_only")
            },
        }
        md_head = t2.format_t2_report_md({
            **base, "telemetry": {"model": "Q7B", "arm": "head_only", "head_only": True, "lora_b_abs_sum": 0.0},
        })
        self.assertIn("Head-Only Control", md_head)
        self.assertIn("| `head_only` |", md_head)
        self.assertNotIn("lora_nohint", md_head)
        self.assertIn("46.2% (n=13)", md_head)
        md_lora = t2.format_t2_report_md({
            **base, "telemetry": {"model": "Q7B", "arm": "lora_nohint", "head_only": False, "lora_b_abs_sum": 3.25},
        })
        self.assertIn("| `lora_nohint` |", md_lora)
        self.assertIn("QLoRA Report", md_lora)

    def test_head_only_presets_differ_from_lora_presets_only_by_flag_and_paths(self):
        spec = importlib.util.spec_from_file_location("exp5_presets", os.path.join(EXP5, "colab", "presets.py"))
        presets = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(presets)

        def train_flags(name):
            cmd = next(s for s in presets.PRESETS[name]["steps"] if "train_lora_t2.py" in s)
            toks = cmd.split()
            for path_flag in ("--out", "--ckpt_dir"):
                i = toks.index(path_flag)
                del toks[i:i + 2]
            return toks

        for lora_name, head_name in (("gd3_2_lora_nohint", "gd3_2_head_only"),
                                     ("gd3_2_lora_sanity", "gd3_2_head_only_sanity"),
                                     ("gd3_2_lora_nohint_bf16", "gd3_2_head_only_bf16"),
                                     ("gd3_2_lora_nohint_mha_bf16", "gd3_2_head_only_mha_bf16"),
                                     ("gd3_2_lora_siamese_bf16", "gd3_2_head_only_siamese_bf16")):
            lora, head = train_flags(lora_name), train_flags(head_name)
            self.assertNotIn("--head_only", lora)
            self.assertEqual(head, lora + ["--head_only"])
            lora_dirs = {s.split("--ckpt_dir ")[1].split()[0] for s in presets.PRESETS[lora_name]["steps"] if "--ckpt_dir" in s}
            head_dirs = {s.split("--ckpt_dir ")[1].split()[0] for s in presets.PRESETS[head_name]["steps"] if "--ckpt_dir" in s}
            self.assertFalse(lora_dirs & head_dirs)
        for hn in ("gd3_2_head_only", "gd3_2_head_only_bf16", "gd3_2_head_only_mha_bf16", "gd3_2_head_only_siamese_bf16"):
            self.assertTrue(any("scores/head_only" in s for s in presets.PRESETS[hn]["steps"]))
        for name in ("gd3_2_bf16_speed", "gd3_2_head_only_bf16_sanity", "gd3_2_lora_nohint_bf16", "gd3_2_head_only_bf16",
                     "gd3_2_mha_bf16_speed", "gd3_2_head_only_mha_bf16", "gd3_2_lora_nohint_mha_bf16",
                     "gd3_2_siamese_bf16_speed", "gd3_2_head_only_siamese_bf16", "gd3_2_lora_siamese_bf16"):
            flags = train_flags(name)
            self.assertIn("--backbone_dtype", flags)
            self.assertEqual(flags[flags.index("--backbone_dtype") + 1], "bf16")
            self.assertEqual(flags[flags.index("--lora_from_layer") + 1], "12")
        for name in ("gd3_2_mha_bf16_speed", "gd3_2_head_only_mha_bf16", "gd3_2_lora_nohint_mha_bf16"):
            flags = train_flags(name)
            self.assertEqual(flags[flags.index("--head_arch") + 1], "mha_mlp")
        for name in ("gd3_2_siamese_bf16_speed", "gd3_2_head_only_siamese_bf16", "gd3_2_lora_siamese_bf16"):
            flags = train_flags(name)
            self.assertEqual(flags[flags.index("--head_arch") + 1], "siamese_res_mha")
            self.assertEqual(flags[flags.index("--lora_dropout") + 1], "0.0")

    def test_pair_sep_strat20_roc_and_mha_report(self):
        sep = t2.compute_pair_separation_stats([2.0, 4.0, 6.0], [1.0, 3.0, 5.0])
        self.assertAlmostEqual(sep["mean_diff"], 1.0, places=4)
        self.assertAlmostEqual(sep["corr_sv_sf"], 1.0, places=4)
        self.assertGreater(sep["d_effect"], 0.5)

        # Length-invariant ROC: within each of 2 bins (short ~100, long ~1000), positives always rank above negatives
        scores = [0.9, 0.1, 0.8, 0.2, 2.9, 2.1, 2.8, 2.2]
        targets = [1, 0, 1, 0, 1, 0, 1, 0]
        chars = [100, 105, 110, 115, 1000, 1005, 1010, 1015]
        self.assertAlmostEqual(t2.compute_length_stratified_roc(scores, targets, chars, n_bins=2), 1.0, places=4)
        # Reversed scores inside bins should yield 0.0
        self.assertAlmostEqual(t2.compute_length_stratified_roc([-s for s in scores], targets, chars, n_bins=2), 0.0, places=4)

        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "p148.jsonl")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(json.dumps({"pair_id": "e5_post_000", "source": "e5_post", "cve": "CVE-2026-1", "func_v": "ab", "func_f": "abc"}) + "\n")
            loaded = t2.load_extra_pair_eval(p)
            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded[0]["v_idx"], "ext_v_0")
            self.assertEqual(loaded[0]["f_idx"], "ext_f_0")

        md_mha = t2.format_t2_report_md({
            "telemetry": {
                "model": "Q7B", "arm": "head_only", "head_only": True,
                "backbone_dtype": "bf16", "lora_from_layer": 12, "head_arch": "mha_mlp",
                "mid_layer": 13, "last_layer": 27, "max_len": 2048, "lora_b_abs_sum": 0.0,
            },
            "split_stats": {}, "benign_stats": {},
            "test_pair_sep": {"mean_diff": 0.5, "sd_pooled": 1.0, "d_effect": 0.5, "corr_sv_sf": 0.8},
            "test_fulltest": {
                "roc_auc": 0.75, "debiased_roc_auc": 0.66, "strat20_roc": 0.68, "auprc": 0.14,
                "vds_fnr_at_05pct_fpr": 90.0, "recall_at_05pct_fpr": 10.0,
                "actual_fpr_pct": 0.5, "spearman_log_chars": 0.1,
            },
            "extra_pair_eval": {
                "all_148": {
                    "n": 148, "rank_acc": 62.0, "rank_acc_debiased": 61.0, "ties_pct": 0.0,
                    "spearman_log_chars": 0.05, "t0": {"net": 12.0}, "t_median": {"net": 14.0},
                    "pair_sep": {"d_effect": 0.36, "corr_sv_sf": 0.72},
                },
            },
        })
        self.assertIn("head=`mha_mlp`", md_mha)
        self.assertIn("d_effect=0.5", md_mha)
        self.assertIn("**0.6800**", md_mha)
        self.assertIn("Post-Cutoff Generalization", md_mha)
        self.assertIn("| `all_148` |", md_mha)

    def test_bf16_and_lora_layer_helpers_and_report(self):
        self.assertEqual(t2.t2_backbone_desc("nf4"), "4-bit NF4")
        self.assertIn("bf16", t2.t2_backbone_desc("bf16"))
        with self.assertRaises(ValueError):
            t2.t2_backbone_desc("fp8")

        self.assertIsNone(t2.t2_lora_layer_indices(28, 0))
        self.assertEqual(t2.t2_lora_layer_indices(28, 12), list(range(12, 28)))
        with self.assertRaises(ValueError):
            t2.t2_lora_layer_indices(28, 28)

        md_bf16_lora = t2.format_t2_report_md({
            "telemetry": {
                "model": "Q7B", "arm": "lora_nohint", "head_only": False,
                "backbone_dtype": "bf16", "lora_from_layer": 12, "mid_layer": 13, "last_layer": 27,
                "lora_r": 16, "lora_alpha": 16, "max_len": 2048,
            },
            "split_stats": {}, "benign_stats": {},
        })
        self.assertIn("Paired Anti-Shortcut LoRA Report", md_bf16_lora)
        self.assertIn("bf16 (no quantization) LoRA", md_bf16_lora)
        self.assertIn("LoRA on layers `12..27`", md_bf16_lora)

        md_bf16_head = t2.format_t2_report_md({
            "telemetry": {
                "model": "Q7B", "arm": "head_only", "head_only": True,
                "backbone_dtype": "bf16", "lora_from_layer": 12, "mid_layer": 13, "last_layer": 27,
                "max_len": 2048, "lora_b_abs_sum": 0.0,
            },
            "split_stats": {}, "benign_stats": {},
        })
        self.assertIn("Head-Only Control", md_bf16_head)
        self.assertIn("bf16 (no quantization) frozen backbone", md_bf16_head)

    def test_resolve_lora_target_modules_supports_bare_and_wrapped_models(self):
        self.assertEqual(t2.resolve_lora_target_modules([], None), list(t2.T2_LORA_PROJ_NAMES))

        def _fake_names(prefix):
            names = [f"{prefix}embed_tokens", f"{prefix}norm"]
            for i in range(28):
                for p in ("q_proj", "k_proj", "v_proj", "o_proj"):
                    names.append(f"{prefix}layers.{i}.self_attn.{p}")
                for p in ("gate_proj", "up_proj", "down_proj"):
                    names.append(f"{prefix}layers.{i}.mlp.{p}")
                names.append(f"{prefix}layers.{i}.input_layernorm")
            return names

        want = list(range(12, 28))
        bare = t2.resolve_lora_target_modules(_fake_names(""), want)
        self.assertEqual(len(bare), 16 * 7)
        self.assertTrue(all(int(n.split(".")[1]) >= 12 for n in bare))
        self.assertFalse(any(int(n.split(".")[1]) < 12 for n in bare))

        wrapped = t2.resolve_lora_target_modules(_fake_names("model."), want)
        self.assertEqual(len(wrapped), 16 * 7)
        self.assertTrue(all(n.startswith("model.layers.") and int(n.split(".")[2]) >= 12 for n in wrapped))

        with self.assertRaises(RuntimeError):
            t2.resolve_lora_target_modules(["embed_tokens", "norm"], want)

    def test_advance_next_eval_pair_prevents_epoch_boundary_double_eval(self):
        n_tr = 4347
        eval_interval = max(1, int(round(0.5 * n_tr)))  # 2174
        next_ev = eval_interval
        eval_points = []
        # Simulate ep 0 batches ending at 4347, then ep 1 batches starting at 4348
        for ep in (0, 1):
            for done_ep in range(1, n_tr + 1):
                done_total = ep * n_tr + done_ep
                is_end = (done_ep == n_tr)
                if done_total >= next_ev or is_end:
                    eval_points.append(done_total)
                    next_ev = t2.advance_next_eval_pair(done_total, next_ev, eval_interval, is_epoch_end=is_end)
        self.assertEqual(eval_points, [2174, 4347, 6521, 8694])

    def test_siamese_res_mha_head_zero_twin_noise_and_nonzero_step0_grads(self):
        try:
            import torch
        except ImportError:
            self.skipTest("torch unavailable")

        torch.manual_seed(0)
        head = t2.make_t2_head("siamese_res_mha", 32)
        head.train()
        k, seq_len, d = 4, 10, 32
        hv_m = torch.randn(k, seq_len, d)
        hv_l = torch.randn(k, seq_len, d)
        hb_m = torch.randn(k, seq_len, d)
        hb_l = torch.randn(k, seq_len, d)
        h_mid = torch.cat([hv_m, hv_m.clone(), hb_m], dim=0)
        h_last = torch.cat([hv_l, hv_l.clone(), hb_l], dim=0)
        msk_vf = torch.tensor([[1] * 8 + [0, 0], [1] * 10, [1] * 6 + [0] * 4, [1] * 9 + [0]], dtype=torch.long)
        msk_b = torch.ones((k, seq_len), dtype=torch.long)
        msk = torch.cat([msk_vf, msk_vf.clone(), msk_b], dim=0)

        # Identical twins MUST produce identical outputs even with active dropout in train() mode
        logits = head(h_mid, h_last, msk, group_size=3)
        self.assertEqual(float((logits[:k] - logits[k:2 * k]).abs().max().item()), 0.0)

        # Step-0 gradients must be finite and strictly non-zero on all head modules
        h_mid_diff = torch.cat([hv_m, hv_m + 0.1 * torch.randn_like(hv_m), hb_m], dim=0)
        h_last_diff = torch.cat([hv_l, hv_l + 0.1 * torch.randn_like(hv_l), hb_l], dim=0)
        logits_d = head(h_mid_diff, h_last_diff, msk, group_size=3)
        sv, sf, sb = logits_d[:k], logits_d[k:2 * k], logits_d[2 * k:]
        loss, *_ = t2._compute_triplet_loss(sv, sf, sb, torch.ones(k), 1.0)
        loss.backward()

        for mod_prefix in ("lin_res", "q_mid", "q_last", "proj_mean_mid", "proj_mean_last",
                           "proj_head_mid", "proj_head_last", "mlp_fc1", "mlp_fc2"):
            w = dict(head.named_parameters())[f"{mod_prefix}.weight"]
            self.assertIsNotNone(w.grad, f"missing grad on {mod_prefix}")
            self.assertTrue(torch.isfinite(w.grad).all().item())
            self.assertGreater(float(w.grad.abs().sum().item()), 0.0, f"zero step-0 grad on {mod_prefix}")

        head.eval()
        s1, wm, wl = head(h_mid[:2], h_last[:2], msk[:2], return_attn=True)
        s2 = head(h_mid[:2], h_last[:2], msk[:2])
        self.assertAlmostEqual(float((s1 - s2).abs().max().item()), 0.0, places=6)
        self.assertEqual(tuple(wm.shape), (2, seq_len, 4))
        self.assertAlmostEqual(float(wm[0, :, 0].sum().item()), 1.0, places=5)
        self.assertAlmostEqual(float(wm[0, 8:, :].abs().max().item()), 0.0, places=6)
        self.assertAlmostEqual(float(wl[0, 8:, :].abs().max().item()), 0.0, places=6)

    def test_qwen_line_occlusion_mapping_head_occlusion_and_fusion(self):
        try:
            import torch
        except ImportError:
            self.skipTest("torch unavailable")

        import eval_qwen_line_occlusion as occ

        class _FakeTok:
            def _toks(self, text):
                return [(m.start(), m.end()) for m in __import__("re").finditer(r"\S+|\n", text or "")]

            def encode(self, text, add_special_tokens=False):
                prefix = [999] if add_special_tokens else []
                return prefix + list(range(10, 10 + len(self._toks(text))))

            def __call__(self, text, add_special_tokens=False, return_offsets_mapping=True):
                offs = self._toks(text)
                ids = list(range(100, 100 + len(offs)))
                return {"input_ids": ids, "offset_mapping": offs}

        func = (
            "void f(int a, int b, int c) {\n"
            "  char buf[4];\n"
            "  strcpy(buf, src);\n"
            "  a = b + c + 1;\n"
            "  b = a * 2 + c;\n"
            "  c = a + b + 3;\n"
            "  return;\n"
            "}"
        )
        tok = _FakeTok()
        ids_full, cut_full, line_toks = occ.build_probe_input_ids_with_line_spans(func, tok, max_len=256)
        self.assertFalse(cut_full)
        self.assertTrue(len(line_toks[2]) > 0)
        # Truncated budget keeps prefix+suffix+subset of early lines and drops tail line tokens
        ids_cut, cut_flag, line_toks_cut = occ.build_probe_input_ids_with_line_spans(func, tok, max_len=64)
        self.assertTrue(cut_flag)
        self.assertLessEqual(len(ids_cut), 64)
        self.assertEqual(line_toks_cut[-1], [])

        # Synthetic SiameseResidualMHAHead where line 2 carries strong positive dim-0 signal
        head = t2.make_t2_head("siamese_res_mha", 16)
        with torch.no_grad():
            for p in head.parameters():
                p.zero_()
            head.in_norm_mid.weight.fill_(1.0)
            head.in_norm_last.weight.fill_(1.0)
            head.lin_norm.weight.fill_(1.0)
            head.lin_res.weight[0, 0] = 5.0
        head.eval()

        t_len = len(ids_full)
        hm = torch.zeros((1, t_len, 16))
        hl = torch.zeros((1, t_len, 16))
        for ti in line_toks[2]:
            hm[0, ti, 0] = 6.0
        hm[:, :, 1] = 1.0  # non-constant variance across dims for LayerNorm
        hl[:, :, 1] = 1.0
        msk = torch.ones((1, t_len), dtype=torch.long)

        base_s, occ_sc, attn_sc = occ.score_function_line_occlusion(head, hm, hl, msk, line_toks, batch_lines=2)
        self.assertIsNotNone(attn_sc)
        self.assertTrue(all(__import__("math").isfinite(x) for x in occ_sc if x > occ.VALID_THRESHOLD))
        self.assertEqual(occ_sc.index(max(occ_sc)), 2)

        mb_scores = [0.1, 0.1, 0.9, 0.2, 0.2, 0.1, 0.0, -1e9]
        fused = occ.zscore_fuse_lines(mb_scores, occ_sc, lam=0.35)
        self.assertEqual(max(range(len(fused)), key=lambda i: fused[i]), 2)
        fused_miss = occ.zscore_fuse_lines([0.1, -1e9, 0.9], [0.2, -1e9, 0.8], lam=0.35)
        self.assertLess(fused_miss[1], occ.VALID_THRESHOLD)

        # Smoke evaluate_line_methods without network tokenizer downloads
        vul_rows = [{
            "idx": 1, "func": func, "flaw_lines": [2],
            "line_scores": mb_scores, "n_lines": len(mb_scores), "chars": len(func),
        }]
        res_ev = occ.evaluate_line_methods(
            vul_rows, {1: {"occ_scores": occ_sc, "attn_scores": attn_sc}}, {1: "void f() {\n  return;\n}"},
            include_group_info=False,
        )
        self.assertEqual(res_ev["changed"]["qwen_occ_nms_r3"]["ALL"]["hunk2_top1"], 100.0)
        self.assertEqual(res_ev["changed"]["fusion_lam035_nms_r3"]["ALL"]["hunk2_top1"], 100.0)

    def test_t2_scripts_parse_cleanly(self):
        for rel in ("train_lora_t2.py", "eval_qwen_line_occlusion.py", os.path.join("colab", "presets.py")):
            with open(os.path.join(EXP5, rel), encoding="utf-8") as fh:
                ast.parse(fh.read())


if __name__ == "__main__":
    unittest.main()
