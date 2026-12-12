"""Build post_cutoff_148_pairs.jsonl and strictly unconfounded Chặng A batches (0 CU).

Outputs:
  1. experiments/exp5_line_labels/inputs/post_cutoff_148_pairs.jsonl
     - All 148 post-mid-2024 pairs (45 e5_pre + 45 e5_post + 13 e7_pre + 45 e7_post).
  2. experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/changa_batches/<arm>/<arm>_B01..B10.txt
     - 5 strictly unconfounded arms (ONLY aug-nov 2026 post pairs, ZERO pre mixing,
       EXACT 9 functions per batch, twin functions never in the same batch):
         - e5_post_code     (45 Linux post pairs, code only)
         - e5_post_ctx      (45 Linux post pairs, +same-file context <=300 lines)
         - e7_post_code     (45 multi-repo post pairs, code only)
         - e7_post_ctx      (45 multi-repo post pairs, +same-file context <=300 lines)
         - e7_post_fakectx  (45 multi-repo post pairs, +length-matched fake context from another project)
  3. experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/changa_keys/<arm>_key.json
     - Private key mapping anonymized IDs to sha/target/metadata (NEVER given to judges).
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import math
import os
import random
import re
import subprocess
import sys
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
EXP5 = os.path.dirname(os.path.dirname(HERE))  # experiments/exp5_line_labels
sys.path.insert(0, HERE)

from e7_collect import spans  # noqa: E402
from e6_make_batches import KW, defined_names, render  # noqa: E402


def load_jsonl(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def export_post148(out_path):
    """Merge e5_pairs.jsonl (90) and e7_pairs.jsonl (58) into 148 post-cutoff pairs."""
    e5 = load_jsonl(os.path.join(HERE, "e5_pairs.jsonl"))
    e7 = load_jsonl(os.path.join(HERE, "e7_pairs.jsonl"))
    buckets = {"e5_pre": [], "e5_post": [], "e7_pre": [], "e7_post": []}
    for r in e5:
        src = f"e5_{r['group']}"
        buckets[src].append((r, "torvalds/linux"))
    for r in e7:
        src = f"e7_{r['group']}"
        buckets[src].append((r, r.get("project", "")))

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    rows = []
    for src in ("e5_pre", "e5_post", "e7_pre", "e7_post"):
        for i, (r, proj) in enumerate(buckets[src]):
            rows.append({
                "pair_id": f"{src}_{i:03d}",
                "source": src,
                "cve": r.get("cve", ""),
                "project": proj,
                "commit_date": r.get("commit_date", r.get("date", "")),
                "sha": r["sha"],
                "path": r.get("path", ""),
                "name": r["name"],
                "kind": r.get("kind", ""),
                "func_v": r["func_v"],
                "func_f": r["func_f"],
            })
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    counts = {src: len(buckets[src]) for src in buckets}
    print(f"[post148] Wrote {len(rows)} pairs to {out_path} | counts={counts}", flush=True)
    return rows


def fetch_raw_file(project, path, sha, cache_dir):
    """Fetch raw post-commit file via `gh api` with local disk cache."""
    os.makedirs(cache_dir, exist_ok=True)
    safe_tag = f"{project.replace('/', '__')}__{sha[:16]}"
    cache_path = os.path.join(cache_dir, f"{safe_tag}.post.c")
    if os.path.exists(cache_path) and os.path.getsize(cache_path) > 0:
        with open(cache_path, "rb") as fh:
            return fh.read().decode("utf-8", "replace").replace("\r\n", "\n").replace("\r", "\n"), True
    qp = urllib.parse.quote(path)
    cmd = ["gh", "api", f"repos/{project}/contents/{qp}?ref={sha}", "-H", "Accept: application/vnd.github.raw"]
    p = subprocess.run(cmd, capture_output=True)
    if p.returncode != 0 or not p.stdout:
        return None, False
    with open(cache_path, "wb") as fh:
        fh.write(p.stdout)
    return p.stdout.decode("utf-8", "replace").replace("\r\n", "\n").replace("\r", "\n"), True


def build_context_clean(raw_src, target_name, eval_func_text, ref_func_text, budget=300):
    """Build same-file context (<=budget lines) using e7_collect.spans (supports C & C++).

    Locates target span via `ref_func_text` (which lives in `raw_src`), then gathers
    callees / defs / callers matching `idents` from `eval_func_text` only (so `func_v`
    never receives identifiers added solely in `func_f`).
    """
    L = raw_src.split("\n")
    sp = spans(raw_src)
    tgt = None
    for h, e, name, _header in sp:
        if name == target_name and "\n".join(L[h:e + 1]) == ref_func_text:
            tgt = (h, e)
            break
    if tgt is None:
        ref_lines = set(l.strip() for l in ref_func_text.splitlines() if l.strip())
        cands = [(h, e) for h, e, name, _ in sp if name == target_name]
        if cands:
            tgt = max(cands, key=lambda he: len(ref_lines & set(l.strip() for l in L[he[0]:he[1] + 1])))
    if tgt is None:
        return [], {"callees": 0, "defs": 0, "callers": 0}

    idents = set(re.findall(r"[A-Za-z_]\w*", eval_func_text)) - KW
    in_span = [False] * len(L)
    for h, e, _, _ in sp:
        for i in range(h, e + 1):
            in_span[i] = True

    base_name = target_name.split("::")[-1]
    tgt_pat = re.compile(r"\b" + re.escape(base_name) + r"\b")
    callees, callers = [], []
    for h, e, name, _header in sp:
        if (h, e) == tgt:
            continue
        body = L[h:e + 1]
        short_name = name.split("::")[-1]
        if name in idents or short_name in idents:
            callees.append((name, body))
        elif tgt_pat.search("\n".join(body)):
            callers.append((name, body))

    chunks, cur = [], []
    for i, ln in enumerate(L):
        if in_span[i] or not ln.strip():
            if cur:
                chunks.append(cur)
                cur = []
        else:
            cur.append(ln)
    if cur:
        chunks.append(cur)

    defs = []
    for ch in chunks:
        if ch[0].lstrip().startswith(("/*", "*", "//", "#include")) and not any("#define" in x for x in ch):
            continue
        dn = defined_names(ch)
        if dn & idents or tgt_pat.search("\n".join(ch)):
            defs.append(ch)

    out, used = [], 0
    cnt = {"callees": 0, "defs": 0, "callers": 0}

    def add(label, body, cap, kind):
        nonlocal used
        if len(body) > cap:
            body = body[:cap] + ["\t/* ... rest of this item omitted for length ... */"]
        if used + len(body) + 2 > budget:
            return False
        out.append(f"/* ---- {label} ---- */")
        out.extend(body)
        out.append("")
        used += len(body) + 2
        cnt[kind] += 1
        return True

    for name, body in sorted(callees, key=lambda x: len(x[1])):
        add(f"same file: function {name}() (referenced by the target function)", body, 80, "callees")
    for ch in sorted(defs, key=len):
        add("same file: definition referenced by the target function", ch, 40, "defs")
    for name, body in sorted(callers, key=lambda x: len(x[1])):
        add(f"same file: function {name}() (it references the target function)", body, 60, "callers")
    return out, cnt


def assign_pairs_exact_9_per_batch(pair_items, k_batches=10, per_batch=9, rng=None):
    """Assign 45 pairs (90 functions) into 10 batches of EXACTLY 9 functions each.

    Guarantees two halves of a pair NEVER share a batch, and balances batch line counts.
    """
    assert len(pair_items) * 2 == k_batches * per_batch
    batches = [[] for _ in range(k_batches)]
    load = [0] * k_batches

    # Sort pairs heaviest-first so large functions spread evenly
    ordered = sorted(pair_items, key=lambda pr: -(pr[0]["size"] + pr[1]["size"]))
    for it_a, it_b in ordered:
        avail = [j for j in range(k_batches) if len(batches[j]) < per_batch]
        assert len(avail) >= 2
        # Random tie-breaking on equal load, pick 2 least-loaded batches with open slots
        avail.sort(key=lambda j: (load[j], rng.random()))
        b1, b2 = avail[0], avail[1]
        if rng.random() < 0.5:
            b1, b2 = b2, b1
        batches[b1].append(it_a)
        load[b1] += it_a["size"]
        batches[b2].append(it_b)
        load[b2] += it_b["size"]

    for b in batches:
        assert len(b) == per_batch
        shas = [x["sha"] for x in b]
        assert len(shas) == len(set(shas))
    return batches


def emit_arm(arm_name, pairs_with_ctx, include_ctx, id_prefix, seed, batches_dir, keys_dir):
    rng = random.Random(seed)
    used_ids = set()

    def new_id():
        while True:
            s = f"{id_prefix}{rng.randrange(1000, 9999)}"
            if s not in used_ids:
                used_ids.add(s)
                return s

    pair_items = []
    for p in pairs_with_ctx:
        it_v = {
            "id": new_id(),
            "sha": p["sha"],
            "pair_id": p["pair_id"],
            "target": 1,
            "chars": len(p["func_v"]),
            "body": render(p["func_v"].split("\n")),
            "ctx": p["ctx_v"] if include_ctx else [],
            "ctx_n": p["cnt_v"] if include_ctx else {"callees": 0, "defs": 0, "callers": 0},
        }
        it_f = {
            "id": new_id(),
            "sha": p["sha"],
            "pair_id": p["pair_id"],
            "target": 0,
            "chars": len(p["func_f"]),
            "body": render(p["func_f"].split("\n")),
            "ctx": p["ctx_f"] if include_ctx else [],
            "ctx_n": p["cnt_f"] if include_ctx else {"callees": 0, "defs": 0, "callers": 0},
        }
        for it in (it_v, it_f):
            it["size"] = len(it["body"]) + (len(it["ctx"]) + 4 if include_ctx else 0) + 3
        pair_items.append((it_v, it_f))

    batches = assign_pairs_exact_9_per_batch(pair_items, k_batches=10, per_batch=9, rng=rng)
    arm_batch_dir = os.path.join(batches_dir, arm_name)
    os.makedirs(arm_batch_dir, exist_ok=True)
    os.makedirs(keys_dir, exist_ok=True)

    key = {
        "about": f"Chặng A key for {arm_name} (ONLY aug-nov 2026 post, 9 funcs/batch). NEVER show to judge.",
        "arm": arm_name,
        "seed": seed,
        "include_ctx": include_ctx,
        "batches": {},
        "items": {},
    }
    for b_idx, bl in enumerate(batches):
        rng.shuffle(bl)
        bname = f"{arm_name}_B{b_idx + 1:02d}"
        out = [f"BATCH {bname}: {len(bl)} functions. IDs in order: " + ", ".join(it["id"] for it in bl), ""]
        for it in bl:
            out.append(f"===== FUNCTION {it['id']} =====")
            out.extend(it["body"])
            out.append(f"===== END OF {it['id']} =====")
            if include_ctx:
                out.append(
                    f"===== CONTEXT FOR {it['id']} (other code from the same source file; reference only, no verdict on it) ====="
                )
                out.extend(it["ctx"] if it["ctx"] else ["/* no related code was found in the same file */"])
                out.append(f"===== END OF CONTEXT FOR {it['id']} =====")
            out.append("")
        out.append(f"END OF BATCH {bname}")
        with open(os.path.join(arm_batch_dir, bname + ".txt"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(out) + "\n")
        key["batches"][bname] = {"n": len(bl), "lines": len(out), "ids": [it["id"] for it in bl]}
        for it in bl:
            key["items"][it["id"]] = {
                "sha": it["sha"],
                "pair_id": it["pair_id"],
                "target": it["target"],
                "chars": it["chars"],
                "batch": bname,
                "ctx_lines": len(it["ctx"]),
                "ctx_n": it["ctx_n"],
            }

    key_path = os.path.join(keys_dir, f"{arm_name}_key.json")
    with open(key_path, "w", encoding="utf-8") as fh:
        json.dump(key, fh, ensure_ascii=False, indent=1)

    line_counts = [v["lines"] for v in key["batches"].values()]
    print(
        f"[arm:{arm_name:16s}] batches=10 (9 funcs each, 0 twin collisions) | "
        f"batch lines min={min(line_counts)} med={sorted(line_counts)[5]} max={max(line_counts)}",
        flush=True,
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--post148_out", default=os.path.join(EXP5, "inputs", "post_cutoff_148_pairs.jsonl"))
    ap.add_argument("--cache_dir", default=os.path.join(HERE, "cache_files"))
    ap.add_argument("--batches_dir", default=os.path.join(HERE, "changa_batches"))
    ap.add_argument("--keys_dir", default=os.path.join(HERE, "changa_keys"))
    ap.add_argument("--ctx_lines", type=int, default=300)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()

    all148 = export_post148(a.post148_out)
    assert len(all148) == 148, f"Expected 148 pairs, got {len(all148)}"

    post_groups = {
        "e5_post": [r for r in all148 if r["source"] == "e5_post"],
        "e7_post": [r for r in all148 if r["source"] == "e7_post"],
    }
    assert len(post_groups["e5_post"]) == 45 and len(post_groups["e7_post"]) == 45

    def _fetch_one(r):
        src_text, ok = fetch_raw_file(r["project"], r["path"], r["sha"], a.cache_dir)
        return r, src_text, ok

    built = {}
    for gname, plist in post_groups.items():
        with ThreadPoolExecutor(a.workers) as ex:
            fetched = list(ex.map(_fetch_one, plist))
        fails = [(r["cve"], r["project"], r["path"], r["sha"][:8]) for r, _, ok in fetched if not ok]
        if fails:
            print(f"[ERROR] {gname}: {len(fails)}/45 gh api fetches failed: {fails[:5]}", flush=True)
        else:
            print(f"[fetch] {gname}: 45/45 source files fetched/cached cleanly.", flush=True)
        if len(fails) > 4:
            raise RuntimeError(f"Too many fetch failures in {gname}: {len(fails)}/45 (>10%)")

        items = []
        asym_cases = []
        ctx_lens = []
        for r, raw_src, ok in fetched:
            if not ok:
                continue
            ctx_v, cnt_v = build_context_clean(raw_src, r["name"], r["func_v"], r["func_f"], budget=a.ctx_lines)
            ctx_f, cnt_f = build_context_clean(raw_src, r["name"], r["func_f"], r["func_f"], budget=a.ctx_lines)
            if ctx_v != ctx_f:
                asym_cases.append((r["cve"], r["name"], len(ctx_v), len(ctx_f)))
            ctx_lens.append(len(ctx_v))
            items.append({
                **r,
                "ctx_v": ctx_v,
                "ctx_f": ctx_f,
                "cnt_v": cnt_v,
                "cnt_f": cnt_f,
            })
        cs = sorted(ctx_lens)
        zero_n = sum(1 for x in cs if x == 0)
        print(
            f"[ctx:{gname}] pairs={len(items)} | ctx_lines min={cs[0]} med={cs[len(cs)//2]} max={cs[-1]} zero={zero_n} | "
            f"ctx_v!=ctx_f pairs={len(asym_cases)}/{len(items)} {asym_cases}",
            flush=True,
        )
        built[gname] = items

    # Construct length-matched fake_ctx for e7_post (different project & sha, identical fake_ctx for v and f)
    e7_items = built["e7_post"]
    e7_fake = []
    for i, item in enumerate(e7_items):
        lv = len(item["ctx_v"])
        # Prefer different project & non-empty when lv > 0; fallback to different sha
        cands = [
            (j, other) for j, other in enumerate(e7_items)
            if other["sha"] != item["sha"] and other["project"] != item["project"]
            and (lv == 0 or len(other["ctx_v"]) > 0)
        ]
        if not cands:
            cands = [(j, other) for j, other in enumerate(e7_items) if other["sha"] != item["sha"]]
        _, donor = min(cands, key=lambda jo: (abs(len(jo[1]["ctx_v"]) - lv), jo[0]))
        e7_fake.append({
            **item,
            "ctx_v": donor["ctx_v"],
            "ctx_f": donor["ctx_v"],
            "cnt_v": donor["cnt_v"],
            "cnt_f": donor["cnt_v"],
        })
    fake_diffs = [abs(len(a_["ctx_v"]) - len(b_["ctx_v"])) for a_, b_ in zip(e7_items, e7_fake)]
    print(
        f"[fake_ctx:e7_post] matched {len(e7_fake)} pairs from different projects | "
        f"abs line-diff med={sorted(fake_diffs)[len(fake_diffs)//2]} max={max(fake_diffs)}",
        flush=True,
    )

    # Emit all 5 strictly unconfounded arms
    emit_arm("e5_post_code", built["e5_post"], False, "A", 20261201, a.batches_dir, a.keys_dir)
    emit_arm("e5_post_ctx", built["e5_post"], True, "B", 20261202, a.batches_dir, a.keys_dir)
    emit_arm("e7_post_code", built["e7_post"], False, "D", 20261203, a.batches_dir, a.keys_dir)
    emit_arm("e7_post_ctx", built["e7_post"], True, "E", 20261204, a.batches_dir, a.keys_dir)
    emit_arm("e7_post_fakectx", e7_fake, True, "F", 20261205, a.batches_dir, a.keys_dir)
    print("CHANGA_BUILD_DONE", flush=True)


if __name__ == "__main__":
    main()
