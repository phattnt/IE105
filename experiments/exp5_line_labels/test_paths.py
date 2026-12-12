"""Tests for paths.py and for the repo layout it promises (stdlib only).

    python -m unittest discover -s experiments/exp5_line_labels -p "test_*.py"

Checks: run-name rules; every stored result sits in the experiment folder its name maps to; nothing is left
unsorted; every experiment has README.md + PIPELINE.md; local links in the active docs resolve.
"""
import re
import unittest
from pathlib import Path

import paths

REPO = paths.EXP5.parent.parent
LINK = re.compile(r"\]\(([^)\s]+)\)")
REF_DEF = re.compile(r"^\[[^\]]+\]:\s*(\S+)", re.M)


def active_docs():
    docs = [REPO / "README.md", REPO / "AGENTS.md", paths.EXP5 / "README.md",
            REPO / ".claude" / "skills" / "ie105-research" / "SKILL.md",
            REPO / ".agent" / "rules" / "ie105-research.md"]
    docs += sorted((REPO / "docs").glob("*.md"))
    docs += sorted((REPO / "docs" / "tai_lieu").glob("README.md"))
    for exp in sorted(paths.THU_NGHIEM.glob("5*")):
        docs += [exp / "README.md", exp / "PIPELINE.md"]
    return [d for d in docs if d.exists()]


class RulesTest(unittest.TestCase):
    def test_known_run_names(self):
        cases = {
            "eval_pv1_best": paths.A_MODERNBERT,
            "nms_hunk_rescore.md": paths.A_MODERNBERT,
            "leak_audit.json": paths.A_MODERNBERT,
            "llm_full_a100": paths.B_LLM_AUDIT,
            "b8k_testpairs": paths.B_LLM_AUDIT,
            "openvul_test": paths.C_OPENVUL,
            "leak_audit_openvul.json": paths.C_OPENVUL,      # must win over the 5a `leak_audit` rule
            "gd0_audit": paths.D_PLAN_V2,
            "gd1_smoke50a_partial": paths.D_PLAN_V2,
            "gd3_0_audit": paths.E_TIER1,
            "gd3_1_probe_qwen25_7b": paths.E_TIER1,
            "gd3_2_lora_siamese_bf16": paths.F_TIER2,
            "fulltest_f1.md": paths.SHARED,
            "b1_post148_report": paths.H_NEWPAIRS,
            "b1_probe_qwen25_7b": paths.H_NEWPAIRS,
            "h5_fisher_qwen25_7b": paths.I_FISHER,
            "h5_post148_report": paths.I_FISHER,
            "d0_audit": paths.J_LOCAL_AUDIT,
            "d1_smoke": paths.K_LOCAL_CEILING,
            "d1_w15_modernbert": paths.K_LOCAL_CEILING,
            "e0_tools": paths.L_STATIC_TOOLS,
            "e0_report": paths.L_STATIC_TOOLS,
            "e1_inputs": paths.M_QWEN38_ZERO,
            "e1_direct_s0": paths.M_QWEN38_ZERO,
            "e3_cot_s0": paths.N_PAIR_CEILING,
            "e4_repair_s0": paths.O_REPAIR_COMPARE,
            "e5_direct_s0": paths.P_RENAME,
        }
        for name, exp in cases.items():
            self.assertEqual(paths.experiment_of(name), exp, name)

    def test_unknown_name_is_unsorted(self):
        self.assertEqual(paths.experiment_of("brand_new_run"), paths.UNSORTED)

    def test_run_dir_shape(self):
        d = paths.run_dir("gd3_2_lora_siamese_bf16")
        self.assertEqual(d, paths.THU_NGHIEM / paths.F_TIER2 / "results" / "gd3_2_lora_siamese_bf16")
        self.assertTrue(paths.run_path("eval_pv1_best", "pair_protocol.json").endswith("pair_protocol.json"))

    def test_every_rule_target_is_a_folder(self):
        for _, exp in paths.RULES:
            self.assertTrue((paths.THU_NGHIEM / exp).is_dir(), exp)


class LayoutTest(unittest.TestCase):
    def test_stored_results_match_rules(self):
        wrong = []
        for res in sorted(paths.THU_NGHIEM.glob("*/results")):
            exp = res.parent.name
            for entry in sorted(res.iterdir()):
                if paths.experiment_of(entry.name) != exp:
                    wrong.append(f"{exp}/results/{entry.name} -> {paths.experiment_of(entry.name)}")
        self.assertEqual(wrong, [], "results stored outside the folder their name maps to")

    def test_nothing_unsorted(self):
        unsorted = paths.results_root(paths.UNSORTED)
        left = sorted(p.name for p in unsorted.iterdir()) if unsorted.is_dir() else []
        self.assertEqual(left, [], "add a rule to paths.py and move these runs")

    def test_each_experiment_has_readme_and_pipeline(self):
        exps = sorted(paths.THU_NGHIEM.glob("5*"))
        self.assertTrue(exps)
        for exp in exps:
            for doc in ("README.md", "PIPELINE.md"):
                self.assertTrue((exp / doc).is_file(), f"{exp.name}/{doc}")

    def test_local_links_in_active_docs_resolve(self):
        broken = []
        for doc in active_docs():
            text = doc.read_text(encoding="utf-8")
            for target in LINK.findall(text) + REF_DEF.findall(text):
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                path = target.split("#")[0]
                if path and not (doc.parent / path).exists():
                    broken.append(f"{doc.relative_to(REPO)} -> {target}")
        self.assertEqual(broken, [])


if __name__ == "__main__":
    unittest.main()
