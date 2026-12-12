"""Kiểm lại bằng dữ liệu các công thức dùng để giải thích vì sao mức hàm bị kẹt (0 CU, chỉ thư viện chuẩn).

Chạy từ thư mục exp5_line_labels:
    python check_pair_math.py

Chỉ đọc các file điểm đã lưu; không chạy mô hình nào.  Đầu ra (sinh tự động, không sửa tay):
    thu_nghiem/_so_sanh_chung/results/so_sanh_kiem_cong_thuc/kiem_cong_thuc.{md,json}

Mỗi mục kiểm một phát biểu:
  1. Mô hình chuẩn hai biến: Net@med = 2*Phi(d/2)-1, xếp hạng cặp = Phi(d/sqrt(2(1-rho))), độ nhạy theo rho.
  2. Net@med đi theo d hay theo rho?  Kèm d của giám khảo LLM mạnh trên cặp vá mới.
  3. Cặp hoà điểm có phải do hai bản giống hệt nhau sau khi cắt ở 2048 token không?
  4. "Pha loãng": chênh điểm trong cặp có tăng theo phần hàm bị sửa không?
  5. ModernBERT (5a): gộp max có làm bản vá chỉ-thêm-dòng được điểm cao hơn không?
  6. Đẳng thức nối VD-S với Net (trên các dòng của e3).
  7. Chặn Net <= TV <= sqrt(2*I): kiểm số trên phân phối ngẫu nhiên.
  8. Mô hình tích luỹ báo nhầm 1-(1-q)^K trên các nhánh LLM nhỏ.
  9. Điểm LoRA có bị kéo về 0 không.
 10. Cỡ mẫu cần cho cổng "hiệu +10, khoảng tin cậy không chứa 0".
"""
import argparse
import difflib
import importlib.util
import json
import math
import os
import random
import re
import statistics

import paths

G5 = paths.THU_NGHIEM / paths.G_BLIND
RUN = "so_sanh_kiem_cong_thuc"

# cùng biểu thức với thu_nghiem/5g_cham_mu_llm_manh/e4_fulltest_trivial.py
RE_SINK = re.compile(r"\b(memcpy|memmove|memset|strcpy|strncpy|strcat|strncat|sprintf|snprintf|vsprintf|gets|scanf|sscanf|"
                     r"malloc|calloc|realloc|alloca|free|kfree|kmalloc|kzalloc|copy_from_user|copy_to_user|read|recv|fread|"
                     r"strlen|atoi|new|delete)\s*\(")
RE_IDX = re.compile(r"\[[^\]]+\]")

EXTRA_ARMS = [
    ("lora_5f", "gd3_2_lora_siamese_bf16/scores/lora_nohint", "LoRA theo cặp (5f)"),
    ("head_only_5f", "gd3_2_head_only_mha_bf16/scores/head_only", "chỉ học phần đầu (5f)"),
]
# điểm trên 148 cặp vá mới; hai dòng b1_* chỉ có sau khi bước B1 chạy xong (thiếu file thì bỏ qua)
NEW_PAIR_SCORES = [
    ("lora_5f", EXTRA_ARMS[0][1]),
    ("head_only_5f", EXTRA_ARMS[1][1]),
    ("modernbert_5a", "b1_modernbert_pv1"),
    ("probe_len_orth_5e", "b1_probe_qwen25_7b/scores/probe_len_orth"),
    # ba dòng tham khảo của cùng lượt B1 (không phải nhánh đặt trước của B1)
    ("probe_std_5e", "b1_probe_qwen25_7b/scores/probe_std"),
    ("probe_pair_margin_5e", "b1_probe_qwen25_7b/scores/probe_pair_margin"),
    ("length_only_5e", "b1_probe_qwen25_7b/scores/length_only"),
]
DILUTION_ARMS = ["mbert_pv1", "q25_probe_std", "q25_probe_pair", "q25_probe_lenorth", "q25_mlp_lenorth", "lora_5f", "head_only_5f"]
LLM_ARMS = ["q35_plain", "q35_audit", "q35_ctx_none", "openvul_plain", "openvul_audit"]
CUT_SENTINEL = -1e8


