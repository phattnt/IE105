"""E5: đề cho giám khảo từ e5_pairs.jsonl (cặp nhân Linux trước / sau mốc kiến thức).

Cùng định dạng với đề E2 nhánh code.  Hai bản của một cặp luôn nằm ở hai lô khác nhau; hai nhóm
pre / post trộn lẫn trong mỗi lô.

Chạy từ exp5_line_labels:  python thu_nghiem/5g_cham_mu_llm_manh/e5_make_batches.py --out <thư mục đề>
"""
import argparse, json, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))


def render(func_lines):
    w = len(str(len(func_lines)))
    return [f"  {str(i + 1).rjust(w)}| {ln}" for i, ln in enumerate(func_lines)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--batch_lines", type=int, default=1500)
    ap.add_argument("--seed", type=int, default=20261123)
    a = ap.parse_args()
    rows = [json.loads(l) for l in open(os.path.join(HERE, "e5_pairs.jsonl"), encoding="utf-8") if l.strip()]
    rng = random.Random(a.seed)
    used = set()

    def new_id():
        while True:
            s = f"K{rng.randrange(1000, 9999)}"
            if s not in used:
                used.add(s)
                return s

    items = []
    for r in rows:
        for tgt, key in ((1, "func_v"), (0, "func_f")):
            items.append({"id": new_id(), "sha": r["sha"], "group": r["group"], "target": tgt,
                          "chars": len(r[key]), "body": render(r[key].split("\n"))})
    total = sum(len(it["body"]) + 3 for it in items)
    k = max(2, math.ceil(total / a.batch_lines))
    rng.shuffle(items)
    batches = [[] for _ in range(k)]
    load = [0] * k
    for it in sorted(items, key=lambda x: -len(x["body"])):
        ok = [j for j in range(k) if all(o["sha"] != it["sha"] for o in batches[j])]
        b = min(ok, key=lambda j: load[j])
        batches[b].append(it)
        load[b] += len(it["body"]) + 3
    os.makedirs(a.out, exist_ok=True)
    key = {"about": "E5 key. KHÔNG đưa cho giám khảo.", "seed": a.seed, "batches": {}, "items": {}}
    for b, bl in enumerate(batches):
        rng.shuffle(bl)
        name = f"e5_B{b + 1:02d}"
        out = [f"BATCH {name}: {len(bl)} functions. IDs in order: " + ", ".join(it["id"] for it in bl), ""]
        for it in bl:
            out.append(f"===== FUNCTION {it['id']} =====")
            out.extend(it["body"])
            out.append(f"===== END OF {it['id']} =====")
            out.append("")
        out.append(f"END OF BATCH {name}")
        with open(os.path.join(a.out, name + ".txt"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(out) + "\n")
        key["batches"][name] = {"n": len(bl), "lines": len(out), "ids": [it["id"] for it in bl]}
        for it in bl:
            key["items"][it["id"]] = {"sha": it["sha"], "group": it["group"], "target": it["target"],
                                      "chars": it["chars"], "batch": name}
    json.dump(key, open(os.path.join(HERE, "e5_key.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(items)} hàm, {k} lô; " + ", ".join(f"{n}:{v['lines']}d/{v['n']}h" for n, v in key["batches"].items()))
    for n, v in key["batches"].items():
        g = [key["items"][i] for i in v["ids"]]
        print(f"  {n}: pre {sum(x['group'] == 'pre' for x in g)} post {sum(x['group'] == 'post' for x in g)} | lỗi {sum(x['target'] for x in g)} vá {sum(1 - x['target'] for x in g)}")


if __name__ == "__main__":
    main()
