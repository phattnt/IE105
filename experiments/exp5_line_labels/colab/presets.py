"""Named jobs for `colabctl start <preset>`. Each preset is a bash script run on the VM from the exp5 directory of the
synced repo clone (set -eo pipefail: the first failing step ends the job). Data preparation is part of every preset that
needs it and is skipped when the output already exists, so a preset can simply be started again after a VM reset;
train_lines.py resumes from <run>/ckpt_last.pt by itself.

A training preset has `run` = its output directory under /content/exp5 (= thu_nghiem/<thu_nghiem>/results/<run> locally), used by `mirror`.
Run names follow the old scheme slide_{model}_{max_len}_s{seed}{tag} so they line up with the run folders under thu_nghiem/*/results/.
"""
ROOT = "/content/exp5"
PV = f"{ROOT}/primevul"
SECVUL = f"{ROOT}/secvul_lines"
SECVUL_CLEAN = f"{ROOT}/secvul_lines_clean"
SECVUL_DIFF = f"{ROOT}/secvul_lines_diff"
SYNTH = f"{ROOT}/synth_guards"
PV_LINES = f"{ROOT}/primevul_lines"
PV_CLEAN = f"{ROOT}/primevul_lines_clean"
PV_B80K = f"{ROOT}/primevul_lines_b80k"

MODERNBERT = "answerdotai/ModernBERT-base"
COMMON = "--strategy slide --model answerdotai/ModernBERT-base --max_len 2048 --train_tokens 8192 --bf16 --ckpt_every 400"
PLAIN = "--lam_line 0 --lam_fn 0"
CONTRAST = "--lam_line 1.0 --lam_fn 1.0 --margin 1"
CONTRAST_LIGHT = "--lam_line 0.3 --lam_fn 1.0 --margin 1"
DEBIAS = "--select top5_pair_debias"

PREP = {
    SECVUL: f"python prepare_secvuleval.py --out {SECVUL} --primevul_dir {PV}",
    SECVUL_CLEAN: f"python prepare_secvuleval.py --out {SECVUL_CLEAN} --primevul_dir {PV} --drop_trivial_flaw --max_flaw_density 0.5",
    SECVUL_DIFF: f"python prepare_secvuleval.py --out {SECVUL_DIFF} --primevul_dir {PV} --diff_clean --drop_trivial_flaw --max_flaw_density 0.5",
    PV_LINES: f"python prepare_primevul_lines.py --primevul {PV} --out {PV_LINES}",
    PV_CLEAN: f"python prepare_primevul_lines.py --primevul {PV} --out {PV_CLEAN} --diff_clean",
    PV_B80K: f"python prepare_primevul_lines.py --primevul {PV} --out {PV_B80K} --extra_benign 80000 --extra_benign_valid 3000 --seed 0",
    SYNTH: f"python make_synthetic_guards.py --primevul {PV} --secvul {SECVUL} --out {SYNTH} --max_train 40000",
}
NEEDS = {SYNTH: [SECVUL]}


def prep(*dirs):
    """idempotent data steps for the given dirs (and what they depend on), in order"""
    out, seen = [], set()

    def add(d):
        for dep in NEEDS.get(d, []):
            add(dep)
        if d not in seen:
            seen.add(d)
            out.append(f'if [ -f {d}/train.jsonl ]; then echo "data ok: {d}"; else {PREP[d]}; fi')
    for d in dirs:
        add(d)
    return out


def run_name(seed, tag):
    return f"slide_ModernBERT-base_2048_s{seed}{tag}"


def train(seed, tag, data, args, init=None, epochs=4, patience=2):
    """train_lines.py, then eval_primevul.py; each step is skipped when its result file already exists"""
    run = run_name(seed, tag)
    out = f"{ROOT}/{run}"
    x = f"{COMMON} {args} --data {data} --epochs {epochs} --patience {patience} --seed {seed} --tag {tag} --out {out}"
    if init:
        x += f" --init {ROOT}/{init}/ckpt_best.pt"
    return [
        f'if [ -f {out}/results.json ]; then echo "trained already: {run}"; else python train_lines.py {x}; fi',
        f'if [ -f {out}/primevul_results.json ]; then echo "scored already: {run}"; else python eval_primevul.py --run {out} --primevul {PV}; fi',
    ]


PRESETS = {}


def preset(name, steps, run=None, note="", takes_args=False, service=False, pull=()):
    """takes_args: `colabctl start NAME -- ARGS` appends ARGS to the last step. service: a server that runs until killed
    (vllm); keep/watch/mirror do not count it as work, so a VM with only a service left is reported idle. pull: output
    dirs under /content/exp5 that `mirror` copies to thu_nghiem/<thu_nghiem>/results/ (paths.py) when the job ends (training runs are found by itself)."""
    PRESETS[name] = {"steps": steps, "run": run, "note": note, "takes_args": takes_args, "service": service,
                     "pull": list(pull)}


# data only
preset("prep_secvul", prep(SECVUL), note="SecVulEval line labels")
preset("prep_pv_b80k", prep(PV_B80K), note="PrimeVul pairs + 80k benign (the pv1 data)")
preset("prep_synth", prep(SYNTH), note="40k synthetic 'guard removed' pairs (needs SecVulEval)")

# smoke test: 40 functions, 1 epoch, its own output dir; checks GPU, data and the training code end to end
preset("smoke", prep(PV_B80K) + [
    f"python train_lines.py {COMMON} {PLAIN} --data {PV_B80K} --epochs 1 --patience 0 --limit 40 --seed 0 --tag _smoke "
    f"--out {ROOT}/smoke --eval_every 0.5 --log_every 5",
], run="smoke", note="tiny end-to-end training check (~5 min incl. data)")

# seed replication of the two main line-localisation results (roadmap phase 1). Recipes copied from thu_nghiem/<thu_nghiem>/results/*/results.json:
# s0_conv used lr 3e-5 and the default epoch selection; synth1 -> s13_conv used lr 2e-5 and top5_pair_debias.
for s in (1, 2):
    preset(f"conv_s{s}", prep(SECVUL) + train(s, "_conv", SECVUL, f"{PLAIN} --lr 3e-5"),
           run=run_name(s, "_conv"), note=f"plain SecVulEval baseline, seed {s} (~2 h L4)")
    preset(f"s13_s{s}", prep(SYNTH) + train(s, "_synth1", SYNTH, f"{CONTRAST} {DEBIAS}", epochs=1, patience=0)
           + train(s, "_s13_conv", SECVUL, f"{PLAIN} {DEBIAS}", init=run_name(s, "_synth1")),
           run=run_name(s, "_s13_conv"), note=f"synthetic stage 1 then SecVulEval stage 2, seed {s} (~3 h L4)")
    preset(f"contrast03_s{s}", prep(SECVUL) + train(s, "_contrast03_conv", SECVUL, CONTRAST_LIGHT),
           run=run_name(s, "_contrast03_conv"), note=f"light pair contrast, seed {s} (~2 h L4)")

# 25/10 new baseline (recipe audit): the s0_conv recipe, but one epoch-selection rule for every line-level comparison
# (valid Top-5 + Top-10), and a 2-epoch schedule so the LR decays where valid peaks (it always peaked at epoch 1-2 with the
# LR still near its maximum), validated 4x per epoch to catch the peak. Seeds 0 and 1 run one after the other in one job.
BASE = f"{PLAIN} --lr 3e-5 --select top5_top10 --eval_every 0.25"
for s in (0, 1):
    preset(f"base_s{s}", prep(SECVUL) + train(s, "_base2", SECVUL, BASE, epochs=2, patience=0),
           run=run_name(s, "_base2"), note=f"new baseline, seed {s} (~2 h L4)")
preset("base", prep(SECVUL) + train(0, "_base2", SECVUL, BASE, epochs=2, patience=0)
       + train(1, "_base2", SECVUL, BASE, epochs=2, patience=0),
       run=run_name(0, "_base2"), note="new baseline, seeds 0 then 1 (~4 h L4); mirror seed 1 with --run")

