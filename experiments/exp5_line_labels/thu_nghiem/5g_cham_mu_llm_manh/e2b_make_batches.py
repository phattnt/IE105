"""E2b: đề cho giám khảo trên hàm NGOÀI CẶP (phía chỉ tiêu toàn tập).

E2 chỉ có hàm trong cặp (bản lỗi / bản vá).  E2b hỏi câu còn lại: một người đọc mạnh có tách được hàm lỗi
khỏi hàm lành BÌNH THƯỜNG tốt hơn luật độ dài không?

Mẫu (đều lấy từ inputs/fulltest_rest.jsonl, tức các hàm không thuộc cặp test nào):
  U  : n_v hàm lỗi lẻ (trong 131 hàm lỗi không có cặp)
  Bn : n_v hàm lành lấy ngẫu nhiên (phân bố độ dài tự nhiên)
  Bm : n_v hàm lành khớp độ dài từng-đôi-một với các hàm U (log số ký tự gần nhất, không dùng lại)

Chạy từ exp5_line_labels:
    python thu_nghiem/5g_cham_mu_llm_manh/e2b_make_batches.py --out <thư mục đề>
Sinh <out>/full_Bnn.txt và thu_nghiem/5g_cham_mu_llm_manh/e2b_key.json.  Chỉ dùng thư viện chuẩn.
"""
import argparse
import json
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))  # experiments/exp5_line_labels


def load_jsonl(p):
    with open(p, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def render(func_lines):
    w = len(str(len(func_lines)))
    return [f"  {str(i + 1).rjust(w)}| {ln}" for i, ln in enumerate(func_lines)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--n_v", type=int, default=60)
    ap.add_argument("--cap", type=int, default=12000)
    ap.add_argument("--min_chars", type=int, default=120, help="bỏ hàm quá ngắn (khai báo một dòng)")
    ap.add_argument("--batch_lines", type=int, default=1500)
    ap.add_argument("--seed", type=int, default=20261122)
    a = ap.parse_args()

    rows = load_jsonl(os.path.join(ROOT, "inputs", "fulltest_rest.jsonl"))
    rng = random.Random(a.seed)
    vul = [r for r in rows if r["target"] == 1 and a.min_chars <= len(r["func"]) <= a.cap]
    ben = [r for r in rows if r["target"] == 0 and len(r["func"]) <= a.cap]
    n_vul_all = sum(1 for r in rows if r["target"] == 1)
    n_ben_all = sum(1 for r in rows if r["target"] == 0)
    rng.shuffle(vul)
    U = vul[:a.n_v]
    pool = list(ben)
    rng.shuffle(pool)
    Bn = pool[:a.n_v]                                   # tự nhiên: KHÔNG lọc min_chars, đúng phân bố thật
    used = {r["idx"] for r in Bn}
    Bm = []
    cand = [r for r in pool if r["idx"] not in used and len(r["func"]) >= a.min_chars]
    for u in U:
        lu = math.log(len(u["func"]))
        j = min(range(len(cand)), key=lambda k: abs(math.log(len(cand[k]["func"])) - lu))
        Bm.append(cand.pop(j))
    print(f"hàm lỗi lẻ: {n_vul_all} (dùng được sau lọc độ dài: {len(vul)}); hàm lành lấy mẫu: {n_ben_all}")

    def med(v):
        v = sorted(v)
        return v[len(v) // 2]
    for nm, grp in (("U", U), ("Bn", Bn), ("Bm", Bm)):
        print(f"  {nm}: n={len(grp)} trung vị ký tự {med([len(r['func']) for r in grp])}")

    used_ids = set()

    def new_id():
        while True:
            s = f"G{rng.randrange(1000, 9999)}"
            if s not in used_ids:
                used_ids.add(s)
                return s

    items = []
    for grp_name, grp in (("U", U), ("Bn", Bn), ("Bm", Bm)):
        for k, r in enumerate(grp):
            items.append({"id": new_id(), "idx": r["idx"], "group": grp_name, "target": r["target"],
                          "match": (U[k]["idx"] if grp_name == "Bm" else None), "chars": len(r["func"]),
                          "body": render(r["func"].split("\n"))})
    total_lines = sum(len(it["body"]) + 3 for it in items)
    k = max(2, math.ceil(total_lines / a.batch_lines))
    rng.shuffle(items)
    batches = [[] for _ in range(k)]
    load = [0] * k
    for it in sorted(items, key=lambda x: -len(x["body"])):
        b = min(range(k), key=lambda j: load[j])
        batches[b].append(it)
        load[b] += len(it["body"]) + 3
    os.makedirs(a.out, exist_ok=True)
    key = {"about": "E2b key (hàm ngoài cặp). KHÔNG đưa cho giám khảo.", "seed": a.seed, "cap": a.cap,
           "batches": {}, "items": {}}
    for b, bl in enumerate(batches):
        rng.shuffle(bl)
        name = f"full_B{b + 1:02d}"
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
            key["items"][it["id"]] = {"idx": it["idx"], "group": it["group"], "target": it["target"],
                                      "match": it["match"], "chars": it["chars"], "batch": name}
    with open(os.path.join(HERE, "e2b_key.json"), "w", encoding="utf-8") as fh:
        json.dump(key, fh, ensure_ascii=False, indent=1)
    print(f"{len(items)} hàm, {k} lô; dòng/lô: " + ", ".join(f"{nm}:{v['lines']}({v['n']})" for nm, v in key["batches"].items()))


if __name__ == "__main__":
    main()
