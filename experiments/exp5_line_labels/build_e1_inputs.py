"""Roadmap step E1 (thu_nghiem/5m_qwen38_27b_khong_huan_luyen): the function list the 27B model reads (local CPU, stdlib).

Two pair sets, both fixed before any model output exists:
  * main148: inputs/post_cutoff_148_pairs.jsonl (the set every B1 model was measured on);
  * ext:  the 164 new e7_post pairs of inputs/post_cutoff_more_pairs.jsonl (A2 collection, same selection rules as
    5g, commits 2026-08-01..2026-11-11).  That file was never audited, so this script checks each pair and drops (and
    lists) any that fails: identical or whitespace-identical versions, over 12,000 chars, a sha or (project, function)
    already in main148, a duplicate inside ext, commit before 2026-08-01, source other than e7_post.

Writes (code-bearing files go to data/, which is never committed; AGENTS.md rule 6):
  data/e1_inputs/functions.jsonl      one row per function, order shuffled with seed 0; the model only sees `func`, `lang`
  data/e1_inputs/pairs_main148.jsonl, pairs_ext.jsonl   pair files in the score_post148.py format
  paths.run_dir("e1_inputs")/ext_check.json, function_order.jsonl (ids, chars and sha1 of each function, no code)

    python build_e1_inputs.py
"""
import collections
import hashlib
import json
import random
import re
from pathlib import Path

import paths
from build_e0_inputs import POST_PAIRS, load_jsonl

MORE_PAIRS = paths.EXP5 / "inputs" / "post_cutoff_more_pairs.jsonl"
CAP_CHARS = 12000
POST_FROM = "2026-08-01"
QWEN38_RELEASE = "2026-08-14"
DATA_DIR = paths.EXP5.parent.parent / "data" / "e1_inputs"


def lang_of(path):
    return "cpp" if Path(path).suffix.lower() in (".cpp", ".cc", ".cxx", ".hpp", ".hh") else "c"


def check_ext(main, more):
    seen_sha = {p["sha"] for p in main}
    seen_fn = {(p["project"], p["name"]) for p in main}
    keep, dropped = [], collections.defaultdict(list)
    for p in more:
        if p["source"] != "e7_post":
            continue
        why = None
        if p["func_v"] == p["func_f"]:
            why = "identical"
        elif re.sub(r"\s+", "", p["func_v"]) == re.sub(r"\s+", "", p["func_f"]):
            why = "whitespace_only"
        elif max(len(p["func_v"]), len(p["func_f"])) > CAP_CHARS:
            why = "too_long"
        elif p["commit_date"] < POST_FROM:
            why = "before_post_from"
        elif p["sha"] in seen_sha:
            why = "sha_in_main_or_dup"
        elif (p["project"], p["name"]) in seen_fn:
            why = "function_in_main_or_dup"
        if why:
            dropped[why].append(p["pair_id"])
            continue
        seen_sha.add(p["sha"])
        seen_fn.add((p["project"], p["name"]))
        keep.append(p)
    return keep, dropped


def main():
    out = paths.run_dir("e1_inputs")
    out.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    main_pairs = load_jsonl(POST_PAIRS)
    ext, dropped = check_ext(main_pairs, load_jsonl(MORE_PAIRS))
    ext_ids = {p["pair_id"] for p in ext}
    if ext_ids & {p["pair_id"] for p in main_pairs}:
        raise SystemExit("pair_id clash between main148 and ext")
    for name, rows in (("pairs_main148.jsonl", main_pairs), ("pairs_ext.jsonl", ext)):
        with open(DATA_DIR / name, "w", encoding="utf-8", newline="\n") as fh:
            for p in rows:
                fh.write(json.dumps(p, ensure_ascii=False) + "\n")
    funcs = []
    for set_name, rows in (("main148", main_pairs), ("ext", ext)):
        for p in rows:
            for version, key in (("vuln", "func_v"), ("fixed", "func_f")):
                funcs.append({"fid": f"{p['pair_id']}/{version}", "set": set_name, "pair_id": p["pair_id"],
                              "version": version, "lang": lang_of(p["path"]), "func": p[key], "chars": len(p[key])})
    random.Random(0).shuffle(funcs)
    with open(DATA_DIR / "functions.jsonl", "w", encoding="utf-8", newline="\n") as fh, \
            open(out / "function_order.jsonl", "w", encoding="utf-8", newline="\n") as fo:
        for f in funcs:
            fh.write(json.dumps(f, ensure_ascii=False) + "\n")
            fo.write(json.dumps({k: v for k, v in f.items() if k != "func"}
                                | {"sha1": hashlib.sha1(f["func"].encode("utf-8", "surrogateescape")).hexdigest()}) + "\n")
    rep = {"main148_pairs": len(main_pairs), "ext_candidates": sum(p["source"] == "e7_post" for p in load_jsonl(MORE_PAIRS)),
           "ext_kept": len(ext), "dropped": {k: v for k, v in dropped.items()},
           "ext_projects": collections.Counter(p["project"] for p in ext).most_common(),
           "ext_commit_on_or_after_release": sum(p["commit_date"] >= QWEN38_RELEASE for p in ext),
           "ext_fix_longer": sum(len(p["func_f"]) > len(p["func_v"]) for p in ext),
           "ext_fix_shorter": sum(len(p["func_f"]) < len(p["func_v"]) for p in ext),
           "functions": len(funcs), "max_chars": max(f["chars"] for f in funcs)}
    (out / "ext_check.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in rep.items() if k != "ext_projects"}, ensure_ascii=False))
    print("top projects:", rep["ext_projects"][:6])


if __name__ == "__main__":
    main()
