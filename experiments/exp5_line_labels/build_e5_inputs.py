"""Roadmap step E5 (thu_nghiem/5p_doi_ten_dinh_danh): the E3 side-by-side prompt on renamed code (local CPU, stdlib).

The 190 e7_post pairs of E1/E3/E4 (45 of main148 + 145 ext), three rename levels from rename_ids.py
(a1_ten, a2_chu, a3_api), each asked in both orders with E3's PROMPT, as branch "direct" of run_e3_pairs.py
(qid = direct/<level>/<pair_id>/<v|f>A).  Every renamed pair goes through rename_ids.check_pair first; one problem
stops the build before anything is written.
Writes data/e5_inputs/prompts.jsonl and data/e5_inputs/examples.md (code; not committed) and
paths.run_dir("e5_inputs")/{prompt_index.jsonl, audit.json} (ids, lengths, sha1, checks; no code).

    python build_e5_inputs.py
"""
import hashlib
import json
import statistics
import sys

import paths
from build_e1_inputs import DATA_DIR as E1_DATA, lang_of
from build_e3_inputs import PROMPT
from rename_ids import LEVELS, check_pair, guard_count, rename_pair

OUT_DATA = paths.EXP5.parent.parent / "data" / "e5_inputs"


def jl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def sign(x):
    return (x > 0) - (x < 0)


def main():
    main45 = [p for p in jl(E1_DATA / "pairs_main148.jsonl") if p["source"] == "e7_post"]
    ext = jl(E1_DATA / "pairs_ext.jsonl")
    pairs = main45 + ext
    in_main = {p["pair_id"] for p in main45}
    assert len(pairs) == 190 and len({p["pair_id"] for p in pairs}) == 190 and all(p["source"] == "e7_post" for p in pairs)
    rows, problems, audit, examples = [], [], {}, []
    show = set(sorted(p["pair_id"] for p in pairs)[:3])
    for lv in LEVELS:
        st = {"renamed": [], "ids": [], "strings": [], "comments": [], "len_ratio": [], "length_rule_same": 0,
              "guard_same": 0, "prompt_chars_max": 0}
        for p in pairs:
            v, f = p["func_v"], p["func_f"]
            nv, nf, info = rename_pair(v, f, lv, seed_key=p["pair_id"])
            errs = check_pair(v, f, nv, nf, lv)
            if errs:
                problems.append({"pair_id": p["pair_id"], "level": lv, "errors": errs[:3]})
                continue
            st["renamed"].append(info["renamed"])
            st["ids"].append(info["ids"])
            st["strings"].append(info["strings_replaced"])
            st["comments"].append(info["comments_dropped"])
            st["len_ratio"].append((len(nv) + len(nf)) / (len(v) + len(f)))
            st["length_rule_same"] += sign(len(v) - len(f)) == sign(len(nv) - len(nf))
            st["guard_same"] += guard_count(v) == guard_count(nv) and guard_count(f) == guard_count(nf)
            for a_is_vuln in (True, False):
                a, b = (nv, nf) if a_is_vuln else (nf, nv)
                text = PROMPT.format(lang=lang_of(p["path"]), a=a, b=b)
                st["prompt_chars_max"] = max(st["prompt_chars_max"], len(text))
                rows.append({"qid": f"direct/{lv}/{p['pair_id']}/{'v' if a_is_vuln else 'f'}A", "branch": "direct",
                             "level": lv, "pair_id": p["pair_id"], "set": "main148" if p["pair_id"] in in_main else "ext",
                             "source": "e7_post", "a_is_vuln": a_is_vuln, "prompt": text, "cv": len(nv), "cf": len(nf)})
            if p["pair_id"] in show:
                examples.append((p["pair_id"], lv, nv, nf))
        n = len(st["renamed"])
        audit[lv] = {"pairs_ok": n, "pairs_with_problems": len(pairs) - n,
                     "names_per_pair_median": statistics.median(st["ids"]) if n else None,
                     "renamed_per_pair_median": statistics.median(st["renamed"]) if n else None,
                     "renamed_share_pct": round(100 * sum(st["renamed"]) / max(sum(st["ids"]), 1), 1),
                     "pairs_with_strings_replaced": sum(x > 0 for x in st["strings"]),
                     "pairs_with_comments_dropped": sum(x > 0 for x in st["comments"]),
                     "chars_ratio_median": round(statistics.median(st["len_ratio"]), 3) if n else None,
                     "length_rule_same_direction": st["length_rule_same"],
                     "guard_counts_unchanged": st["guard_same"], "prompt_chars_max": st["prompt_chars_max"]}
    report = {"pairs": len(pairs), "main45": len(main45), "ext": len(ext), "prompts": len(rows),
              "checks": "rename_ids.check_pair on every pair and level: same token kinds, one-to-one name map over both "
                        "versions, unchanged difflib opcodes between the versions, no surviving original name, no comment "
                        "left at a2_chu/a3_api, versions still differ",
              "levels": audit, "problems": problems}
    print(json.dumps({k: v for k, v in report.items() if k != "checks"}, ensure_ascii=False, indent=1))
    if problems:
        sys.exit("rename check failed; nothing written")
    OUT_DATA.mkdir(parents=True, exist_ok=True)
    out = paths.run_dir("e5_inputs")
    out.mkdir(parents=True, exist_ok=True)
    with open(OUT_DATA / "prompts.jsonl", "w", encoding="utf-8", newline="\n") as fh, \
            open(out / "prompt_index.jsonl", "w", encoding="utf-8", newline="\n") as fi:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
            fi.write(json.dumps({k: v for k, v in r.items() if k != "prompt"}
                                | {"sha1": hashlib.sha1(r["prompt"].encode("utf-8", "surrogateescape")).hexdigest()}) + "\n")
    (out / "audit.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    md = ["# E5 examples (renamed fixed versions; generated by build_e5_inputs.py, not committed)", ""]
    for pid, lv, nv, nf in sorted(examples):
        md += [f"## {pid} · {lv}", "", "```c", nf, "```", ""]
    (OUT_DATA / "examples.md").write_text("\n".join(md), encoding="utf-8")


if __name__ == "__main__":
    main()