# 25/10 listwise loss (task "Thử loss xếp hạng theo hàm"): the base2 recipe with only the loss changed, one seed
# (compare with both base2 seeds). smoke_lw checks the new code path end to end on 40 SecVulEval functions.
# --mask_contradict was dropped after the pre-run debate: 41% of the lines it masks are trivial ({, }, break;), ~40% match
# a clean line by accident, and the fixed version's 0 is the correct label; it would also confound the loss change.
LW = f"{BASE} --loss listwise --lam_bce 0.3"
preset("smoke_lw", prep(SECVUL) + [
    f"python train_lines.py {COMMON} {LW} --data {SECVUL} --epochs 1 --patience 0 --limit 40 --seed 0 --tag _smoke_lw "
    f"--out {ROOT}/smoke_lw --eval_every 0.5 --log_every 5",
    f"python eval_primevul.py --run {ROOT}/smoke_lw --primevul {PV} --limit 20",
], run="smoke_lw", note="tiny check of the listwise loss incl. PrimeVul scoring and mirror's final pull (~5 min)")
preset("lw_s0", prep(SECVUL) + train(0, "_lw", SECVUL, LW, epochs=2, patience=0),
       run=run_name(0, "_lw"), note="base2 recipe with the listwise loss + contradiction mask, seed 0 (~2 h L4)")

# synthetic stage 1 (the synth1 recipe unchanged) then the new-baseline recipe as stage 2: the only difference from
# base_s{s} is --init, so base2 vs s13b2 isolates the synthetic pre-training. `after_base` waits for the base job.
# 25/10: started once, lost with the VM after ~1 h, then dropped (expected gain within the seed-to-seed spread).
S1 = f"{CONTRAST} {DEBIAS} --lr 2e-5"
AFTER_BASE = [f"while [ ! -f {ROOT}/jobs/base/exit ]; do sleep 60; done; echo \"base exit: $(cat {ROOT}/jobs/base/exit)\""]
s13b = []
for s in (0, 1):
    s13b += train(s, "_synth1", SYNTH, S1, epochs=1, patience=0) + train(s, "_s13b2", SECVUL, BASE, init=run_name(s, "_synth1"),
                                                                          epochs=2, patience=0)
preset("s13b", prep(SYNTH) + s13b, run=run_name(0, "_s13b2"),
       note="synthetic stage 1 + new-baseline stage 2, seeds 0 then 1 (~5 h L4); mirror the others with --run")
preset("s13b_after_base", AFTER_BASE + prep(SYNTH) + s13b, run=run_name(0, "_s13b2"),
       note="s13b, started once the base job has exited")

# cleaned SecVulEval line labels (LABEL_NOISE.md): the s0_conv recipe with only --data changed
preset("conv_clean", prep(SECVUL, SECVUL_CLEAN) + [f"cmp {SECVUL}/test.jsonl {SECVUL_CLEAN}/test.jsonl"]
       + train(0, "_conv_clean", SECVUL_CLEAN, f"{PLAIN} --lr 3e-5"),
       run=run_name(0, "_conv_clean"), note="plain s0_conv recipe on cleaned line labels (~2 h L4)")

# PrimeVul runs
preset("pv1", prep(PV_B80K) + train(0, "_pv1", PV_B80K, f"{PLAIN} --select top5_top10 --eval_every 0.5 --log_every 50",
                                    epochs=10, patience=3),
       run=run_name(0, "_pv1"), note="PrimeVul-only line BCE (exists: thu_nghiem/5a_modernbert_dinh_vi_dong/results/slide_..._s0_pv1)")
# Tier 1 theoretically grounded presets: clean diff labels + collar_radius=2 + norm_maxmean + listwise
LW_CLEAN = f"{PLAIN} --lr 3e-5 --loss listwise --lam_bce 0.3 --collar_radius 2 --arch norm_maxmean --select top5_top10 --eval_every 0.25"
preset("pv_lw_clean", prep(PV_CLEAN) + train(0, "_pv_lw_clean", PV_CLEAN, LW_CLEAN, epochs=4, patience=2),
       run=run_name(0, "_pv_lw_clean"),
       note="PrimeVul pairs only (no 80k benigns, ~15x faster/epoch) + diff_clean + collar_radius=2 + norm_maxmean + listwise")
preset("secvul_lw_clean", prep(SECVUL_DIFF) + train(0, "_secvul_lw_clean", SECVUL_DIFF, LW_CLEAN, epochs=2, patience=0),
       run=run_name(0, "_secvul_lw_clean"),
       note="SecVulEval diff_clean + collar_radius=2 + norm_maxmean + listwise (~2 h L4)")
preset("pv_mix", prep(PV_LINES, SYNTH) + train(0, "_pv_mix_conv", PV_LINES, f"{PLAIN} {DEBIAS} --extra_train {SYNTH} --extra_pairs 8000"),
       run=run_name(0, "_pv_mix_conv"), note="PrimeVul + 8k synthetic pairs mixed into every epoch (never run)")
preset("mix", prep(SECVUL, SYNTH) + train(0, "_mix_conv", SECVUL, f"{PLAIN} {DEBIAS} --extra_train {SYNTH} --extra_pairs 8000"),
       run=run_name(0, "_mix_conv"), note="SecVulEval + 8k synthetic pairs mixed (never run)")

# LLM (use its own session, e.g. -s exp5llm: installing vLLM upgrades torch on that VM). The server is a long-running job;
# stop it with `colabctl kill vllm`. llm_audit takes its arguments after `--`, inputs go up with `colabctl push`.
preset("vllm", [
    "pip install -U --progress-bar off 'vllm>=0.17'",
    "exec python -m vllm.entrypoints.openai.api_server --model ${LLM_MODEL:-Qwen/Qwen3.5-9B} --served-model-name llm "
    "--reasoning-parser qwen3 --max-model-len ${LLM_MAX_LEN:-20480} --gpu-memory-utilization 0.92 "
    "--max-num-seqs ${LLM_MAX_SEQS:-32} --dtype bfloat16 --quantization ${LLM_QUANT:-fp8} --port 8000",
], note="vLLM OpenAI server for Qwen3.5-9B on port 8000 (FP8)", service=True)
preset("llm_audit", ["python llm_audit.py run"], note="llm_audit.py run <args after -->, needs the vllm job up",
       takes_args=True)

# OpenVul 4B (Phase 1): OpenVul-Qwen3-4B-SFT-ep3 with symmetric neutral hints (K=3)
WAIT_VLLM = "until curl -sf http://127.0.0.1:8000/v1/models >/dev/null; do echo 'waiting for vllm'; sleep 30; done"
OPENVUL_MODEL = "Leopo1d/OpenVul-Qwen3-4B-SFT-ep3"
preset("vllm_openvul", [
    "pip install -U --progress-bar off 'vllm>=0.17'",
    f"exec python -m vllm.entrypoints.openai.api_server --model {OPENVUL_MODEL} --served-model-name llm "
    "--reasoning-parser qwen3 --max-model-len 16384 --gpu-memory-utilization 0.90 "
    "--max-num-seqs 32 --dtype bfloat16 --port 8000",
], note="vLLM OpenAI server for OpenVul-4B on port 8000 (bfloat16)", service=True)

preset("openvul_smoke", [
    WAIT_VLLM,
    f"python llm_audit.py run --scores {ROOT}/upload/test_scores.jsonl --out {ROOT}/openvul_smoke --arms audit_hint audit --k 3 --hint_style neutral --workers 16 --limit 10 --tokenizer {OPENVUL_MODEL}",
    f"python llm_audit.py score --scores {ROOT}/upload/test_scores.jsonl --out {ROOT}/openvul_smoke",
], note="Smoke test (10 pairs) for OpenVul-4B with symmetric hints K=3", pull=["openvul_smoke"])

preset("openvul_test", [
    WAIT_VLLM,
    f"python llm_audit.py run --scores {ROOT}/upload/test_scores.jsonl --out {ROOT}/openvul_test --arms audit_hint audit plain --k 3 --hint_style neutral --workers 24 --tokenizer {OPENVUL_MODEL}",
    f"python llm_audit.py score --scores {ROOT}/upload/test_scores.jsonl --out {ROOT}/openvul_test",
], note="Full test for OpenVul-4B with symmetric hints K=3 on PrimeVul test pairs", pull=["openvul_test"])

# Plan v2 (Phase 1): OpenVul-Qwen3-4B-GRPO with prefix caching + 50-pair CLEAN smoke gate
OPENVUL_GRPO_MODEL = "Leopo1d/OpenVul-Qwen3-4B-GRPO"
preset("vllm_openvul_grpo", [
    "pip install -U --progress-bar off 'vllm>=0.17'",
    f"exec python -m vllm.entrypoints.openai.api_server --model {OPENVUL_GRPO_MODEL} --served-model-name llm "
    "--reasoning-parser qwen3 --enable-prefix-caching --max-model-len 16384 --gpu-memory-utilization 0.90 "
    "--max-num-seqs 32 --dtype bfloat16 --port 8000",
], note="vLLM OpenAI server for OpenVul-Qwen3-4B-GRPO on port 8000 (bfloat16, prefix-cache)", service=True)