def _load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_jsonl(p):
    with open(p, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


# ---------------------------------------------------------------- toán
def Phi(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def bvn_quadrants(d, rho, step=0.004):
    """P-C và P-R (tỉ lệ) tại ngưỡng giữa hai trung bình, cho (Sv, Sf) chuẩn hai biến cùng phương sai.

    Zv, Zf chuẩn hoá, tương quan rho; bản lỗi qua ngưỡng khi Zv > -d/2, bản vá qua ngưỡng khi Zf > d/2.
    """
    a = d / 2.0
    rho = max(min(rho, 0.999999), -0.999999)
    s = math.sqrt(1.0 - rho * rho)
    pc = pr = 0.0
    z = -8.0
    while z < 8.0:
        zc = z + step / 2.0
        w = math.exp(-0.5 * zc * zc) / math.sqrt(2.0 * math.pi) * step
        below = Phi((a - rho * zc) / s)          # P(Zf < a | Zv = zc)
        if zc > -a:
            pc += w * below
        else:
            pr += w * (1.0 - below)
        z += step
    return pc, pr


def moments(ps):
    """d = (mean sv - mean sf) / sd gộp, rho = corr(sv, sf)."""
    a = [x for x, _ in ps]
    b = [y for _, y in ps]
    ma, mb = statistics.mean(a), statistics.mean(b)
    sa, sb = statistics.pstdev(a), statistics.pstdev(b)
    sp = math.sqrt((sa * sa + sb * sb) / 2.0) or 1.0
    cov = sum((x - ma) * (y - mb) for x, y in ps) / len(ps)
    rho = cov / (sa * sb) if sa and sb else float("nan")
    sdd = statistics.pstdev([x - y for x, y in ps])
    return {"d": (ma - mb) / sp, "rho": rho, "sd": sp, "mean_diff": ma - mb, "mean_v": ma, "mean_f": mb,
            "dz": (ma - mb) / sdd if sdd else float("nan")}


def pair_values(ps, thr):
    """Giá trị từng cặp: net (+1/0/-1), nhạy (0/1), xếp hạng (1/0.5/0)."""
    net, sens, rank = [], [], []
    for sv, sf in ps:
        fv, ff = sv > thr, sf > thr
        net.append(1.0 if (fv and not ff) else -1.0 if (ff and not fv) else 0.0)
        sens.append(1.0 if fv != ff else 0.0)
        rank.append(1.0 if sv > sf else 0.5 if sv == sf else 0.0)
    return net, sens, rank


def boot_means(cols, B, rng):
    """Khoảng tin cậy 95% của trung bình cho nhiều cột giá trị từng cặp (lấy mẫu lại theo cặp)."""
    n = len(cols[0])
    sums = [[] for _ in cols]
    for _ in range(B):
        idx = [rng.randrange(n) for _ in range(n)]
        for k, c in enumerate(cols):
            sums[k].append(sum(c[i] for i in idx) / n)
    out = []
    for s in sums:
        s.sort()
        out.append((s[int(0.025 * B)], s[int(0.975 * B) - 1]))
    return out


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2.0 + 1.0
        i = j + 1
    return r


def pearson(x, y):
    mx, my = statistics.mean(x), statistics.mean(y)
    sx = math.sqrt(sum((a - mx) ** 2 for a in x))
    sy = math.sqrt(sum((b - my) ** 2 for b in y))
    if not sx or not sy:
        return float("nan")
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy)


def spearman(x, y):
    return pearson(ranks(x), ranks(y))


def boot_stat(n, fn, B, rng):
    vals = []
    for _ in range(B):
        v = fn([rng.randrange(n) for _ in range(n)])
        if v == v:
            vals.append(v)
    vals.sort()
    if not vals:
        return (float("nan"), float("nan"))
    return (vals[int(0.025 * len(vals))], vals[max(int(0.975 * len(vals)) - 1, 0)])


def ols_slope(x, y):
    mx, my = statistics.mean(x), statistics.mean(y)
    den = sum((a - mx) ** 2 for a in x)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / den if den else float("nan")


# ---------------------------------------------------------------- chỉnh sửa trong cặp
def edit_stats(func_v, func_f):
    """So hai bản theo dòng: phần bị sửa, dòng đầu tiên khác nhau, ánh xạ dòng không đổi, dòng thêm ở bản vá."""
    lv, lf = func_v.split("\n"), func_f.split("\n")
    sm = difflib.SequenceMatcher(None, lv, lf, autojunk=False)
    same, added = {}, set(range(len(lf)))
    for b in sm.get_matching_blocks():
        for k in range(b.size):
            same[b.a + k] = b.b + k
            added.discard(b.b + k)
    first = 0
    while first < min(len(lv), len(lf)) and lv[first] == lf[first]:
        first += 1
    changed = (len(lv) - len(same)) + (len(lf) - len(same))
    return {
        "n_v": len(lv), "n_f": len(lf), "changed": changed, "frac": changed / (len(lv) + len(lf)),
        "first_changed": first, "same": same, "added_f": added,
        "add_only": len(same) == len(lv) and len(lf) > len(lv),
    }


# ---------------------------------------------------------------- mô hình tích luỹ báo nhầm
def fit_accumulate(ks, flags, with_floor):
    """Khớp P(báo) = 1-(1-q0)(1-q)^K bằng dò lưới hợp lý cực đại.  with_floor=False ép q0 = 0."""
    def ll(q0, q):
        t = 0.0
        for k, f in zip(ks, flags):
            p = 1.0 - (1.0 - q0) * (1.0 - q) ** k
            p = min(max(p, 1e-6), 1.0 - 1e-6)
            t += math.log(p) if f else math.log(1.0 - p)
        return t
    q0s = [i / 50.0 for i in range(0, 50)] if with_floor else [0.0]
    qs = [0.0] + [10 ** (-4 + 4 * i / 80.0) for i in range(0, 80)]
    best = max(((ll(q0, q), q0, q) for q0 in q0s for q in qs), key=lambda t: t[0])
    return {"loglik": best[0], "q0": best[1], "q": best[2]}


# ---------------------------------------------------------------- các mục
def sec_normal_model(arms, pairs_of, B, seed):
    rows = []
    for name, ps in pairs_of.items():
        alls = [a for a, _ in ps] + [b for _, b in ps]
        med = statistics.median(alls)
        net, sens, rank = pair_values(ps, med)
        m = moments(ps)
        (nlo, nhi), (slo, shi), (rlo, rhi) = boot_means([net, sens, rank], B, random.Random(seed))
        pc, pr = bvn_quadrants(m["d"], m["rho"]) if m["rho"] == m["rho"] else (float("nan"),) * 2
        rank_pred = Phi(m["d"] / math.sqrt(2.0 * (1.0 - m["rho"]))) if m["rho"] < 1 else float("nan")
        rows.append({
            "arm": name, "n": len(ps), "discrete": len(set(alls)) < 20, "distinct": len(set(alls)),
            "d": m["d"], "rho": m["rho"], "dz": m["dz"],
            "net": 100 * statistics.mean(net), "net_ci": [100 * nlo, 100 * nhi], "net_pred": 100 * (2 * Phi(m["d"] / 2) - 1),
            "sens": 100 * statistics.mean(sens), "sens_ci": [100 * slo, 100 * shi], "sens_pred": 100 * (pc + pr),
            "sens_sheppard": 100 * math.acos(max(min(m["rho"], 1.0), -1.0)) / math.pi,
            "rank": 100 * statistics.mean(rank), "rank_ci": [100 * rlo, 100 * rhi], "rank_pred": 100 * rank_pred,
            "ties": 100 * sum(1 for a, b in ps if a == b) / len(ps),
            "amplify": 1.0 / math.sqrt(2.0 * (1.0 - m["rho"])) if m["rho"] < 1 else float("nan"),
        })
    cont = [r for r in rows if not r["discrete"]]
    inside = lambda r, k: r[k + "_ci"][0] <= r[k + "_pred"] <= r[k + "_ci"][1]
    summary = {
        "n_continuous": len(cont),
        "net_pred_in_ci": sum(inside(r, "net") for r in cont),
        "sens_pred_in_ci": sum(inside(r, "sens") for r in cont),
        "rank_pred_in_ci": sum(inside(r, "rank") for r in cont),
        "mean_abs_err_net": statistics.mean(abs(r["net"] - r["net_pred"]) for r in cont),
        "mean_abs_err_sens": statistics.mean(abs(r["sens"] - r["sens_pred"]) for r in cont),
        "mean_abs_err_rank": statistics.mean(abs(r["rank"] - r["rank_pred"]) for r in cont),
        "spearman_net_vs_d": spearman([r["net"] for r in cont], [r["d"] for r in cont]),
        "spearman_net_vs_rho": spearman([r["net"] for r in cont], [r["rho"] for r in cont]),
        "spearman_sens_vs_rho": spearman([r["sens"] for r in cont], [r["rho"] for r in cont]),
        "spearman_d_vs_rho": spearman([r["d"] for r in cont], [r["rho"] for r in cont]),
        "spearman_rank_vs_dz": spearman([r["rank"] for r in cont], [r["dz"] for r in cont]),
    }
    a_, b_, c_ = summary["spearman_net_vs_rho"], summary["spearman_net_vs_d"], summary["spearman_d_vs_rho"]
    summary["partial_net_vs_rho_given_d"] = (a_ - b_ * c_) / math.sqrt((1 - b_ * b_) * (1 - c_ * c_))
    summary["partial_net_vs_d_given_rho"] = (b_ - a_ * c_) / math.sqrt((1 - a_ * a_) * (1 - c_ * c_))
    # d cần để đạt một mức Net@med theo mô hình
    need = {}
    for target in (10, 14, 25, 44.4):
        lo, hi = 0.0, 5.0
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if 100 * (2 * Phi(mid / 2) - 1) < target else (lo, mid)
        need[str(target)] = hi
    return {"rows": rows, "summary": summary, "d_needed": need}


def sec_new_pairs(changa, B, seed):
    """d và rho trên các nhóm cặp vá mới: mô hình cục bộ trong NEW_PAIR_SCORES (điểm liên tục) và giám khảo LLM mạnh (xác suất p)."""
    out = []
    for name, rel in NEW_PAIR_SCORES:
        p = paths.run_path(*rel.split("/"), "extra_pair_scores.jsonl")
        if not os.path.exists(p):
            continue
        rows = load_jsonl(p)
        for g in ("e7_post", "e5_post"):
            ps = [(r["sv"], r["sf"]) for r in rows if r["source"] == g]
            med = statistics.median([a for a, _ in ps] + [b for _, b in ps])
            net, _, rank = pair_values(ps, med)
            m = moments(ps)
            out.append({"arm": name, "group": g, "n": len(ps), "d": m["d"], "rho": m["rho"], "dz": m["dz"],
                        "net_pred": 100 * (2 * Phi(m["d"] / 2) - 1),
                        "net_med": 100 * statistics.mean(net), "rank": 100 * statistics.mean(rank), "net_verdict": None})
    for arm, pairs in changa.items():
        ps = [(pv, pf) for pv, pf, _, _ in pairs]
        med = statistics.median([a for a, _ in ps] + [b for _, b in ps])
        net, _, rank = pair_values(ps, med)
        m = moments(ps)
        verdict = 100 * statistics.mean((1.0 if (a and not b) else -1.0 if (b and not a) else 0.0) for _, _, a, b in pairs)
        out.append({"arm": "llm_manh:" + arm, "group": arm[:7], "n": len(ps), "d": m["d"], "rho": m["rho"], "dz": m["dz"],
                    "net_pred": 100 * (2 * Phi(m["d"] / 2) - 1),
                    "net_med": 100 * statistics.mean(net), "rank": 100 * statistics.mean(rank), "net_verdict": verdict})
    return out


def sec_ties(pairs_of, ok_of, after_cut, cut_v):
    rows = []
    for name, ps in pairs_of.items():
        alls = [a for a, _ in ps] + [b for _, b in ps]
        if len(set(alls)) < 20:
            continue
        ids = ok_of[name]
        tie = {v for v, (a, b) in zip(ids, ps) if a == b}
        ins = [v for v in ids if v in after_cut]
        outs = [v for v in ids if v not in after_cut]
        rows.append({
            "arm": name, "n": len(ids), "ties": len(tie), "distinct": len(set(alls)), "n_scores": len(alls),
            "n_after_cut": len(ins), "ties_after_cut": sum(1 for v in ins if v in tie),
            "n_other": len(outs), "ties_other": sum(1 for v in outs if v in tie),
            "ties_other_cut_v": sum(1 for v in outs if v in tie and v in cut_v),
        })
    return rows


def sec_dilution(pairs_of, ok_of, edits, exclude, B, seed):
    rows = []
    for name in DILUTION_ARMS:
        if name not in pairs_of:
            continue
        sd = moments(pairs_of[name])["sd"]
        data = [(edits[v]["frac"], edits[v]["changed"], edits[v]["n_v"] + edits[v]["n_f"], abs(a - b) / sd, (a - b) / sd)
                for v, (a, b) in zip(ok_of[name], pairs_of[name]) if v not in exclude and edits[v]["changed"] > 0]
        frac, m, L, y, signed = (list(c) for c in zip(*data))
        n = len(data)
        rng = random.Random(seed)
        sp = spearman(frac, y)
        lo, hi = boot_stat(n, lambda idx: spearman([frac[i] for i in idx], [y[i] for i in idx]), B, rng)

        def slope_of(idx):
            sub = sorted(((frac[i], y[i]) for i in idx), key=lambda t: t[0])
            k = len(sub) // 5
            xs, ys = [], []
            for b in range(5):
                part = sub[b * k:(b + 1) * k] if b < 4 else sub[4 * k:]
                q = sum(t[1] ** 2 for t in part) / (2.0 * len(part))
                if q <= 0:
                    return float("nan")
                xs.append(math.log(statistics.median(t[0] for t in part)))
                ys.append(math.log(q))
            return ols_slope(xs, ys)

        slope = slope_of(range(n))
        slo, shi = boot_stat(n, slope_of, B, rng)
        sub = sorted(zip(frac, y, signed), key=lambda t: t[0])
        k = n // 5
        bins = []
        for b in range(5):
            part = sub[b * k:(b + 1) * k] if b < 4 else sub[4 * k:]
            bins.append({"median_frac": statistics.median(t[0] for t in part), "n": len(part),
                         "local_1_minus_rho": sum(t[1] ** 2 for t in part) / (2.0 * len(part)),
                         "median_abs_diff": statistics.median(t[1] for t in part),
                         "mean_signed_diff": statistics.mean(t[2] for t in part),
                         "rank": 100 * statistics.mean(1.0 if t[2] > 0 else 0.5 if t[2] == 0 else 0.0 for t in part)})
        rows.append({"arm": name, "n": n, "spearman_frac": sp, "spearman_frac_ci": [lo, hi],
                     "spearman_changed_lines": spearman(m, y), "spearman_total_lines": spearman(L, y),
                     "loglog_slope": slope, "loglog_slope_ci": [slo, shi], "bins": bins})
    return rows


def sec_max_pool(lines_by, pairs, edits, tax, B, seed):
    if not lines_by:
        return None
    eq = [abs(r["logit"] - max(r["line_scores"])) < 1e-3 for r in lines_by.values() if r["line_scores"]]
    funcs = [r for r in lines_by.values() if r["line_scores"]]
    n_lines = sum(len(r["line_scores"]) for r in funcs)
    n_blank = sum(1 for r in funcs for x in r["line_scores"] if x <= CUT_SENTINEL)
    out = {"n_functions": len(funcs), "logit_is_max_line_share": 100 * sum(eq) / len(eq),
           "share_lines_without_score": 100 * n_blank / n_lines,
           "spearman_logit_vs_n_lines": spearman([r["logit"] for r in funcs], [math.log(len(r["line_scores"])) for r in funcs]),
           "groups": []}
    for label, sel in (("mọi cặp", lambda v: True),
                       ("bản vá chỉ thêm dòng", lambda v: edits[v]["add_only"]),
                       ("bản vá có xoá hoặc sửa dòng", lambda v: not edits[v]["add_only"])):
        ok = [(v, f) for v, f in pairs if v in lines_by and f in lines_by and sel(v)
              and lines_by[v]["line_scores"] and lines_by[f]["line_scores"]]
        if not ok:
            continue
        rank, arg_added, top_delta, unchanged_abs, max_unch_ge = [], [], [], [], []
        for v, f in ok:
            sv, sf = lines_by[v]["line_scores"], lines_by[f]["line_scores"]
            e = edits[v]
            mv, mf = max(sv), max(sf)
            rank.append(1.0 if mv > mf else 0.5 if mv == mf else 0.0)
            jf = max(range(len(sf)), key=lambda j: sf[j])
            arg_added.append(1.0 if jf in e["added_f"] else 0.0)
            iv = max(range(len(sv)), key=lambda i: sv[i])
            if iv in e["same"] and e["same"][iv] < len(sf) and sf[e["same"][iv]] > CUT_SENTINEL:
                top_delta.append(sf[e["same"][iv]] - sv[iv])
            live = [(i, j) for i, j in e["same"].items() if i < len(sv) and j < len(sf)
                    and sv[i] > CUT_SENTINEL and sf[j] > CUT_SENTINEL]
            d = [abs(sf[j] - sv[i]) for i, j in live]
            if d:
                unchanged_abs.append(statistics.mean(d))
            um = [sf[j] for i, j in live]
            if um:
                max_unch_ge.append(1.0 if max(um) >= mv - 1e-9 else 0.0)
        rng = random.Random(seed)
        (rlo, rhi), = boot_means([rank], B, rng)
        row = {"group": label, "n": len(ok), "rank": 100 * statistics.mean(rank), "rank_ci": [100 * rlo, 100 * rhi],
               "fix_argmax_on_added_line": 100 * statistics.mean(arg_added),
               "mean_abs_change_unchanged_lines": statistics.mean(unchanged_abs) if unchanged_abs else float("nan"),
               "share_max_over_unchanged_lines_not_lower": 100 * statistics.mean(max_unch_ge) if max_unch_ge else float("nan")}
        if top_delta:
            (dlo, dhi), = boot_means([top_delta], B, rng)
            row.update({"n_top_line_unchanged": len(top_delta), "top_line_delta": statistics.mean(top_delta),
                        "top_line_delta_ci": [dlo, dhi],
                        "top_line_lower_share": 100 * sum(1 for x in top_delta if x < 0) / len(top_delta)})
        out["groups"].append(row)
    out["line_score_sd"] = statistics.pstdev([x for r in funcs for x in r["line_scores"] if x > CUT_SENTINEL])
    out["function_score_sd"] = statistics.pstdev([r["logit"] for r in funcs])
    return out


def sec_vds(path):
    """Trên từng dòng của e3: kiểm đẳng thức recall*N_lỗi = N_cặp*Net + FP_bản_vá + N_lẻ*r_lẻ."""
    if not os.path.exists(path):
        return None
    head = open(path, encoding="utf-8").readline()
    m = re.search(r"(\d+) hàm, (\d+) lỗi \(có cặp (\d+), lẻ (\d+)\); lành (\d+)", head)
    n_vul, n_pair, n_single, n_benign = int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5))
    rows = []
    for line in open(path, encoding="utf-8"):
        c = [x.strip() for x in line.split("|")]
        if len(c) < 14 or c[1] not in ("0.5", "1.0", "5.0"):
            continue
        fpr, fnr, r_single, fp_patch, fp_other = float(c[1]), float(c[3]), float(c[5]), float(c[6]), float(c[7])
        pc, pv, pr = float(c[9]), float(c[10]), float(c[12])
        recall = 100.0 - fnr
        identity = 100.0 * (n_pair * (pc - pr) / 100.0 + n_pair * (pv + pr) / 100.0 + n_single * r_single / 100.0) / n_vul
        budget = fpr / 100.0 * n_benign
        bound = 100.0 * (n_pair * (pc - pr) / 100.0 + budget - fp_other + n_single * r_single / 100.0) / n_vul
        rows.append({"arm": c[0], "fpr": fpr, "recall": recall, "identity": identity, "bound": bound,
                     "fp_total": fp_patch + fp_other, "budget": budget})
    return {
        "n_rows": len(rows), "n_vul": n_vul, "n_pair": n_pair, "n_single": n_single, "n_benign": n_benign,
        "max_abs_identity_error": max(abs(r["recall"] - r["identity"]) for r in rows),
        "bound_violations_over_0p5": sum(1 for r in rows if r["recall"] > r["bound"] + 0.5),
        "max_recall_minus_bound": max(r["recall"] - r["bound"] for r in rows),
        "max_fp_over_budget": max(r["fp_total"] - r["budget"] for r in rows),
        "floor_fnr_no_pair_separation": {
            str(f): 100.0 * (1.0 - min(1.0, (f / 100.0 * n_benign + n_single) / n_vul)) for f in (0.5, 1.0, 5.0)},
    }


