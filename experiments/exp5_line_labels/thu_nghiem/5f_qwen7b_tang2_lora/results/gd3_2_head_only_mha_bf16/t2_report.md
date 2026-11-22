# Plan v3 Tier 2 — Head-Only Control Report (frozen backbone, LoRA never updated)

- **Model:** `Qwen/Qwen2.5-Coder-7B-Instruct` (bf16 (no quantization) frozen backbone, head=`mha_mlp`, head-only control, layers `13+27`, `max_len=2048`)
- **Telemetry:** trainable params `1618313`, peak VRAM `15.95 GB`, train time `12206.3s`, OOM fallbacks `0`, LoRA `sum|B|` `0` (0 = backbone identical to the base model)
- **Clean Splits & Anti-Shortcut Sampling:** train `4347` pairs (`cf>cv=3574`, `cv>cf=637`), extra benign `4347` (`matched=3695`, `random=652`, median chars pair=`2136.0` vs benign=`1737.0`), valid `562` pairs + `1000` benign
- **Pair Separation:** `d_effect=0.0286`, `corr(sv, sf)=0.9682`, `mean_diff=0.0316`, `sd_pooled=1.106`
- **Pre-Registered Gate Verdict:** **`PARTIAL_BELOW_TARGET`** (`{"net_med_ge_14": false, "patch_removes_ge_58": false, "unseen_projects_ge_65": false, "fulltest_debias_roc_ge_065": true, "fulltest_abs_spearman_lt_025": false}`)

## 1. Training & Validation Curve

| Epoch | Pairs Done | Train Loss | Valid Bal Rank | Valid `PatchRemoves` | Valid Debias ROC | Valid Net@med | Composite |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.50 | 2174 | 2.3289 | 52.0% | 60.5% (n=67) | 0.6110 | -0.9% | 0.5656 |
| 1.00 | 4347 | 2.2657 | 52.7% | 54.5% (n=67) | 0.6204 | -2.5% | 0.5738 |
| 1.00 | 4348 | 1.5638 | 52.7% | 54.5% (n=67) | 0.6204 | -2.5% | 0.5738 |
| 1.50 | 6522 | 2.0522 | 57.6% | 56.0% (n=67) | 0.6299 | +0.7% | 0.6028 |
| 2.00 | 8694 | 2.0539 | 59.5% | 58.2% (n=67) | 0.6313 | +1.2% | 0.6134 |

## 2. 5-Gate Anti-Shortcut Pair Matrix (`primevul_test_paired`)

| Method | Net@t0 / Net@med | All Rank / Debias / Ties | Bal Rank | LenMatched5% | **PatchRemoves Rank** | Seen / Unseen | Changed / AddOnly | Spearman |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `head_only` | +0.5% / +0.3% | 57.3% / 62.1% / 11.7% | 52.0% | 55.0% | **44.6%** | 56.6% / 60.2% | 55.6% / 60.1% | +0.147 |

## 3. Full PrimeVul Test (25,911 Functions Weighted Estimate)

| Method | ROC-AUC | **Debiased ROC-AUC** | **Strat20 ROC** | AUPRC | **VD-S (FNR @ 0.5% FPR)** | Recall @ 0.5% FPR | Actual FPR | Spearman(log chars) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `head_only` | 0.8009 | **0.6587** | **0.6650** | 0.1003 | **97.55%** | 2.45% | 0.447% | +0.637 |

## 4. Local vs Outside Stratification (`manual40` & `patch_taxonomy`)

| Subset | n | Rank Acc | Debias Rank | Net@med |
|---|---:|---:|---:|---:|
| `manual40_local` | 15 | 56.7% | 56.7% | +6.7% |
| `manual40_outside` | 14 | 64.3% | 78.6% | +0.0% |
| `manual40_not_a_to_b` | 11 | 59.1% | 59.1% | -9.1% |
| `tax_local_ab` | 58 | 49.1% | 56.0% | +0.0% |
| `tax_out_ab` | 296 | 59.8% | 64.9% | +3.0% |
| `tax_not_a_to_b` | 210 | 56.0% | 60.2% | +1.9% |

## 5. Post-Cutoff Generalization (148 Pairs, 2024-11..2026-11)

| Subset | n | Net@t0 / Net@med | Rank / Debias / Ties | `d_effect` | `corr(sv, sf)` | Spearman |
|---|---:|---:|---:|---:|---:|---:|
| `all_148` | 148 | +1.4% / +1.4% | 54.7% / 56.8% / 8.1% | +0.013 | +0.971 | +0.132 |
| `all_post_90` | 90 | +2.2% / +0.0% | 56.1% / 58.3% / 5.6% | +0.018 | +0.965 | +0.182 |
| `e5_pre` | 45 | +0.0% / +2.2% | 46.7% / 42.2% / 13.3% | +0.014 | +0.984 | -0.087 |
| `e5_post` | 45 | +2.2% / +0.0% | 46.7% / 46.7% / 8.9% | -0.029 | +0.971 | -0.005 |
| `e7_pre` | 13 | +0.0% / +7.7% | 73.1% / 73.1% / 7.7% | -0.037 | +0.981 | +0.349 |
| `e7_post` | 45 | +2.2% / +6.7% | 65.6% / 67.8% / 2.2% | +0.066 | +0.955 | +0.202 |
| `patch_removes_code` | 15 | +0.0% / +6.7% | 53.3% / 60.0% / 0.0% | -0.106 | +0.950 | -0.329 |
