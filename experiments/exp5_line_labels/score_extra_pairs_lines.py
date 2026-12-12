"""Score an extra paired set (e.g. inputs/post_cutoff_148_pairs.jsonl) with a train_lines.py checkpoint (GPU, inference only).

Each function is scored alone: the model sees the code of that one function and nothing else (no label, no flaw lines,
not the other version of the pair).  Function score = max line logit, the same `logit` pair_protocol.py reads for 5a.

Writes into --out:
  extra_pair_scores.jsonl   one row per pair, the format train_lora_t2.py writes (pair_id, source, sv, sf, cv, cf, ...)
  extra_pair_lines.jsonl    per-function line logits (kept so line localisation on these pairs needs no second GPU run)

    python score_extra_pairs_lines.py --ckpt <ckpt_best.pt> --model answerdotai/ModernBERT-base --max_len 2048 \
        --pairs inputs/post_cutoff_148_pairs.jsonl --out <run dir> [--limit 20]
"""
import argparse
import json
import os


def pairs_to_rows(pairs):
    """train_lines row format, two rows per pair (vulnerable first).  flaw_lines stays empty: nothing label-derived
    reaches the scorer."""
    rows = []
    for p in pairs:
        for side, func in (("v", p["v_func"]), ("f", p["f_func"])):
            rows.append({"idx": f"{p['pair_id']}:{side}", "func": func, "n_lines": func.count("\n") + 1, "flaw_lines": []})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--max_len", type=int, required=True)
    ap.add_argument("--pairs", required=True)
    ap.add_argument("--eval_tokens", type=int, default=16384)
    ap.add_argument("--limit", type=int, default=None, help="score only the first N pairs (smoke test)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    import train_lines as tl
    from counterfactual_score import load_model
    from probe_llm_t1 import load_extra_pairs

    pairs = load_extra_pairs(a.pairs, a.limit)
    if not pairs:
        raise SystemExit(f"no pairs loaded from {a.pairs}")
    rows = pairs_to_rows(pairs)
    model, tok, device = load_model(a)
    tl.log(f"{len(pairs)} pairs, {len(rows)} functions | device {device}")
    ls, fs = tl.score_rows(model, tok, rows, "slide", a, device)

    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "extra_pair_scores.jsonl"), "w", encoding="utf-8") as fh:
        for k, p in enumerate(pairs):
            fh.write(json.dumps({
                "pair_id": p["pair_id"], "source": p["source"], "cve": p["cve"], "project": p["project"],
                "commit_date": p["commit_date"], "sv": float(fs[2 * k]), "sf": float(fs[2 * k + 1]),
                "cv": p["cv"], "cf": p["cf"],
            }) + "\n")
    with open(os.path.join(a.out, "extra_pair_lines.jsonl"), "w", encoding="utf-8") as fh:
        for r, s, f in zip(rows, ls, fs):
            fh.write(json.dumps({"idx": r["idx"], "chars": len(r["func"]), "n_lines": r["n_lines"], "logit": round(float(f), 4),
                                 "line_scores": [round(float(x), 4) for x in s]}) + "\n")
    with open(os.path.join(a.out, "run_info.json"), "w", encoding="utf-8") as fh:
        json.dump({"ckpt": os.path.basename(os.path.dirname(os.path.abspath(a.ckpt))) + "/" + os.path.basename(a.ckpt),
                   "model": a.model, "max_len": a.max_len, "strategy": "slide", "pairs_file": os.path.basename(a.pairs),
                   "n_pairs": len(pairs), "limit": a.limit, "function_score": "max line logit"}, fh, indent=1)
    tl.log("wrote", a.out)
    print("EXTRA_PAIRS_DONE", flush=True)


if __name__ == "__main__":
    main()