def sec_pinsker(trials, seed):
    rng = random.Random(seed)
    worst = 0.0
    viol = 0
    for _ in range(trials):
        k = rng.randint(2, 6)
        p = [rng.random() ** 3 for _ in range(k)]
        q = [rng.random() ** 3 for _ in range(k)]
        sp, sq = sum(p), sum(q)
        p, q = [x / sp for x in p], [x / sq for x in q]
        tv = 0.5 * sum(abs(a - b) for a, b in zip(p, q))
        jsd = 0.0
        for a, b in zip(p, q):
            mm = (a + b) / 2
            if a > 0:
                jsd += 0.5 * a * math.log(a / mm)
            if b > 0:
                jsd += 0.5 * b * math.log(b / mm)
        bound = math.sqrt(2 * jsd)
        viol += tv > bound + 1e-12
        if bound > 0:
            worst = max(worst, tv / bound)
    return {"trials": trials, "violations": viol, "max_tv_over_bound": worst,
            "min_info_nats_for_net": {str(t): (t / 100.0) ** 2 / 2.0 for t in (14, 26.7, 44.4)}}


def sec_accumulate(arms, by, pairs, B, seed):
    rows = []
    for name in LLM_ARMS:
        if name not in arms:
            continue
        s = arms[name]
        for side, pick in (("bản vá", 1), ("bản lỗi", 0)):
            ids = [p[pick] for p in pairs if p[pick] in s]
            ks = [len(RE_SINK.findall(by[i]["func"])) + len(RE_IDX.findall(by[i]["func"])) for i in ids]
            flags = [s[i] > 0 for i in ids]
            chars = [by[i]["chars"] for i in ids]
            fl = [1.0 if f else 0.0 for f in flags]
            n = len(ids)
            rng = random.Random(seed)
            sp = spearman(ks, fl)
            lo, hi = boot_stat(n, lambda idx: spearman([ks[i] for i in idx], [fl[i] for i in idx]), B, rng)
            a = fit_accumulate(ks, flags, with_floor=False)
            b = fit_accumulate(ks, flags, with_floor=True)
            rate = sum(fl) / n
            ll_const = sum(math.log(rate) if f else math.log(1 - rate) for f in flags) if 0 < rate < 1 else 0.0
            order = sorted(range(n), key=lambda i: ks[i])
            k5 = n // 5
            bins = []
            for q in range(5):
                part = order[q * k5:(q + 1) * k5] if q < 4 else order[4 * k5:]
                km = statistics.median(ks[i] for i in part)
                bins.append({"median_K": km, "n": len(part), "flag_rate": 100 * sum(fl[i] for i in part) / len(part),
                             "pred_no_floor": 100 * statistics.mean(1 - (1 - a["q"]) ** ks[i] for i in part),
                             "pred_floor": 100 * statistics.mean(1 - (1 - b["q0"]) * (1 - b["q"]) ** ks[i] for i in part)})
            rows.append({"arm": name, "side": side, "n": n, "flag_rate": 100 * rate, "median_K": statistics.median(ks),
                         "spearman_flag_K": sp, "spearman_flag_K_ci": [lo, hi], "spearman_flag_chars": spearman(chars, fl),
                         "fit_no_floor": a, "fit_floor": b, "loglik_constant": ll_const, "bins": bins})
    return rows