GD1_SANITY_CHECK = (
    "python - << 'PY'\n"
    "import json, sys\n"
    "s = json.load(open('/content/exp5/gd1_sanity/scores/summary.json'))\n"
    "for arm, v in s.items():\n"
    "    m = v.get('modes', {})\n"
    "    tot_m = max(sum(m.values()), 1)\n"
    "    tf = 100.0 * m.get('think_forced', 0) / tot_m\n"
    "    print(f'SANITY {arm}: answer_rate={v[\"answer_rate\"]}% think_forced={tf:.1f}% modes={m} gen_mean={v[\"gen_tokens\"][\"mean\"]}')\n"
    "    if v['answer_rate'] < 90.0 or tf > 25.0:\n"
    "        sys.exit(f'SANITY_GATE_FAIL on {arm}: answer_rate={v[\"answer_rate\"]} think_forced={tf:.1f}%')\n"
    "print('SANITY_GATE_PASS')\n"
    "PY"
)
GD1_SCORES = f"{ROOT}/upload/test_scores.jsonl"
GD1_OUT = f"{ROOT}/gd1_smoke50"
GD1_SUB = f"{ROOT}/upload/smoke50_clean_pairs.json"
GD1_LEAK = f"{ROOT}/upload/leak_audit_openvul_grpo.json"
GD1_TPL = f"{ROOT}/upload/openvul_grpo_plain_templates.json"
GD1_WAIT_VLLM = (
    "for i in $(seq 1 40); do "
    "if curl -sf http://127.0.0.1:8000/v1/models >/dev/null; then break; fi; "
    f"if [ -f {ROOT}/jobs/vllm_openvul_grpo/exit ]; then echo 'vllm_openvul_grpo exited early'; cat {ROOT}/logs/vllm_openvul_grpo.log | tail -n 40; exit 1; fi; "
    "echo 'waiting for vllm_openvul_grpo'; sleep 30; done; "
    "curl -sf http://127.0.0.1:8000/v1/models >/dev/null"
)
preset("gd1_smoke50", [
    GD1_WAIT_VLLM,
    # 2-pair sanity gate (4 functions) testing native plain + 2-stage debate_nms before spending GPU on 50 pairs
    f"python -u llm_audit.py run --scores {GD1_SCORES} --out {ROOT}/gd1_sanity --arms plain --limit 2 --k 3 --nms_radius 3 --n_samples 1 --think_budget 3072 --answer_tokens 768 --workers 8 --tokenizer {OPENVUL_GRPO_MODEL} --plain_template_file {GD1_TPL}",
    f"python -u llm_audit.py run --scores {GD1_SCORES} --out {ROOT}/gd1_sanity --arms debate_nms --limit 2 --k 3 --nms_radius 3 --n_samples 1 --think_budget 2048 --answer_tokens 768 --workers 8 --tokenizer {OPENVUL_GRPO_MODEL}",
    f"python -u llm_audit.py score --scores {GD1_SCORES} --out {ROOT}/gd1_sanity",
    GD1_SANITY_CHECK,
    # Batch 1: plain, plain_hint_nms, plain_rand with n_samples=3
    f"T0=$(date +%s); python -u llm_audit.py run --scores {GD1_SCORES} --out {GD1_OUT} --subset_json {GD1_SUB} --arms plain plain_hint_nms plain_rand --k 3 --nms_radius 3 --n_samples 3 --think_budget 3072 --answer_tokens 768 --workers 16 --tokenizer {OPENVUL_GRPO_MODEL} --plain_template_file {GD1_TPL}; B1_ELAPSED=$(( $(date +%s) - T0 )); echo \"BATCH1_SECS=$B1_ELAPSED\"; N_DEB=1; if [ $B1_ELAPSED -lt 900 ]; then N_DEB=3; fi; echo \"USING_N_DEB=$N_DEB\"; python -u llm_audit.py run --scores {GD1_SCORES} --out {GD1_OUT} --subset_json {GD1_SUB} --arms debate_nms debate_rand debate_none --k 3 --nms_radius 3 --n_samples $N_DEB --think_budget 2048 --answer_tokens 768 --workers 16 --tokenizer {OPENVUL_GRPO_MODEL}",
    f"python -u llm_audit.py score --scores {GD1_SCORES} --out {GD1_OUT}",
    f"python -u pair_protocol.py --primevul {PV} --clean_json {GD1_LEAK} --runs {GD1_OUT}/scores/plain {GD1_OUT}/scores/plain_hint_nms {GD1_OUT}/scores/plain_rand {GD1_OUT}/scores/debate_nms {GD1_OUT}/scores/debate_rand {GD1_OUT}/scores/debate_none --out {GD1_OUT}/pair_protocol.json",
    f"python -u compare_arms.py --primevul {PV} --line none --llm {GD1_OUT} --clean_json {GD1_LEAK} --out {GD1_OUT}/compare_arms.json",
], note="(Deprecated Plan v2) L4 50-pair CLEAN smoke incl. same-model debate_* on OpenVul-GRPO", pull=["gd1_smoke50", "gd1_sanity"])

