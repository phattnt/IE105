"""Roadmap step E0 (thu_nghiem/5l_cong_cu_tinh_phu), part 1: build the files the static tools read (local CPU, stdlib).

Two groups, kept apart:
  * post90: the 90 post-cutoff pairs (e5_post, e7_post).  The fixed whole file comes from 5g's cache_files/
    (`<owner>__<repo>__<sha[:16]>.post.c`); the vulnerable file is the same text with `func_f` replaced by `func_v`.
    The file gets the extension of the pair's `path` (.c / .cpp / .cc), never `.post.c`.
  * pv564: the 564 PrimeVul test pairs, one bare function per file; extension guessed (.cpp when the body has C++
    markers, else .c) because PrimeVul does not record the language.

Writes
  data/e0_inputs/            the code files + manifest.jsonl  (not committed; tarred for the VM)
  data/e0_inputs.tar.gz      what `colabctl push` sends to /content/exp5/upload/e0_inputs.tar.gz
  paths.run_dir("e0_inputs") manifest.jsonl (no code), match_check.json, commit_dates.json/.md

    python build_e0_inputs.py
"""
import argparse
import collections
import json
import re
import shutil
import tarfile
from pathlib import Path

import paths

CACHE = paths.THU_NGHIEM / paths.G_BLIND / "cache_files"
POST_PAIRS = paths.EXP5 / "inputs" / "post_cutoff_148_pairs.jsonl"
PV_PAIRS = paths.EXP5 / "inputs" / "pv_test_pairs.jsonl"
QWEN38_RELEASE = "2026-08-14"          # Qwen/Qwen3.8-27B release date used by E1 (DINH_HUONG.md, H8)
CPP_MARKERS = re.compile(r"::|\btemplate\s*<|\bclass\s+\w|\bnamespace\s+\w")


def read_text(p):
    with open(p, encoding="utf-8", errors="surrogateescape", newline="") as fh:
        return fh.read()


def write_text(p, text):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8", errors="surrogateescape", newline="") as fh:
        fh.write(text)