def sec_centering(pairs_of):
    rows = []
    for name in ("lora_5f", "head_only_5f", "q25_probe_lenorth", "mbert_pv1"):
        if name not in pairs_of:
            continue
        ps = pairs_of[name]
        alls = [a for a, _ in ps] + [b for _, b in ps]
        m = moments(ps)
        rows.append({"arm": name, "mean_v": m["mean_v"], "mean_f": m["mean_f"], "sd": m["sd"],
                     "median_all": statistics.median(alls), "share_above_0": 100 * sum(1 for x in alls if x > 0) / len(alls),
                     "share_abs_below_quarter_sd": 100 * sum(1 for x in alls if abs(x) < 0.25 * m["sd"]) / len(alls)})
    return rows


def sec_sample_size(changa, contrasts):
    rows = []
    for arm, pairs in changa.items():
        vals = [(1.0 if (a and not b) else -1.0 if (b and not a) else 0.0) for _, _, a, b in pairs]
        sd = statistics.pstdev(vals)
        rows.append({"what": "Net của một nhánh: " + arm, "n": len(vals), "sd_per_pair": sd,
                     "se_at_n": 100 * sd / math.sqrt(len(vals)), "n_for_plus10_power80": math.ceil((2.80 * sd / 0.10) ** 2)})
    for label, diffs in contrasts.items():
        sd = statistics.pstdev(diffs)
        rows.append({"what": "hiệu hai nhánh trên cùng cặp: " + label, "n": len(diffs), "sd_per_pair": sd,
                     "se_at_n": 100 * sd / math.sqrt(len(diffs)), "n_for_plus10_power80": math.ceil((2.80 * sd / 0.10) ** 2)})
    return rows


