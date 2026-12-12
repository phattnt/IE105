"""F1 on the full PrimeVul test set (25,911 functions) from saved score files.  Stdlib only, 0 CU.

Why this exists: none of the training / eval scripts logs F1, but papers on PrimeVul report it.  This script recomputes
it for every model that has scores on the whole test set, next to a length-only rule, so the numbers can be compared.

Two kinds of score file:
  * `fulltest_scores.jsonl` of the Qwen runs: the 1,126 pair functions + 131 other vulnerable ones + 2,000 sampled
    benign functions; the sampled benign rows stand for all other benign functions through the weight stored in
    inputs/fulltest_manifest.json (stratum B).
  * `primevul_test_scores.jsonl` of the ModernBERT line model: all 25,911 functions, weight 1 (it also has `chars`,
    which gives the length-only rule "longer = vulnerable").

Three operating points per model:
  F1 @ logit>0   the model's own decision (probability 0.5)
  F1 @ 0.5% FPR  the VD-S operating point of the PrimeVul paper
  best F1        threshold picked ON THE TEST SET -> an optimistic upper bound, never a result to claim

usage (from experiments/exp5_line_labels):  python fulltest_f1.py
writes thu_nghiem/_so_sanh_chung/results/fulltest_f1.md
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths  # noqa: E402

WEIGHTED = [  # (label, run, sub-path under the run folder)
    ("5f LoRA `siamese_res_mha` (gd3_2_lora_siamese_bf16)", "gd3_2_lora_siamese_bf16", "scores/lora_nohint/fulltest_scores.jsonl"),
    ("5f head_only `mha_mlp` (gd3_2_head_only_mha_bf16)", "gd3_2_head_only_mha_bf16", "scores/head_only/fulltest_scores.jsonl"),
    ("5e `mlp_len_orth`", "gd3_1_probe_qwen25_7b", "scores/mlp_len_orth/fulltest_scores.jsonl"),
    ("5e `probe_len_orth`", "gd3_1_probe_qwen25_7b", "scores/probe_len_orth/fulltest_scores.jsonl"),
    ("5e `probe_mixed_benign`", "gd3_1_probe_qwen25_7b", "scores/probe_mixed_benign/fulltest_scores.jsonl"),
]
MODERNBERT = ("eval_pv1_best", "primevul_test_scores.jsonl")


def sweep(rows, with_zero=True):
    """rows: (score, target, weight).  Returns (f1@0, f1@0.5%FPR, best f1), each (f1, precision, recall)."""
    n_pos = sum(w for _, y, w in rows if y)
    n_neg = sum(w for _, y, w in rows if not y)

    def prf(tp, fp):
        p = tp / (tp + fp) if tp + fp else 0.0
        r = tp / n_pos
        return (2 * p * r / (p + r) if p + r else 0.0, p, r)

    ordered = sorted(rows, key=lambda t: -t[0])
    tp = fp = 0.0
    best = (0.0, 0.0, 0.0)
    at_fpr = (0.0, 0.0, 0.0)
    i = 0
    while i < len(ordered):          # scores tied with each other cross the threshold together
        s = ordered[i][0]
        while i < len(ordered) and ordered[i][0] == s:
            if ordered[i][1]:
                tp += ordered[i][2]
            else:
                fp += ordered[i][2]
            i += 1
        cur = prf(tp, fp)
        if cur[0] > best[0]:
            best = cur
        if fp / n_neg <= 0.005:
            at_fpr = cur
    zero = None
    if with_zero:
        zero = prf(sum(w for s, y, w in rows if s > 0 and y), sum(w for s, y, w in rows if s > 0 and not y))
    return zero, at_fpr, best


def fmt(t):
    return "—" if t is None else f"{t[0] * 100:.1f} (P {t[1] * 100:.1f} / R {t[2] * 100:.1f})"


def main():
    man = json.load(open(os.path.join(str(paths.EXP5), "inputs", "fulltest_manifest.json"), encoding="utf-8"))
    sampled_b = set(man["sampled_benign_idx"])
    w_b = float(man["strata"]["B"]["weight"])
    out = ["# F1 trên toàn bộ tập test PrimeVul (25.911 hàm, 695 hàm lỗi)", "",
           "Tự sinh bởi `fulltest_f1.py` từ các file điểm đã lưu; không sửa tay. Cột \"F1 tốt nhất\" chọn ngưỡng ngay trên "
           "tập test nên chỉ là trần lạc quan, không phải kết quả.", "",
           "| Mô hình | Số dòng điểm | F1 @ logit>0 | F1 @ 0,5% FPR | F1 tốt nhất (chọn ngưỡng trên test) |", "|---|---:|---:|---:|---:|"]
    for label, run, sub in WEIGHTED:
        p = paths.run_path(run, *sub.split("/"))
        if not os.path.exists(p):
            out.append(f"| {label} | thiếu file `{sub}` | | | |")
            continue
        rows = []
        for line in open(p, encoding="utf-8"):
            r = json.loads(line)
            rows.append((float(r["logit"]), int(r["target"]), w_b if r["idx"] in sampled_b else 1.0))
        z, f, b = sweep(rows)
        out.append(f"| {label} | {len(rows)} | {fmt(z)} | {fmt(f)} | {fmt(b)} |")
    p = paths.run_path(*MODERNBERT)
    if os.path.exists(p):
        raw = [json.loads(line) for line in open(p, encoding="utf-8")]
        z, f, b = sweep([(float(r["logit"]), int(r["target"]), 1.0) for r in raw])
        out.append(f"| 5a ModernBERT `eval_pv1_best` (điểm hàm = max điểm dòng) | {len(raw)} | {fmt(z)} | {fmt(f)} | {fmt(b)} |")
        z, f, b = sweep([(math.log(max(1, r["chars"])), int(r["target"]), 1.0) for r in raw], with_zero=False)
        out.append(f"| Đối chứng: chỉ độ dài (`log(chars)`, dài hơn = lỗi) | {len(raw)} | {fmt(z)} | {fmt(f)} | {fmt(b)} |")
        n_pos = sum(int(r["target"]) for r in raw)
        pr = n_pos / len(raw)
        out.append(f"| Đối chứng: báo lỗi tất cả | {len(raw)} | — | — | {2 * pr / (pr + 1) * 100:.1f} (P {pr * 100:.1f} / R 100.0) |")
    dst = paths.run_dir("fulltest_f1.md")
    os.makedirs(dst.parent, exist_ok=True)
    open(dst, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
    print("\n".join(out))
    print("\nwrote", dst)


if __name__ == "__main__":
    main()
