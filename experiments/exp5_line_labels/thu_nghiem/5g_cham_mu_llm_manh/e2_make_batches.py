"""E2: sinh đề cho phép thử "giám khảo mù cặp" (blind single-function judge).

Mỗi giám khảo (một tác tử con, ngữ cảnh mới) nhận một file gồm nhiều hàm rời nhau, mã hoá ID,
hai bản của một cặp KHÔNG BAO GIỜ nằm chung một file. Giám khảo trả về phán quyết từng hàm.

Chạy từ thư mục exp5_line_labels:
    python thu_nghiem/5g_cham_mu_llm_manh/e2_make_batches.py --out <thư mục đề> [--n_pairs 120] [--cap 12000]

Sinh ra:
    <out>/<arm>_Bnn.txt     đề cho từng lô (arm: code | hint | ctx)
    thu_nghiem/5g_cham_mu_llm_manh/e2_key.json   khoá giải (id -> idx, cặp, nhãn) -- KHÔNG đưa cho giám khảo

Chỉ dùng thư viện chuẩn.
"""
import argparse
import difflib
import json
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))  # experiments/exp5_line_labels
import sys  # noqa: E402
sys.path.insert(0, ROOT)
import paths  # noqa: E402  (run name -> thu_nghiem/<experiment>/results)