# ---------------------------------------------------------------- nạp dữ liệu
def load_changa():
    """Kết quả giám khảo LLM mạnh (Chặng A): {nhánh: [(p_v, p_f, báo_v, báo_f, sha)]}, cộng hiệu từng cặp giữa các nhánh."""
    mod = _load_module(str(G5 / "score_changa.py"), "score_changa")
    arms, by_sha = {}, {}
    for arm in ("e7_post_code", "e5_post_code", "e7_post_ctx", "e7_post_fakectx", "e5_post_ctx"):
        key_path, out_dir = G5 / "changa_keys" / f"{arm}_key.json", G5 / "changa_out" / arm
        if not key_path.exists() or not out_dir.is_dir():
            continue
        items = json.load(open(key_path, encoding="utf-8"))["items"]
        res, _ = mod.load_arm_res(str(out_dir), items)
        d = {}
        for fid, it in items.items():
            if fid in res:
                d.setdefault(it["sha"], {})[it["target"]] = res[fid]
        by_sha[arm] = {s: (mod.pval(x[1]), mod.pval(x[0]), mod.is_vuln(x[1]), mod.is_vuln(x[0]))
                       for s, x in d.items() if 1 in x and 0 in x}
        arms[arm] = [by_sha[arm][s] for s in sorted(by_sha[arm])]
    net = lambda t: 1.0 if (t[2] and not t[3]) else -1.0 if (t[3] and not t[2]) else 0.0
    contrasts = {}
    for a, b in (("e7_post_ctx", "e7_post_code"), ("e7_post_ctx", "e7_post_fakectx"), ("e5_post_ctx", "e5_post_code")):
        if a in by_sha and b in by_sha:
            contrasts[f"{a} - {b}"] = [net(by_sha[a][s]) - net(by_sha[b][s]) for s in sorted(by_sha[a]) if s in by_sha[b]]
    return {k: v for k, v in arms.items() if k.endswith("_code")}, contrasts


# ---------------------------------------------------------------- in
def f1(x):
    return "–" if x is None or x != x else f"{x:.1f}"


def ci(c, sign=False):
    return f"[{c[0]:+.1f}; {c[1]:+.1f}]" if sign else f"[{c[0]:.1f}; {c[1]:.1f}]"


