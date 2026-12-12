"""Where every exp5 run lives on disk.  Stdlib only; imported by scripts, tests and colab/colabctl.py.

Layout:  experiments/exp5_line_labels/thu_nghiem/<experiment>/results/<run>
A run name (the folder a script writes, e.g. `gd3_2_lora_siamese_bf16`) maps to exactly one experiment folder
through RULES below.  To add a new experiment: create its folder with README.md + PIPELINE.md, then add one rule.
Never write results anywhere else; a run whose name matches no rule lands in `_chua_phan_loai` so it is noticed.
"""
import re
from pathlib import Path

EXP5 = Path(__file__).resolve().parent
THU_NGHIEM = EXP5 / "thu_nghiem"

A_MODERNBERT = "5a_modernbert_dinh_vi_dong"
B_LLM_AUDIT = "5b_llm_audit_qwen35_9b"
C_OPENVUL = "5c_openvul_4b"
D_PLAN_V2 = "5d_plan_v2_openvul_grpo"
E_TIER1 = "5e_qwen7b_tang1_probe"
F_TIER2 = "5f_qwen7b_tang2_lora"
G_BLIND = "5g_cham_mu_llm_manh"    # no rule on purpose: 5g keeps its scripts and outputs flat in its own folder
H_NEWPAIRS = "5h_do_tren_cap_va_moi"
I_FISHER = "5i_khu_thanh_phan_ham"
J_LOCAL_AUDIT = "5j_phan_tai_cho"
K_LOCAL_CEILING = "5k_kiem_tai_cho_tran"
L_STATIC_TOOLS = "5l_cong_cu_tinh_phu"
M_QWEN38_ZERO = "5m_qwen38_27b_khong_huan_luyen"
N_PAIR_CEILING = "5n_so_cap_canh_nhau"
O_REPAIR_COMPARE = "5o_sua_thu_roi_so"
P_RENAME = "5p_doi_ten_dinh_danh"
SHARED = "_so_sanh_chung"          # tables that compare runs of several experiments
UNSORTED = "_chua_phan_loai"

# first match wins; patterns are matched against the run (or file) name with re.match
RULES = [
    (r"(fulltest_f1|so_sanh_)", SHARED),
    (r"b1_", H_NEWPAIRS),
    (r"h5_", I_FISHER),
    (r"d0_", J_LOCAL_AUDIT),
    (r"d1_", K_LOCAL_CEILING),
    (r"e0_", L_STATIC_TOOLS),
    (r"e1_", M_QWEN38_ZERO),
    (r"e3_", N_PAIR_CEILING),
    (r"e4_", O_REPAIR_COMPARE),
    (r"e5_", P_RENAME),
    (r"gd3_2_", F_TIER2),
    (r"(gd3_0_|gd3_1_|patch_taxonomy)", E_TIER1),
    (r"(gd0_|gd1_)", D_PLAN_V2),
    (r"(openvul_|leak_audit_openvul)", C_OPENVUL),
    (r"(llm_|b8k_|joint_rescore)", B_LLM_AUDIT),
    (r"(slide_|eval_|pv1_|guard_audit|cmp_|smoke|nms_hunk_rescore|controls|bootstrap_|counterfactual_|"
     r"transfer_analysis|label_noise|label_filter|leak_audit|pair_protocol|anvil_)", A_MODERNBERT),
]


def experiment_of(name):
    """Experiment folder name for a run / result file name."""
    for pat, exp in RULES:
        if re.match(pat, name):
            return exp
    return UNSORTED


def results_root(experiment):
    """thu_nghiem/<experiment>/results"""
    return THU_NGHIEM / experiment / "results"


def run_dir(name):
    """Full path of a run folder or top-level result file, e.g. run_dir('eval_pv1_best')."""
    return results_root(experiment_of(name)) / name


def run_path(name, *parts):
    """run_dir(name) joined with sub-paths, returned as str for os.path users."""
    return str(run_dir(name).joinpath(*parts))
