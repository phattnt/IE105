"""Phân tích toán trên điểm đã lưu (0 CU) để chọn hướng mức hàm tiếp theo. Chỉ là khảo sát, không có cổng.

Khung: với điểm liên tục của một mô hình, gọi d = (TB bản lỗi − TB bản vá) / độ lệch chuẩn gộp trong lớp,
d_z = TB hiệu trong cặp / độ lệch chuẩn của hiệu, rho = tương quan điểm hai bản. Khi điểm gần chuẩn:
    Net@med ≈ 2·Φ(d/2) − 1,      d = d_z · sqrt(2(1 − rho))        (dữ kiện 10–11 của DINH_HUONG.md)
Cổng +14 ứng với d ≥ 0,353.

Ba câu hỏi:
  A. Mô hình 27B có suy nghĩ (5m) nhiễu bao nhiêu? Lấy trung bình K lần trả lời (tự nhất quán) cứu được tới đâu?
     Mô hình thành phần: s = T + E, E độc lập giữa các lần lấy mẫu; từ hai hạt giống ước lượng
     sigma_E^2 = TB((s0 − s1)^2)/2 trong từng lớp; d_K = Δμ / sqrt(sigma_T^2 + sigma_E^2 / K).
  B. Các mô hình đã có sai khác nhau không? Gộp tuyến tính tối ưu (Fisher LDA tối đa hoá đúng d) được bao nhiêu,
     đo trung thực bằng kiểm chéo bỏ-một-cặp (không chọn gì trên cặp được chấm)?
  C. Mỗi mô hình thiếu ở đâu: d_z (tín hiệu trong cặp) hay rho (điểm bị chi phối bởi "đây là hàm nào")?
  D. Kiểm ngoài mẫu: trọng số LDA khớp trên 148 cặp, đem chấm 145 cặp `ext` (chưa dùng để khớp gì).
  E. Đặt lại thành xếp hạng ưu tiên: trong k% hàm bị nghi nhất (gộp bản lỗi và bản vá, nền 50%) có bao nhiêu % là bản lỗi.

    python phan_tich_huong_moi.py      -> paths.run_dir("so_sanh_huong_moi")/{phan_tich.json, phan_tich.md}
"""
import json
import math
from pathlib import Path

import numpy as np

import paths

T = paths.THU_NGHIEM
SRC = {
    "modernbert_5a": T / paths.H_NEWPAIRS / "results/b1_modernbert_pv1/extra_pair_scores.jsonl",
    "probe_len_orth_5e": T / paths.H_NEWPAIRS / "results/b1_probe_qwen25_7b/scores/probe_len_orth/extra_pair_scores.jsonl",
    "lora_5f": T / paths.F_TIER2 / "results/gd3_2_lora_siamese_bf16/scores/lora_nohint/extra_pair_scores.jsonl",
    "head_only_5f": T / paths.F_TIER2 / "results/gd3_2_head_only_mha_bf16/scores/head_only/extra_pair_scores.jsonl",
}
E1 = T / paths.M_QWEN38_ZERO / "results"
PAIRS = paths.EXP5.parent.parent / "data/e1_inputs/pairs_main148.jsonl"
GROUPS = ("e7_post", "all_post_90", "all_148")


def jl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def net_med(sv, sf):
    t = np.median(np.concatenate([sv, sf]))
    return float(((sv > t) & ~(sf > t)).mean() - (~(sv > t) & (sf > t)).mean()) * 100


def effect(sv, sf):
    sd = math.sqrt((sv.var(ddof=1) + sf.var(ddof=1)) / 2)
    dlt = sv - sf
    rho = float(np.corrcoef(sv, sf)[0, 1])
    return {"d": float((sv.mean() - sf.mean()) / sd), "d_z": float(dlt.mean() / dlt.std(ddof=1)), "rho": rho,
            "net_med": net_med(sv, sf), "net_formula": (2 * phi((sv.mean() - sf.mean()) / sd / 2) - 1) * 100}


def boot_ci(fn, n, B=2000, seed=0):
    rng = np.random.default_rng(seed)
    vals = [fn(rng.integers(0, n, n)) for _ in range(B)]
    return [round(float(np.percentile(vals, 2.5)), 2), round(float(np.percentile(vals, 97.5)), 2)]