def format_md(rep):
    L = ["# Kiểm lại các công thức giải thích mức hàm bằng dữ liệu đã lưu", "",
         "Sinh bởi `check_pair_math.py`. Không sửa tay; sửa script rồi chạy lại. Chỉ đọc file điểm đã lưu, 0 CU.",
         "Ký hiệu: `d` = (trung bình điểm bản lỗi − bản vá) / độ lệch chuẩn gộp; `rho` = tương quan điểm hai bản của một cặp.",
         "Khoảng tin cậy 95% lấy mẫu lại theo cặp. \"Rời\" = điểm có dưới 20 giá trị khác nhau (mô hình chuẩn không áp được).", ""]
    s1 = rep["normal_model"]
    L += ["## 1. Mô hình chuẩn hai biến so với số đo (564 cặp test PrimeVul)", "",
          "Dự đoán: Net@med = 2·Φ(d/2) − 1; xếp hạng cặp = Φ(d/√(2(1−rho))); độ nhạy tính bằng tích phân chuẩn hai biến.", "",
          "| Nhánh | d | rho | d_z | Net@med đo [CI] | dự đoán | Độ nhạy đo [CI] | dự đoán | arccos(rho)/π | Xếp hạng đo [CI] | dự đoán | Hoà % |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in s1["rows"]:
        tag = " (rời)" if r["discrete"] else ""
        L.append(f"| `{r['arm']}`{tag} | {r['d']:+.3f} | {r['rho']:.4f} | {r['dz']:+.2f} | {r['net']:+.1f} {ci(r['net_ci'], True)} | {r['net_pred']:+.1f} | "
                 f"{r['sens']:.1f} {ci(r['sens_ci'])} | {f1(r['sens_pred'])} | {f1(r['sens_sheppard'])} | "
                 f"{r['rank']:.1f} {ci(r['rank_ci'])} | {f1(r['rank_pred'])} | {r['ties']:.1f} |")
    sm = s1["summary"]
    L += ["", f"Trên {sm['n_continuous']} nhánh điểm liên tục: dự đoán nằm trong khoảng tin cậy của số đo ở "
          f"{sm['net_pred_in_ci']} nhánh (Net@med), {sm['sens_pred_in_ci']} nhánh (độ nhạy), {sm['rank_pred_in_ci']} nhánh (xếp hạng). "
          f"Sai số tuyệt đối trung bình: {sm['mean_abs_err_net']:.1f} / {sm['mean_abs_err_sens']:.1f} / {sm['mean_abs_err_rank']:.1f} điểm.", "",
          "`d_z` = trung bình (sv − sf) / độ lệch chuẩn của (sv − sf): cỡ hiệu ứng **trong cặp**. Liên hệ: d = d_z · √(2(1 − rho)).", ""]
    L += ["## 2. Net@med đi theo d hay theo rho", "",
          f"Tương quan hạng giữa các nhánh liên tục: Net@med với d = {sm['spearman_net_vs_d']:+.2f}; "
          f"Net@med với rho = {sm['spearman_net_vs_rho']:+.2f}; độ nhạy với rho = {sm['spearman_sens_vs_rho']:+.2f}; "
          f"d với rho = {sm['spearman_d_vs_rho']:+.2f}; xếp hạng với d_z = {sm['spearman_rank_vs_dz']:+.2f}. "
          f"Tương quan riêng phần: Net@med với d khi giữ rho = {sm['partial_net_vs_d_given_rho']:+.2f}; "
          f"Net@med với rho khi giữ d = {sm['partial_net_vs_rho_given_d']:+.2f} ({sm['n_continuous']} nhánh, chỉ để tham khảo).", "",
          "d cần theo mô hình: " + "; ".join(f"Net@med +{k} → d ≥ {v:.3f}" for k, v in s1["d_needed"].items()) + ".", "",
          "Trên cặp vá mới (điểm của mô hình cục bộ là điểm liên tục; của giám khảo LLM mạnh là xác suất p nó tự khai, Chặng A). "
          "Các dòng `*_5e` và `modernbert_5a` lấy từ lượt B1 (5h); `probe_std_5e`, `probe_pair_margin_5e`, `length_only_5e` là dòng tham khảo:", "",
          "| Nhánh | Nhóm | n | d | rho | d_z | Xếp hạng | Net@med đo | Net@med dự đoán từ d | Net theo phán quyết |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in rep["new_pairs"]:
        L.append(f"| `{r['arm']}` | {r['group']} | {r['n']} | {r['d']:+.3f} | {r['rho']:.3f} | {r['dz']:+.2f} | {r['rank']:.1f} | "
                 f"{r['net_med']:+.1f} | {r['net_pred']:+.1f} | "
                 f"{'–' if r['net_verdict'] is None else format(r['net_verdict'], '+.1f')} |")
    L += ["", "## 3. Cặp hoà điểm và việc cắt ở 2048 token", "",
          f"\"Vá sau chỗ cắt\" = dòng đầu tiên khác nhau nằm sau dòng cuối mà mô hình Qwen còn đọc được ở bản lỗi "
          f"(theo `qwen_line_occlusion_scores.jsonl` của 5f): {rep['ties_meta']['n_after_cut']} / {rep['ties_meta']['n_pairs']} cặp; "
          f"bản lỗi bị cắt: {rep['ties_meta']['n_cut_v']} cặp. Với ModernBERT (cửa sổ khác) cột này chỉ để tham khảo.", "",
          "| Nhánh | Hoà / n | Hoà trong nhóm vá sau chỗ cắt | Hoà ở các cặp còn lại | trong đó bản lỗi bị cắt | Số giá trị điểm khác nhau / số hàm |",
          "|---|---:|---:|---:|---:|---:|"]
    for r in rep["ties"]:
        L.append(f"| `{r['arm']}` | {r['ties']} / {r['n']} | {r['ties_after_cut']} / {r['n_after_cut']} | {r['ties_other']} / {r['n_other']} | {r['ties_other_cut_v']} | {r['distinct']} / {r['n_scores']} |")
    L += ["", "## 4. \"Pha loãng\": chênh điểm trong cặp theo phần hàm bị sửa", "",
          "Chỉ các cặp không thuộc nhóm vá sau chỗ cắt. Phần bị sửa = số dòng khác nhau / tổng số dòng hai bản. "
          "Chênh = |sv − sf| / độ lệch chuẩn gộp. Giả thuyết pha loãng dự đoán độ dốc log–log của (chênh²/2) theo phần bị sửa bằng 2.", "",
          "| Nhánh | n | Spearman(chênh, phần bị sửa) [CI] | với số dòng sửa | với tổng số dòng | Độ dốc log–log [CI] |", "|---|---:|---:|---:|---:|---:|"]
    for r in rep["dilution"]:
        L.append(f"| `{r['arm']}` | {r['n']} | {r['spearman_frac']:+.2f} [{r['spearman_frac_ci'][0]:+.2f}; {r['spearman_frac_ci'][1]:+.2f}] | "
                 f"{r['spearman_changed_lines']:+.2f} | {r['spearman_total_lines']:+.2f} | "
                 f"{r['loglog_slope']:+.2f} [{r['loglog_slope_ci'][0]:+.2f}; {r['loglog_slope_ci'][1]:+.2f}] |")
    L += ["", "Chênh trung vị theo năm nhóm phần bị sửa (từ ít tới nhiều):", "", "| Nhánh | " + " | ".join(f"nhóm {i}" for i in range(1, 6)) + " |", "|---|" + "---:|" * 5]
    for r in rep["dilution"]:
        L.append(f"| `{r['arm']}` | " + " | ".join(f"{b['median_abs_diff']:.3f} (sửa {100 * b['median_frac']:.1f}%)" for b in r["bins"]) + " |")
    L += ["", "Hiệu có dấu (sv − sf) / độ lệch chuẩn gộp, trung bình theo nhóm, và xếp hạng cặp trong nhóm:", "",
          "| Nhánh | " + " | ".join(f"nhóm {i}" for i in range(1, 6)) + " |", "|---|" + "---:|" * 5]
    for r in rep["dilution"]:
        L.append(f"| `{r['arm']}` | " + " | ".join(f"{b['mean_signed_diff']:+.3f} (hạng {b['rank']:.0f})" for b in r["bins"]) + " |")
    mp = rep["max_pool"]
    if mp:
        L += ["", "## 5. ModernBERT (5a): gộp max và bản vá thêm dòng", "",
              f"Điểm hàm đúng bằng max điểm dòng ở {mp['logit_is_max_line_share']:.1f}% trong {mp['n_functions']} hàm. "
              f"Spearman(điểm hàm, log số dòng) = {mp['spearman_logit_vs_n_lines']:+.2f}. Độ lệch chuẩn: điểm dòng {mp['line_score_sd']:.3f}, "
              f"điểm hàm {mp['function_score_sd']:.3f}. {mp['share_lines_without_score']:.1f}% số dòng không có điểm "
              "(giá trị đánh dấu −1e9: dòng trống hoặc ngoài cửa sổ) và bị bỏ khỏi các cột về dòng.", "",
              "| Nhóm cặp | n | Xếp hạng cặp [CI] | Dòng cao nhất của bản vá là dòng thêm | Dòng không đổi: đổi điểm trung bình | max trên dòng không đổi không thấp hơn max bản lỗi | Dòng cao nhất của bản lỗi (nếu còn): đổi điểm [CI] | bị hạ điểm |",
              "|---|---:|---:|---:|---:|---:|---:|---:|"]
        for g in mp["groups"]:
            td = (f"{g['top_line_delta']:+.3f} [{g['top_line_delta_ci'][0]:+.3f}; {g['top_line_delta_ci'][1]:+.3f}] (n={g['n_top_line_unchanged']})"
                  if "top_line_delta" in g else "–")
            L.append(f"| {g['group']} | {g['n']} | {g['rank']:.1f} {ci(g['rank_ci'])} | {g['fix_argmax_on_added_line']:.1f}% | "
                     f"{g['mean_abs_change_unchanged_lines']:.3f} | {g['share_max_over_unchanged_lines_not_lower']:.1f}% | {td} | "
                     f"{f1(g.get('top_line_lower_share'))}% |")
    v = rep["vds"]
    if v:
        L += ["", "## 6. Đẳng thức nối VD-S với Net", "",
              f"recall × {v['n_vul']} = {v['n_pair']} × Net + (số bản vá bị báo) + {v['n_single']} × recall hàm lẻ. "
              f"Trên {v['n_rows']} dòng của `e3_vds_coupling.out.txt`: sai lệch lớn nhất {v['max_abs_identity_error']:.2f} điểm recall "
              f"(file gốc làm tròn 0.1). Chặn trên dùng ngân sách báo động giả: vượt quá 0.5 điểm ở {v['bound_violations_over_0p5']} dòng "
              f"(recall − chặn lớn nhất {v['max_recall_minus_bound']:+.2f}; số báo động giả vượt ngân sách nhiều nhất {v['max_fp_over_budget']:+.1f} hàm, do điểm trùng ngưỡng).", "",
              "Sàn của VD-S khi Net = 0 và bắt hết hàm lỗi lẻ: " +
              "; ".join(f"FPR {k}% → FNR ≥ {x:.1f}%" for k, x in v["floor_fnr_no_pair_separation"].items()) + "."]
    p = rep["pinsker"]
    L += ["", "## 7. Chặn Net ≤ TV ≤ √(2·I)", "",
          f"{p['trials']} cặp phân phối ngẫu nhiên: {p['violations']} lần vi phạm; TV / √(2·I) lớn nhất {p['max_tv_over_bound']:.3f}. "
          "Chặn đúng, nhưng I không đo được trên dữ liệu; chỉ có chiều ngược: một bộ chấm đạt Net thì I ≥ Net²/2. "
          + "; ".join(f"Net +{k} → I ≥ {x:.4f} nat" for k, x in p["min_info_nats_for_net"].items()) + ".",
          "", "## 8. Mô hình tích luỹ báo nhầm 1 − (1 − q)^K trên LLM nhỏ", "",
          "K = số lời gọi hàm nhạy cảm + số biểu thức chỉ số mảng trong hàm (biểu thức của e4). Báo = điểm > 0. "
          "Ba mô hình: không sàn (K = 0 thì không báo), có sàn q0, và tỉ lệ hằng. Hợp lý log càng gần 0 càng khớp.", "",
          "| Nhánh | Bản | n | Tỉ lệ báo | Spearman(báo, K) [CI] | Spearman(báo, ký tự) | q không sàn | LL không sàn | q0, q có sàn | LL có sàn | LL hằng |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in rep["accumulate"]:
        L.append(f"| `{r['arm']}` | {r['side']} | {r['n']} | {r['flag_rate']:.1f}% | {r['spearman_flag_K']:+.2f} "
                 f"[{r['spearman_flag_K_ci'][0]:+.2f}; {r['spearman_flag_K_ci'][1]:+.2f}] | {r['spearman_flag_chars']:+.2f} | "
                 f"{r['fit_no_floor']['q']:.3f} | {r['fit_no_floor']['loglik']:.1f} | {r['fit_floor']['q0']:.2f}, {r['fit_floor']['q']:.4f} | "
                 f"{r['fit_floor']['loglik']:.1f} | {r['loglik_constant']:.1f} |")
    L += ["", "Tỉ lệ báo trên bản vá theo năm nhóm K (đo / dự đoán không sàn / dự đoán có sàn):", "",
          "| Nhánh | " + " | ".join(f"nhóm {i}" for i in range(1, 6)) + " |", "|---|" + "---:|" * 5]
    for r in rep["accumulate"]:
        if r["side"] != "bản vá":
            continue
        L.append(f"| `{r['arm']}` | " + " | ".join(
            f"K≈{b['median_K']:.0f}: {b['flag_rate']:.0f} / {b['pred_no_floor']:.0f} / {b['pred_floor']:.0f}" for b in r["bins"]) + " |")
    L += ["", "## 9. Điểm có bị kéo về 0 không", "",
          "| Nhánh | Trung bình bản lỗi | Trung bình bản vá | Độ lệch chuẩn gộp | Trung vị | % điểm > 0 | % điểm trong ±0,25 độ lệch chuẩn quanh 0 |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    for r in rep["centering"]:
        L.append(f"| `{r['arm']}` | {r['mean_v']:+.3f} | {r['mean_f']:+.3f} | {r['sd']:.3f} | {r['median_all']:+.3f} | "
                 f"{r['share_above_0']:.1f} | {r['share_abs_below_quarter_sd']:.1f} |")
    L += ["", "## 10. Cỡ mẫu", "",
          "Số cặp cần để một hiệu thật +10 điểm Net có lực 80% ở mức 5% hai phía: n = (2,80 × độ lệch chuẩn từng cặp / 0,10)².", "",
          "| Đại lượng | n hiện có | Độ lệch chuẩn từng cặp | Sai số chuẩn ở n đó (điểm) | n cần |", "|---|---:|---:|---:|---:|"]
    for r in rep["sample_size"]:
        L.append(f"| {r['what']} | {r['n']} | {r['sd_per_pair']:.3f} | {r['se_at_n']:.1f} | {r['n_for_plus10_power80']} |")
    L += ["", "## Nguồn", ""] + [f"- {s}" for s in rep["sources"]]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(paths.run_dir(RUN)))
    ap.add_argument("--B", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()

    e1 = _load_module(str(G5 / "e1_cross_arm.py"), "e1_cross_arm")
    rows = load_jsonl(os.path.join(str(paths.EXP5), "inputs", "pv_test_pairs.jsonl"))
    by = {r["idx"]: r for r in rows}
    pairs = [(r["idx"], r["pair_idx"]) for r in rows if r["target"] == 1 and r["pair_idx"] in by]

    arms, pairs_of, ok_of = {}, {}, {}
    for name, rel, _ in list(e1.ARMS) + EXTRA_ARMS:
        s = e1.load_scores(rel)
        if s is None:
            continue
        arms[name] = s
        ok = [(v, f) for v, f in pairs if v in s and f in s]
        ok_of[name] = [v for v, _ in ok]
        pairs_of[name] = [(s[v], s[f]) for v, f in ok]

    edits = {v: edit_stats(by[v]["func"], by[f]["func"]) for v, f in pairs}
    occ_path = paths.run_path("gd3_2_lora_siamese_bf16", "qwen_line_occlusion_scores.jsonl")
    after_cut, cut_v = set(), set()
    if os.path.exists(occ_path):
        for r in load_jsonl(occ_path):
            if r["idx"] in edits and r["cut"]:
                cut_v.add(r["idx"])
                covered = sum(1 for x in r["occ_scores"] if x > CUT_SENTINEL)
                if edits[r["idx"]]["first_changed"] >= covered:
                    after_cut.add(r["idx"])

    lines_path = paths.run_path("eval_pv1_best", "primevul_pair_lines.jsonl")
    lines_by = {r["idx"]: r for r in load_jsonl(lines_path)} if os.path.exists(lines_path) else {}
    tax_path = paths.run_path("patch_taxonomy", "test_pairs.jsonl")
    tax = {t["idx"]: t for t in load_jsonl(tax_path)} if os.path.exists(tax_path) else {}
    changa, contrasts = load_changa()
    changa5 = {k: [(pv, pf, a_, b_) for pv, pf, a_, b_ in v] for k, v in changa.items()}

    rep = {
        "normal_model": sec_normal_model(arms, pairs_of, a.B, a.seed),
        "new_pairs": sec_new_pairs(changa5, a.B, a.seed),
        "ties_meta": {"n_pairs": len(pairs), "n_after_cut": len(after_cut), "n_cut_v": len(cut_v)},
        "ties": sec_ties(pairs_of, ok_of, after_cut, cut_v),
        "dilution": sec_dilution(pairs_of, ok_of, edits, after_cut, min(a.B, 500), a.seed),
        "max_pool": sec_max_pool(lines_by, pairs, edits, tax, a.B, a.seed),
        "vds": sec_vds(str(G5 / "e3_vds_coupling.out.txt")),
        "pinsker": sec_pinsker(20000, a.seed),
        "accumulate": sec_accumulate(arms, by, pairs, min(a.B, 500), a.seed),
        "centering": sec_centering(pairs_of),
        "sample_size": sec_sample_size(changa5, contrasts),
        "sources": [
            "`inputs/pv_test_pairs.jsonl` (564 cặp test PrimeVul, có mã)",
            "`primevul_test_scores.jsonl` của từng nhánh (danh sách ở `thu_nghiem/5g_cham_mu_llm_manh/e1_cross_arm.py`, thêm hai nhánh 5f)",
            "`thu_nghiem/5f_qwen7b_tang2_lora/results/gd3_2_lora_siamese_bf16/qwen_line_occlusion_scores.jsonl` (dòng nào còn trong cửa sổ 2048 token)",
            "`thu_nghiem/5a_modernbert_dinh_vi_dong/results/eval_pv1_best/primevul_pair_lines.jsonl` (điểm từng dòng)",
            "`thu_nghiem/5g_cham_mu_llm_manh/e3_vds_coupling.out.txt`, `changa_out/`, `changa_keys/` (chỉ dùng để chấm)",
            "`extra_pair_scores.jsonl` của hai lượt 5f và của hai lượt B1 trong 5h (148 cặp vá mới)",
            f"B = {a.B} (mục 4 và 8: {min(a.B, 500)}), hạt giống {a.seed}",
        ],
    }
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "kiem_cong_thuc.json"), "w", encoding="utf-8") as fh:
        json.dump(rep, fh, ensure_ascii=False, indent=1)
    with open(os.path.join(a.out, "kiem_cong_thuc.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(format_md(rep))
    print("KIEM_CONG_THUC_DONE", os.path.join(a.out, "kiem_cong_thuc.md"))


if __name__ == "__main__":
    main()