# Plan v2.1 (Phase 1A): OpenVul-Qwen3-4B-GRPO native format on A100 (--max-num-seqs 48, --workers 32)
GD1A_OUT = f"{ROOT}/gd1_smoke50a"
GD1A_LINE_DIR = f"{ROOT}/upload"
GD1A_FLAGS = (
    f"--scores {GD1_SCORES} --out {GD1A_OUT} --subset_json {GD1_SUB} "
    f"--k 3 --nms_radius 3 --n_samples 3 --think_budget 3072 --answer_tokens 768 "
    f"--workers 24 --tokenizer {OPENVUL_GRPO_MODEL} --plain_template_file {GD1_TPL}"
)
GD1A_GATE_CHECK = (
    "python - << 'PY'\n"
    "import json, sys\n"
    f"s = json.load(open('{GD1A_OUT}/scores/summary.json'))\n"
    "v = s['plain']\n"
    "m = v.get('modes', {})\n"
    "tot_m = max(sum(m.values()), 1)\n"
    "tf = 100.0 * m.get('think_forced', 0) / tot_m\n"
    "print(f'GD1A_PLAIN_GATE: answer_rate={v[\"answer_rate\"]}% think_forced={tf:.1f}% modes={m} gen_mean={v[\"gen_tokens\"][\"mean\"]}')\n"
    "if v['answer_rate'] < 90.0 or tf > 25.0:\n"
    "    sys.exit(f'GD1A_PLAIN_GATE_FAIL: answer_rate={v[\"answer_rate\"]} think_forced={tf:.1f}%')\n"
    "print('GD1A_PLAIN_GATE_PASS')\n"
    "PY"
)
GD1A_ABLATION = (
    "python - << 'PY'\n"
    "import json\n"
    "import numpy as np\n"
    "\n"
    f"out_dir = '{GD1A_OUT}'\n"
    f"ts_rows = {{r['idx']: r for r in (json.loads(l) for l in open('{GD1_SCORES}', encoding='utf-8'))}}\n"
    f"sub = json.load(open('{GD1_SUB}', encoding='utf-8'))\n"
    "pairs = []\n"
    "for a, b in sub['pair_indices']:\n"
    "    ra, rb = ts_rows[a], ts_rows[b]\n"
    "    v_idx, f_idx = (a, b) if ra['target'] == 1 else (b, a)\n"
    "    fl = list(ts_rows[v_idx].get('flaw_lines') or [])\n"
    "    pairs.append((v_idx, f_idx, fl))\n"
    "\n"
    "nms_recs = {r['idx']: r for r in (json.loads(l) for l in open(f'{out_dir}/plain_hint_nms.jsonl', encoding='utf-8'))}\n"
    "hit_flags = []\n"
    "for v_idx, _, fl in pairs:\n"
    "    if not fl:\n"
    "        hit_flags.append(None)\n"
    "    else:\n"
    "        hints = nms_recs[v_idx].get('hint_lines') or []\n"
    "        hit = any(abs((h - 1) - x) <= 2 for h in hints for x in fl)\n"
    "        hit_flags.append(hit)\n"
    "\n"
    "masks = {\n"
    "    'all': np.ones(len(pairs), dtype=bool),\n"
    "    'changed': np.array([bool(fl) for _, _, fl in pairs]),\n"
    "    'add_only': np.array([not bool(fl) for _, _, fl in pairs]),\n"
    "    'hit_hunk2': np.array([h is True for h in hit_flags]),\n"
    "    'miss_changed': np.array([h is False for h in hit_flags]),\n"
    "}\n"
    "\n"
    "def calc_metrics(sv, sf, m):\n"
    "    sv, sf = sv[m], sf[m]\n"
    "    n = int(m.sum())\n"
    "    if n == 0:\n"
    "        return {'n': 0}\n"
    "    fv, ff = sv > 0, sf > 0\n"
    "    pc = float((fv & ~ff).mean() * 100)\n"
    "    pv = float((fv & ff).mean() * 100)\n"
    "    pb = float((~fv & ~ff).mean() * 100)\n"
    "    pr = float((~fv & ff).mean() * 100)\n"
    "    rank = np.where(sv > sf, 1.0, np.where(sv == sf, 0.5, 0.0))\n"
    "    return {\n"
    "        'n': n,\n"
    "        'P-C': round(pc, 2), 'P-V': round(pv, 2), 'P-B': round(pb, 2), 'P-R': round(pr, 2),\n"
    "        'net': round(pc - pr, 2),\n"
    "        'rank_acc': round(float(rank.mean() * 100), 2),\n"
    "        'ties_pct': round(float((sv == sf).mean() * 100), 2),\n"
    "        'flag_rate': round(float(np.concatenate([fv, ff]).mean() * 100), 2),\n"
    "    }\n"
    "\n"
    "arms = ('plain', 'plain_hint_nms', 'plain_rand')\n"
    "res = {'counts': {k: int(v.sum()) for k, v in masks.items()}, 'n1_vs_n3': {}, 'stratified_n3': {}}\n"
    "for arm in arms:\n"
    "    raw = {r['idx']: r for r in (json.loads(l) for l in open(f'{out_dir}/{arm}.jsonl', encoding='utf-8'))}\n"
    "    n3_sc = {r['idx']: r['logit'] for r in (json.loads(l) for l in open(f'{out_dir}/scores/{arm}/primevul_test_scores.jsonl', encoding='utf-8'))}\n"
    "    def s1_score(idx):\n"
    "        rec = raw[idx]\n"
    "        s0 = rec['samples'][0] if isinstance(rec.get('samples'), list) and rec['samples'] else rec\n"
    "        if s0.get('status') == 'ok' and s0.get('parsed'):\n"
    "            return 1.5 if s0['parsed'].get('vulnerable') else -1.5\n"
    "        return 0.0\n"
    "    sv1 = np.array([s1_score(v) for v, _, _ in pairs])\n"
    "    sf1 = np.array([s1_score(f) for _, f, _ in pairs])\n"
    "    sv3 = np.array([n3_sc[v] for v, _, _ in pairs])\n"
    "    sf3 = np.array([n3_sc[f] for _, f, _ in pairs])\n"
    "    res['n1_vs_n3'][arm] = {}\n"
    "    for sname in ('all', 'changed', 'add_only'):\n"
    "        res['n1_vs_n3'][arm][sname] = {\n"
    "            'n1': calc_metrics(sv1, sf1, masks[sname]),\n"
    "            'n3': calc_metrics(sv3, sf3, masks[sname]),\n"
    "        }\n"
    "    res['stratified_n3'][arm] = {sname: calc_metrics(sv3, sf3, masks[sname]) for sname in ('hit_hunk2', 'miss_changed', 'add_only')}\n"
    "\n"
    "with open(f'{out_dir}/ablation_n1_vs_n3.json', 'w', encoding='utf-8') as fh:\n"
    "    json.dump(res, fh, indent=1)\n"
    "print('=== ABLATION N1 vs N3 ===')\n"
    "print(json.dumps(res, indent=1))\n"
    "PY"
)
preset("gd1_smoke50a", [
    GD1_WAIT_VLLM,
    f"python -u llm_audit.py run {GD1A_FLAGS} --arms plain",
    f"python -u llm_audit.py score --scores {GD1_SCORES} --out {GD1A_OUT}",
    GD1A_GATE_CHECK,
    f"python -u llm_audit.py run {GD1A_FLAGS} --arms plain_hint_nms plain_rand",
    f"python -u llm_audit.py score --scores {GD1_SCORES} --out {GD1A_OUT}",
    f"python -u pair_protocol.py --primevul {PV} --clean_json {GD1_LEAK} --runs {GD1A_OUT}/scores/plain {GD1A_OUT}/scores/plain_hint_nms {GD1A_OUT}/scores/plain_rand --out {GD1A_OUT}/pair_protocol.json",
    f"python -u compare_arms.py --primevul {PV} --line {GD1A_LINE_DIR} --llm {GD1A_OUT} --clean_json {GD1_LEAK} --out {GD1A_OUT}/compare_arms.json",
    GD1A_ABLATION,
], note="Plan v2.1 Phase 1A: 50-pair CLEAN smoke (plain/plain_hint_nms/plain_rand, n=3) on A100", pull=["gd1_smoke50a"])

# Plan v3 (Phase 3.0 CPU Audit + Phase 3.1 Tier 1 Frozen Qwen2.5-Coder-7B Probing)
GD3_0_OUT = f"{ROOT}/gd3_0_audit"
preset("gd3_0_audit", [
    f"python -u audit_gd3_cpu.py --primevul {PV} --out {GD3_0_OUT} --manifest {ROOT}/upload/fulltest_manifest.json --test_scores {ROOT}/upload/test_scores.jsonl --tokenizer Qwen/Qwen2.5-Coder-7B-Instruct",
], note="Plan v3 Phase 3.0: PrimeVul train/valid/test pair, length, token & project overlap audit (CPU)", pull=["gd3_0_audit"])

GD3_1_OUT = f"{ROOT}/gd3_1_probe_qwen25_7b"
preset("gd3_1_probe_qwen25_7b", [
    f"python -u probe_llm_t1.py --primevul {PV} --out {GD3_1_OUT} --model Qwen/Qwen2.5-Coder-7B-Instruct --manifest {ROOT}/upload/fulltest_manifest.json --test_scores {ROOT}/upload/test_scores.jsonl --manual40 {ROOT}/upload/manual_labels_test40.json --max_len 2048 --extra_benign 2000 --seed 42 --cache_npz {ROOT}/tmp_emb/qwen25_7b_feats.npz",
    f"python -u pair_protocol.py --primevul {PV} --runs {GD3_1_OUT}/scores/zero_shot_yesno {GD3_1_OUT}/scores/probe_std {GD3_1_OUT}/scores/probe_len_balanced {GD3_1_OUT}/scores/probe_len_orth {GD3_1_OUT}/scores/probe_mixed_benign {GD3_1_OUT}/scores/mlp_len_orth --out {GD3_1_OUT}/pair_protocol_t1.json",
], note="Plan v3 Tier 1: Frozen Qwen2.5-Coder-7B-Instruct probing & 5-gate anti-shortcut audit (L4)", pull=["gd3_1_probe_qwen25_7b"])

GD3_2_PIP = (
    '(python -c "import peft, bitsandbytes, accelerate" 2>/dev/null '
    '|| python -m pip install -q --progress-bar off peft bitsandbytes accelerate) '
    '&& (python -m pip uninstall -y -q torchao >/dev/null 2>&1 || true)'
)
# The head-only control arms take exactly the same data / schedule flags as the LoRA arms and add --head_only, so
# the two runs differ only in whether LoRA is ever updated. Keep the flag strings shared.
GD3_2_SANITY_ARGS = "--train_limit 200 --extra_benign 200 --valid_limit 100 --valid_benign 200 --epochs 1 --eval_every 1.0 --ckpt_every 100 --head_warmup_pairs 64 --lr 2e-5 --head_lr 5e-4 --lora_alpha 16 --matched_frac 0.85 --skip_test --no_resume --max_len 2048"
GD3_2_FULL_ARGS = f"--manifest {ROOT}/upload/fulltest_manifest.json --test_scores {ROOT}/upload/test_scores.jsonl --manual40 {ROOT}/upload/manual_labels_test40.json --taxonomy {ROOT}/upload/taxonomy_test_pairs.jsonl --epochs 2 --eval_every 0.5 --ckpt_every 400 --head_warmup_pairs 400 --lr 2e-5 --head_lr 5e-4 --lora_alpha 16 --max_len 2048 --extra_benign 4347 --matched_frac 0.85 --valid_benign 1000"

