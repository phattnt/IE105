"""E4: các luật tầm thường trên TOÀN BỘ tập test PrimeVul (25.911 hàm, tính chính xác, không lấy mẫu) (0 CU).

Câu hỏi: ở chỉ tiêu toàn tập (ROC-AUC, AUPRC, VD-S = FNR tại FPR 0,5%), các mô hình của dự án hơn được
bao nhiêu so với những luật không hiểu gì về lỗ hổng: độ dài hàm, số lời gọi, số thao tác "nguy hiểm",
và tỉ lệ lỗi của dự án trong tập train.

Chạy từ exp5_line_labels:  python thu_nghiem/5g_cham_mu_llm_manh/e4_fulltest_trivial.py
Chỉ dùng thư viện chuẩn.  Đọc data/primevul/primevul_{train,test}.jsonl (train 343 MB, mất vài chục giây).
"""
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))  # experiments/exp5_line_labels
import sys  # noqa: E402
sys.path.insert(0, ROOT)
import paths  # noqa: E402  (run name -> thu_nghiem/<experiment>/results)
REPO = os.path.dirname(os.path.dirname(ROOT))
DATA = os.path.join(REPO, "data", "primevul")

RE_CALL = re.compile(r"\b[A-Za-z_]\w*\s*\(")
RE_SINK = re.compile(r"\b(memcpy|memmove|memset|strcpy|strncpy|strcat|strncat|sprintf|snprintf|vsprintf|gets|scanf|sscanf|"
                     r"malloc|calloc|realloc|alloca|free|kfree|kmalloc|kzalloc|copy_from_user|copy_to_user|read|recv|fread|"
                     r"strlen|atoi|new|delete)\s*\(")
RE_IDX = re.compile(r"\[[^\]]+\]")
RE_BRANCH = re.compile(r"\b(if|for|while|case|switch)\b")
RE_ARROW = re.compile(r"->")


def feats(func):
    n = len(func)
    return {
        "chars": n,
        "lines": func.count("\n") + 1,
        "calls": len(RE_CALL.findall(func)),
        "sinks": len(RE_SINK.findall(func)),
        "index": len(RE_IDX.findall(func)),
        "branches": len(RE_BRANCH.findall(func)),
        "arrows": len(RE_ARROW.findall(func)),
    }


def roc_auc(y, s):
    order = sorted(range(len(s)), key=lambda i: s[i])
    ranks = [0.0] * len(s)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and s[order[j + 1]] == s[order[i]]:
            j += 1
        r = (i + j) / 2 + 1
        for k in range(i, j + 1):
            ranks[order[k]] = r
        i = j + 1
    npos = sum(y)
    nneg = len(y) - npos
    return (sum(r for r, t in zip(ranks, y) if t) - npos * (npos + 1) / 2) / (npos * nneg)


def pr_and_vds(y, s, fprs=(0.005, 0.01, 0.05)):
    """AUPRC (average precision, gộp điểm bằng nhau) và recall tại các mức FPR."""
    order = sorted(range(len(s)), key=lambda i: -s[i])
    npos = sum(y)
    nneg = len(y) - npos
    tp = fp = 0
    ap = 0.0
    rec_at = {f: 0.0 for f in fprs}
    best_f1 = 0.0
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and s[order[j + 1]] == s[order[i]]:
            j += 1
        gt = sum(y[order[k]] for k in range(i, j + 1))
        gf = (j - i + 1) - gt
        tp2, fp2 = tp + gt, fp + gf
        if gt:
            ap += (gt / npos) * (tp2 / (tp2 + fp2))
        for f in fprs:
            if fp2 <= f * nneg + 1e-9:
                rec_at[f] = tp2 / npos
        if tp2:
            p, r = tp2 / (tp2 + fp2), tp2 / npos
            best_f1 = max(best_f1, 2 * p * r / (p + r))
        tp, fp = tp2, fp2
        i = j + 1
    return ap, rec_at, best_f1


