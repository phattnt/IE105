"""E3: VD-S trên toàn tập test bị ràng buộc bởi khả năng phân biệt cặp như thế nào (0 CU).

Ý tưởng: trong 25.216 hàm lành của tập test PrimeVul có 562 hàm là BẢN ĐÃ VÁ của một hàm có lỗ hổng
cũng nằm trong tập test.  VD-S đo FNR tại FPR 0,5%, tức chỉ cho phép ~126 báo động giả.  Nếu máy dò
không tách được bản lỗi với bản vá thì cứ bắt một hàm lỗi (có cặp) là phải trả một báo động giả.

Script đo trên các file điểm đã lưu (fulltest_scores.jsonl: 1.126 hàm cặp + 131 hàm lỗi lẻ + 2.000 hàm
lành lấy mẫu, trọng số 12,327):
  * ngưỡng tại FPR 0,5% (có trọng số), FNR tại đó (= VD-S), tách theo hàm lỗi có cặp / không cặp;
  * báo động giả tại ngưỡng đó đến từ bản vá hay từ hàm lành khác;
  * phản thực: nếu bỏ 562 bản vá khỏi tập lành thì VD-S là bao nhiêu;
  * kết cục cặp (P-C/P-V/P-B/P-R) tại đúng ngưỡng VD-S.

Chạy từ exp5_line_labels:  python thu_nghiem/5g_cham_mu_llm_manh/e3_vds_coupling.py
Chỉ dùng thư viện chuẩn.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))  # experiments/exp5_line_labels
import sys  # noqa: E402
sys.path.insert(0, ROOT)
import paths  # noqa: E402  (run name -> thu_nghiem/<experiment>/results)


def jl(p):
    with open(p, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def main():
    man = json.load(open(os.path.join(ROOT, "inputs", "fulltest_manifest.json"), encoding="utf-8"))
    wB = man["strata"]["B"]["weight"]
    sampled_b = set(man["sampled_benign_idx"])
    rest_v = set(man["rest_vulnerable_idx"])
    prow = jl(os.path.join(ROOT, "inputs", "pv_test_pairs.jsonl"))
    by = {}
    for r in prow:
        by.setdefault(r["idx"], r)
    pairs = [(r["idx"], r["pair_idx"]) for r in prow if r["target"] == 1 and r["pair_idx"] in by]
    twin_ids = {r["idx"] for r in prow if r["target"] == 0}
    paired_v = {r["idx"] for r in prow if r["target"] == 1}
    n_twin = len(twin_ids)
    n_b_other = man["strata"]["B"]["n"]
    benign_mass = n_twin + n_b_other
    n_vul = len(paired_v) + len(rest_v)
    print(f"tập test đầy đủ: {man['n_full']} hàm, {man['n_full_vulnerable']} lỗi "
          f"(có cặp {len(paired_v)}, lẻ {len(rest_v)}); lành {benign_mass} = bản vá {n_twin} + khác {n_b_other}")
    print(f"bản vá chiếm {n_twin / benign_mass * 100:.2f}% khối lượng hàm lành")
    for fpr in (0.005, 0.01, 0.05):
        bud = fpr * benign_mass
        print(f"  ngân sách báo động giả ở FPR {fpr * 100:.1f}%: {bud:.1f} hàm; "
              f"trần recall của máy dò KHÔNG tách được cặp (bắt 1 hàm lỗi có cặp = trả 1 báo động giả, "
              f"bắt hết hàm lỗi lẻ miễn phí): {(min(bud, len(paired_v)) + len(rest_v)) / n_vul * 100:.1f}% "
              f"-> FNR >= {100 - (min(bud, len(paired_v)) + len(rest_v)) / n_vul * 100:.1f}%")

    arms = {}
    base = paths.run_path("gd3_1_probe_qwen25_7b", "scores")
    for a in sorted(os.listdir(base)):
        fp = os.path.join(base, a, "fulltest_scores.jsonl")
        if os.path.exists(fp):
            arms[a] = {r["idx"]: r["logit"] for r in jl(fp)}

    hdr = ("arm", "FPR%", "ngưỡng", "FNR%", "rec cặp%", "rec lẻ%", "FP bản vá", "FP khác", "%FP là bản vá",
           "P-C", "P-V", "P-B", "P-R", "FNR% nếu bỏ bản vá")
    print("\n" + " | ".join(hdr))
    for name, sc in arms.items():
        ids = list(sc)
        miss = [i for i in list(paired_v) + list(rest_v) + list(twin_ids) + list(sampled_b) if i not in sc]
        if miss:
            print(f"{name}: thiếu {len(miss)} hàm, bỏ qua")
            continue
        ben = [(sc[i], 1.0, "twin") for i in twin_ids] + [(sc[i], wB, "other") for i in sampled_b]
        vul_p = [sc[i] for i in paired_v]
        vul_u = [sc[i] for i in rest_v]

        def thr_at(items, total, fpr):
            # ngưỡng nhỏ nhất sao cho khối lượng lành có điểm > ngưỡng <= fpr * total
            bud = fpr * total
            srt = sorted(items, key=lambda x: -x[0])
            acc, t = 0.0, float("inf")
            k = 0
            while k < len(srt):
                j = k
                grp = 0.0
                while j < len(srt) and srt[j][0] == srt[k][0]:   # các điểm bằng nhau đi cùng nhau
                    grp += srt[j][1]
                    j += 1
                if acc + grp > bud + 1e-9:
                    break
                acc += grp
                k = j
            t = srt[k][0] if k < len(srt) else -float("inf")     # flag = score > t
            return t, acc

        for fpr in (0.005, 0.01, 0.05):
            t, acc = thr_at(ben, benign_mass, fpr)
            fp_twin = sum(1 for i in twin_ids if sc[i] > t)
            fp_other = sum(wB for i in sampled_b if sc[i] > t)
            rp = sum(1 for s in vul_p if s > t)
            ru = sum(1 for s in vul_u if s > t)
            fnr = 100 - (rp + ru) / n_vul * 100
            c = v = b = r = 0
            for vi, fi in pairs:
                a_, b_ = sc[vi] > t, sc[fi] > t
                if a_ and not b_:
                    c += 1
                elif a_ and b_:
                    v += 1
                elif not a_ and not b_:
                    b += 1
                else:
                    r += 1
            n = len(pairs)
            # phản thực: tập lành không có bản vá
            t2, _ = thr_at([x for x in ben if x[2] == "other"], n_b_other, fpr)
            rp2 = sum(1 for s in vul_p if s > t2)
            ru2 = sum(1 for s in vul_u if s > t2)
            fnr2 = 100 - (rp2 + ru2) / n_vul * 100
            tot_fp = fp_twin + fp_other
            print(f"{name} | {fpr * 100:.1f} | {t:+.3f} | {fnr:.1f} | {rp / len(vul_p) * 100:.1f} | {ru / len(vul_u) * 100:.1f} | "
                  f"{fp_twin} | {fp_other:.0f} | {(fp_twin / tot_fp * 100 if tot_fp else 0):.0f} | "
                  f"{c / n * 100:.1f} | {v / n * 100:.1f} | {b / n * 100:.1f} | {r / n * 100:.1f} | {fnr2:.1f}")

    # Điều kiện cần về P-C tại ngưỡng nghiêm ngặt để đạt một mức VD-S cho trước
    print("\nĐiều kiện cần: recall = [N_cặp*(P-C + P-V) + N_lẻ*r_lẻ] / N_lỗi, với N_cặp*(P-V + P-R) + FP_khác <= ngân sách.")
    bud = 0.005 * benign_mass
    np_, nu = len(paired_v), len(rest_v)
    for target_fnr in (80, 70, 60, 50, 40, 30):
        need = (100 - target_fnr) / 100 * n_vul
        line = []
        for r_u in (1.0, 0.5, 0.25):
            # tốt nhất: dùng hết ngân sách cho P-V (mỗi báo động giả là bản vá mua được một hàm lỗi)
            pc = (need - bud - nu * r_u) / np_
            line.append(f"r_lẻ={r_u:.2f}: P-C >= {max(pc, 0) * 100:.1f}%")
        print(f"  VD-S (FNR@0,5%) <= {target_fnr}%  cần  " + ";  ".join(line))


if __name__ == "__main__":
    main()