GD3_2_SANITY_OUT = f"{ROOT}/gd3_2_lora_sanity"
preset("gd3_2_lora_sanity", [
    GD3_2_PIP,
    f"python -u train_lora_t2.py --primevul {PV} --out {GD3_2_SANITY_OUT} --ckpt_dir {ROOT}/tmp_ckpt/gd3_2_sanity {GD3_2_SANITY_ARGS}",
], note="Plan v3 Tier 2 sanity: 200-pair batched LP-FT Qwen2.5-7B NF4 QLoRA check (~5 min L4)", pull=["gd3_2_lora_sanity"])

GD3_2_HEAD_SANITY_OUT = f"{ROOT}/gd3_2_head_only_sanity"
preset("gd3_2_head_only_sanity", [
    GD3_2_PIP,
    f"python -u train_lora_t2.py --primevul {PV} --out {GD3_2_HEAD_SANITY_OUT} --ckpt_dir {ROOT}/tmp_ckpt/gd3_2_head_only_sanity {GD3_2_SANITY_ARGS} --head_only",
], note="Plan v3 Tier 2 sanity control: same 200 pairs, head only (LoRA never updated)", pull=["gd3_2_head_only_sanity"])

GD3_2_OUT = f"{ROOT}/gd3_2_lora_nohint"
preset("gd3_2_lora_nohint", [
    GD3_2_PIP,
    f"python -u train_lora_t2.py --primevul {PV} --out {GD3_2_OUT} --ckpt_dir {ROOT}/tmp_ckpt/gd3_2_nohint {GD3_2_FULL_ARGS}",
    f"python -u pair_protocol.py --primevul {PV} --runs {GD3_2_OUT}/scores/lora_nohint --out {GD3_2_OUT}/pair_protocol_t2.json",
], note="Plan v3 Tier 2: Paired Anti-Shortcut QLoRA (no hint, L13+L27 attn head, L4)", pull=["gd3_2_lora_nohint"])

GD3_2_HEAD_OUT = f"{ROOT}/gd3_2_head_only"
preset("gd3_2_head_only", [
    GD3_2_PIP,
    f"python -u train_lora_t2.py --primevul {PV} --out {GD3_2_HEAD_OUT} --ckpt_dir {ROOT}/tmp_ckpt/gd3_2_head_only {GD3_2_FULL_ARGS} --head_only",
    f"python -u pair_protocol.py --primevul {PV} --runs {GD3_2_HEAD_OUT}/scores/head_only --out {GD3_2_HEAD_OUT}/pair_protocol_t2.json",
], note="Plan v3 Tier 2 control: frozen backbone + the same attn head / loss / data (what LoRA adds = lora_nohint - this)", pull=["gd3_2_head_only"])

# bf16 + top-16 LoRA (layers 12..27) presets: ~3x faster than NF4 on L4 when VRAM < 21 GB.
# Arms that are compared share GD3_2_BF16_FLAGS and differ only by --head_only and paths.
GD3_2_BF16_FLAGS = "--backbone_dtype bf16 --lora_from_layer 12"
GD3_2_BF16_SPEED_ARGS = "--train_limit 50 --extra_benign 50 --valid_limit 20 --valid_benign 20 --epochs 1 --eval_every 1.0 --ckpt_every 0 --head_warmup_pairs 16 --lr 2e-5 --head_lr 5e-4 --lora_alpha 16 --matched_frac 0.85 --skip_test --no_resume --max_len 2048"

GD3_2_BF16_SPEED_OUT = f"{ROOT}/gd3_2_bf16_speed"
preset("gd3_2_bf16_speed", [
    GD3_2_PIP,
    f"python -u train_lora_t2.py --primevul {PV} --out {GD3_2_BF16_SPEED_OUT} --ckpt_dir {ROOT}/tmp_ckpt/gd3_2_bf16_speed {GD3_2_BF16_SPEED_ARGS} {GD3_2_BF16_FLAGS}",
], note="Chặng 0 speed/VRAM gate: 50-pair bf16 + layers 12..27 LoRA (target >=1300 tok/s, peak VRAM <21 GB on L4)", pull=["gd3_2_bf16_speed"])

GD3_2_HEAD_BF16_SANITY_OUT = f"{ROOT}/gd3_2_head_only_bf16_sanity"
preset("gd3_2_head_only_bf16_sanity", [
    GD3_2_PIP,
    f"python -u train_lora_t2.py --primevul {PV} --out {GD3_2_HEAD_BF16_SANITY_OUT} --ckpt_dir {ROOT}/tmp_ckpt/gd3_2_head_only_bf16_sanity {GD3_2_SANITY_ARGS} {GD3_2_BF16_FLAGS} --head_only",
], note="Chặng 0 sanity control: 200 pairs, bf16 frozen backbone, verifies sum|lora_B|=0 on GPU", pull=["gd3_2_head_only_bf16_sanity"])

GD3_2_BF16_OUT = f"{ROOT}/gd3_2_lora_nohint_bf16"
preset("gd3_2_lora_nohint_bf16", [
    GD3_2_PIP,
    f"python -u train_lora_t2.py --primevul {PV} --out {GD3_2_BF16_OUT} --ckpt_dir {ROOT}/tmp_ckpt/gd3_2_nohint_bf16 {GD3_2_FULL_ARGS} {GD3_2_BF16_FLAGS}",
    f"python -u pair_protocol.py --primevul {PV} --runs {GD3_2_BF16_OUT}/scores/lora_nohint --out {GD3_2_BF16_OUT}/pair_protocol_t2.json",
], note="Plan v3 Tier 2 (bf16, layers 12..27 LoRA): Paired Anti-Shortcut LoRA (~8 CU on L4)", pull=["gd3_2_lora_nohint_bf16"])

GD3_2_HEAD_BF16_OUT = f"{ROOT}/gd3_2_head_only_bf16"
preset("gd3_2_head_only_bf16", [
    GD3_2_PIP,
    f"python -u train_lora_t2.py --primevul {PV} --out {GD3_2_HEAD_BF16_OUT} --ckpt_dir {ROOT}/tmp_ckpt/gd3_2_head_only_bf16 {GD3_2_FULL_ARGS} {GD3_2_BF16_FLAGS} --head_only",
    f"python -u pair_protocol.py --primevul {PV} --runs {GD3_2_HEAD_BF16_OUT}/scores/head_only --out {GD3_2_HEAD_BF16_OUT}/pair_protocol_t2.json",
], note="Plan v3 Tier 2 control (bf16): frozen backbone + same attn head / loss / data (~3.5 CU on L4)", pull=["gd3_2_head_only_bf16"])

# Chặng B: Multi-Head Attn (K=4) + 2-layer GELU MLP head + 148 post-cutoff eval
GD3_2_MHA_FLAGS = f"--backbone_dtype bf16 --lora_from_layer 12 --head_arch mha_mlp --extra_pair_eval {ROOT}/upload/post_cutoff_148_pairs.jsonl"

GD3_2_MHA_SPEED_OUT = f"{ROOT}/gd3_2_mha_bf16_speed"
preset("gd3_2_mha_bf16_speed", [
    GD3_2_PIP,
    f"python -u train_lora_t2.py --primevul {PV} --out {GD3_2_MHA_SPEED_OUT} --ckpt_dir {ROOT}/tmp_ckpt/gd3_2_mha_bf16_speed {GD3_2_BF16_SPEED_ARGS} --backbone_dtype bf16 --lora_from_layer 12 --head_arch mha_mlp",
], note="Chặng B speed/VRAM gate: 50-pair bf16 + layers 12..27 LoRA + mha_mlp head", pull=["gd3_2_mha_bf16_speed"])

GD3_2_HEAD_MHA_OUT = f"{ROOT}/gd3_2_head_only_mha_bf16"
preset("gd3_2_head_only_mha_bf16", [
    GD3_2_PIP,
    f"python -u train_lora_t2.py --primevul {PV} --out {GD3_2_HEAD_MHA_OUT} --ckpt_dir {ROOT}/tmp_ckpt/gd3_2_head_only_mha_bf16 {GD3_2_FULL_ARGS} {GD3_2_MHA_FLAGS} --head_only",
    f"python -u pair_protocol.py --primevul {PV} --runs {GD3_2_HEAD_MHA_OUT}/scores/head_only --out {GD3_2_HEAD_MHA_OUT}/pair_protocol_t2.json",
], note="Chặng B frozen 7B + mha_mlp head + 148 post-cutoff eval (~3.5-4 CU on L4)", pull=["gd3_2_head_only_mha_bf16"])