def load_jsonl(p):
    with open(p, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def changed_regions(a_lines, b_lines, pad=1):
    """Vùng thay đổi nhìn từ mỗi phía, tính bằng difflib trên dòng đã strip.

    Trả về (set chỉ số dòng 0-based phía a, set phía b).  Nếu phía đó không có dòng nào
    (bản vá chỉ thêm / chỉ xoá) thì đánh dấu hai dòng neo quanh điểm chèn.  Mở rộng +-pad dòng.
    """
    sm = difflib.SequenceMatcher(None, [x.strip() for x in a_lines], [x.strip() for x in b_lines], autojunk=False)
    ra, rb = set(), set()
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        ra.update(range(i1, i2) if i2 > i1 else [i1 - 1, i1])
        rb.update(range(j1, j2) if j2 > j1 else [j1 - 1, j1])

    def widen(s, n):
        out = set()
        for i in s:
            out.update(range(i - pad, i + pad + 1))
        return {i for i in out if 0 <= i < n}

    return widen(ra, len(a_lines)), widen(rb, len(b_lines))


def render(func_lines, marks=None):
    w = len(str(len(func_lines)))
    out = []
    for i, ln in enumerate(func_lines):
        flag = ">>" if (marks is not None and i in marks) else "  "
        out.append(f"{flag}{str(i + 1).rjust(w)}| {ln}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--n_pairs", type=int, default=120)
    ap.add_argument("--n_pairs_small", type=int, default=60, help="số cặp cho nhánh hint và ctx")
    ap.add_argument("--cap", type=int, default=12000, help="bỏ cặp có bản nào dài hơn cap ký tự")
    ap.add_argument("--batch_lines", type=int, default=1500)
    ap.add_argument("--seed", type=int, default=20261121)
    a = ap.parse_args()

    rows = load_jsonl(os.path.join(ROOT, "inputs", "ctx_test_pairs.jsonl"))
    by = {r["idx"]: r for r in rows}
    pairs = [(r["idx"], r["pair_idx"]) for r in rows if r["target"] == 1 and r["pair_idx"] in by]
    tax = {t["idx"]: t for t in load_jsonl(paths.run_path("patch_taxonomy", "test_pairs.jsonl"))}
    man = json.load(open(paths.run_path("patch_taxonomy", "manual_labels_test40.json"), encoding="utf-8"))
    n = len(pairs)
    order = random.Random(1).sample(range(n), n)          # cùng phép xáo với manual40: 40 cặp đầu là manual40
    man_by_pos = {order[x["s"]]: x for x in man["labels"]}
    assert all(tax[pairs[p][0]]["project"] == x["project"] for p, x in man_by_pos.items())

    sel, skipped_long = [], 0
    for p in order:
        v, f = pairs[p]
        if by[v]["pair_idx"] != f or by[f]["pair_idx"] != v:
            continue                                        # 2 cặp ghép không đối xứng: bỏ
        if max(len(by[v]["func"]), len(by[f]["func"])) > a.cap:
            skipped_long += 1
            continue
        sel.append(p)
        if len(sel) == a.n_pairs:
            break
    print(f"chọn {len(sel)} cặp (bỏ {skipped_long} cặp dài hơn {a.cap} ký tự trước khi đủ); "
          f"trong đó thuộc manual40: {sum(1 for p in sel if p in man_by_pos)}")

    os.makedirs(a.out, exist_ok=True)
    key = {"about": "E2 blind judge key. KHÔNG đưa cho giám khảo.", "seed": a.seed, "cap": a.cap,
           "pairs": [], "arms": {}}
    for rank, p in enumerate(sel):
        v, f = pairs[p]
        t = tax[v]
        stratum = "not_a_to_b" if not t["a_to_b"] else ("out_ab" if t["needs_outside"] else "local_ab")
        m = man_by_pos.get(p)
        mlab = None
        if m is not None:
            mlab = "not_a_to_b" if m["a_to_b"] is False else ("local" if m["outside"] is False else "outside")
        key["pairs"].append({"pos": p, "rank": rank, "v_idx": v, "f_idx": f, "project": t["project"], "cwe": t.get("cwe", ""),
                             "kind": t["kind"], "tax": stratum, "manual": mlab,
                             "chars_v": by[v]["chars"], "chars_f": by[f]["chars"]})

    rng = random.Random(a.seed)
    used_ids = set()

    def new_id():
        while True:
            s = f"F{rng.randrange(1000, 9999)}"
            if s not in used_ids:
                used_ids.add(s)
                return s

    for arm, n_arm in (("code", len(sel)), ("hint", a.n_pairs_small), ("ctx", a.n_pairs_small)):
        items = []
        for rank, p in enumerate(sel[:n_arm]):
            v, f = pairs[p]
            lv, lf = by[v]["func"].split("\n"), by[f]["func"].split("\n")
            mv, mf = changed_regions(lv, lf) if arm == "hint" else (None, None)
            for idx, lines, marks, tgt in ((v, lv, mv, 1), (f, lf, mf, 0)):
                body = render(lines, marks)
                if arm == "ctx":
                    ctx = (by[idx].get("context") or "").rstrip("\n")
                    body.append("")
                    body.append("----- REPOSITORY CONTEXT (code found elsewhere in the same repository; may be incomplete or empty) -----")
                    body.extend(ctx.split("\n") if ctx else ["(none found)"])
                    body.append("----- END OF REPOSITORY CONTEXT -----")
                items.append({"id": new_id(), "idx": idx, "pair_rank": rank, "target": tgt, "body": body,
                              "marks": sorted(marks) if marks is not None else None})
        total_lines = sum(len(it["body"]) + 3 for it in items)
        k = max(2, math.ceil(total_lines / a.batch_lines))
        rng.shuffle(items)
        batches = [[] for _ in range(k)]
        load = [0] * k
        for it in sorted(items, key=lambda x: -len(x["body"])):       # xếp hàm dài trước cho cân
            cand = [b for b in range(k) if all(o["pair_rank"] != it["pair_rank"] for o in batches[b])]
            b = min(cand, key=lambda j: load[j])
            batches[b].append(it)
            load[b] += len(it["body"]) + 3
        key["arms"][arm] = {"n_pairs": n_arm, "batches": {}, "items": {}}
        for b, bl in enumerate(batches):
            rng.shuffle(bl)
            name = f"{arm}_B{b + 1:02d}"
            out = [f"BATCH {name}: {len(bl)} functions. IDs in order: " + ", ".join(it["id"] for it in bl), ""]
            for it in bl:
                out.append(f"===== FUNCTION {it['id']} =====")
                out.extend(it["body"])
                out.append(f"===== END OF {it['id']} =====")
                out.append("")
            out.append(f"END OF BATCH {name}")
            with open(os.path.join(a.out, name + ".txt"), "w", encoding="utf-8", newline="\n") as fh:
                fh.write("\n".join(out) + "\n")
            key["arms"][arm]["batches"][name] = {"n": len(bl), "lines": len(out), "ids": [it["id"] for it in bl]}
            for it in bl:
                key["arms"][arm]["items"][it["id"]] = {"idx": it["idx"], "pair_rank": it["pair_rank"], "target": it["target"],
                                                       "batch": name, "marks": it["marks"]}
        sizes = [(nm, v["n"], v["lines"]) for nm, v in key["arms"][arm]["batches"].items()]
        print(f"[{arm}] {n_arm} cặp, {len(items)} hàm, {k} lô; dòng/lô: min {min(s[2] for s in sizes)} max {max(s[2] for s in sizes)}; "
              f"hàm/lô: min {min(s[1] for s in sizes)} max {max(s[1] for s in sizes)}")

    with open(os.path.join(HERE, "e2_key.json"), "w", encoding="utf-8") as fh:
        json.dump(key, fh, ensure_ascii=False, indent=1)
    strata = {}
    for pr in key["pairs"]:
        strata[pr["tax"]] = strata.get(pr["tax"], 0) + 1
    print("tầng taxonomy trong mẫu:", strata)
    print("manual trong mẫu:", {m: sum(1 for pr in key["pairs"] if pr["manual"] == m) for m in ("local", "outside", "not_a_to_b")})


if __name__ == "__main__":
    main()
