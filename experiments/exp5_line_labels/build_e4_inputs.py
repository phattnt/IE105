"""Roadmap step E4 (thu_nghiem/5o_sua_thu_roi_so): the 380 functions of the 190 e7_post pairs (local CPU, stdlib).

Each version of a pair is its own row; the model never sees the other version.  `pilot` marks the 45 e7_post pairs of
main148 (run first, kept as part of the full run).
Writes data/e4_inputs/functions.jsonl (with code; not committed) and paths.run_dir("e4_inputs")/function_index.jsonl.

    python build_e4_inputs.py
"""
import hashlib
import json

import paths
from build_e1_inputs import DATA_DIR as E1_DATA

OUT_DATA = paths.EXP5.parent.parent / "data" / "e4_inputs"


def jl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def main():
    e7 = {p["pair_id"] for p in jl(E1_DATA / "pairs_main148.jsonl") if p["source"] == "e7_post"}
    e7 |= {p["pair_id"] for p in jl(E1_DATA / "pairs_ext.jsonl")}
    rows = [r | {"pilot": r["set"] == "main148"} for r in jl(E1_DATA / "functions.jsonl") if r["pair_id"] in e7]
    OUT_DATA.mkdir(parents=True, exist_ok=True)
    out = paths.run_dir("e4_inputs")
    out.mkdir(parents=True, exist_ok=True)
    with open(OUT_DATA / "functions.jsonl", "w", encoding="utf-8", newline="\n") as fh, \
            open(out / "function_index.jsonl", "w", encoding="utf-8", newline="\n") as fi:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
            fi.write(json.dumps({k: v for k, v in r.items() if k != "func"}
                                | {"sha1": hashlib.sha1(r["func"].encode("utf-8", "surrogateescape")).hexdigest()}) + "\n")
    print(json.dumps({"functions": len(rows), "pairs": len(e7), "pilot_functions": sum(r["pilot"] for r in rows)}))


if __name__ == "__main__":
    main()