GD3_2_LORA_MHA_OUT = f"{ROOT}/gd3_2_lora_nohint_mha_bf16"
preset("gd3_2_lora_nohint_mha_bf16", [
    GD3_2_PIP,
    f"python -u train_lora_t2.py --primevul {PV} --out {GD3_2_LORA_MHA_OUT} --ckpt_dir {ROOT}/tmp_ckpt/gd3_2_lora_nohint_mha_bf16 {GD3_2_FULL_ARGS} {GD3_2_MHA_FLAGS}",
    f"python -u pair_protocol.py --primevul {PV} --runs {GD3_2_LORA_MHA_OUT}/scores/lora_nohint --out {GD3_2_LORA_MHA_OUT}/pair_protocol_t2.json",
], note="Chặng B LoRA (layers 12..27, bf16) + mha_mlp head + 148 post-cutoff eval (~8 CU on L4)", pull=["gd3_2_lora_nohint_mha_bf16"])

# Phase 2: SiameseResidualMHAHead + zero-dropout twin invariance + layers 12..27 bf16 LoRA + Task 2 line occlusion
GD3_2_SIAMESE_FULL_ARGS = GD3_2_FULL_ARGS.replace("--matched_frac 0.85", "--matched_frac 0.98")
GD3_2_SIAMESE_FLAGS = (
    f"--backbone_dtype bf16 --lora_from_layer 12 --head_arch siamese_res_mha --lora_dropout 0.0 "
    f"--extra_pair_eval {ROOT}/upload/post_cutoff_148_pairs.jsonl"
)

GD3_2_SIAMESE_SPEED_OUT = f"{ROOT}/gd3_2_siamese_bf16_speed"
preset("gd3_2_siamese_bf16_speed", [
    GD3_2_PIP,
    f"python -u train_lora_t2.py --primevul {PV} --out {GD3_2_SIAMESE_SPEED_OUT} --ckpt_dir {ROOT}/tmp_ckpt/gd3_2_siamese_bf16_speed {GD3_2_BF16_SPEED_ARGS} --backbone_dtype bf16 --lora_from_layer 12 --head_arch siamese_res_mha --lora_dropout 0.0",
    f"python -u eval_qwen_line_occlusion.py --ckpt {ROOT}/tmp_ckpt/gd3_2_siamese_bf16_speed/ckpt_best --primevul {PV} --test_scores {ROOT}/upload/test_scores.jsonl --out {GD3_2_SIAMESE_SPEED_OUT} --max_len 2048 --limit 10",
], note="Phase 2 speed/VRAM + Task 2 gate: 50-pair siamese_res_mha LoRA + 10-func line occlusion", pull=["gd3_2_siamese_bf16_speed"])

GD3_2_HEAD_SIAMESE_OUT = f"{ROOT}/gd3_2_head_only_siamese_bf16"
preset("gd3_2_head_only_siamese_bf16", [
    GD3_2_PIP,
    f"python -u train_lora_t2.py --primevul {PV} --out {GD3_2_HEAD_SIAMESE_OUT} --ckpt_dir {ROOT}/tmp_ckpt/gd3_2_head_only_siamese_bf16 {GD3_2_SIAMESE_FULL_ARGS} {GD3_2_SIAMESE_FLAGS} --head_only",
    f"python -u pair_protocol.py --primevul {PV} --runs {GD3_2_HEAD_SIAMESE_OUT}/scores/head_only --out {GD3_2_HEAD_SIAMESE_OUT}/pair_protocol_t2.json",
], note="Phase 2 symmetric head-only control for siamese_res_mha (bf16)", pull=["gd3_2_head_only_siamese_bf16"])

GD3_2_LORA_SIAMESE_OUT = f"{ROOT}/gd3_2_lora_siamese_bf16"
preset("gd3_2_lora_siamese_bf16", [
    GD3_2_PIP,
    f"python -u train_lora_t2.py --primevul {PV} --out {GD3_2_LORA_SIAMESE_OUT} --ckpt_dir {ROOT}/tmp_ckpt/gd3_2_lora_siamese_bf16 {GD3_2_SIAMESE_FULL_ARGS} {GD3_2_SIAMESE_FLAGS}",
    f"python -u pair_protocol.py --primevul {PV} --runs {GD3_2_LORA_SIAMESE_OUT}/scores/lora_nohint --out {GD3_2_LORA_SIAMESE_OUT}/pair_protocol_t2.json",
    f"python -u eval_qwen_line_occlusion.py --ckpt {ROOT}/tmp_ckpt/gd3_2_lora_siamese_bf16/ckpt_best --primevul {PV} --test_scores {ROOT}/upload/test_scores.jsonl --out {GD3_2_LORA_SIAMESE_OUT} --max_len 2048",
], note="Phase 2 full LoRA (siamese_res_mha, layers 12..27, bf16) + 148 CVE + Task 2 line occlusion", pull=["gd3_2_lora_siamese_bf16"])


# phase 2: cross-function context (build_context.py) on PrimeVul pairs. Arms: audit (no context), audit_ctx (real),
# audit_ctxfake (control). Inputs go up first: colabctl push inputs/ctx_<split>_pairs.jsonl /content/exp5/upload/...
# llm_ctx_valid is the check run (60 valid pairs); llm_ctx_test is the one pre-registered test run.
WAIT_VLLM = "until curl -sf http://127.0.0.1:8000/v1/models >/dev/null; do echo 'waiting for vllm'; sleep 30; done"
CTX_ARMS = "--arms audit audit_ctx audit_ctxfake --workers 24 --max_model_len 20480"
for split, extra in (("valid", " --limit 60"), ("test", "")):
    src, out = f"{ROOT}/upload/ctx_{split}_pairs.jsonl", f"{ROOT}/llm_ctx_{split}"
    preset(f"llm_ctx_{split}", [WAIT_VLLM, f"python llm_audit.py run --scores {src} --out {out} {CTX_ARMS}{extra}",
                                f"python llm_audit.py score --scores {src} --out {out}"],
           note=f"context arms on PrimeVul {split} pairs{extra} (needs the vllm job)", pull=[f"llm_ctx_{split}"])

# checks for colabctl itself (no GPU work): two short jobs, the second queued behind the first, each writing a file.
# `mirror selftest` must follow both, pull work/selftest, then report the VM idle; `watch` must report each exit.
# Roadmap step B1 (thu_nghiem/5h_do_tren_cap_va_moi): existing models on the 148 new-patch pairs, inference only.
# Push first (see 5h/PIPELINE.md): upload/post_cutoff_148_pairs.jsonl, upload/pv1_ckpt_best.pt (ModernBERT pv1) and, for
# the probe, upload/fulltest_manifest.json + upload/test_scores.jsonl + upload/manual_labels_test40.json.
B1_PAIRS = f"{ROOT}/upload/post_cutoff_148_pairs.jsonl"
B1_MB_CKPT = f"{ROOT}/upload/pv1_ckpt_best.pt"
B1_MB = f"--ckpt {B1_MB_CKPT} --model {MODERNBERT} --max_len 2048"
B1_PV = f'if [ -f {PV}/primevul_train_paired.jsonl ]; then echo "data ok: {PV}"; else python -c "import eval_primevul as e; e.primevul_rows(\'{PV}\', limit=1)"; fi'
B1_PROBE = (
    f"python -u probe_llm_t1.py --primevul {PV} --model Qwen/Qwen2.5-Coder-7B-Instruct --max_len 2048 --extra_benign 2000 "
    f"--seed 42 --extra_pair_eval {B1_PAIRS}"
)

preset("b1_smoke", [
    B1_PV,
    f"python -u score_extra_pairs_lines.py {B1_MB} --pairs {B1_PAIRS} --out {ROOT}/smoke_b1/modernbert --limit 20",
    f"{B1_PROBE} --out {ROOT}/smoke_b1/probe --smoke_pairs 40 --cache_npz {ROOT}/tmp_emb/b1_smoke_feats.npz",
], note="B1 smoke: ModernBERT on 20 new pairs + Qwen-7B probe on 40 pairs per split (L4, a few minutes after the model download)",
    pull=["smoke_b1"])   # "smoke*" dirs are pulled to colab/work/smoke/, not into results

B1_MB_OUT = f"{ROOT}/b1_modernbert_pv1"
preset("b1_modernbert_pv1", [
    B1_PV,
    f"python -u score_extra_pairs_lines.py {B1_MB} --pairs {B1_PAIRS} --out {B1_MB_OUT}",
    # same checkpoint on the 564 PrimeVul pairs: compared on CPU with 5a's eval_pv1_best to prove it is the 5a model
    f"python -u score_pairs_lines.py {B1_MB} --primevul {PV} --out {B1_MB_OUT}/primevul_pair_lines.jsonl",
], note="B1: ModernBERT pv1 (5a) on the 148 new-patch pairs + checkpoint identity check (L4, about 10 min)",
    pull=["b1_modernbert_pv1"])