def main():
    # 1) tỉ lệ lỗi theo dự án trong train
    tr_n, tr_v = {}, {}
    n_tr = v_tr = 0
    with open(os.path.join(DATA, "primevul_train.jsonl"), encoding="utf-8") as fh:
        for l in fh:
            if not l.strip():
                continue
            # chỉ cần project và target: tách thô để khỏi parse cả func (nhanh hơn nhiều)
            r = json.loads(l)
            p = r.get("project")
            tr_n[p] = tr_n.get(p, 0) + 1
            tr_v[p] = tr_v.get(p, 0) + r["target"]
            n_tr += 1
            v_tr += r["target"]
    p0 = v_tr / n_tr
    print(f"train: {n_tr} hàm, {v_tr} lỗi ({p0 * 100:.2f}%), {len(tr_n)} dự án")

    rows = []
    with open(os.path.join(DATA, "primevul_test.jsonl"), encoding="utf-8") as fh:
        for l in fh:
            if l.strip():
                r = json.loads(l)
                f = feats(r["func"])
                p = r.get("project")
                a = 20.0
                f["proj_prior"] = (tr_v.get(p, 0) + a * p0) / (tr_n.get(p, 0) + a)
                f["proj_seen"] = 1 if p in tr_n else 0
                rows.append((r["idx"], r["target"], p, f))
    y = [t for _, t, _, _ in rows]
    n, npos = len(y), sum(y)
    print(f"test: {n} hàm, {npos} lỗi ({npos / n * 100:.2f}%); AUPRC ngẫu nhiên = {npos / n:.4f}")
    seen = sum(1 for _, _, _, f in rows if f["proj_seen"])
    print(f"hàm test thuộc dự án có trong train: {seen / n * 100:.1f}%")

    def z(vals):
        m = sum(vals) / len(vals)
        sd = math.sqrt(sum((v - m) ** 2 for v in vals) / len(vals)) or 1.0
        return [(v - m) / sd for v in vals]

    scores = {}
    for k in ("chars", "lines", "calls", "sinks", "index", "branches", "arrows"):
        scores[k] = [math.log1p(f[k]) for _, _, _, f in rows]
    scores["proj_prior"] = [math.log(f["proj_prior"]) for _, _, _, f in rows]
    zc, zp, zs = z(scores["chars"]), z(scores["proj_prior"]), z(scores["sinks"])
    scores["chars+proj"] = [a + b for a, b in zip(zc, zp)]
    scores["chars+proj+sinks"] = [a + b + c for a, b, c in zip(zc, zp, zs)]
    # mật độ: số thao tác nguy hiểm trên mỗi ký tự (không còn là độ dài thuần)
    scores["sink_density"] = [f["sinks"] / max(f["chars"], 1) for _, _, _, f in rows]

    # mô hình của dự án có điểm cho cả 25.911 hàm
    mb = {}
    with open(paths.run_path("eval_pv1_best", "primevul_test_scores.jsonl"), encoding="utf-8") as fh:
        for l in fh:
            if l.strip():
                r = json.loads(l)
                mb[r["idx"]] = r["logit"]
    if all(i in mb for i, _, _, _ in rows):
        scores["MODEL ModernBERT pv1 (train trên PrimeVul)"] = [mb[i] for i, _, _, _ in rows]

    print("\n| luật / mô hình | ROC-AUC | AUPRC | VD-S = FNR@0,5%FPR | recall@1% | recall@5% | F1 tốt nhất (ngưỡng tiên tri) |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for name, s in scores.items():
        auc = roc_auc(y, s)
        ap, rec, f1 = pr_and_vds(y, s)
        print(f"| {name} | {auc:.4f} | {ap:.4f} | {100 - rec[0.005] * 100:.2f}% | {rec[0.01] * 100:.2f}% | {rec[0.05] * 100:.2f}% | {f1 * 100:.2f} |")

    # trong từng dự án: độ dài còn phân biệt không (ROC trong dự án, trung bình có trọng số theo số cặp lỗi-lành)
    byp = {}
    for (i, t, p, f), s in zip(rows, scores["chars"]):
        byp.setdefault(p, []).append((t, s))
    num = den = 0.0
    for p, lst in byp.items():
        yy = [t for t, _ in lst]
        if 0 < sum(yy) < len(yy):
            w = sum(yy) * (len(yy) - sum(yy))
            num += roc_auc(yy, [s for _, s in lst]) * w
            den += w
    print(f"\nROC-AUC của độ dài TRONG CÙNG DỰ ÁN (trung bình có trọng số): {num / den:.4f}")

    # hàm lỗi dài hơn hàm lành cỡ nào
    def med(v):
        v = sorted(v)
        return v[len(v) // 2]
    cv = [f["chars"] for _, t, _, f in rows if t == 1]
    cb = [f["chars"] for _, t, _, f in rows if t == 0]
    print(f"trung vị số ký tự: hàm lỗi {med(cv)}, hàm lành {med(cb)}")


if __name__ == "__main__":
    main()