def load_scores(pairs):
    out = {}
    for name, p in SRC.items():
        by = {r["pair_id"]: r for r in jl(p)}
        out[name] = (np.array([by[q["pair_id"]]["sv"] for q in pairs]), np.array([by[q["pair_id"]]["sf"] for q in pairs]))
    for run in ("e1_direct_s0", "e1_cot_s0", "e1_cot_s1"):
        by = {r["fid"]: r["score"] for r in jl(E1 / run / "function_scores.jsonl")}
        out[run.replace("e1_", "q27b_")] = (np.array([by[f"{q['pair_id']}/vuln"] for q in pairs]),
                                            np.array([by[f"{q['pair_id']}/fixed"] for q in pairs]))
    out["log_chars"] = (np.log([len(q["func_v"]) for q in pairs]), np.log([len(q["func_f"]) for q in pairs]))
    return out


def masks(pairs):
    src = np.array([q["source"] for q in pairs])
    return {"e7_post": src == "e7_post", "all_post_90": np.isin(src, ["e5_post", "e7_post"]), "all_148": np.ones(len(src), bool)}


def part_a(sc, mk):
    """noise of the 27B cot scores and the self-consistency forecast"""
    s0v, s0f = sc["q27b_cot_s0"]
    s1v, s1f = sc["q27b_cot_s1"]
    res = {}
    for g, m in mk.items():
        a0 = np.concatenate([s0v[m], s0f[m]])
        a1 = np.concatenate([s1v[m], s1f[m]])
        y = np.r_[np.ones(m.sum()), np.zeros(m.sum())]
        r = float(np.corrcoef(a0, a1)[0, 1])
        # within-class variance of a single sample, and noise variance from the two seeds
        wv = lambda a: (a[y == 1].var(ddof=1) + a[y == 0].var(ddof=1)) / 2
        var1 = (wv(a0) + wv(a1)) / 2
        var_e = float(np.mean((a0 - a1) ** 2) / 2)
        var_t = max(var1 - var_e, 1e-9)
        dmu = float(((a0 + a1) / 2)[y == 1].mean() - ((a0 + a1) / 2)[y == 0].mean())
        fc = {}
        for K in (1, 2, 4, 8, 16, 10 ** 6):
            dK = dmu / math.sqrt(var_t + var_e / K)
            fc["inf" if K == 10 ** 6 else str(K)] = {"d": round(dK, 3), "net_pred": round((2 * phi(dK / 2) - 1) * 100, 1)}
        avg = ((s0v[m] + s1v[m]) / 2, (s0f[m] + s1f[m]) / 2)
        res[g] = {"n_pairs": int(m.sum()), "test_retest_r": round(r, 3), "noise_share": round(var_e / var1, 3),
                  "forecast": fc, "two_seed_avg_observed": round(net_med(*avg), 1),
                  "same_pair_order_both_seeds": int(((s0v[m] > s0f[m]) == (s1v[m] > s1f[m])).sum())}
    return res


def part_b(sc, mk, names):
    """Fisher LDA on z-scored model scores; leave-one-pair-out so no pair is scored by weights fitted on it."""
    n = len(next(iter(sc.values()))[0])
    Xv = np.column_stack([sc[k][0] for k in names])
    Xf = np.column_stack([sc[k][1] for k in names])
    allx = np.vstack([Xv, Xf])
    mu, sd = allx.mean(0), allx.std(0) + 1e-9            # label-free standardisation
    Zv, Zf = (Xv - mu) / sd, (Xf - mu) / sd

    def fit(idx):
        A, B = Zv[idx], Zf[idx]
        Sw = (np.cov(A, rowvar=False) + np.cov(B, rowvar=False)) / 2
        Sw = Sw + 0.1 * np.eye(Sw.shape[0])             # fixed shrinkage, not tuned
        return np.linalg.solve(Sw, A.mean(0) - B.mean(0))

    out = {}
    for g, m in mk.items():
        idx = np.where(m)[0]
        lv, lf = np.zeros(len(idx)), np.zeros(len(idx))
        for j, i in enumerate(idx):
            w = fit(np.setdiff1d(idx, [i]))
            lv[j], lf[j] = Zv[i] @ w, Zf[i] @ w
        e = effect(lv, lf)
        e["net_ci"] = boot_ci(lambda b: net_med(lv[b], lf[b]), len(idx))
        out[g] = {k: (round(v, 3) if isinstance(v, float) else v) for k, v in e.items()}
        out[g]["weights_full_fit"] = dict(zip(names, np.round(fit(idx), 3).tolist()))
    # correlation of the standardised within-pair differences across models
    D = (Zv - Zf)
    out["corr_of_pair_differences_all148"] = {"names": names, "matrix": np.round(np.corrcoef(D, rowvar=False), 2).tolist()}
    return out


EXT = paths.EXP5.parent.parent / "data/e1_inputs/pairs_ext.jsonl"


