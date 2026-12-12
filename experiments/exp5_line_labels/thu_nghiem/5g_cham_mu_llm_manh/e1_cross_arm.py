"""E1 (0 CU): phân tích chéo các file điểm đã lưu trên 564 cặp test PrimeVul.

Chỉ dùng thư viện chuẩn. Chạy từ thư mục exp5_line_labels:
    python thu_nghiem/5g_cham_mu_llm_manh/e1_cross_arm.py > thu_nghiem/5g_cham_mu_llm_manh/e1_cross_arm.out.txt

Câu hỏi:
  1. Mỗi nhánh (arm) đổi phán quyết giữa bản lỗi và bản vá ở bao nhiêu cặp (do_nhay = P-C + P-R),
     và khi đổi thì đúng chiều bao nhiêu (dung_chieu = P-C / (P-C + P-R))?  Net = do_nhay * (2*dung_chieu - 1).
  2. Tín hiệu có tập trung ở các cặp "quyết định được tại chỗ" (taxonomy local_ab) hay không?
  3. Các mô hình độc lập có đúng trên cùng các cặp không (phi giữa các nhánh)?
  4. Trần khi chọn nhánh tốt nhất theo từng cặp (oracle union) là bao nhiêu?
"""
import json
import math
import os
import random
import statistics
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # experiments/exp5_line_labels
sys.path.insert(0, ROOT)
import paths  # noqa: E402  (run name -> thu_nghiem/<experiment>/results)

ARMS = [
    # (tên, đường dẫn file điểm, mô tả)
    ("length_only", "gd3_1_probe_qwen25_7b/scores/length_only", "chỉ độ dài"),
    ("tfidf_word", "gd3_1_probe_qwen25_7b/scores/tfidf_word", "TF-IDF từ"),
    ("mbert_pv1", "eval_pv1_best", "ModernBERT line model (max dòng)"),
    ("q25_zero_shot", "gd3_1_probe_qwen25_7b/scores/zero_shot_yesno", "Qwen2.5-7B zero-shot Yes/No"),
    ("q25_probe_std", "gd3_1_probe_qwen25_7b/scores/probe_std", "probe tuyến tính"),
    ("q25_probe_pair", "gd3_1_probe_qwen25_7b/scores/probe_pair_margin", "probe margin theo cặp"),
    ("q25_probe_lenorth", "gd3_1_probe_qwen25_7b/scores/probe_len_orth", "probe trực giao độ dài"),
    ("q25_probe_mixed", "gd3_1_probe_qwen25_7b/scores/probe_mixed_benign", "probe + benign ngoài cặp"),
    ("q25_mlp_lenorth", "gd3_1_probe_qwen25_7b/scores/mlp_len_orth", "MLP trực giao độ dài"),
    ("q35_plain", "llm_full_a100/scores/plain", "Qwen3.5-9B plain"),
    ("q35_audit", "llm_full_a100/scores/audit", "Qwen3.5-9B audit"),
    ("q35_audit_hint", "llm_full_a100/scores/audit_hint", "Qwen3.5-9B audit + gợi ý dòng"),
    ("q35_audit_rand", "llm_full_a100/scores/audit_rand", "Qwen3.5-9B audit + dòng ngẫu nhiên"),
    ("q35_ctx_none", "llm_ctx_test/scores/audit", "audit, không ngữ cảnh (đợt ctx)"),
    ("q35_ctx_real", "llm_ctx_test/scores/audit_ctx", "audit + ngữ cảnh thật"),
    ("q35_ctx_fake", "llm_ctx_test/scores/audit_ctxfake", "audit + ngữ cảnh giả"),
    ("openvul_plain", "openvul_test/scores/plain", "OpenVul-SFT plain"),
    ("openvul_audit", "openvul_test/scores/audit", "OpenVul-SFT audit"),
    ("openvul_audit_hint", "openvul_test/scores/audit_hint", "OpenVul-SFT audit + gợi ý"),
]


