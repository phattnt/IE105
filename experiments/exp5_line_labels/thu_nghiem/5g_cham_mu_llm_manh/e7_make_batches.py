"""E7: đề cho giám khảo mù trên cặp C/C++ NGOÀI nhân Linux (e7_pairs.jsonl), hai nhánh:
    --arm func : chỉ thân hàm (như E5)          -> e7f_Bnn.txt, e7f_key.json, ID N####
    --arm ctx  : thân hàm + ngữ cảnh cùng file  -> e7c_Bnn.txt, e7c_key.json, ID X####  (như E6)

Dùng lại build_context của e6_make_batches, thay bộ tách hàm kiểu nhân Linux bằng bộ tổng quát của e7_collect.
Hai bản của một cặp luôn ở hai lô khác nhau.

Chạy từ exp5_line_labels:
    python thu_nghiem/5g_cham_mu_llm_manh/e7_make_batches.py --arm func --cache <scratchpad>/e7/cache --out <scratchpad>/e7/batches
"""
import argparse
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import e6_make_batches as e6  # noqa: E402
import e7_collect as e7  # noqa: E402


def last(name):
    return name.split("::")[-1]


def general_spans(L):
    return [(h, e, last(n), hd) for h, e, n, hd in e7.spans("\n".join(L))]


e6.spans = general_spans


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", choices=["func", "ctx"], required=True)
    ap.add_argument("--cache", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--group", default="post")
    ap.add_argument("--ctx_lines", type=int, default=300)
    ap.add_argument("--batch_lines", type=int, default=0)
    ap.add_argument("--seed", type=int, default=20261126)
    a = ap.parse_args()
    ctx_arm = a.arm == "ctx"
    pre, letter = ("e7c", "X") if ctx_arm else ("e7f", "N")
    batch_lines = a.batch_lines or (1900 if ctx_arm else 1500)
    recs = [json.loads(l) for l in open(os.path.join(HERE, "e7_pairs.jsonl"), encoding="utf-8") if l.strip()]
    recs = [r for r in recs if r["group"] == a.group]
    rng = random.Random(a.seed + (1 if ctx_arm else 0))
    used = set()

    def new_id():
        while True:
            s = f"{letter}{rng.randrange(1000, 9999)}"
            if s not in used:
                used.add(s)
                return s

    items, sizes = [], []
    tot = {"callees": 0, "defs": 0, "callers": 0}
    for r in recs:
        for target, ver, func in ((1, "pre", r["func_v"]), (0, "post", r["func_f"])):
            ctx, cnt = [], {}
            if ctx_arm:
                raw = open(os.path.join(a.cache, f"{r['tag']}.{ver}.c"), "rb").read().decode("utf-8", "replace").replace("\r\n", "\n")
                ctx, cnt = e6.build_context(raw.split("\n"), last(r["name"]), func, a.ctx_lines)
                for k in tot:
                    tot[k] += cnt[k]
                sizes.append(len(ctx))
            items.append({"id": new_id(), "sha": r["sha"], "target": target, "chars": len(func),
                          "body": e6.render(func.split("\n")), "ctx": ctx, "ctx_n": cnt})
    n = len(items)
    if ctx_arm:
        cs = sorted(sizes)
        print(f"{n} hàm; dòng ngữ cảnh: min {cs[0]}, trung vị {cs[n // 2]}, max {cs[-1]}; không có ngữ cảnh: {sum(1 for x in cs if x == 0)}; {tot}")

    def size(it):
        return len(it["body"]) + len(it["ctx"]) + 6

    k = max(2, math.ceil(sum(size(it) for it in items) / batch_lines))
    batches, load, where = [[] for _ in range(k)], [0] * k, {}
    for it in sorted(items, key=lambda x: -size(x)):
        cand = [j for j in range(k) if where.get((it["sha"], 1 - it["target"])) != j]
        b = min(cand, key=lambda j: load[j])
        batches[b].append(it)
        load[b] += size(it)
        where[(it["sha"], it["target"])] = b
    os.makedirs(a.out, exist_ok=True)
    key = {"about": f"E7 key, nhánh {a.arm}. KHÔNG đưa cho giám khảo.", "seed": a.seed, "batches": {}, "items": {}}
    for b, bl in enumerate(batches):
        rng.shuffle(bl)
        name = f"{pre}_B{b + 1:02d}"
        out = [f"BATCH {name}: {len(bl)} functions. IDs in order: " + ", ".join(it["id"] for it in bl), ""]
        for it in bl:
            out.append(f"===== FUNCTION {it['id']} =====")
            out.extend(it["body"])
            out.append(f"===== END OF {it['id']} =====")
            if ctx_arm:
                out.append(f"===== CONTEXT FOR {it['id']} (other code from the same source file; reference only, no verdict on it) =====")
                out.extend(it["ctx"] if it["ctx"] else ["/* no related code was found in the same file */"])
                out.append(f"===== END OF CONTEXT FOR {it['id']} =====")
            out.append("")
        out.append(f"END OF BATCH {name}")
        with open(os.path.join(a.out, name + ".txt"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(out) + "\n")
        key["batches"][name] = {"n": len(bl), "lines": len(out), "ids": [it["id"] for it in bl]}
        for it in bl:
            key["items"][it["id"]] = {"sha": it["sha"], "group": a.group, "target": it["target"], "chars": it["chars"],
                                      "batch": name, "ctx_lines": len(it["ctx"])}
        assert len({it["sha"] for it in bl}) == len(bl), name
    with open(os.path.join(HERE, pre + "_key.json"), "w", encoding="utf-8") as fh:
        json.dump(key, fh, ensure_ascii=False, indent=1)
    print(f"{k} lô; " + ", ".join(f"{nm}:{v['lines']}d/{v['n']}h" for nm, v in key["batches"].items()))


if __name__ == "__main__":
    main()