def load_jsonl(p):
    with open(p, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def cache_name(pair):
    return f"{pair['project'].replace('/', '__')}__{pair['sha'][:16]}.post.c"


def pv_ext(func):
    return ".cpp" if CPP_MARKERS.search(func) else ".c"


def pv_pairs(rows):
    """(vuln row, fixed row) for the 564 test pairs, the same pairing as check_pair_math.py."""
    by = {r["idx"]: r for r in rows}
    return [(r, by[r["pair_idx"]]) for r in rows if r["target"] == 1 and r["pair_idx"] in by]


def build(out_code, out_res):
    if out_code.exists():
        shutil.rmtree(out_code)
    manifest, checks = [], []

    for p in load_jsonl(POST_PAIRS):
        if p["source"] not in ("e5_post", "e7_post"):
            continue
        name = cache_name(p)
        src = CACHE / name
        chk = {"pair_id": p["pair_id"], "cache_file": name, "found": src.exists()}
        if not src.exists():
            checks.append(chk)
            continue
        text = read_text(src)
        if "\r\n" in text and "\r\n" not in p["func_f"]:
            text = text.replace("\r\n", "\n")
            chk["crlf_normalised"] = True
        n_occ = text.count(p["func_f"])
        chk["func_f_occurrences"] = n_occ
        if n_occ != 1:
            checks.append(chk)
            continue
        off = text.index(p["func_f"])
        chk["starts_at_line_start"] = off == 0 or text[off - 1] == "\n"
        start = text.count("\n", 0, off) + 1
        ext = Path(p["path"]).suffix or ".c"
        text_v = text[:off] + p["func_v"] + text[off + len(p["func_f"]):]
        for version, body, ftext in (("vuln", p["func_v"], text_v), ("fixed", p["func_f"], text)):
            rel = f"post90/{p['pair_id']}/{version}{ext}"
            write_text(out_code / rel, ftext)
            manifest.append({"unit": f"{p['pair_id']}/{version}", "group": p["source"], "pair_id": p["pair_id"],
                             "version": version, "file": rel, "ext": ext, "func_start": start,
                             "func_lines": body.count("\n") + 1, "whole_file": True})
        checks.append(chk)

    pv = pv_pairs(load_jsonl(PV_PAIRS))
    if len(pv) != 564:
        raise SystemExit(f"expected 564 PrimeVul test pairs, got {len(pv)}")
    for rv, rf in pv:
        pid = f"pv_{rv['idx']}"
        ext = pv_ext(rv["func"] + "\n" + rf["func"])          # same extension for both versions of a pair
        for version, r in (("vuln", rv), ("fixed", rf)):
            rel = f"pv564/{pid}/{version}{ext}"
            write_text(out_code / rel, r["func"])
            manifest.append({"unit": f"{pid}/{version}", "group": "primevul_test", "pair_id": pid, "version": version,
                             "file": rel, "ext": ext, "func_start": 1, "func_lines": r["func"].count("\n") + 1,
                             "whole_file": False, "pv_idx": r["idx"]})

    with open(out_code / "manifest.jsonl", "w", encoding="utf-8", newline="\n") as fh:
        for m in manifest:
            fh.write(json.dumps(m, ensure_ascii=False) + "\n")

    out_res.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(out_code / "manifest.jsonl", out_res / "manifest.jsonl")
    ok = [c for c in checks if c.get("func_f_occurrences") == 1]
    match = {"post_pairs": len(checks), "matched_exactly_once": len(ok),
             "not_at_line_start": sum(not c.get("starts_at_line_start", True) for c in ok),
             "crlf_normalised": sum(bool(c.get("crlf_normalised")) for c in checks),
             "problems": [c for c in checks if c.get("func_f_occurrences") != 1],
             "ext_post90": dict(collections.Counter(m["ext"] for m in manifest if m["whole_file"] and m["version"] == "vuln")),
             "ext_pv564": dict(collections.Counter(m["ext"] for m in manifest if not m["whole_file"] and m["version"] == "vuln")),
             "units": len(manifest)}
    (out_res / "match_check.json").write_text(json.dumps(match, indent=1, ensure_ascii=False), encoding="utf-8")
    return match


def commit_dates(out_res):
    """How many of the 148 pairs were committed after the Qwen3.8-27B release (E1 reports a strict slice on them)."""
    rows = load_jsonl(POST_PAIRS)
    by = collections.defaultdict(lambda: {"n": 0, "before_release": 0, "on_or_after_release": 0})
    for r in rows:
        b = by[r["source"]]
        b["n"] += 1
        b["on_or_after_release" if r["commit_date"] >= QWEN38_RELEASE else "before_release"] += 1
    early_post = sorted((r["commit_date"], r["pair_id"]) for r in rows
                        if r["source"].endswith("post") and r["commit_date"] < QWEN38_RELEASE)
    rep = {"release_date": QWEN38_RELEASE, "by_source": dict(by), "post_pairs_before_release": early_post}
    (out_res / "commit_dates.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
    L = ["# Ngày commit của 148 cặp so với ngày phát hành Qwen3.8-27B",
         "", "File sinh tự động bởi `build_e0_inputs.py`. Không sửa tay.", "",
         f"Ngày phát hành dùng để so: `{QWEN38_RELEASE}` (ngày phát hành, không phải mốc kiến thức).", "",
         "| Nhóm | n | commit trước ngày phát hành | commit từ ngày phát hành |", "|---|---:|---:|---:|"]
    for s in ("e7_post", "e5_post", "e7_pre", "e5_pre"):
        b = by[s]
        L.append(f"| `{s}` | {b['n']} | {b['before_release']} | {b['on_or_after_release']} |")
    L += ["", "Cặp sau mốc có commit trước ngày phát hành:", ""]
    L += [f"- `{pid}` ({d})" for d, pid in early_post] or ["- không có"]
    (out_res / "commit_dates.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return rep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--code_out", default=str(paths.EXP5.parent.parent / "data" / "e0_inputs"))
    ap.add_argument("--out", default=str(paths.run_dir("e0_inputs")))
    a = ap.parse_args()
    code, res = Path(a.code_out), Path(a.out)
    match = build(code, res)
    dates = commit_dates(res)
    tar = code.with_suffix(".tar.gz")
    with tarfile.open(tar, "w:gz") as tf:
        for p in sorted(code.rglob("*")):
            if p.is_file():
                tf.add(p, arcname=p.relative_to(code).as_posix())
    print(json.dumps({k: v for k, v in match.items() if k != "problems"}, ensure_ascii=False))
    print("problems:", match["problems"])
    print("post pairs committed before release:", len(dates["post_pairs_before_release"]))
    print("tar:", tar, tar.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