def load_jsonl(p):
    with open(p, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def load_scores(rel):
    p = paths.run_path(*rel.split("/"), "primevul_test_scores.jsonl")
    if not os.path.exists(p):
        return None
    return {r["idx"]: float(r["logit"]) for r in load_jsonl(p)}


def polyfit3_resid(xs, ys):
    """Residual of ys after a cubic least-squares fit in xs (normal equations, stdlib)."""
    mx, sx = statistics.mean(xs), statistics.pstdev(xs) or 1.0
    z = [(x - mx) / sx for x in xs]
    A = [[zi ** k for k in range(4)] for zi in z]
    AtA = [[sum(a[i] * a[j] for a in A) for j in range(4)] for i in range(4)]
    Aty = [sum(a[i] * y for a, y in zip(A, ys)) for i in range(4)]
    M = [row[:] + [b] for row, b in zip(AtA, Aty)]
    for c in range(4):
        piv = max(range(c, 4), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        for r in range(4):
            if r != c and M[c][c] != 0:
                f = M[r][c] / M[c][c]
                M[r] = [a - f * b for a, b in zip(M[r], M[c])]
    beta = [M[i][4] / M[i][i] if M[i][i] else 0.0 for i in range(4)]
    return [y - sum(b * a_k for b, a_k in zip(beta, a)) for a, y in zip(A, ys)]


def quad(sv, sf, t):
    """Per-pair outcome at threshold t: 'C','V','B','R'."""
    fv, ff = sv > t, sf > t
    return "C" if (fv and not ff) else "V" if (fv and ff) else "B" if (not fv and not ff) else "R"


def summarize(pairs_s, t):
    n = len(pairs_s)
    if n == 0:
        return None
    cnt = {"C": 0, "V": 0, "B": 0, "R": 0}
    for sv, sf in pairs_s:
        cnt[quad(sv, sf, t)] += 1
    pc, pv, pb, pr = (100.0 * cnt[k] / n for k in "CVBR")
    sens = pc + pr
    dirp = 100.0 * cnt["C"] / (cnt["C"] + cnt["R"]) if (cnt["C"] + cnt["R"]) else float("nan")
    return {"n": n, "PC": pc, "PV": pv, "PB": pb, "PR": pr, "net": pc - pr, "sens": sens, "dir": dirp}


def rank_acc(pairs_s):
    if not pairs_s:
        return float("nan")
    return 100.0 * sum(1.0 if a > b else 0.5 if a == b else 0.0 for a, b in pairs_s) / len(pairs_s)


def boot_ci(vals, B=2000, seed=0):
    rng = random.Random(seed)
    n = len(vals)
    if n == 0:
        return (float("nan"), float("nan"))
    ms = []
    for _ in range(B):
        ms.append(sum(vals[rng.randrange(n)] for _ in range(n)) / n)
    ms.sort()
    return (ms[int(0.025 * B)], ms[int(0.975 * B) - 1])


def phi(a, b):
    n = len(a)
    n11 = sum(1 for x, y in zip(a, b) if x and y)
    n10 = sum(1 for x, y in zip(a, b) if x and not y)
    n01 = sum(1 for x, y in zip(a, b) if (not x) and y)
    n00 = n - n11 - n10 - n01
    den = math.sqrt((n11 + n10) * (n01 + n00) * (n11 + n01) * (n10 + n00))
    return (n11 * n00 - n10 * n01) / den if den else float("nan")


def main():
    rows = load_jsonl(os.path.join(ROOT, "inputs", "pv_test_pairs.jsonl"))
    by = {r["idx"]: r for r in rows}
    pairs = [(r["idx"], r["pair_idx"]) for r in rows if r["target"] == 1 and r["pair_idx"] in by]
    tax = {t["idx"]: t for t in load_jsonl(paths.run_path("patch_taxonomy", "test_pairs.jsonl"))}
    print(f"cặp: {len(pairs)}; có taxonomy: {sum(1 for v, _ in pairs if v in tax)}")

    def stratum(v):
        t = tax[v]
        if not t["a_to_b"]:
            return "not_a_to_b"
        return "out_ab" if t["needs_outside"] else "local_ab"

    def dlen(v, f):
        d = by[f]["chars"] - by[v]["chars"]
        return "fix_dai_hon" if d > 0 else "fix_ngan_hon" if d < 0 else "bang_nhau"

    arms = {}
    for name, rel, _ in ARMS:
        s = load_scores(rel)
        if s is None:
            print(f"!! thiếu {rel}")
            continue
        arms[name] = s

    # ---------- Bảng 1: độ nhạy và đúng chiều ----------
    print("\n## Bảng 1. Toàn bộ cặp: rank, và phân rã Net = độ nhạy x (2*đúng chiều - 1)")
    print("arm | n | rank | rank_debias | t0: P-C/P-V/P-B/P-R | Net@0 | nhạy@0 | đúng chiều@0 | Net@med [CI95] | nhạy@med | đúng chiều@med")
    per_pair = {}
    for name, rel, _ in ARMS:
        if name not in arms:
            continue
        s = arms[name]
        ok = [(v, f) for v, f in pairs if v in s and f in s]
        ps = [(s[v], s[f]) for v, f in ok]
        allc = [by[v]["chars"] for v, _ in ok] + [by[f]["chars"] for _, f in ok]
        alls = [a for a, _ in ps] + [b for _, b in ps]
        res = polyfit3_resid([math.log(max(c, 1)) for c in allc], alls)
        n = len(ok)
        ps_d = list(zip(res[:n], res[n:]))
        med = statistics.median(alls)
        s0, sm = summarize(ps, 0.0), summarize(ps, med)
        netv = [(1 if quad(a, b, med) == "C" else -1 if quad(a, b, med) == "R" else 0) * 100.0 for a, b in ps]
        lo, hi = boot_ci(netv)
        print(f"{name} | {n} | {rank_acc(ps):.1f} | {rank_acc(ps_d):.1f} | "
              f"{s0['PC']:.1f}/{s0['PV']:.1f}/{s0['PB']:.1f}/{s0['PR']:.1f} | {s0['net']:+.1f} | {s0['sens']:.1f} | {s0['dir']:.1f} | "
              f"{sm['net']:+.1f} [{lo:+.1f};{hi:+.1f}] | {sm['sens']:.1f} | {sm['dir']:.1f}")
        per_pair[name] = {
            "ok": ok, "ps": ps, "med": med,
            "rank": {v: (1.0 if a > b else 0.5 if a == b else 0.0) for (v, _), (a, b) in zip(ok, ps)},
            "q0": {v: quad(a, b, 0.0) for (v, _), (a, b) in zip(ok, ps)},
            "qm": {v: quad(a, b, med) for (v, _), (a, b) in zip(ok, ps)},
        }

    # ---------- Bảng 2: theo taxonomy ----------
    for key, fn in (("taxonomy", lambda v, f: stratum(v)), ("delta_do_dai", dlen), ("kind", lambda v, f: tax[v]["kind"])):
        print(f"\n## Bảng 2 ({key}). rank / Net@med / nhạy@med theo tầng (ngưỡng = trung vị toàn bộ của nhánh đó)")
        groups = sorted({fn(v, f) for v, f in pairs})
        print("arm | " + " | ".join(f"{g} (n={sum(1 for v, f in pairs if fn(v, f) == g)})" for g in groups))
        for name in per_pair:
            pp = per_pair[name]
            cells = []
            for g in groups:
                sel = [(v, f) for v, f in pp["ok"] if fn(v, f) == g]
                if not sel:
                    cells.append("-")
                    continue
                ra = 100.0 * sum(pp["rank"][v] for v, _ in sel) / len(sel)
                c = sum(1 for v, _ in sel if pp["qm"][v] == "C")
                r_ = sum(1 for v, _ in sel if pp["qm"][v] == "R")
                cells.append(f"{ra:.1f} / {100.0 * (c - r_) / len(sel):+.1f} / {100.0 * (c + r_) / len(sel):.1f}")
            print(f"{name} | " + " | ".join(cells))

    # ---------- Bảng 3: các nhánh có đúng trên cùng cặp không ----------
    names = list(per_pair)
    common = [v for v, _ in pairs if all(v in per_pair[n_]["rank"] for n_ in names)]
    print(f"\n## Bảng 3. phi giữa các nhánh trên {len(common)} cặp chung (trên: rank đúng; dưới: P-C@med)")
    sel = ["length_only", "tfidf_word", "mbert_pv1", "q25_zero_shot", "q25_probe_lenorth", "q25_probe_mixed", "q35_plain", "q35_audit", "openvul_plain"]
    sel = [s for s in sel if s in per_pair]
    print("      " + " ".join(f"{s[:9]:>9}" for s in sel))
    for a in sel:
        line = []
        for b in sel:
            if sel.index(b) > sel.index(a):
                x = [per_pair[a]["rank"][v] > 0.5 for v in common]
                y = [per_pair[b]["rank"][v] > 0.5 for v in common]
            elif b == a:
                line.append(f"{'--':>9}")
                continue
            else:
                x = [per_pair[a]["qm"][v] == "C" for v in common]
                y = [per_pair[b]["qm"][v] == "C" for v in common]
            line.append(f"{phi(x, y):>9.2f}")
        print(f"{a[:9]:>9} " + " ".join(line))

    # ---------- Bảng 4: trần oracle ----------
    print("\n## Bảng 4. Trần 'chọn nhánh theo từng cặp' (oracle), ngưỡng t0 của từng nhánh")
    llm = [n_ for n_ in ("q35_plain", "q35_audit", "q35_ctx_real", "openvul_plain", "openvul_audit", "q25_zero_shot") if n_ in per_pair]
    for label, group in (("6 nhánh LLM zero-shot/SFT", llm), ("mọi nhánh", names)):
        cm = [v for v, _ in pairs if all(v in per_pair[n_]["q0"] for n_ in group)]
        any_c = sum(1 for v in cm if any(per_pair[n_]["q0"][v] == "C" for n_ in group))
        all_c = sum(1 for v in cm if all(per_pair[n_]["q0"][v] == "C" for n_ in group))
        maj_c = sum(1 for v in cm if sum(per_pair[n_]["q0"][v] == "C" for n_ in group) * 2 > len(group))
        never = sum(1 for v in cm if all(per_pair[n_]["q0"][v] in ("V", "B") for n_ in group))
        print(f"{label}: n={len(cm)}; ít nhất 1 nhánh P-C: {100.0 * any_c / len(cm):.1f}% ; đa số P-C: {100.0 * maj_c / len(cm):.1f}% ; mọi nhánh P-C: {100.0 * all_c / len(cm):.1f}% ; không nhánh nào đổi phán quyết: {100.0 * never / len(cm):.1f}%")
        for g in ("local_ab", "out_ab", "not_a_to_b"):
            sub = [v for v in cm if stratum(v) == g]
            if not sub:
                continue
            k = [sum(per_pair[n_]["q0"][v] == "C" for n_ in group) for v in sub]
            kr = [sum(per_pair[n_]["q0"][v] == "R" for n_ in group) for v in sub]
            print(f"    {g} (n={len(sub)}): số nhánh P-C trung bình {statistics.mean(k):.2f}/{len(group)}, số nhánh P-R trung bình {statistics.mean(kr):.2f}/{len(group)}")

    # ---------- Bảng 5: d chuẩn hoá ----------
    print("\n## Bảng 5. Dịch chuyển trong cặp so với phân tán giữa các hàm (điểm thô)")
    print("arm | mean(sv-sf) | sd(sv) | d = mean(sv-sf)/sd_gộp | corr(sv,sf) | Net@med dự đoán = 2*Phi(d/2)-1 | Net@med đo")
    for name in per_pair:
        ps = per_pair[name]["ps"]
        a = [x for x, _ in ps]
        b = [y for _, y in ps]
        if len(set(a)) < 20:
            continue
        ma, mb = statistics.mean(a), statistics.mean(b)
        sa, sb = statistics.pstdev(a), statistics.pstdev(b)
        sp = math.sqrt((sa * sa + sb * sb) / 2) or 1.0
        cov = sum((x - ma) * (y - mb) for x, y in ps) / len(ps)
        d = (ma - mb) / sp
        pred = 100.0 * (2 * 0.5 * (1 + math.erf((d / 2) / math.sqrt(2))) - 1)
        sm = summarize(ps, per_pair[name]["med"])
        print(f"{name} | {ma - mb:+.4f} | {sa:.4f} | {d:+.3f} | {cov / (sa * sb):.4f} | {pred:+.1f} | {sm['net']:+.1f}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
