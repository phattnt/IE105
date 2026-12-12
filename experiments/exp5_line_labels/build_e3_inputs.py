"""Roadmap step E3 (thu_nghiem/5n_so_cap_canh_nhau): side-by-side prompts "which of A / B is vulnerable" (local CPU, stdlib).

Pairs: the 90 post-cutoff pairs of main148 (e7_post, e5_post) and the 145 checked ext pairs (e7_post) of 5m.
  direct: both orders for every pair (A = vulnerable, then A = fixed)          -> 470 prompts
  cot:    one order per e7_post pair, balanced: exactly half have A = vulnerable, assigned with seed 0  -> 190 prompts
Writes data/e3_inputs/prompts.jsonl (with code; not committed) and paths.run_dir("e3_inputs")/prompt_index.jsonl
(ids, order, sha1, no code).

    python build_e3_inputs.py
"""
import hashlib
import json
import random
from pathlib import Path

import paths
from build_e1_inputs import DATA_DIR as E1_DATA, lang_of

OUT_DATA = paths.EXP5.parent.parent / "data" / "e3_inputs"
PROMPT = ("Below are two versions of the same C/C++ function, labelled A and B. Exactly one of them contains a security "
          "vulnerability that the other version does not have.\n\n"
          "Version A:\n```{lang}\n{a}\n```\n\n"
          "Version B:\n```{lang}\n{b}\n```\n\n"
          "Which version contains the vulnerability? Answer with exactly one letter: A or B.")


def jl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def main():
    main148 = [p for p in jl(E1_DATA / "pairs_main148.jsonl") if p["source"] in ("e7_post", "e5_post")]
    ext = jl(E1_DATA / "pairs_ext.jsonl")
    pairs = main148 + ext
    e7_ids = sorted(p["pair_id"] for p in pairs if p["source"] == "e7_post")
    rng = random.Random(0)
    shuffled = e7_ids[:]
    rng.shuffle(shuffled)
    cot_a_vuln = set(shuffled[: len(shuffled) // 2])
    rows = []
    for p in pairs:
        lang = lang_of(p["path"])
        for branch, orders in (("direct", (True, False)), ("cot", ((p["pair_id"] in cot_a_vuln),) if p["source"] == "e7_post" else ())):
            for a_is_vuln in orders:
                a, b = (p["func_v"], p["func_f"]) if a_is_vuln else (p["func_f"], p["func_v"])
                text = PROMPT.format(lang=lang, a=a, b=b)
                rows.append({"qid": f"{branch}/{p['pair_id']}/{'v' if a_is_vuln else 'f'}A", "branch": branch,
                             "pair_id": p["pair_id"], "set": "main148" if p in main148 else "ext", "source": p["source"],
                             "a_is_vuln": a_is_vuln, "prompt": text, "cv": len(p["func_v"]), "cf": len(p["func_f"])})
    OUT_DATA.mkdir(parents=True, exist_ok=True)
    out = paths.run_dir("e3_inputs")
    out.mkdir(parents=True, exist_ok=True)
    with open(OUT_DATA / "prompts.jsonl", "w", encoding="utf-8", newline="\n") as fh, \
            open(out / "prompt_index.jsonl", "w", encoding="utf-8", newline="\n") as fi:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
            fi.write(json.dumps({k: v for k, v in r.items() if k != "prompt"}
                                | {"sha1": hashlib.sha1(r["prompt"].encode("utf-8", "surrogateescape")).hexdigest()}) + "\n")
    n = {b: sum(r["branch"] == b for r in rows) for b in ("direct", "cot")}
    print(json.dumps({"pairs": len(pairs), "e7_post": len(e7_ids), "prompts": n,
                      "cot_a_is_vuln": sum(r["a_is_vuln"] for r in rows if r["branch"] == "cot")}))


if __name__ == "__main__":
    main()
