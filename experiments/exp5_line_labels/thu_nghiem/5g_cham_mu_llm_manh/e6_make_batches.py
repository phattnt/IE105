"""E6: đề cho giám khảo mù trên các cặp `post` của E5, lần này KÈM NGỮ CẢNH CÙNG FILE.

Câu hỏi: ở E5 người đọc mạnh gần như không tách được bản lỗi / bản vá của các bản sửa nó chưa từng thấy
(Net +6,7).  Nếu thứ thiếu là thông tin ngoài hàm thì cho thêm mã cùng file (hàm được gọi, hàm gọi nó,
struct/macro liên quan) phải kéo Net lên.

Ngữ cảnh lấy từ CÙNG phiên bản file với hàm đích (commit chỉ đổi một hàm nên ngữ cảnh của hai bản như nhau,
không làm lộ bản nào là bản vá).  Ngân sách: --ctx_lines dòng mỗi hàm, ưu tiên: hàm được gọi (ngắn trước),
khối định nghĩa struct/macro/biến toàn cục có tên xuất hiện trong hàm đích, rồi hàm gọi hàm đích.

Chạy từ exp5_line_labels:
    python thu_nghiem/5g_cham_mu_llm_manh/e6_make_batches.py --cache <scratchpad>/e5/cache --out <scratchpad>/e6/batches
Sinh <out>/e6_Bnn.txt và thu_nghiem/5g_cham_mu_llm_manh/e6_key.json.  Chỉ dùng thư viện chuẩn.
"""
import argparse
import json
import math
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from e5_collect import spans  # noqa: E402

KW = set("if else for while do switch case default return break continue goto sizeof struct union enum static const "
         "int char long short unsigned signed void bool true false NULL u8 u16 u32 u64 s8 s16 s32 s64 size_t inline "
         "typedef extern volatile register".split())


def render(func_lines):
    w = len(str(len(func_lines)))
    return [f"  {str(i + 1).rjust(w)}| {ln}" for i, ln in enumerate(func_lines)]


def defined_names(chunk):
    names = set()
    for ln in chunk:
        m = re.match(r"\s*#\s*define\s+(\w+)", ln)
        if m:
            names.add(m.group(1))
        for m in re.finditer(r"\b(?:struct|union|enum)\s+(\w+)\s*\{", ln):
            names.add(m.group(1))
    head = chunk[0]
    m = re.match(r"^[A-Za-z_][\w\s\*]*?\b(\w+)\s*(?:\[[^\]]*\])*\s*=", head)
    if m:
        names.add(m.group(1))
    if re.match(r"^\s*(?:typedef\s+)?enum\b", head):                # tên các hằng enum
        for ln in chunk[1:]:
            m = re.match(r"\s*([A-Z_][A-Z0-9_]+)\b", ln)
            if m:
                names.add(m.group(1))
    return names


def build_context(L, target_name, func_text, budget):
    sp = spans(L)
    tgt = None
    for h, e, name, header in sp:
        if name == target_name and "\n".join(L[h:e + 1]) == func_text:
            tgt = (h, e)
    if tgt is None:
        for h, e, name, header in sp:
            if name == target_name:
                tgt = (h, e)
    if tgt is None:
        return [], {"callees": 0, "defs": 0, "callers": 0}
    idents = set(re.findall(r"[A-Za-z_]\w*", func_text)) - KW
    in_span = [False] * len(L)
    for h, e, _, _ in sp:
        for i in range(h, e + 1):
            in_span[i] = True
    callees, callers = [], []
    for h, e, name, header in sp:
        if (h, e) == tgt:
            continue
        body = L[h:e + 1]
        if name in idents:
            callees.append((name, body))
        elif re.search(r"\b" + re.escape(target_name) + r"\b", "\n".join(body)):
            callers.append((name, body))
    # khối ngoài hàm, tách theo dòng trống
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
        if dn & idents or re.search(r"\b" + re.escape(target_name) + r"\b", "\n".join(ch)):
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--group", default="post")
    ap.add_argument("--ctx_lines", type=int, default=300)
    ap.add_argument("--batch_lines", type=int, default=1900)
    ap.add_argument("--seed", type=int, default=20261124)
    a = ap.parse_args()
    recs = [json.loads(l) for l in open(os.path.join(HERE, "e5_pairs.jsonl"), encoding="utf-8") if l.strip()]
    recs = [r for r in recs if r["group"] == a.group]
    rng = random.Random(a.seed)
    used_ids = set()

    def new_id():
        while True:
            s = f"C{rng.randrange(1000, 9999)}"
            if s not in used_ids:
                used_ids.add(s)
                return s

    items = []
    tot = {"callees": 0, "defs": 0, "callers": 0}
    ctx_sizes = []
    for r in recs:
        for target, ver, func in ((1, "pre", r["func_v"]), (0, "post", r["func_f"])):
            raw = open(os.path.join(a.cache, f"{r['sha']}.{ver}.c"), "rb").read().decode("utf-8", "replace")
            ctx, cnt = build_context(raw.split("\n"), r["name"], func, a.ctx_lines)
            for k in tot:
                tot[k] += cnt[k]
            ctx_sizes.append(len(ctx))
            items.append({"id": new_id(), "sha": r["sha"], "target": target, "chars": len(func),
                          "body": render(func.split("\n")), "ctx": ctx, "ctx_n": cnt})
    n = len(items)
    cs = sorted(ctx_sizes)
    print(f"{n} hàm; dòng ngữ cảnh mỗi hàm: min {cs[0]}, trung vị {cs[n // 2]}, max {cs[-1]}; "
          f"không có ngữ cảnh: {sum(1 for x in cs if x == 0)}; tổng mục: {tot}")

    def size(it):
        return len(it["body"]) + len(it["ctx"]) + 6

    total = sum(size(it) for it in items)
    k = max(2, math.ceil(total / a.batch_lines))
    batches = [[] for _ in range(k)]
    load = [0] * k
    where = {}
    order = sorted(items, key=lambda x: -size(x))
    for it in order:
        cand = [j for j in range(k) if where.get((it["sha"], 1 - it["target"])) != j]
        b = min(cand, key=lambda j: load[j])
        batches[b].append(it)
        load[b] += size(it)
        where[(it["sha"], it["target"])] = b
    os.makedirs(a.out, exist_ok=True)
    key = {"about": "E6 key (cặp post của E5 + ngữ cảnh cùng file). KHÔNG đưa cho giám khảo.", "seed": a.seed,
           "ctx_lines": a.ctx_lines, "batches": {}, "items": {}}
    for b, bl in enumerate(batches):
        rng.shuffle(bl)
        name = f"e6_B{b + 1:02d}"
        out = [f"BATCH {name}: {len(bl)} functions. IDs in order: " + ", ".join(it["id"] for it in bl), ""]
        for it in bl:
            out.append(f"===== FUNCTION {it['id']} =====")
            out.extend(it["body"])
            out.append(f"===== END OF {it['id']} =====")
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
                                      "batch": name, "ctx_lines": len(it["ctx"]), "ctx_n": it["ctx_n"]}
    with open(os.path.join(HERE, "e6_key.json"), "w", encoding="utf-8") as fh:
        json.dump(key, fh, ensure_ascii=False, indent=1)
    print(f"{k} lô; " + ", ".join(f"{nm}:{v['lines']}d/{v['n']}h" for nm, v in key["batches"].items()))
    # kiểm: không lô nào chứa cả hai bản của một cặp
    for nm, v in key["batches"].items():
        shas = [key["items"][i]["sha"] for i in v["ids"]]
        assert len(shas) == len(set(shas)), nm


if __name__ == "__main__":
    main()