def fn_scores(run, plist):
    by = {r["fid"]: r["score"] for r in jl(E1 / run / "function_scores.jsonl")}
    return np.array([by[f"{q['pair_id']}/vuln"] for q in plist]), np.array([by[f"{q['pair_id']}/fixed"] for q in plist])


def feats(plist, names):
    cv, cf = [], []
    for n in names:
        if n == "log_chars":
            v, f = np.log([len(q["func_v"]) for q in plist]), np.log([len(q["func_f"]) for q in plist])
        else:
            v, f = fn_scores(n, plist)
        cv.append(v)
        cf.append(f)
    return np.column_stack(cv), np.column_stack(cf)


def part_d(main_pairs, ext):
    out = {}
    for names in (["e1_direct_s0", "e1_cot_s0"], ["e1_direct_s0", "e1_cot_s0", "log_chars"], ["e1_cot_s0", "log_chars"]):
        Xv, Xf = feats(main_pairs, names)
        allx = np.vstack([Xv, Xf])
        mu, sd = allx.mean(0), allx.std(0)
        Zv, Zf = (Xv - mu) / sd, (Xf - mu) / sd
        Sw = (np.cov(Zv, rowvar=False) + np.cov(Zf, rowvar=False)) / 2 + 0.1 * np.eye(len(names))
        w = np.linalg.solve(Sw, Zv.mean(0) - Zf.mean(0))
        Ev, Ef = feats(ext, names)
        allE = np.vstack([Ev, Ef])
        muE, sdE = allE.mean(0), allE.std(0)            # label-free standardisation on ext
        lv, lf = ((Ev - muE) / sdE) @ w, ((Ef - muE) / sdE) @ w
        e = effect(lv, lf)
        out["+".join(names)] = {"weights": np.round(w, 3).tolist(), "ext_net_med": round(e["net_med"], 1),
                                "ext_net_ci": boot_ci(lambda b: net_med(lv[b], lf[b]), len(ext)),
                                "ext_d": round(e["d"], 3), "ext_d_z": round(e["d_z"], 3), "ext_rho": round(e["rho"], 3)}
    single = effect(*fn_scores("e1_cot_s0", ext))
    out["cot_s0_alone_on_ext"] = {k: round(v, 3) for k, v in single.items()}
    return out


def part_e(main_pairs, ext):
    e7 = [q for q in main_pairs if q["source"] == "e7_post"] + ext
    out = {}
    for name, plist in (("ext145", ext), ("e7_post_190", e7)):
        y = np.r_[np.ones(len(plist)), np.zeros(len(plist))]
        short = -np.log([len(q["func_v"]) for q in plist] + [len(q["func_f"]) for q in plist])
        arms = {"cot_s0": np.concatenate(fn_scores("e1_cot_s0", plist)), "direct_s0": np.concatenate(fn_scores("e1_direct_s0", plist)),
                "shorter_is_vuln": short}
        out[name] = {}
        for lab, sc in arms.items():
            o = np.argsort(-sc)
            pos, neg = sc[y == 1], sc[y == 0]
            auc = float(np.mean(pos[:, None] > neg[None, :]) + 0.5 * np.mean(pos[:, None] == neg[None, :]))
            out[name][lab] = {"auc": round(auc, 3)}
            for frac in (0.05, 0.1, 0.2):
                k = max(1, int(round(frac * len(sc))))
                out[name][lab][f"precision_top{int(frac * 100)}"] = round(100 * float(y[o[:k]].mean()), 1)
    return out