B1_PROBE_OUT = f"{ROOT}/b1_probe_qwen25_7b"
preset("b1_probe_qwen25_7b", [
    B1_PV,
    f"{B1_PROBE} --out {B1_PROBE_OUT} --manifest {ROOT}/upload/fulltest_manifest.json --test_scores {ROOT}/upload/test_scores.jsonl "
    f"--manual40 {ROOT}/upload/manual_labels_test40.json --cache_npz {ROOT}/tmp_emb/b1_qwen25_7b_feats.npz",
], note="B1: 5e probes refit exactly as gd3_1 (same args, seed 42), then scored on the 148 new-patch pairs (L4, about 3.3 CU)",
    pull=["b1_probe_qwen25_7b"])

# Roadmap step B3 (thu_nghiem/5i_khu_thanh_phan_ham): Fisher arms on the frozen features cached by b1_probe_qwen25_7b.
# CPU VM: no LLM is loaded (--cache_readonly stops the job if a cache is missing).  Push first (see 5i/PIPELINE.md):
# tmp_emb/b1_qwen25_7b_feats.npz, tmp_emb/b1_qwen25_7b_feats_extra.npz and the upload/ files of the B1 probe.
H5_FLAGS = f"--cache_npz {ROOT}/tmp_emb/b1_qwen25_7b_feats.npz --fisher --no_lr_sweep --cache_readonly"
preset("h5_smoke", [
    B1_PV,
    f"{B1_PROBE} --out {ROOT}/smoke_h5/fisher --smoke_pairs 200 {H5_FLAGS}",
], note="B3 smoke: Fisher arms on 200 pairs per split from the cached features (CPU, a few minutes)",
    pull=["smoke_h5"])   # "smoke*" dirs are pulled to colab/work/smoke/, not into results

H5_OUT = f"{ROOT}/h5_fisher_qwen25_7b"
preset("h5_fisher_qwen25_7b", [
    B1_PV,
    f"{B1_PROBE} --out {H5_OUT} --manifest {ROOT}/upload/fulltest_manifest.json --test_scores {ROOT}/upload/test_scores.jsonl "
    f"--manual40 {ROOT}/upload/manual_labels_test40.json {H5_FLAGS}",
], note="B3: Fisher arms (fisher_len_orth pre-set, fisher_std reference) on the B1 features, same splits as b1_probe (CPU)",
    pull=["h5_fisher_qwen25_7b"])

# Roadmap step D1 (thu_nghiem/5k_kiem_tai_cho_tran): local-window ModernBERT ceiling verification + valid 5a anchor scoring.
# Push before running: upload/pv1_ckpt_best.pt and data/d1_windows.tar.gz -> upload/d1_windows.tar.gz
D1_DATA = f"{ROOT}/d1_data"
D1_TAR = f"{ROOT}/upload/d1_windows.tar.gz"
D1_VALID_5A = f"{D1_DATA}/primevul_valid_pair_lines.jsonl"
D1_UNPACK = f'if [ -f {D1_DATA}/w31/test_pairs.jsonl ]; then echo "d1_data ok"; else mkdir -p {D1_DATA} && tar -xzf {D1_TAR} -C {D1_DATA}; fi'
D1_SCORE_VALID_5A = (
    f'if [ -f {D1_VALID_5A} ]; then echo "valid_5a ok"; '
    f'else python -u score_pairs_lines.py {B1_MB} --primevul {PV} --split valid '
    f'--out {D1_VALID_5A} --summary_out {ROOT}/d1_valid_5a_lines/valid_5a_summary.json; fi'
)

preset("d1_valid_5a", [
    B1_PV,
    f"mkdir -p {D1_DATA}",
    D1_SCORE_VALID_5A,
], note="D1: score 5a eval_pv1_best on 1,124 valid functions for max-bg & D2 prep (L4)",
    pull=["d1_valid_5a_lines"])

preset("d1_smoke", [
    D1_UNPACK,
    f"python -u train_d1_local.py --mode smoke --data {D1_DATA} --w 21 --limit_pairs 200 --epochs 1 --bf16 --seed 0 "
    f"--out {ROOT}/smoke_d1 --ckpt_dir {ROOT}/tmp_ckpt/smoke_d1",
], note="D1 smoke: 200 train pairs, 1 epoch, W=21 bf16 throughput & CU extrapolation (L4)",
    pull=["smoke_d1"])

D1_S0_STEPS = [B1_PV, D1_UNPACK, D1_SCORE_VALID_5A]
for _w in (15, 21, 31):
    _out = f"{ROOT}/d1_w{_w}_modernbert_s0"
    _ckpt = f"{ROOT}/tmp_ckpt/d1_w{_w}_s0"
    D1_S0_STEPS.append(
        f'if [ -f {_out}/valid_scores.json ] && [ -f {_ckpt}/ckpt_best.pt ]; then echo "done d1 w={_w} s0"; '
        f'else python -u train_d1_local.py --mode train_valid --data {D1_DATA} --w {_w} --epochs 3 --bf16 --seed 0 '
        f'--valid_5a {D1_VALID_5A} --primevul {PV} --out {_out} --ckpt_dir {_ckpt}; fi'
    )
D1_S0_STEPS.append(
    f"python -u train_d1_local.py --mode select_and_eval_test --data {D1_DATA} --bf16 "
    f"--valid_runs {ROOT}/d1_w15_modernbert_s0 {ROOT}/d1_w21_modernbert_s0 {ROOT}/d1_w31_modernbert_s0 "
    f"--ckpt_dirs {ROOT}/tmp_ckpt/d1_w15_s0 {ROOT}/tmp_ckpt/d1_w21_s0 {ROOT}/tmp_ckpt/d1_w31_s0 "
    f"--out {ROOT}/d1_s0_select"
)
preset("d1_s0", D1_S0_STEPS,
       note="D1 s0: train W in {15,21,31}, select W on valid (stop H7 if fails controls), eval test once (L4)",
       pull=["d1_valid_5a_lines", "d1_w15_modernbert_s0", "d1_w21_modernbert_s0", "d1_w31_modernbert_s0", "d1_s0_select"])

preset("d1_s1", [
    B1_PV,
    D1_UNPACK,
    D1_SCORE_VALID_5A,
    f"python -u train_d1_local.py --mode eval_s1 --data {D1_DATA} --epochs 3 --bf16 --seed 1 "
    f"--valid_5a {D1_VALID_5A} --primevul {PV} --out {ROOT}/d1_s1_eval --ckpt_dir {ROOT}/tmp_ckpt/d1_s1 "
    f"--s0_dir {ROOT}/d1_s0_select",
], note="D1 s1: second seed replication on s0's selected W (optional extra -- --w W, only if s0 passes all gates)",
    takes_args=True, pull=["d1_s1_eval"])

# Roadmap step E0 (thu_nghiem/5l_cong_cu_tinh_phu): Cppcheck + Semgrep OSS on the 90 post-cutoff whole files and the
# 564 PrimeVul test pairs.  CPU VM (`-s exp5cpu new --gpu none`).  Push first: data/e0_inputs.tar.gz ->
# upload/e0_inputs.tar.gz (built by build_e0_inputs.py).  Tools pinned in 5l/README.md.
E0_DIR = f"{ROOT}/e0_inputs"
E0_RULES_SHA = "8eb1ac1eaf0926a8b0434a68552f74edcda40db4"
E0_RULES = f"{ROOT}/semgrep-rules-{E0_RULES_SHA}/c/lang"
E0_SETUP = [
    f'if [ -f {E0_DIR}/manifest.jsonl ]; then echo "e0 inputs ok"; else mkdir -p {E0_DIR} && tar -xzf {ROOT}/upload/e0_inputs.tar.gz -C {E0_DIR}; fi',
    "if command -v cppcheck >/dev/null; then echo 'cppcheck ok'; else apt-get -qq update && apt-get -qq install -y cppcheck >/dev/null; fi",
    # the VM's python has no ensurepip (no venv): semgrep goes into the system site-packages of this throwaway CPU VM
    "if command -v semgrep >/dev/null; then echo 'semgrep ok'; else python -m pip install -q --progress-bar off semgrep; fi",
    "semgrep --version",
    "cppcheck --version",
    f'if [ -d {E0_RULES} ]; then echo "rules ok"; else curl -sL https://github.com/semgrep/semgrep-rules/archive/{E0_RULES_SHA}.tar.gz '
    f'| tar -xz -C {ROOT}; fi',
    f"ls {E0_RULES}",
]
E0_RUN = f"python -u run_e0_tools.py --inputs {E0_DIR} --rules {E0_RULES} --semgrep semgrep"
preset("e0_smoke", E0_SETUP + [f"{E0_RUN} --out {ROOT}/smoke_e0 --limit 5"],
       note="E0 smoke: tools on 5 pairs per group (CPU VM, a few minutes incl. installs)", pull=["smoke_e0"])
