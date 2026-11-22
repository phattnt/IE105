# Plan v3 Tier 2 — Paired Anti-Shortcut LoRA Report

- **Model:** `Qwen/Qwen2.5-Coder-7B-Instruct` (bf16 (no quantization) LoRA `r=16`, `alpha=16`, LoRA on layers `12..27`, head=`mha_mlp`, layers `13+27`, `max_len=2048`)
- **Telemetry:** trainable params `24686985`, peak VRAM `19.06 GB`, train time `139.4s`, OOM fallbacks `0`, LoRA `sum|B|` `193` (0 = backbone identical to the base model)
- **Clean Splits & Anti-Shortcut Sampling:** train `50` pairs (`cf>cv=43`, `cv>cf=5`), extra benign `50` (`matched=42`, `random=8`, median chars pair=`1546.0` vs benign=`1194.0`), valid `20` pairs + `20` benign

## 1. Training & Validation Curve

| Epoch | Pairs Done | Train Loss | Valid Bal Rank | Valid `PatchRemoves` | Valid Debias ROC | Valid Net@med | Composite |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1.00 | 50 | 2.6051 | 48.8% | 50.0% (n=2) | 0.3900 | -5.0% | 0.4388 |