def main():
    pairs = jl(PAIRS)
    sc = load_scores(pairs)
    mk = masks(pairs)
    rep = {"effects": {}, "noise_27b_cot": part_a(sc, mk)}
    for k, (sv, sf) in sc.items():
        rep["effects"][k] = {g: {a: round(b, 3) for a, b in effect(sv[m], sf[m]).items()} for g, m in mk.items()}
    combo_names = ["modernbert_5a", "probe_len_orth_5e", "lora_5f", "head_only_5f", "q27b_direct_s0", "q27b_cot_s0", "log_chars"]
    rep["lda_all_models_loo"] = part_b(sc, mk, combo_names)
    rep["lda_without_length_loo"] = part_b(sc, mk, combo_names[:-1])
    ext = jl(EXT)
    rep["lda_out_of_sample_ext"] = part_d(pairs, ext)
    rep["triage"] = part_e(pairs, ext)
    out = paths.run_dir("so_sanh_huong_moi")
    out.mkdir(parents=True, exist_ok=True)
    (out / "phan_tich.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(rep["noise_27b_cot"], ensure_ascii=False, indent=1))
    for k in ("lda_all_models_loo", "lda_without_length_loo"):
        print(k, {g: {a: rep[k][g][a] for a in ("net_med", "net_ci", "d", "d_z", "rho")} for g in GROUPS})
    print("effects e7_post:", {k: {a: v["e7_post"][a] for a in ("d", "d_z", "rho", "net_med")} for k, v in rep["effects"].items()})
    print("effects all_148:", {k: {a: v["all_148"][a] for a in ("d", "d_z", "rho", "net_med")} for k, v in rep["effects"].items()})
    print("corr of pair differences:", rep["lda_all_models_loo"]["corr_of_pair_differences_all148"])
    print("out of sample:", json.dumps(rep["lda_out_of_sample_ext"], ensure_ascii=False))
    print("triage:", json.dumps(rep["triage"], ensure_ascii=False))
    (out / "phan_tich.md").write_text(format_md(rep), encoding="utf-8")


def format_md(rep):
    n = rep["noise_27b_cot"]
    L = ["# Phân tích toán để chọn hướng mức hàm (0 CU)", "",
         "File sinh tự động bởi `phan_tich_huong_moi.py`. Không sửa tay. Chỉ là khảo sát, không có cổng.", "",
         "Khung: Net@med ≈ 2·Φ(d/2) − 1 và d = d_z·√(2(1 − ρ)); cổng +14 ứng với d ≥ 0,353.", "",
         "## A. Nhiễu của 27B có suy nghĩ và dự báo tự nhất quán (trung bình K lần trả lời)", "",
         "| Nhóm | n cặp | tương quan hai hạt giống | phần nhiễu | Net dự báo K=1 / 4 / ∞ | TB hai hạt giống (đo) |", "|---|---:|---:|---:|---|---:|"]
    for g, v in n.items():
        f = v["forecast"]
        L.append(f"| `{g}` | {v['n_pairs']} | {v['test_retest_r']} | {v['noise_share']} | {f['1']['net_pred']} / {f['4']['net_pred']} / {f['inf']['net_pred']} | {v['two_seed_avg_observed']} |")
    L += ["", "Dự báo dùng chênh lệch trung bình đo trên chính các cặp này (đã gồm phần may của hạt giống 0), nên là cận trên.", "",
          "## B. Gộp tuyến tính (Fisher LDA), kiểm chéo bỏ-một-cặp trên 148 cặp", "",
          "| Bộ gộp | Nhóm | Net@med [CI] | d | d_z | ρ |", "|---|---|---:|---:|---:|---:|"]
    for k in ("lda_all_models_loo", "lda_without_length_loo"):
        for g in GROUPS:
            v = rep[k][g]
            L.append(f"| `{k}` | `{g}` | {v['net_med']:+.1f} {v['net_ci']} | {v['d']} | {v['d_z']} | {v['rho']} |")
    L += ["", "## C. Từng mô hình (d, d_z, ρ, Net@med)", "", "| Mô hình | Nhóm | d | d_z | ρ | Net@med |", "|---|---|---:|---:|---:|---:|"]
    for k, by in rep["effects"].items():
        for g in ("e7_post", "all_148"):
            v = by[g]
            L.append(f"| `{k}` | `{g}` | {v['d']} | {v['d_z']} | {v['rho']} | {v['net_med']:+.1f} |")
    L += ["", "## D. Kiểm ngoài mẫu: khớp trên 148 cặp, chấm 145 cặp `ext`", "", "| Bộ gộp | trọng số | Net@med ext [CI] | d | d_z | ρ |", "|---|---|---:|---:|---:|---:|"]
    for k, v in rep["lda_out_of_sample_ext"].items():
        if k == "cot_s0_alone_on_ext":
            continue
        L.append(f"| `{k}` | {v['weights']} | {v['ext_net_med']:+.1f} {v['ext_net_ci']} | {v['ext_d']} | {v['ext_d_z']} | {v['ext_rho']} |")
    c = rep["lda_out_of_sample_ext"]["cot_s0_alone_on_ext"]
    L += ["", f"`cot_s0` một mình trên ext: Net@med {c['net_med']:+.1f}, d {c['d']}, d_z {c['d_z']}, ρ {c['rho']}.", "",
          "## E. Xếp hạng ưu tiên (gộp bản lỗi và bản vá, nền 50%)", "", "| Bộ | Cách chấm | % bản lỗi trong top 5% / 10% / 20% | AUC |", "|---|---|---|---:|"]
    for g, by in rep["triage"].items():
        for lab, v in by.items():
            L.append(f"| `{g}` | `{lab}` | {v['precision_top5']} / {v['precision_top10']} / {v['precision_top20']} | {v['auc']} |")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
