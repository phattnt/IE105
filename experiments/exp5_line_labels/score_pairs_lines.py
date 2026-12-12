"""Score the PrimeVul test pairs with a train_lines.py checkpoint and SAVE the per-line scores (eval_primevul.py keeps
only the aggregate Top-k), so that pair_protocol.py can compute Top-1/3/5, MFR and line ROC-AUC on CPU.

    python score_pairs_lines.py --ckpt <ckpt_best.pt> --model answerdotai/ModernBERT-base --max_len 2048 \
        --primevul ../../data/primevul --out <run>/primevul_pair_lines.jsonl
"""
import argparse
import hashlib
import json
import os

import train_lines as tl
from counterfactual_score import load_model
from eval_primevul import primevul_rows


def valid_pair_rows(primevul_dir):
    """Load primevul_valid_paired.jsonl rows for line inference without exposing labels."""
    path = os.path.join(primevul_dir, "primevul_valid_paired.jsonl")
    with open(path, encoding="utf-8") as fh:
        paired = [json.loads(line) for line in fh if line.strip()]
    rows = []
    for k in range(0, len(paired) - 1, 2):
        a_row, b_row = paired[k], paired[k + 1]
        if a_row["commit_id"] != b_row["commit_id"] or {a_row["target"], b_row["target"]} != {0, 1}:
            continue
        for r, partner in ((a_row, b_row), (b_row, a_row)):
            rows.append({
                "idx": r["idx"],
                "pair_idx": partner["idx"],
                "target": r["target"],
                "func": r["func"],
                "n_lines": r["func"].count("\n") + 1,
                "flaw_lines": [],
            })
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--max_len", type=int, required=True)
    ap.add_argument("--primevul", required=True)
    ap.add_argument("--split", choices=("test", "valid"), default="test")
    ap.add_argument("--eval_tokens", type=int, default=16384)
    ap.add_argument("--out", required=True)
    ap.add_argument("--summary_out", default=None)
    a = ap.parse_args()
    model, tok, device = load_model(a)
    if a.split == "valid":
        rows = valid_pair_rows(a.primevul)
    else:
        rows, _ = primevul_rows(a.primevul)
    tl.log(f"{a.split}: {len(rows) // 2} pairs ({len(rows)} functions)")
    ls, fs = tl.score_rows(model, tok, rows, "slide", a, device)
    out_dir = os.path.dirname(os.path.abspath(a.out))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    h = hashlib.sha256()
    n_bytes = 0
    with open(a.out, "w", encoding="utf-8") as fh:
        for r, s, f in zip(rows, ls, fs):
            line = json.dumps({"idx": r["idx"], "pair_idx": r["pair_idx"], "target": r["target"], "chars": len(r["func"]),
                               "func": r["func"], "flaw_lines": r["flaw_lines"], "logit": round(f, 4),
                               "line_scores": [round(float(x), 4) for x in s]}) + "\n"
            fh.write(line)
            enc = line.encode("utf-8")
            h.update(enc)
            n_bytes += len(enc)
    if a.summary_out:
        sdir = os.path.dirname(os.path.abspath(a.summary_out))
        if sdir:
            os.makedirs(sdir, exist_ok=True)
        with open(a.summary_out, "w", encoding="utf-8") as fh:
            json.dump({
                "split": a.split,
                "n_pairs": len(rows) // 2,
                "n_funcs": len(rows),
                "ckpt": a.ckpt,
                "out_path": a.out,
                "bytes": n_bytes,
                "sha256": h.hexdigest(),
            }, fh, indent=1)
    tl.log("wrote", a.out)


if __name__ == "__main__":
    main()