preset("e0_tools", E0_SETUP + [f"{E0_RUN} --out {ROOT}/e0_tools"],
       note="E0: Cppcheck + Semgrep OSS on 90 post-cutoff whole files + 564 PrimeVul pairs (CPU VM, < 1 h)",
       pull=["e0_tools"])

# Roadmap step E1 (thu_nghiem/5m_qwen38_27b_khong_huan_luyen): Qwen3.8-27B INT4 zero-shot YES/NO log-odds per function.
# L4 VM in its own session (`-s exp5llm new --gpu L4`: vLLM upgrades torch).  Push first: data/e1_inputs/functions.jsonl
# -> upload/e1_functions.jsonl (built by build_e1_inputs.py).  Design pinned in 5m/README.md.
E1_FUNCS = f"{ROOT}/upload/e1_functions.jsonl"
E1_SETUP = ["pip install -U -q --progress-bar off 'vllm>=0.28'",
            "python -c 'import vllm, torch; print(\"vllm\", vllm.__version__, \"torch\", torch.__version__)'"]
E1_RUN = f"python -u run_e1_qwen.py --functions {E1_FUNCS}"
preset("e1_smoke", E1_SETUP + [f"{E1_RUN} --out_prefix {ROOT}/smoke_e1/ --branches direct cot --smoke_pairs 10"],
       note="E1 smoke: 10 main148 pairs (20 functions), both branches; technical gate only (L4)", pull=["smoke_e1"])
# smoke (11/12): cot costs ~1.5 CU per 100 functions on L4, so cot runs on main148 only (fallback pinned in 5m/README)
preset("e1_main", E1_SETUP + [f"{E1_RUN} --out_prefix {ROOT}/e1_ --branches direct cot --cot_sets main148"],
       note="E1: direct on 586 functions, cot (seed 0) on main148's 296; L4 ~5 CU; resumable; extra args after --",
       takes_args=True, pull=["e1_direct_s0", "e1_cot_s0"])

# E1 replication (5m README "Bước lặp lại"): cot seed 1 on main148, then cot seed 0 on ext appended to e1_cot_s0
# (resume skips the main148 functions already there).  Push first: upload/e1_functions.jsonl and the local
# e1_cot_s0/{function_scores,thinking}.jsonl -> /content/exp5/e1_cot_s0/.
preset("e1_rep", E1_SETUP + [
    f"mkdir -p {ROOT}/e1_cot_s0",
    f"if [ -f {ROOT}/e1_cot_s0/function_scores.jsonl ]; then echo 'cot_s0 present'; else "
    f"cp {ROOT}/upload/e1_cot_s0_function_scores.jsonl {ROOT}/e1_cot_s0/function_scores.jsonl && "
    f"cp {ROOT}/upload/e1_cot_s0_thinking.jsonl {ROOT}/e1_cot_s0/thinking.jsonl; fi",
    f"wc -l {ROOT}/e1_cot_s0/function_scores.jsonl {ROOT}/e1_cot_s0/thinking.jsonl",
    f"{E1_RUN} --out_prefix {ROOT}/e1_ --branches cot --cot_sets main148 --seed 1",
    f"{E1_RUN} --out_prefix {ROOT}/e1_ --branches cot --cot_sets main148 ext --seed 0",
], note="E1 replication: cot seed 1 (main148), then cot seed 0 on ext (L4, ~8.6 CU, resumable)",
    pull=["e1_cot_s1", "e1_cot_s0"])

# Roadmap step E3 (thu_nghiem/5n_so_cap_canh_nhau): side-by-side "A or B is vulnerable" with Qwen3.8-27B INT4 (L4).
# Push first: data/e3_inputs/prompts.jsonl -> upload/e3_prompts.jsonl (built by build_e3_inputs.py).
E3_RUN = f"python -u run_e3_pairs.py --prompts {ROOT}/upload/e3_prompts.jsonl"
preset("e3_smoke", E1_SETUP + [f"{E3_RUN} --out_prefix {ROOT}/smoke_e3/ --branches direct cot --smoke_pairs 10"],
       note="E3 smoke: 10 e7_post pairs, both branches; technical gate only (L4)", pull=["smoke_e3"])
preset("e3_main", E1_SETUP + [f"{E3_RUN} --out_prefix {ROOT}/e3_ --branches direct cot"],
       note="E3: direct 470 prompts (both orders) + cot 190 prompts (one balanced order), L4 ~5.5 CU; extra args after --",
       takes_args=True, pull=["e3_direct_s0", "e3_cot_s0"])

# Roadmap step E4 (thu_nghiem/5o_sua_thu_roi_so): repair one function, then compare it with its repair (L4).
# Push first: data/e4_inputs/functions.jsonl -> upload/e4_functions.jsonl (built by build_e4_inputs.py).
E4_RUN = f"python -u run_e4_repair.py --functions {ROOT}/upload/e4_functions.jsonl --out {ROOT}/e4_repair_s0"
preset("e4_pilot", E1_SETUP + [f"{E4_RUN} --pilot_only"],
       note="E4 pilot: the 45 e7_post pairs of main148 (90 functions), kept in the full run (L4)", pull=["e4_repair_s0"])
# full run after a released VM: the pilot results come back from upload/ first, so the script skips those 90 functions
E4_RESUME = [f"mkdir -p {ROOT}/e4_repair_s0",
             f"if [ -f {ROOT}/e4_repair_s0/scores.jsonl ]; then echo 'e4 results present'; else "
             f"cp {ROOT}/upload/e4_scores.jsonl {ROOT}/e4_repair_s0/scores.jsonl && cp {ROOT}/upload/e4_repairs.jsonl {ROOT}/e4_repair_s0/repairs.jsonl; fi",
             f"wc -l {ROOT}/e4_repair_s0/scores.jsonl {ROOT}/e4_repair_s0/repairs.jsonl"]
preset("e4_main", E1_SETUP + E4_RESUME + [E4_RUN],
       note="E4: all 190 e7_post pairs (380 functions), resumes after the pilot (L4, cap 6 CU)", pull=["e4_repair_s0"])

# Roadmap step E5 (thu_nghiem/5p_doi_ten_dinh_danh): E3's direct prompt on renamed code, three levels (L4).
# Push first: data/e5_inputs/prompts.jsonl -> upload/e5_prompts.jsonl (built by build_e5_inputs.py).  The smoke run is
# named e5_smoke_direct_s0 so its technical check is kept in 5p/results.
E5_RUN = f"python -u run_e3_pairs.py --prompts {ROOT}/upload/e5_prompts.jsonl --branches direct"
preset("e5_smoke", E1_SETUP + [f"{E5_RUN} --out_prefix {ROOT}/e5_smoke_ --smoke_pairs 10"],
       note="E5 smoke: 10 e7_post pairs x 3 levels x 2 orders = 60 prompts; technical gate only (L4)",
       pull=["e5_smoke_direct_s0"])
preset("e5_main", E1_SETUP + [f"{E5_RUN} --out_prefix {ROOT}/e5_"],
       note="E5: 1140 prompts (3 levels x 190 pairs x 2 orders), L4, cap 3 CU; extra args after --",
       takes_args=True, pull=["e5_direct_s0"])

TICK = "for i in $(seq 1 {n}); do echo \"{job} tick $i\"; sleep 15; done"
preset("selftest", [f"mkdir -p {ROOT}/selftest", TICK.format(n=8, job="selftest"),
                    f"date -u > {ROOT}/selftest/a.txt"], note="colabctl check: 2 min job", pull=["selftest"])
preset("selftest_after", [f"while [ ! -f {ROOT}/jobs/selftest/exit ]; do sleep 10; done", TICK.format(n=8, job="selftest_after"),
                          f"date -u > {ROOT}/selftest/b.txt"], note="colabctl check: 2 min job queued behind selftest",
       pull=["selftest"])
