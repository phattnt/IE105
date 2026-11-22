# Plan v3 Tier 2 — Paired Anti-Shortcut LoRA Report

- **Model:** `Qwen/Qwen2.5-Coder-7B-Instruct` (bf16 (no quantization) LoRA `r=16`, `alpha=16`, LoRA on layers `12..27`, head=`siamese_res_mha`, layers `13+27`, `max_len=2048`)
- **Telemetry:** trainable params `24708490`, peak VRAM `18.36 GB`, train time `7247.7s`, OOM fallbacks `0`, LoRA `sum|B|` `4476` (0 = backbone identical to the base model)
- **Clean Splits & Anti-Shortcut Sampling:** train `4347` pairs (`cf>cv=3574`, `cv>cf=637`), extra benign `4347` (`matched=4260`, `random=87`, median chars pair=`2136.0` vs benign=`2071.0`), valid `562` pairs + `1000` benign
- **Pair Separation:** `d_effect=0.0389`, `corr(sv, sf)=0.9857`, `mean_diff=0.0384`, `sd_pooled=0.9875`
- **Pre-Registered Gate Verdict:** **`PARTIAL_BELOW_TARGET`** (`{"net_med_ge_14": false, "patch_removes_ge_58": false, "unseen_projects_ge_65": false, "fulltest_debias_roc_ge_065": false, "fulltest_abs_spearman_lt_025": true}`)

## 1. Training & Validation Curve

| Epoch | Pairs Done | Train Loss | Valid Bal Rank | Valid `PatchRemoves` | Valid Debias ROC | Valid Net@med | Composite |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.50 | 2174 | 2.3017 | 52.9% | 50.0% (n=67) | 0.6167 | +0.2% | 0.5729 |
| 1.00 | 4347 | 2.2590 | 62.8% | 61.2% (n=67) | 0.6069 | +0.7% | 0.6172 |
| 1.50 | 6521 | 2.0082 | 60.2% | 58.2% (n=67) | 0.5989 | +2.3% | 0.6007 |
| 2.00 | 8694 | 2.0132 | 61.1% | 58.2% (n=67) | 0.6083 | +3.2% | 0.6098 |

## 2. 5-Gate Anti-Shortcut Pair Matrix (`primevul_test_paired`)

| Method | Net@t0 / Net@med | All Rank / Debias / Ties | Bal Rank | LenMatched5% | **PatchRemoves Rank** | Seen / Unseen | Changed / AddOnly | Spearman |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `lora_nohint` | +0.0% / +1.1% | 61.2% / 62.4% / 17.0% | 57.7% | 58.2% | **53.1%** | 61.6% / 59.3% | 59.2% / 64.5% | -0.075 |

## 3. Full PrimeVul Test (25,911 Functions Weighted Estimate)

| Method | ROC-AUC | **Debiased ROC-AUC** | **Strat20 ROC** | AUPRC | **VD-S (FNR @ 0.5% FPR)** | Recall @ 0.5% FPR | Actual FPR | Spearman(log chars) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `lora_nohint` | 0.6700 | **0.6416** | **0.6454** | 0.0809 | **95.11%** | 4.89% | 0.494% | +0.149 |

## 4. Local vs Outside Stratification (`manual40` & `patch_taxonomy`)

| Subset | n | Rank Acc | Debias Rank | Net@med |
|---|---:|---:|---:|---:|
| `manual40_local` | 15 | 60.0% | 60.0% | +6.7% |
| `manual40_outside` | 14 | 57.1% | 50.0% | +0.0% |
| `manual40_not_a_to_b` | 11 | 59.1% | 59.1% | +9.1% |
| `tax_local_ab` | 58 | 51.7% | 51.7% | +3.5% |
| `tax_out_ab` | 296 | 64.5% | 66.2% | +1.7% |
| `tax_not_a_to_b` | 210 | 59.0% | 61.0% | +1.9% |

## 5. Post-Cutoff Generalization (148 Pairs, 2024-11..2026-11)

| Subset | n | Net@t0 / Net@med | Rank / Debias / Ties | `d_effect` | `corr(sv, sf)` | Spearman |
|---|---:|---:|---:|---:|---:|---:|
| `all_148` | 148 | +0.0% / +1.4% | 55.7% / 55.7% / 11.5% | +0.043 | +0.987 | -0.061 |
| `all_post_90` | 90 | +0.0% / +2.2% | 56.7% / 56.7% / 11.1% | +0.045 | +0.988 | -0.046 |
| `e5_pre` | 45 | +0.0% / +8.9% | 51.1% / 44.4% / 13.3% | +0.040 | +0.987 | -0.256 |
| `e5_post` | 45 | +0.0% / +0.0% | 52.2% / 52.2% / 6.7% | +0.041 | +0.984 | -0.329 |
| `e7_pre` | 13 | +0.0% / +7.7% | 65.4% / 73.1% / 7.7% | +0.044 | +0.979 | +0.004 |
| `e7_post` | 45 | +0.0% / +2.2% | 61.1% / 61.1% / 15.6% | +0.055 | +0.989 | +0.022 |
| `patch_removes_code` | 15 | +0.0% / +6.7% | 40.0% / 60.0% / 13.3% | -0.006 | +0.995 | -0.243 |
