# R1 — Digest exp1–4, exp6 và các báo cáo exp5 (trọng tâm: mức hàm)

Viết ngày 2026-11-21 bởi nhánh R1. Chỉ đọc repo, không sửa file nào khác, không dùng web.
Không đọc lại `PLAN_V2_AUDIT_AND_DESIGN.md` và `PLAN_V3_BREAKTHROUGH.md` (bạn đã đọc).

## 0. Quy ước đọc file này

**Viết tắt đường dẫn** (tất cả tính từ gốc repo `C:\Users\kakushi\Documents\GitHub\IE105\`):

| Viết tắt | Đường dẫn đầy đủ |
|---|---|
| `X1/` | `experiments/exp1_linevul_on_primevul/` |
| `X2/` | `experiments/exp2_context_strategies/` |
| `X3/` | `experiments/exp3_pilot_train/` |
| `X4/` | `experiments/exp4_secvuleval/` |
| `X6/` | `experiments/exp6_openvul_line_audit/` |
| `E5/` | `experiments/exp5_line_labels/` |
| `R/` | `experiments/exp5_line_labels/results/` |
| `SL/<tag>/` | `R/slide_ModernBERT-base_2048_<tag>/` |

**Nhãn nguồn.** "JSON" = số lấy trực tiếp từ file kết quả. "chỉ có trong tài liệu" = số chỉ xuất hiện trong file `.md`, tôi không tìm thấy file kết quả tương ứng trong repo. "nhận xét R1" = suy ra của tôi từ số, không phải kết luận của tài liệu.

**Định nghĩa metric dùng trong repo** (đọc từ code, không phải từ tài liệu):

- Cặp (vulnerable v, fixed f), "flagged" = score > ngưỡng. P-C: v flagged, f không. P-V: cả hai flagged. P-B: cả hai không. P-R: f flagged, v không. Net = P-C − P-R. (`E5/pair_protocol.py` dòng 62–70.)
- `t0`: ngưỡng 0 (với LLM là phán quyết của chính model). `t_median`: ngưỡng = trung vị mọi score trong tập con. Docstring gọi đây là "flag rate 50%", nhưng score LLM rời rạc nên flag rate thực tại `t_median` chỉ 5.9–47.9% (xem mục 9, điểm 7).
- `rank_acc`: 1 / 0.5 / 0 cho score(v) > / = / < score(f).
- Debias độ dài: trừ một đa thức bậc 3 theo log(chars), fit không dùng nhãn trên chính tập được chấm (`pair_protocol.py` dòng 41–43). Có **hai biến thể**: `deb(0.5)` giữ các cặp hòa ở 0.5; `deb(tb)` để phần dư độ dài phá hòa (cặp hòa thành thắng/thua chỉ do độ dài). Các file `pair_protocol.json` đã lưu (trừ `R/gd0_audit/pair_protocol_check.json`) chỉ có một khóa `rank_acc_debiased` và giá trị của nó trùng với `deb(tb)` trong `compare_arms.json`, tức chúng được sinh bởi bản script cũ. Với encoder (ít hòa) hai biến thể gần nhau; với LLM (24–50% cặp hòa) chúng lệch tới 12 điểm.
- `null P-C` = p(1−p) với p là flag rate (mô hình flag ngẫu nhiên độc lập).
- Score LLM (`E5/llm_audit.py`, hàm `to_score`): `(+1 nếu vulnerable, −1 nếu không) + (probability − 50)/100`; không trả lời được → 0.0 (không flagged). Score nhận khoảng 20 giá trị.
- CI: bootstrap 95% trên cặp.
- `ρ` = Spearman giữa score hàm và số token (`spearman_with_tokens`).

**Tập dữ liệu** (số đã đối chiếu JSON):

- PrimeVul test: 25,911 hàm, 695 vulnerable (prevalence 0.026823) — `R/cmp_base2_vs_conv/debias.json`. 564 cặp test; 357 cặp có flaw line (1,301 dòng), 207 add-only — `R/eval_pv1_best/pair_protocol.json`, `R/gd3_0_audit/primevul_audit.md`.
- Tập con cặp PrimeVul: `length_matched_5pct` n=337; `patch_adds_code` n=482; `patch_removes_code` n=65. "Bản fixed dài hơn" đúng ở 86.97% cặp (83.83% trong 337 cặp length-matched).
- SecVulEval test (exp5): 2,606 hàm, 1,061 vulnerable, 1,037 có flaw line, 979 cặp — `E5/TONG_KET_24-25_10.md`, `R/cmp_base2_vs_conv/debias.json` (n 2606, prevalence 0.4071).

---

## 1. Bảng mọi lần thử ở mức hàm

Thứ tự theo ngày ghi trong tài liệu hoặc ngày sửa thư mục. Chỗ không có ngày tôi chỉ giữ thứ tự tương đối. Trừ khi ghi khác, mọi hàng đánh giá trên PrimeVul: "PV full" = 25,911 hàm, "PV 564" = 564 cặp test.

### 1.A. exp1–exp3: encoder 512 token, nhãn mức hàm (trước 22/10/2026)

Nguồn chung: `experiments/RESULTS.md`, `experiments/results.csv` và JSON từng thí nghiệm. Cột cặp là số đếm trên 564 cặp. VD-S oracle = FNR tại FPR ≤ 0.5% (ngưỡng chọn trên test).

| # | Run | Model, input | Train | Cặp P-C/P-V/P-B/P-R (@0.5) | Net | rank_acc | PV full: P / R / F1 | flag | AUPRC | ROC | VD-S oracle | Nguồn |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | exp1 head | LineVul = CodeBERT-base + checkpoint `12heads_linevul_model.bin`; 512 token đầu | zero-shot (train trên Big-Vul) | 7/106/445/6 (1.24/18.79/78.90/1.06%) | +0.177 | 47.25 | 0.0767 / 0.1971 / 0.1104 | 0.0689 | 0.0648 | 0.7302 | 0.9827 (FPR 0.00488) | `X1/results/results.json` |
| 2 | exp2/head | như #1, chạy lại | zero-shot | 7/106/445/6 | +0.177 | 47.70 | 0.077 / 0.197 / 0.110 | 0.069 | 0.065 | 0.730 | 0.983 | `X2/results/results.json`, `X2/results/ranking_check.json` |
| 3 | exp2/headtail | đầu + cuối hàm, 510 token | zero-shot | 2/96/461/5 | −0.532 | 51.06 | 0.072 / 0.176 / 0.102 | 0.065 | 0.055 | 0.679 | 0.991 | như trên |
| 4 | exp2/slide_max | cửa sổ trượt stride 256, lấy max | zero-shot | 2/149/396/17 | −2.660 | 47.52 | 0.083 / 0.272 / 0.127 | 0.088 | 0.076 | 0.751 | 0.984 | như trên |
| 5 | exp2/slide_mean | cửa sổ trượt, lấy mean | zero-shot | 5/74/479/6 | −0.177 | 46.99 | 0.060 / 0.132 / 0.082 | 0.059 | 0.064 | 0.740 | 0.988 | như trên |
| 6 | exp2/slice | giữ dòng có "mỏ neo" (API bộ nhớ/chuỗi, chỉ số mảng, con trỏ, `sizeof`, biến kích thước) kèm 1 dòng lân cận, cắt ở 510 token | zero-shot | 5/48/495/16 | −1.950 | 50.44 | 0.058 / 0.089 / 0.070 | 0.041 | 0.058 | 0.715 | 0.990 | như trên |
| 7 | exp3/head | CodeBERT-base + LineVul head, 512 | PrimeVul: 5,574 vuln + 5× benign ngẫu nhiên = 33,444 hàm; 3 epoch; 1 seed | 2/94/462/6 | −0.709 | 43.09 | 0.198 / 0.188 / 0.1932 | 0.0255 | 0.1302 | 0.8330 | 0.9468 | `X3/results/head/results.json` |
| 8 | exp3/head_codebert-c | CodeBERT-C, 512 | như #7 | 4/202/347/11 | −1.241 | 45.92 | 0.168 / 0.377 / 0.2328 | 0.0601 | 0.1570 | 0.8278 | 0.9108 | `X3/results/head_codebert-c/results.json` |
| 9 | exp3/head_unixcoder-base | UniXcoder-base, 512 | như #7 | 8/223/319/14 | −1.064 | 41.13 | 0.154 / 0.422 / 0.2257 | 0.0734 | 0.1507 | 0.8326 | 0.9165 | `X3/results/head_unixcoder-base/results.json` |
| 10 | exp3/length | logistic trên [log tokens, log lines], hệ số [0.3046, 0.6712]; **không có model code** | như #7 | 1/120/441/2 | −0.177 | 13.65 | 0.179 / 0.223 / 0.1988 | 0.0333 | 0.1303 | 0.8135 | 0.9410 | `X3/results/length/results.json` |
| 11 | exp3/slice | CodeBERT-base, input cắt lát | như #7 | 5/189/359/11 | −1.064 | 38.83 | 0.179 / 0.350 / 0.2371 | 0.0523 | 0.1654 | 0.8349 | 0.9022 | `X3/results/slice/results.json` |
| 12 | exp3/slide | CodeBERT-base, train trên cửa sổ (kế thừa nhãn hàm, tối đa 4 cửa sổ/hàm/epoch), max khi suy luận | như #7 | 11/223/310/20 | −1.596 | 44.68 | 0.149 / 0.437 / 0.2228 | 0.0785 | 0.1509 | 0.8380 | 0.9151 | `X3/results/slide/results.json` |

Số bổ sung exp3 (cùng JSON): F1 tại ngưỡng chọn trên valid / VD-S valid: head 0.2086 / 0.9353; codebert-c 0.1738 / 0.9223; unixcoder 0.1851 / 0.9165; length 0.1722 / 0.9324; slice 0.1818 / 0.9180; slide 0.1952 / 0.8950. Valid AUPRC: head 0.5407 (valid ROC 0.8363), codebert-c 0.5482, slide 0.5603. Best epoch: head 1, codebert-c 2, unixcoder 2, slice 2, slide 1.

**Kết luận ghi trong tài liệu và lý do bỏ.**

- exp1 (`X1/README.md`): LineVul zero-shot hầu như không phân biệt được cặp (P-B 78.90%). 35.46% cặp giống hệt nhau sau khi cắt 512 token; 71.63% hàm lỗi bị cắt; 23.40% hàm lỗi mất toàn bộ flaw line. Hướng tiếp: cho model thấy phần còn lại của hàm (exp2).
- exp2 (`X2/README.md`): không chiến lược nào tách được vuln/fixed; bước tiếp là train lại với cùng chiến lược (exp3). Lưu ý `ranking_accuracy_pct` trong `X2/results/results.json` (head 52.13, headtail 59.57, slice 58.51) bị nhiễu fp32/fp16 trên 200 cặp giống hệt; số đúng nằm ở `ranking_check.json` và trong CSV.
- exp3 (`X3/README.md`): README chỉ nêu giới hạn — tỉ lệ train 1:5 so với test 1:36, một seed, nhãn cửa sổ nhiễu. Nhận xét R1 từ số: train trên PrimeVul nâng ROC từ 0.73 lên 0.83 nhưng `length` (hàng 10, không có model code) đạt ROC 0.8135, AUPRC 0.1303, F1 0.1988 — ngang các model; và mọi model có rank_acc < 50 (38.8–45.9) trên cặp.
- Dump thô tồn tại nhưng không đọc: `X1/results/{full_test_predictions,localization_records,pair_predictions}.jsonl`; `X2/results/full_test_*.jsonl` (5 file ~1.58 MB), `localization_*.jsonl`; `X3/results/<run>/{full_test,localization,pair_predictions}.jsonl`.

### 1.B. exp4: không có lần thử mức hàm

`X4/` chỉ là thống kê dữ liệu SecVulEval (`X4/results/secvuleval_stats.json`), không có model. Số liên quan nằm ở mục 5.

### 1.C. exp5, encoder dòng train trên SecVulEval → score hàm = max line logit (đến 25/10/2026)

Model: ModernBERT-base (README gốc gọi là "encoder 150M"), cửa sổ trượt 2048 token (stride 1023), hoặc UniXcoder-base 1024. Input: chỉ code của một hàm. **Không có đầu ra mức hàm riêng**: score hàm là max logit dòng (xem mục 7). Train: SecVulEval, nhãn dòng. Test: SEC = SecVulEval test (2,606 hàm, 979 cặp); PV 564 cặp; PV full 25,911 hàm (prevalence 0.0268, AUPRC ngẫu nhiên ≈ 0.027).

Bảng 1.C-1 — ROC/AUPRC. Nguồn: `SL/<tag>/results.json` (SEC) và `SL/<tag>/primevul_results.json` (PV).

| # | Run (tham số chính) | SEC: AUPRC / ROC / ρ | SEC pairs | PV 1,128 hàm cặp: AUPRC / ROC / ρ | PV pairs | PV full: AUPRC / ROC / ρ |
|---|---|---|---|---|---|---|
| 13 | `s0` (pilot; 3 epoch; lr 3e-5; best ep 2) | 0.4287 / 0.522 / −0.7525 | 53.78 | 0.527 / 0.5195 / −0.667 | 58.87 | 0.0169 / 0.2697 / −0.7045 |
| 14 | `s0_contrast` (pilot; λ_line 1, λ_fn 1; `results.json` dựng lại từ log vì VM bị thu hồi) | 0.4447 / 0.5375 / −0.7921 | 68.28 | 0.5367 / 0.5315 / — | 71.90 | không có |
| 15 | `s0_conv` (4 epoch; lr 3e-5; patience 2; best ep 1) | 0.4276 / 0.5249 / −0.7527 | 57.97 | 0.5258 / 0.5185 / −0.6841 | 62.41 | 0.01689 / 0.248362 / −0.7669 |
| 16 | `s0_contrast_conv` (λ 1/1; best ep 2) | 0.4397 / 0.5337 / −0.4002 | 62.26 | 0.5354 / 0.5354 / −0.472 | 62.32 | 0.0204 / 0.3593 / −0.3202 |
| 17 | `s0_contrast03_conv` (lr 2e-5; λ_line 0.3, λ_fn 1; best ep 3) | 0.4364 / 0.5302 / −0.3775 | 55.16 | 0.529 / 0.5353 / −0.3526 | 60.64 | 0.0203 / 0.3681 / −0.3619 |
| 18 | `slide_unixcoder-base_1024_s0_conv` (lr 2e-5; best ep 0) | 0.422 / 0.5231 / −0.7866 | 57.46 | 0.518 / 0.5117 / — | 59.93 | 0.0166 / 0.2357 / −0.7772 |
| 19 | `s0_synth1` (data `synth_guards`; 1 epoch; λ 1/1) | 0.4341 / 0.5347 / −0.2059 | 56.28 | 0.5215 / 0.5205 / −0.0569 | 58.78 | 0.0214 / 0.3901 / −0.4143 |
| 20 | `s0_s13_conv` (init từ `synth1`; lr 2e-5; select `top5_pair_debias`; best ep 0) | 0.4317 / 0.5236 / −0.873 | 62.87 | 0.5206 / 0.5126 / −0.8589 | 64.80 | 0.0171 / 0.2211 / −0.8934 |
| 21 | `s0_s13bal_conv` (thêm `--balance_length`; best ep 2) | 0.436 / 0.5312 / −0.6931 | 56.03 | 0.5209 / 0.5197 / — | 58.33 | 0.0165 / 0.2593 / −0.6388 |
| 22 | `s0_base2` (2 epoch; lr 3e-5; select `top5_top10`; best_epoch 1.75) | 0.4315 / 0.5244 / −0.811 | 58.53 | 0.5191 / 0.5182 / — | 62.68 | 0.0172 / 0.2276 / −0.8051 |
| 23 | `s1_base2` (seed 1) | 0.4349 / 0.5308 / −0.7294 | 57.97 | 0.5227 / 0.5159 / — | 59.84 | 0.0172 / 0.2584 / −0.7424 |
| 24 | `s0_lw` (loss listwise, lam_bce 0.3; 2 epoch) | 0.4274 / 0.5182 / −0.6849 | 53.68 | 0.5087 / 0.5062 / — | 54.88 | 0.0217 / 0.3089 / −0.6292 |

Bảng 1.C-2 — Pair protocol trên 564 cặp PrimeVul. Nguồn: `R/pair_protocol.json` (chỉ có 8 run; `base2`, `lw` không có trong file này).

| Run | rank_acc [CI] | deb(tb) | flag @t0 | P-C/P-V/P-B/P-R @t0 | Net @t0 [CI] | Net @t_median [CI] | LM-337: rank / deb / P-C / Net [CI] |
|---|---|---|---|---|---|---|---|
| `s0` | 58.87 [54.79;62.85] | 52.3 | 71.54 | 2.84/68.09/25.0/4.08 | −1.24 [−3.37;0.89] | 2.66 [0.35;5.14] | 52.23 / 50.15 / — / — |
| `s0_conv` | 62.5 [58.69;66.22] | 54.7 | 62.77 | 3.72/59.57/34.04/2.66 | 1.06 [−1.06;3.19] (null P-C 23.37) | 4.26 [2.3;6.38] | 55.04 / 50.89 / 2.37 / +0.30 [−2.08;2.67] |
| `contrast_conv` | 62.32 [58.33;66.14] | 58.16 | 52.3 | 8.16/47.52/42.91/1.42 | 6.74 [4.26;9.4] | 6.21 [3.9;8.69] | 55.93 / 52.52 / 3.26 / +1.78 [−0.59;4.15] |
| `contrast03_conv` | 60.64 [56.74;64.45] | 59.13 | 62.23 | 8.87/56.38/31.91/2.84 | 6.03 [3.19;8.87] | 5.67 [2.66;8.69] | 56.68 / 55.93 / 5.64 / +3.26 [0.3;6.23] |
| unixcoder | 59.75 [55.76;63.48] | 49.56 | 77.48 | 2.48/75.53/20.57/1.42 | 1.06 [−0.53;2.84] | — | 50.74 / 47.03 / 1.48 / −0.59 |
| `synth1` | 58.69 [54.61;62.77] | 54.96 | 67.82 | 4.61/64.01/28.37/3.01 | 1.6 [−0.53;3.9] | — | 55.04 / 57.27 / 3.56 / +1.78 [−0.59;4.45] |
| `s13_conv` | 64.8 [60.99;68.53] | 51.77 | 45.12 | 3.01/43.09/52.84/1.06 | 1.95 [0.35;3.72] | — | 56.38 / 50.45 / 1.48 / −0.3 |
| `s13bal_conv` | 58.42 [54.52;62.32] | 52.04 | 73.94 | 3.9/71.28/23.4/1.42 | 2.48 [0.53;4.43] | 3.19 [0.89;5.5] | 50.45 / 48.81 / 3.56 / +1.48 [−0.89;4.15] |

Trên `patch_removes_code` (n=65): `s0` 48.46 / 47.69 (rank / deb); `s0_conv` 47.69 / 52.31; `contrast_conv` 50.77 / 53.85; `contrast03_conv` 38.46 [26.92;50.0] / 38.46, Net −3.08; unixcoder 37.69 / 49.23; `synth1` 45.38 / 43.08, Net −6.15; `s13_conv` 42.31 / 46.15; `s13bal_conv` 36.15 / 38.46. Trên `patch_adds_code` (n=482): `s0_conv` 65.15 / 55.19; `contrast03_conv` 63.17 / 61.62; `s13_conv` 69.09 / 53.53. Tức mọi encoder SecVulEval thua mức ngẫu nhiên ở các cặp mà bản vá rút ngắn hàm.

Bảng 1.C-3 — Debias trên toàn bộ tập. Nguồn: `R/cmp_base2_vs_conv/debias.json` (`debias_same` = fit trên chính tập đang chấm; `debias_xfer` = fit trên SecVulEval test rồi áp sang PrimeVul; `E5/debias_length.py`).

| Tập | Score | Raw: AUPRC / ROC / pair | `debias_same`: AUPRC / ROC / pair | `debias_xfer`: AUPRC / ROC / pair |
|---|---|---|---|---|
| SecVulEval test (n 2,606) | `length_only` (logistic log chars + log lines, CV 5 phần theo project) | 0.4074 / 0.5069 / 61.59 (ρ −0.8413) | | |
| SecVulEval test | luật "ngắn hơn = vulnerable" | pair 81.15 | | |
| SecVulEval test | `s0_conv` | 0.4276 / 0.5249 / 57.97 | 0.4220 / 0.5154 / 51.02 | |
| SecVulEval test | `s0_base2` | 0.4315 / 0.5244 / 58.53 | 0.4237 / 0.5144 / 52.20 | |
| PrimeVul full (n 25,911) | **`length_only`** | **0.1233 / 0.8057 / 15.78** (ρ 0.9863) | | |
| PrimeVul full | luật "ngắn hơn = vulnerable" | pair 86.97 | | |
| PrimeVul full | `s0_conv` | 0.01689 / 0.2484 / 62.5 (ρ −0.7662) | 0.0428 / 0.4894 / 53.28 | 0.0401 / 0.4736 / 54.26 |
| PrimeVul full | `s0_base2` | 0.01717 / 0.2276 / 62.59 | 0.0342 / 0.4846 / 50.35 | 0.0336 / 0.4799 / 50.18 |

Số SEC bổ sung từ `SL/<tag>/results.json` → `test.extra`: `s0_base2` acc_debiased 52.20, acc_length_matched 53.69 (n 636), acc_top3mean 57.66, P-C_at50 4.29, P-R_at50 2.86, net_at50 1.43, roc_auc_debiased 0.5144, roc_auc_top3mean 0.5236. `s1_base2`: 53.12, 53.62, net 3.06, roc_auc_debiased 0.5229. `s0_lw`: 50.05, 51.34, net 0.41, 0.5048.

**Kết luận ghi trong tài liệu và lý do bỏ.**

- `README.md` (gốc) và `E5/README.md`: "Encoder 150M chạm trần". Bản fixed dài hơn ở 74% cặp SecVulEval và 87.0% cặp PrimeVul; sau khi trừ độ dài ROC ≈ 0.49–0.50.
- `E5/ANALYSIS.md`: model A (`s0_conv`) là bộ dò độ dài (đúng 66 khi fix dài hơn, 41 khi ngắn hơn; ρ −0.75); model B (`s0_contrast_conv`) giữ được 62.6 trên 344 cặp có abs(Δchars) ≤ 20 (A: 50.7), chênh +11.9 [+3.0;+20.2]; nhưng B mất Top-10 dòng −5.9 [−8.5;−3.4]. Một seed.
- `E5/TRANSFER_ANALYSIS.md` + `R/transfer_analysis.json`: "11/11 run có AUPRC PrimeVul thấp hơn prevalence 695/25.911" (AUPRC − prevalence từ −0.51 đến −1.03 điểm); trong khi trên SecVulEval mọi run chỉ hơn prevalence +1.49 đến +3.25 điểm (pilot contrast +3.76).
- `E5/TONG_KET_24-25_10.md`: `lw` KHÔNG đạt luật đã đăng ký trước (pair acc 53.7 < ngưỡng chặn 55); bootstrap `lw − base2 s0` pair −5.16 [−9.82;−1.56] (`R/cmp_lw_vs_base2/bootstrap_vs_s0.json`). `s13b` chưa chạy xong, bị bỏ.
- `--balance_length` (`s13bal_conv`): bỏ 3,285 cặp (6,570 hàm, 35%); pairs 56.0 → 51.0 sau debias (SEC), PrimeVul full ROC 0.26 → 0.48 — chỉ có trong tài liệu ngoài các số raw ở bảng trên.

### 1.D. `pv1` — encoder duy nhất train trên PrimeVul (thư mục ngày 24/10/2026)

| # | Run | Model, input | Train | Test | Metrics | Nguồn |
|---|---|---|---|---|---|---|
| 25 | `s0_pv1` | ModernBERT-base 2048 trượt; chỉ line BCE (`lam_line` 0.0, `lam_fn` 0.0, `pair_batches` False); 10 epoch, lr 2e-5, patience 3, best_epoch 1.0 (step 7246); score hàm = max line logit | `primevul_lines_b80k`: cặp PrimeVul train + benign không cặp (preset ghi "PrimeVul pairs + 80k benign"), nhãn dòng | PV full 25,911 | AUPRC 0.08448, ROC 0.78485, ρ +0.67246 | `R/eval_pv1_best/primevul_results.json`, `SL/s0_pv1/results.json` (args), `E5/colab/presets.py` dòng 83, 147–149 |
| | | | | PV 1,128 hàm cặp | AUPRC 0.4999, ROC 0.4889, ρ +0.316 | `R/eval_pv1_best/eval.log` |
| | | | | PV 564 cặp | rank 47.61 [43.71;51.51]; deb(tb) 55.85 (deb(0.5) 54.17); @t0 flag 2.57, P-C/P-V/P-B/P-R 0.71/2.13/96.99/0.18, Net 0.53 [−0.18;1.42], null P-C 2.50; @t_median (ngưỡng −1.8672) 2.13/46.81/47.34/3.72, Net −1.60 [−3.55;0.35] | `R/eval_pv1_best/pair_protocol.json`, `R/llm_full_a100/compare_arms.json` (`line_model`) |
| | | | | LM-337 | rank 48.66 [43.77;53.41]; deb(tb) 53.41; Net@t0 0.30 [−0.59;1.48] | như trên |
| | | | | adds-482 / removes-65 | rank 45.54 [41.18;49.79] / 56.92 [44.62;67.69]; Net@t_median −2.28 [−4.36;−0.21] / 3.08 [−3.08;9.23] | như trên |

Số phụ trong `eval.log`: cặp hòa 63; acc_top3mean 46.01; roc_auc_debiased 0.4960; roc_auc_top3mean 0.4891; same_text (n 200) 45.75.

Nhận xét R1: `pv1` có ROC toàn tập 0.785 nhưng `length_only` trên cùng tập đạt 0.8057 (bảng 1.C-3) và score của `pv1` tương quan dương với độ dài (ρ +0.67). Trên cặp, nơi độ dài đi ngược chiều, rank_acc là 47.61. `pv1` không bị bỏ: nó được dùng làm `line_model` sinh gợi ý dòng cho các nhánh LLM (mục 3). Tài liệu không coi nó là bộ phát hiện mức hàm.

### 1.E. Các score mức hàm hậu xử lý, không train thêm (22–25/10/2026)

| # | Thử | Làm gì | Tập test | Kết quả mức hàm | Nguồn |
|---|---|---|---|---|---|
| 26 | `ensemble_scores.py` (22/10) | trung bình z-score của 2–4 run; trên PrimeVul chỉ ensemble ở mức hàm | SEC + PV | deb pair PV: ModernBERT+UniXcoder 54.5 (+1.2 [−2.4;+4.1] so với thành viên tốt nhất); A+B 58.8 (+0.6 [−2.2;+3.2]); cả bốn 59.8 (+1.1 [−2.2;+4.3]); PV full ROC sau debias 0.49 / 0.50 / 0.49 | `E5/README.md` — **chỉ có trong tài liệu** (không có JSON ensemble trong `R/`) |
| 27 | `aggregate_scores.py` (23/10) | 9 cách gộp dòng → hàm trên 4 run | SEC | ROC toàn tập sau debias 0.50–0.53 với mọi cách gộp và mọi run (length control 0.507); các cách gộp kiểu đếm cho pairs 35–48 | `E5/README.md` — **chỉ có trong tài liệu** |
| 28 | `guard_audit.py` trên `pv1` | 7 score luật (mục 4) | PV 564 | tốt nhất về Net@50%: `neg_guard_count` +3.0 [+1.4;+4.6] và `guard_density` +2.8 [+0.9;+4.8], cả hai **không dùng model**; `unguarded_max` +0.2 [−1.8;+2.1] | `R/guard_audit_pv1/pair_protocol.md` |
| 29 | `counterfactual_score.py` trên `synth1` | chèn guard giả trên K=8 dòng điểm cao nhất, đo độ giảm | PV 564 + mẫu 695 vuln + 2,000 benign | debias ROC trên cặp 0.5055–0.5179; trên mẫu toàn tập 0.4838–0.5054 | `R/counterfactual_synth1.json` |

Chi tiết #28–29 ở mục 4. Nhận xét R1 từ số: không score nào vượt rõ mức ngẫu nhiên sau khi trừ độ dài. `E5/README.md` không nhắc tới `guard_audit` (grep không ra); thí nghiệm này chỉ có file kết quả và docstring của script.

### 1.F. LLM zero-shot Qwen3.5-9B, một hàm mỗi lần (FINAL_REPORT 26/10/2026)

Model: `Qwen/Qwen3.5-9B` (vLLM, FP8, A100). Input: một hàm (cắt ở 24,000 ký tự; `cut_functions` 49). Không train. `think_budget` 1536, `answer_tokens` 768. Test: 1,128 dòng dữ liệu = 1,126 idx duy nhất (idx 349259 và 439495 lặp; `score` giữ dòng cuối) → 564 cặp.

Nguồn: `R/llm_full_a100/pair_protocol.json`, `R/llm_full_a100/compare_arms.json`, `R/llm_full_a100/scores/summary.json`, `R/gd0_audit/pair_protocol_check.json` (bản chạy lại, số trùng).

| # | Arm | think_forced | flag @t0 | P-C/P-V/P-B/P-R | Net@t0 [CI] | null P-C | Net@t_median [CI] (flag thực) | rank_acc [CI] | deb(0.5) / deb(tb) | hòa % | LM-337 Net@t0 [CI] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 30 | `plain` | 752/1126 (66.8%) | 73.49 | 12.94/62.77/15.78/8.51 | 4.43 [0.71;8.16] | 19.48 | 6.38 [1.95;10.82] (28.9) | 54.43 [50.89;58.16] | 56.03 / 59.04 | 24.47 | 4.45 [−0.59;9.2] |
| 31 | `audit` | 1058/1126 (94.0%) | 76.15 | 16.84/61.88/9.57/11.7 | 5.14 [0.89;9.57] | 18.16 | 10.99 [6.38;15.78] (42.91) | 56.74 [53.46;60.02] | 56.56 / 46.99 | 34.04 | 0.89 [−5.04;6.53] |
| 32 | `audit_hint` (K=5 dòng từ `pv1`) | 1108/1126 (98.4%) | 62.68 | 19.68/46.28/20.92/13.12 | 6.56 [1.95;11.35] | 23.39 | 7.27 [3.01;11.88] (35.37) | 54.7 [51.42;57.8] | 53.46 / 43.62 | 39.89 | 4.15 [−1.78;10.09] |
| 33 | `audit_rand` (K=5 dòng ngẫu nhiên) | 1108/1126 (98.4%) | 56.47 | 22.7/37.06/24.11/16.13 | 6.56 [1.24;11.52] | 24.58 | 4.43 [−0.18;8.87] (31.12) | 54.61 [51.51;57.71] | 53.55 / 41.58 | 37.94 | 3.86 [−2.67;10.09] |
| 34 | `audit_hint_nt` (không thinking) | 0 (no_think 1126) | 75.18 | 15.43/61.7/11.35/11.52 | 3.9 [−0.18;7.98] | 18.66 | 1.95 [−0.18;4.26] (5.94; ngưỡng 1.45) | 53.63 [50.89;56.47] | 53.63 / 54.08 | 49.82 | 1.19 [−4.15;6.23] |
| 35 | `llm_mean` (trung bình score của `plain`, `audit`, `audit_hint`, `audit_rand`; "exploratory") | — | 62.77 | 19.15/48.05/22.52/10.28 | 8.87 [4.43;13.3] | — | — | 56.83 [52.93;60.55] | 55.41 / 54.79 | 4.43 | 5.93 [0.59;11.57] |

Tỉ lệ trả lời được: `audit` 1120/1126, `audit_hint` 1113, `audit_hint_nt` 1066 (94.7%), `audit_rand` 1117, `plain` 1122. Token sinh trung bình: `audit` 2566, `audit_hint` 2649, `audit_rand` 2609, `plain` 1937, `audit_hint_nt` 395.

Tập con `patch_removes_code` (n=65) @t0: `plain` Net 1.54 [−10.77;13.85], rank 48.46; `audit` 1.54 [−10.77;15.38], rank 55.38; `audit_hint` −3.08 [−13.85;6.15], rank 50.77; `audit_rand` 7.69 [−7.69;21.54], rank 50.77; `audit_hint_nt` 12.31 [−1.54;26.15], rank 56.15. CI rộng vì n=65.

**Kết luận ghi trong `FINAL_REPORT.md` §3:** ở mức hàm, biến thiên đến từ cấu trúc prompt, `flag_rate` và `think_forced`, không phải nội dung gợi ý. Bảng 2.1 của báo cáo lệch so với JSON (mục 9, điểm 1).

### 1.G. `b8k_testpairs` — Qwen3.5-9B `audit` với `--think_budget 8192`

| # | Arm | n | think_forced | flag | P-C/P-V/P-B/P-R | Net@t0 [CI] | rank_acc [CI] | deb(0.5) / deb(tb) | Nguồn |
|---|---|---|---|---|---|---|---|---|---|
| 36 | `audit_8k` | 1,108 hàm (8 lỗi HTTP 400 không trả lời); 550 cặp | 411/1108 (37.1%) | 89.55 | 8.18/83.09/4.0/4.73 | 3.45 [0.55;6.55] | 55.09 [51.82;58.36] | 54.91 / 55.0 | `R/b8k_testpairs/compare_arms.json`, `R/b8k_testpairs/scores/summary.json` |
| | `audit` (budget 1536) trên cùng 550 cặp | | 94.0% | | 16.73/62.18/9.45/11.64 | 5.09 [0.73;9.45] | 57.0 | | như trên |

Contrast `audit_8k − audit`: Net −1.64 [−6.55;3.27]; rank −1.91 [−6.18;2.55]; LM 0.0 [−6.77;6.77]. Token sinh trung bình 7231 (median 8362, max 9543). Kết luận trong `README.md` gốc: budget lớn làm flag_rate 76.5% → 89.6% và Net +5.1% → +3.5% ("OR-gate"). Lý do bỏ: không cải thiện Net, chi phí token gấp ~2.8 lần.

### 1.H. OpenVul-Qwen3-4B SFT (cùng `X6/` và `R/openvul_test/`, md5 trùng nhau)

Model: OpenVul-Qwen3-4B (SFT; train trên PrimeVul + SecVulEval theo `TONG_KET_24-25_10.md`). Input: một hàm. Gợi ý K=3 dòng (khác K=5 của Qwen). Test: 1,126 hàm → 564 cặp; CLEAN 408 / LEAKED 156 theo `R/leak_audit_openvul.json`.

Nguồn: `R/openvul_test/pair_protocol.json`, `R/openvul_test/compare_arms.json`, `R/openvul_test/scores/summary.json`, `R/openvul_rescore_summary.md`.

| # | Arm | think_forced | flag @t0 | P-C/P-V/P-B/P-R | Net@t0 [CI] | Net@t_median [CI] (ngưỡng 1.25; flag thực) | rank_acc [CI] | deb(0.5) / deb(tb) | hòa % | LM-337 Net@t0 [CI] |
|---|---|---|---|---|---|---|---|---|---|---|
| 37 | `plain` | 450/1126 (40.0%) | 66.05 | 19.50/51.24/19.15/10.11 | 9.40 [5.14;13.83] (null P-C 22.43) | 4.43 [−0.36;8.87] (28.99) | 55.67 [52.39;58.95] | 56.03 / 53.01 | 34.75 | 5.64 [0.30;11.28] |
| 38 | `audit` | 835/1126 (74.2%) | 76.51 | 14.18/63.83/10.82/11.17 | 3.01 [−1.24;7.27] | 0.71 [−3.55;4.79] (27.66) | 50.80 [47.43;54.08] | 50.80 / 44.95 | 30.67 | 0.30 [−5.04;5.64] |
| 39 | `audit_hint` (K=3 từ `pv1`) | 696/1126 (61.8%) | 67.82 | 18.62/53.01/17.38/10.99 | 7.62 [3.19;12.06] | 5.50 [0.53;10.28] (29.52) | 55.05 [51.95;58.60] | 54.88 / 44.68 | 32.80 | 3.56 [−1.78;9.20] |
| 40 | `llm_mean` (trung bình `plain`, `audit`, `audit_hint`) | — | 74.82 | 14.72/62.77/13.12/9.40 | 5.32 [1.42;9.40] | — | 59.22 [55.32;63.12] | 58.87 / 56.38 | 10.64 | 1.78 [−3.26;6.53] |

Theo `R/openvul_rescore_summary.md` (luật quyết định của `joint_rescore.py`, hơi khác `pair_protocol`): `plain` ALL +9.22 [5.0;13.5], CLEAN +9.31 [3.9;14.5], LEAKED +8.97 [1.3;17.3], CHANGED +10.08 [5.0;15.4], ADD_ONLY +7.73 [0.5;15.5], LENGTH_MATCHED +5.79 [0.0;11.6]. `audit` t0: ALL +3.01, CLEAN +0.49 [−4.4;5.4], LEAKED +9.62. `audit_hint` t0: ALL +7.62, CLEAN +5.39 [0.0;10.5], LEAKED +13.46 [6.4;21.8], ADD_ONLY +12.56 [4.3;20.3], LENGTH_MATCHED +3.35 [−2.7;9.1].

Contrast (`compare_arms.json`): `audit − plain` Net −6.38 [−12.23;−0.53], rank −4.88 [−9.67;−0.44]; `audit_hint − plain` Net −1.77 [−8.16;4.43]; `audit_hint − audit` Net +4.61 [−1.42;10.64], rank +4.26 [−0.27;9.04]; `plain − line_model` Net +8.87 [4.61;13.48], rank +8.07 [3.28;12.94], rank_d +1.86 [−3.28;6.92].

**Đây là Net@t0 cao nhất trong toàn repo cho một arm đơn có số test đầy đủ: `plain` OpenVul +9.40, và nó giữ nguyên trên CLEAN (+9.31).** Prompt `audit` làm nó tệ đi có ý nghĩa thống kê. `TONG_KET_24-25_10.md` ghi paper OpenVul báo P-C 21.08 trên split riêng (chỉ có trong tài liệu).

### 1.I. `llm_ctx_test` — Qwen3.5-9B với ngữ cảnh ngoài hàm

Ba arm `audit` / `audit_ctx` / `audit_ctxfake`, 1,126 hàm mỗi arm, trả lời 1126/1126. Số đầy đủ ở mục 2.

| # | Arm | think_forced | flag @t0 | P-C/P-V/P-B/P-R | Net@t0 [CI] | Net@t_median [CI] (flag thực) | rank_acc [CI] | deb(tb) |
|---|---|---|---|---|---|---|---|---|
| 41 | `audit` (chạy lại) | 1007/1126 (89.4%) | 85.28 | 12.23/76.06/5.5/6.21 | 6.03 [2.48;9.57] | 9.57 [4.96;14.54] (47.87) | 56.12 [52.83;59.49] | 49.02 |
| 42 | `audit_ctx` | 1031/1126 (91.6%) | 80.23 | 13.3/69.68/9.22/7.8 | 5.5 [1.6;9.05] | 9.75 [4.79;14.54] (38.03) | 55.59 [52.3;58.95] | 49.38 |
| 43 | `audit_ctxfake` | 1040/1126 (92.4%) | 82.27 | 13.48/70.92/6.38/9.22 | 4.26 [0.0;7.98] | 5.32 [0.18;10.46] (39.18) | 54.52 [50.98;57.89] | 47.16 |

Nguồn: `R/llm_ctx_test/pair_protocol.json`, `R/llm_ctx_test/scores/summary.json`. Kết luận trong `E5/README.md`: "Không đạt" luật đã đăng ký trước.

### 1.J. OpenVul GRPO (Plan v2, GĐ1; 20/11/2026) — chỉ sanity và smoke dở dang

| # | Run | n | Kết quả | Nguồn |
|---|---|---|---|---|
| 44 | `gd1_sanity` | 4 hàm | `plain`: 4/4 think_complete, flag 75.0, 2703 token. `debate_nms`: giai đoạn 1 forced 3/4, flag 100.0, defense_rejected_rate 0.0, 3686 token | `R/gd1_sanity/scores/summary.json` |
| 45 | `gd1_smoke50a_partial` (`plain`, `n_samples` 3) | 51 hàm, 153 rollout, 25 cặp đủ | dừng ở 50/100 sau 38.8 phút (1.3 hàm/phút); think_complete 51.63%, forced 35.29%; flag 86.27%; 10,525 token/hàm | `R/gd1_smoke50a_partial/{scores/summary.json, partial_eval_vs_sft.json}` |

So sánh trên 25 cặp CLEAN đủ rollout (`partial_eval_vs_sft.json`): P-C/P-V/P-B/P-R, Net, rank, hòa, flag.

| Model | Cặp | Net | rank | hòa | flag |
|---|---|---|---|---|---|
| OpenVul-GRPO plain (n=3) | 8.0/80.0/8.0/4.0 | 4.0 | 48.0 | 72.0 | 86.0 |
| OpenVul-GRPO plain (n=1, s0) | 8.0/76.0/8.0/8.0 | 0.0 | 50.0 | 84.0 | 84.0 |
| OpenVul-SFT plain | 20.0/60.0/16.0/4.0 | 16.0 | 66.0 | 36.0 | 72.0 |
| Qwen3.5-9B plain | 4.0/68.0/24.0/4.0 | 0.0 | 58.0 | 20.0 | 72.0 |
| Qwen3.5-9B audit_ctx | 16.0/64.0/12.0/8.0 | 8.0 | 58.0 | 36.0 | 76.0 |

Trên cả 50 cặp smoke (baseline có sẵn): OpenVul-SFT plain 28.0/54.0/14.0/4.0, Net 24.0, rank 68.0; OpenVul-SFT audit_hint Net 10.0, rank 53.0; Qwen plain Net 0.0, rank 58.0; Qwen audit Net 2.0; Qwen audit_hint Net 0.0; Qwen audit_ctx Net 10.0. n=25–50 nên không có ý nghĩa thống kê; tôi không thấy CI trong file.

### 1.K. Plan v3 — Tier 1 probe đóng băng và Tier 2 QLoRA (11/2026)

Bạn đã có bảng Tier 1 từ Plan v3; tôi chỉ ghi các số cần cho mục 8 và 9. Nguồn: `R/gd3_1_probe_qwen25_7b/t1_report.md`.

| # | Method (Qwen2.5-Coder-7B đóng băng, max_len 2048) | Net@t0 / Net@med | Rank / Debias / Ties | LM5% Rank | PatchRemoves (65) | PV full (ước lượng có trọng số): ROC / Debiased ROC / AUPRC / VD-S |
|---|---|---|---|---|---|---|
| 46 | `length_only` | +2.1 / +1.4 | 76.4 / 53.2 / 2.5 | 66.8 | 20.0 | 0.1952 / 0.5087 / 0.0152 / 100.00% |
| 47 | `tfidf_word` | +5.7 / +3.2 | 73.7 / 69.8 / 4.1 | 67.4 | 53.1 | 0.3230 / 0.4939 / 0.0179 / 100.00% |
| 48 | `zero_shot_yesno` | +0.0 / +1.4 | 51.3 / 61.8 / 9.8 | 53.6 | 60.0 | 0.7636 / 0.5653 / 0.0757 / 97.70% |
| 49 | `probe_std` | +10.1 / +10.6 | 77.5 / 76.1 / 5.7 | 70.6 | 50.8 | 0.3328 / 0.4877 / 0.0188 / 99.71% |
| 50 | `probe_pair_margin` | +5.8 / +6.0 | 83.0 / 78.4 / 5.7 | 77.2 | 50.8 | 0.2433 / 0.4541 / 0.0178 / 99.57% |
| 51 | `probe_len_balanced` | +6.0 / +6.7 | 77.8 / 75.7 / 5.7 | 71.5 | 63.1 | 0.3859 / 0.4687 / 0.0253 / 98.99% |
| 52 | `probe_len_orth` | +6.7 / +6.7 | 77.2 / 78.8 / 0.2 | 71.1 | 64.6 | 0.4303 / 0.4548 / 0.0287 / 98.42% |
| 53 | `probe_mixed_benign` | +1.4 / +1.8 | 60.3 / 65.2 / 5.7 | 59.6 | 64.6 | 0.7811 / 0.5888 / 0.0857 / 97.55% |
| 54 | `mlp_len_orth` | +5.0 / +5.0 | 72.2 / 75.3 / 0.2 | 67.2 | 69.2 | 0.7477 / 0.5825 / 0.0653 / 97.70% |
| 55 | Tier 2 QLoRA sanity (r=16, lớp 13+27; 200 cặp, 1 epoch) | — | valid bal rank 55.97%; valid PatchRemoves 46.15%; valid debias ROC 0.5411; valid Net@med +1.0% | — | — | `test_pairs`: null, `test_fulltest`: null, `gate`: null (`R/gd3_2_lora_sanity/t2_results.json`) |

Điều đáng chú ý cho câu hỏi của bạn: probe cặp (#49–52) có rank cặp 77–83% nhưng ROC toàn tập **dưới 0.5** (0.24–0.43) và Debiased ROC 0.45–0.49; các probe có ROC toàn tập cao (#48, #53, #54: 0.75–0.78) lại có rank cặp 51–72%. Không có hàng nào tốt cả hai. Tier 2 **chưa có số test nào**.

---

## 2. Ngữ cảnh ngoài hàm

### 2.1. exp2 — "context" ở đây chỉ là bên trong hàm

`X2/README.md`: thay đổi phần nào của hàm dài mà LineVul nhìn thấy (head, head+tail, cửa sổ trượt max/mean, slice), chỉ suy luận, ngân sách 510 token, stride 256. Không có thông tin ngoài hàm. Số ở bảng 1.A hàng 2–6. Thêm:

| | head | headtail | slide_max | slide_mean | slice |
|---|---|---|---|---|---|
| rank trên cặp phân biệt được (`ranking_check.json`) | 46.43 (n=364) | 51.65 (n=364) | 47.52 (n=564) | 46.99 (n=564) | 50.68 (n=365) |
| Cặp giống hệt sau xử lý | 35.5% | 35.5% | 0% | 0% | 35.3% |
| Flag rate hàm lỗi bị cắt / không bị cắt | 24.5 / 8.75 | 20.8 / 8.75 | 33.9 / 8.75 | 16.1 / 8.75 | 10.6 / 6.25 |
| F1 balanced trên cặp | 0.286 | 0.257 | 0.343 | 0.219 | 0.156 |

Không có kiểm định ý nghĩa nào trong exp2. Kết luận README: không chiến lược nào tách được vuln/fixed.

### 2.2. SecVulEval có trường `context` nhưng chưa từng đưa vào model

`X4/results/secvuleval_stats.json`: trường `context` chỉ là tên symbol (trung vị 60 token, p90 113); tỉ lệ không rỗng: External Function 69.11%, Type Execution Declaration 46.45%, Globals 33.60%, Function Argument 32.04%, Execution Environment 5.46%. `HANDOFF.md` ghi rõ input của mọi model là chỉ code.

### 2.3. `build_context.py` — ngữ cảnh thật và ngữ cảnh giả

`E5/build_context.py` (đọc 70 dòng đầu):

- Lấy từ commit cha của commit vá (commit^), dựng một lần cho cả cặp nên hai phiên bản nhận **cùng** ngữ cảnh.
- `callees`: định nghĩa / prototype / macro của các hàm mà bản vulnerable gọi. `callers`: vị trí gọi hàm này (tên hàm bao + vài dòng).
- Phạm vi tìm có giới hạn: file C/C++ commit chạm tới, header cùng thư mục, header chúng `#include` (một cấp). `MAX_FILES = 30`, `MAX_FILE_BYTES = 600_000`. Không clone; dùng `gh` + raw.githubusercontent.com.
- Đối chứng ("fake"): cùng file và ngân sách, nhưng là định nghĩa các hàm mà bản vulnerable **không** gọi, và dòng quanh các lời gọi ngẫu nhiên khác.
- Trong `llm_audit.py`: `MAX_CTX_CHARS = 9000`.
- Độ phủ (`E5/README.md`, chỉ có trong tài liệu): 1065/1071 commit; 531/564 cặp test có ngữ cảnh (478 có định nghĩa callee, 340 có call site); khoảng 2,000 ký tự mỗi cặp.

### 2.4. `llm_ctx_test` — ĐÃ chạy thật, kết quả: không đạt

Có đủ ba file raw `R/llm_ctx_test/{audit,audit_ctx,audit_ctxfake}.jsonl` (11.3–11.6 MB), `scores/summary.json`, `pair_protocol.json`, `preregistered_diff.json`, `by_type.json`. Model Qwen3.5-9B; n=1126 hàm mỗi arm; trả lời 1126/1126; think_budget 1536 (think_forced 89.4% / 91.6% / 92.4%). Số từng arm ở bảng 1.I.

Chất lượng dòng không đổi theo ngữ cảnh (`scores/summary.json`): `any_sink_is_a_flaw_line` 31.3 / 32.2 / 30.7; `a_missing_sink_is_a_flaw_line` 24.5 / 24.0 / 23.0 (audit / ctx / ctxfake).

Bảng hiệu Net đã đăng ký trước (`R/llm_ctx_test/preregistered_diff.json`; "t50" = `t_median`):

| Tập con (n) | Ngưỡng | ctx − ctxfake [CI] | ctx − audit [CI] | ctxfake − audit [CI] | Net ctx / ctxfake / audit |
|---|---|---|---|---|---|
| all (564) | t0 | +1.24 [−3.09;5.33] | −0.53 [−5.98;4.12] | −1.77 [−7.04;2.74] | 5.50 / 4.26 / 6.03 |
| all (564) | t50 | +4.43 [−2.18;11.00] | +0.18 [−7.62;7.53] | −4.26 [−11.60;2.40] | 9.75 / 5.32 / 9.57 |
| length_matched (337) | t0 | +2.08 [−2.93;7.66] | −0.30 [−6.37;5.00] | −2.37 [−10.80;4.71] | 3.86 / 1.78 / 4.15 |
| length_matched (337) | t50 | +8.31 [0.0;17.48] | +3.56 [−5.30;13.23] | −4.75 [−12.42;2.37] | 9.50 / 1.19 / 5.93 |
| length_matched_no_leakflag (330) | t0 | +2.73 [−2.58;8.36] | +0.30 [−6.85;6.36] | −2.42 [−11.75;5.47] | 3.94 / 1.21 / 3.64 |
| length_matched_no_leakflag (330) | t50 | +7.27 [−0.81;16.47] | +3.03 [−6.05;12.23] | −4.24 [−12.11;2.81] | 8.79 / 1.52 / 5.76 |
| length_matched_with_ctx (320) | t0 | +2.19 [−3.04;8.33] | −0.94 [−7.28;4.58] | −3.13 [−12.33;4.44] | 3.44 / 1.25 / 4.38 |
| length_matched_with_ctx (320) | t50 | +9.69 [1.03;19.94] | +4.06 [−4.96;13.26] | −5.63 [−13.98;1.61] | 10.31 / 0.63 / 6.25 |

Luật đã đăng ký (`E5/README.md`): real − fake trên 337 cặp length-matched ≥ +5 và CI không chứa 0. Kết quả tại t0: +2.1 [−2.9;+7.7]. README: "Không đạt." Tại `t_median` hiệu là +8.31 nhưng CI chạm 0 [0.0;17.48], và **ctx − audit (so với không có ngữ cảnh) là +3.56 [−5.30;13.23]**: phần lớn khoảng cách real − fake đến từ việc ngữ cảnh giả làm tệ đi (fake − audit −4.75), không phải ngữ cảnh thật làm tốt lên.

Theo loại (`R/llm_ctx_test/by_type.json`; Net audit / ctx / fake; real − none [CI]; real − fake [CI]):

| Loại (n) | Ngưỡng | audit / ctx / fake | real − none | real − fake |
|---|---|---|---|---|
| fix chạm callee có trong ngữ cảnh (149) | t0 | 1.34 / −0.67 / 2.68 | −2.01 [−12.90;8.46] | −3.36 [−14.69;6.98] |
| như trên (149) | t50 | 2.68 / 10.07 / 4.70 | +7.38 [−4.58;22.09] | +5.37 [−8.21;18.06] |
| fix không chạm callee nào được đưa (415) | t0 | 7.71 / 7.71 / 4.82 | 0.0 [−5.56;4.95] | +2.89 [−1.60;7.73] |
| như trên (415) | t50 | 12.05 / 9.64 / 5.54 | −2.41 [−11.11;4.72] | +4.10 [−3.33;11.99] |
| có callers (340) | t0 | 6.76 / 7.35 / 2.65 | +0.59 [−5.83;5.26] | +4.71 [−0.95;10.15] |
| có callers (340) | t50 | 9.12 / 9.12 / 7.35 | 0.0 [−8.94;7.88] | +1.76 [−6.01;9.66] |
| add-only fix (205) | t0 | 7.32 / 4.39 / 7.80 | −2.93 [−12.04;4.79] | −3.41 [−11.62;5.93] |
| add-only fix (205) | t50 | 11.71 / 17.07 / 7.80 | +5.37 [−8.70;14.77] | +9.27 [0.59;19.73] |
| nhãn tay: cần thông tin ngoài hàm (12) | t0 | 0.0 / −16.67 / 0.0 | −16.67 [−50.0;16.67] | −16.67 [−66.67;14.29] |
| nhãn tay: cần thông tin ngoài hàm (12) | t50 | −8.33 / 8.33 / −25.0 | +16.67 [−50.0;66.67] | +33.33 [−30.0;85.71] |
| nhãn tay: local a_to_b (15) | t0 | −6.67 / 20.0 / 20.0 | +26.67 [−6.67;66.67] | 0.0 [−46.67;46.67] |
| nhãn tay: local a_to_b (15) | t50 | 20.0 / 40.0 / 40.0 | +20.0 [−20.0;60.0] | 0.0 [−40.0;40.0] |

Ý nghĩa thống kê: chỉ hai ô có CI không chứa 0 — `length_matched_with_ctx` t50 real − fake +9.69 [1.03;19.94] và add-only t50 real − fake +9.27 [0.59;19.73]. Cả hai là so với ngữ cảnh giả, ở ngưỡng không đăng ký làm tiêu chí chính, và không được hiệu chỉnh cho nhiều phép so. Không có ô real − none nào có CI loại 0.

**Ba điều làm kết quả này khó diễn giải (đều có số):**

1. Khoảng 90% câu trả lời bị cắt ở think budget 1536 (think_forced 89.4–92.4%). Budget lớn hơn chưa bao giờ được thử cho các arm ctx (README tự ghi).
2. Nhiễu chạy lại: cùng arm `audit`, cùng prompt và budget, ở hai lần chạy cho flag 76.15 vs 85.28, Net@t0 5.14 vs 6.03, Net@t_median 10.99 vs 9.57 (`R/llm_full_a100/` vs `R/llm_ctx_test/`). Docstring `llm_audit.py`: seed theo hàm không làm lần chạy lại giống hệt vì batching của vLLM. Nhật ký của bạn (E1) đã đo mức đồng thuận 79.6%.
3. Ngữ cảnh chỉ được thử với prompt `audit` trên Qwen3.5-9B. Trên OpenVul (model có `plain` tốt nhất) chưa thử; với prompt `plain` thì không có arm nào trong code.

Trong `R/joint_rescore_summary.md` (Qwen, luật `joint_rescore.py`): `audit_ctx` t0 ALL +4.43 [0.7;8.3], CLEAN +2.94 [−2.0;7.4], LENGTH_MATCHED +2.44 [−2.1;7.3]; `audit_ctxfake` t0 ALL +3.37 [−0.5;7.6], LENGTH_MATCHED +0.91 [−4.0;5.5].

### 2.5. Ngữ cảnh cho encoder hoặc probe

Không có. Mọi encoder (exp1–3, exp5) và mọi probe Tier 1 nhận đúng một hàm.

---

## 3. Gợi ý dòng → mức hàm

### 3.1. Cách gợi ý được tạo (`E5/llm_audit.py`, hàm `hint_lines`)

- Arm `*_hint`: top-k dòng code theo `line_scores` của `line_model` = `pv1` (`R/eval_pv1_best/test_scores.jsonl`); arm `*_nms` thêm NMS 1D bán kính 3.
- Arm `*_rand`: `random.Random(f"{r['idx']}").sample(code, k)` trên các dòng code.
- Mẫu câu mặc định `--hint_style neutral`: "A static analysis pass identified candidate lines performing sensitive/critical operations".
- K=5 trong lần chạy Qwen (`llm_full_a100`: 1,125 dòng có 5 gợi ý, 3 dòng có 4); K=3 trong lần chạy OpenVul. Mặc định hiện tại của code là `--k 3`.
- Chất lượng `pv1` trên 357 hàm có flaw line (`R/eval_pv1_best/pair_protocol.json`, `lines_anvil_style`): Exact Top-1/3/5/10 = 18.77 / 43.14 / 50.42 / 61.62 (ngẫu nhiên 6.96 / 17.59 / 26.01 / 41.52). Tức với K=5, khoảng một nửa số hàm lỗi có ít nhất một flaw line trong gợi ý; với 207 cặp add-only không có flaw line nào để trúng.

### 3.2. `audit_hint` vs `audit_rand` vs không gợi ý — Qwen3.5-9B

Số từng arm ở bảng 1.F. Contrast (`R/llm_full_a100/compare_arms.json`, n=564):

| Contrast | Tập con | ΔNet [CI] | Δrank [CI] |
|---|---|---|---|
| **`audit_hint − audit_rand`** (dòng của line model vs dòng ngẫu nhiên) | all | **0.0 [−6.74;6.91]** | +0.09 [−4.08;4.43] (rank_d −0.09 [−4.52;4.43]) |
| | changed (357) | +3.08 [−5.32;11.2] | +1.68 |
| | add_only (207) | −5.31 [−17.4;6.28] | −2.66 [−9.66;4.83] |
| | length_matched (337) | +0.3 [−8.01;8.61] | +1.78 |
| `audit_hint − audit` (có gợi ý vs không) | all | +1.42 [−4.61;7.27] | −2.04 [−6.83;2.31] |
| | length_matched | +3.26 [−4.75;10.99] | |
| `audit − plain` | all | +0.71 [−5.14;6.56] | +2.3 [−2.13;7.27] |
| | length_matched | −3.56 [−10.68;3.56] | |
| `audit_hint − plain` | all | +2.13 [−3.55;7.98] | +0.27 [−4.43;5.14] |
| | add_only | +5.31 [−4.35;14.98] | |
| `audit_hint − audit_hint_nt` (thinking vs không) | all | +2.66 [−3.55;9.04] | +1.06 [−3.11;5.32] |

Theo tập con (`compare_arms.json`): `audit_hint` changed Net 5.88 [0.0;11.48], add_only 7.73 [0.0;15.94]; `audit_rand` changed 2.8 [−3.36;9.24], add_only 13.04 [4.35;21.74]. Gợi ý ngẫu nhiên cho Net cao nhất đúng ở tập con mà line model không thể trúng dòng nào.

Ở mức dòng thì gợi ý có tác dụng (`R/llm_full_a100/scores/summary.json`, 356 hàm lỗi có flaw line và có danh sách sink đọc được):

| | `audit` | `audit_rand` | `audit_hint` | `audit_hint_nt` |
|---|---|---|---|---|
| `any_sink_is_a_flaw_line` | 32.3 | 29.5 | 41.0 | 43.1 (n 339) |
| `a_missing_sink_is_a_flaw_line` | 22.5 | 15.4 | 24.7 | 26.8 |
| `a_missing_sink_is_a_hint_line` | 0.0 | 48.0 | 68.3 | 84.4 |
| sink "missing" trung bình mỗi hàm | 1.99 | 1.22 | 1.65 | 2.4 |

Tức model làm theo gợi ý (68.3% hàm có sink "missing" nằm trên dòng gợi ý; 48.0% ngay cả khi dòng là ngẫu nhiên), nhưng điều đó không chuyển thành phán quyết mức hàm tốt hơn.

### 3.3. Hậu lọc `prob ≥ 85%` và `Sink-in-Hint` (`E5/joint_rescore.py`, `R/joint_rescore_summary.md`)

`joint_rescore.py` đặt `is_vul = False` nếu `prob < min_prob`; "Sink-in-Hint" còn đòi một sink có verdict "miss…" nằm trong `hint_lines`. Bộ lọc được chọn sau khi xem test (post-hoc).

| Arm (Qwen) | ALL | CLEAN | CHANGED | ADD_ONLY | LENGTH_MATCHED |
|---|---|---|---|---|---|
| `plain` | +4.61 [0.7;8.5] | +2.70 [−1.5;7.1] | +6.72 [2.0;11.5] | +0.97 [−5.3;7.2] | +4.88 [0.0;10.1] |
| `audit` t0 | +5.32 [1.1;9.8] | +3.68 [−1.7;9.1] | +4.48 [−1.1;9.5] | +6.76 [−0.5;14.5] | +1.52 [−4.9;7.3] |
| `audit` ≥85% | +7.62 [3.2;11.9] | +6.62 [1.5;12.5] | +7.00 [1.4;12.3] | +8.70 [0.5;16.9] | +4.57 [−1.5;10.7] |
| `audit_hint` t0 | +6.38 [2.1;10.6] | +5.15 [−0.5;10.3] | +5.32 [−0.6;11.5] | +8.21 [0.0;16.4] | +3.66 [−2.1;9.8] |
| `audit_hint` ≥85% | +8.51 [3.9;12.9] | +7.60 [2.2;13.0] | +7.00 [1.4;13.2] | +11.11 [2.9;19.3] | +6.40 [0.3;12.5] |
| `audit_hint` ≥85% + Sink-in-Hint | +8.51 [4.3;12.8] | +7.84 [2.5;13.0] | +6.44 [0.8;12.3] | +12.08 [3.4;20.3] | +7.01 [0.9;13.1] |
| `audit_rand` t0 (không lọc) | +6.56 [1.4;11.5] | +6.86 [0.5;12.7] | +2.80 [−3.4;9.3] | +13.04 [4.3;20.8] | +3.96 [−2.4;10.1] |

`audit_rand` không được chấm với bộ lọc `≥85%`, nên không có so sánh công bằng hint-có-lọc vs rand-có-lọc. Riêng `audit` không gợi ý với `≥85%` đã đạt +7.62, tức phần lớn mức tăng +8.51 đến từ ngưỡng xác suất chứ không từ gợi ý.

Trên OpenVul bộ lọc làm tệ đi (`R/openvul_rescore_summary.md`): `audit_hint` t0 ALL +7.62 → `≥85%` +3.90 [−0.2;8.5]; ADD_ONLY +12.56 → −0.48.

### 3.4. OpenVul-4B

`audit_hint − audit`: all ΔNet +4.61 [−1.42;10.64], Δrank +4.26 [−0.27;9.04]; add_only ΔNet +9.18 [−1.45;19.81], Δrank +7.97 [0.24;15.22]; changed ΔNet +1.96; LM +3.26. Nhưng `audit_hint − plain`: ΔNet −1.77 [−8.16;4.43], changed −5.60 [−13.45;1.96]. **`audit_rand` chưa bao giờ chạy trên OpenVul**, nên không biết +4.61 là do nội dung dòng hay do có-gợi-ý-bất-kỳ (trên Qwen là vế sau). Mức dòng (`R/openvul_test/scores/summary.json`): `any_sink_is_a_flaw_line` 21.1 (audit) → 28.0 (audit_hint); `a_missing_sink_is_a_hint_line` 72.9.

### 3.5. Oracle hint (dòng thật bị sửa) — CHƯA TỪNG thử

`ARMS` trong `llm_audit.py` là: `plain`, `plain_hint`, `plain_hint_nms`, `plain_rand`, `audit`, `audit_hint`, `audit_rand`, `audit_hint_nt`, `audit_ctx`, `audit_ctxfake`, `debate_nms`, `debate_rand`, `debate_none`. Không có arm nào lấy `flaw_lines` làm gợi ý. Grep `oracle|gold|ground truth` trên `E5/*.py` và `E5/*.md` chỉ ra ngưỡng oracle trong `fulltest_metrics.py` và script `e1_cross_arm.py` của bạn. Vì vậy repo **không có cận trên** cho câu hỏi "nếu localization hoàn hảo thì mức hàm được bao nhiêu". Lưu ý thêm: với 207/564 cặp add-only, bản vulnerable không có flaw line nào, nên oracle hint chỉ định nghĩa được cho 357 cặp (hoặc phải dùng anchor như `--anchor_add_only`).

Các arm gợi ý đã code nhưng **không có thư mục kết quả**: `plain_hint`, `plain_hint_nms`, `plain_rand`, `debate_rand`, `debate_none`. `debate_nms` chỉ chạy trên 4 hàm (`gd1_sanity`).

---

## 4. Guard / counterfactual / synthetic

### 4.1. `probe_guards.py` — đo xem model dòng có "hiểu" guard không

`E5/probe_guards.py` (đọc 110 dòng đầu). Chạy trên SecVulEval test với checkpoint đã lưu, không train. Mặc định `--n 250`.

- `insert` (hàm lỗi có flaw line, ≤ 400 dòng): chèn một dòng ngay trên flaw line đầu tiên. G1 = `if (!IDENT) return;` (IDENT lấy từ flaw line); G2 = `if (error) return;`; N = `/* checked */` (đối chứng).
- `delete` (hàm benign): xóa một guard có sẵn dạng `if (...) return/break/continue/goto;` (1 dòng hoặc 3 dòng); "nạn nhân" là dòng code kế tiếp. Đối chứng: xóa một lệnh gán thường.
- Đo: thay đổi logit của flaw line / dòng nạn nhân và của score hàm.

Kết quả (`E5/README.md`; **chỉ có trong tài liệu** — không có JSON probe nào trong `R/`, tham số `--out` của script ghi vào `data/` vốn không nằm trong repo):

| Checkpoint | G1 | G2 | N | G1 − N | xóa guard | xóa guard liên quan | xóa lệnh thường |
|---|---|---|---|---|---|---|---|
| UniXcoder 1024 plain | −0.07 | −0.05 | +0.01 | −0.08 [−0.10;−0.07] | +0.07 | +0.10 | +0.04 |
| ModernBERT 2048 λ0.3 | +0.01 | +0.20 | −0.17 | +0.17 | +0.14 | +0.09 | 0.00 |
| `synth1` | −1.66 (77% > 0.5) | −1.44 | +1.21 | | +6.00 (99%) | +6.09 | +0.82 |

Thêm (tài liệu): ModernBERT λ0.3 — xóa guard không liên quan +0.18; Top-10 58 → 51 khi thêm một dòng comment. Sau `s13_conv`: G1 −0.12, xóa guard +0.28 (liên quan +0.34 vs không liên quan +0.23). Sau `s13bal_conv`: xóa guard +0.49, G1 −0.27, comment −0.29.

Đọc số: các model train trên SecVulEval gần như không phản ứng với guard (độ lớn ≤ 0.2 logit, cùng cỡ với phản ứng trước một comment). `synth1` phản ứng mạnh vì được train đúng trên phép biến đổi đó; sau khi fine-tune tiếp trên SecVulEval (`s13_conv`) phản ứng tụt về 0.1–0.3.

### 4.2. `make_synthetic_guards.py` và các run `synth1` / `s13_conv` / `s13bal_conv`

`E5/make_synthetic_guards.py` (đọc toàn bộ): với mỗi hàm benign của `primevul_train` (valid: `primevul_valid`) dài 5–300 dòng có guard 1 dòng hoặc 3 dòng, xóa một guard (ưu tiên guard chung identifier với dòng code kế tiếp). Kết quả là hàm "giả lỗi" có đúng một flaw line (dòng nạn nhân); hàm gốc là bản fixed của nó. Bỏ các hàm có text (bỏ whitespace) trùng bất kỳ split SecVulEval nào hoặc `primevul_test`. Mặc định `--max_train 60000`, `--max_valid 2000`. README: 40,000 cặp train (64% guard chung biến với dòng nạn nhân), 2,000 cặp valid.

| Run | Trên valid tổng hợp | SecVulEval | PrimeVul | Nguồn |
|---|---|---|---|---|
| `synth1` (λ 1/1, 1 epoch) | Top-1/5/10 74.7/91.4/95.8; pairs 99.1 | Top-10 64.3 (A 91.8, B 58.9, C 23.8); pairs 56.3 → 55.4 debias; ρ −0.21 | Top-10 51.8; pairs 58.78; PV full ROC 0.3901, AUPRC 0.0214 | `E5/README.md`; JSON khớp: `SL/s0_synth1/results.json` (pairs 56.28, ρ −0.2059), `R/transfer_analysis.json` (64.32 / 51.82) |
| `s13_conv` (init `synth1` rồi SecVulEval) | | Top-10 71.5 (A 92.8, B 71.7, C 32.5), Top-5 56.3; vs `s0_conv`: Top-10 +2.7 [+0.7;+5.4], Top-5 +2.7 [+0.4;+5.5], pairs +5.1 [−1.2;+9.5]; ρ −0.88; debias 52.8 (plain 51.0) | Top-10 58.8; pairs 64.8 → 50.5 debias; PV full ROC 0.22 → 0.52 | `E5/README.md`; JSON: `SL/s0_s13_conv/` (pairs 62.87 / 64.80, ROC 0.2211, ρ −0.873), `R/pair_protocol.json` (deb(tb) 51.77) |
| `s13bal_conv` (`--balance_length`, bỏ 3,285 cặp = 6,570 hàm, 35%) | | Top-10 65.8; pairs 56.0 → 51.0; ρ −0.69 | Top-10 54.3; pairs 58.3 → 52.9; PV full ROC 0.26 → 0.48 | `E5/README.md`; JSON: `SL/s0_s13bal_conv/` (56.03 / 58.33, ROC 0.2593) |

Hàng tổng kết của README "PrimeVul cặp trừ độ dài; ROC toàn tập sau trừ": `s0_conv` 53.3; 0.49. `synth1` 54.8; 0.48. `s13_conv` 50.5; 0.52. Các số "sau debias" của README lấy từ `debias_length.py`; tôi chỉ tìm được JSON debias cho `s0_conv` và `s0_base2` (`R/cmp_base2_vs_conv/debias.json`), nên các số debias của `synth1`, `s13_conv`, `s13bal_conv` là **chỉ có trong tài liệu** (số gần tương đương theo cách tính khác có trong `R/pair_protocol.json`: 54.96 / 51.77 / 52.04).

Kết luận của README: tiền huấn luyện tổng hợp giúp localization (+2.7 Top-10) nhưng không giúp mức hàm; cần run trộn `_mix_conv` (`--extra_train`). Preset `mix` và `pv_mix` trong `E5/colab/presets.py` dòng 158–161 tự ghi "(never run)"; không có thư mục kết quả.

### 4.3. `guard_audit.py` — luật "sink không được guard" trên điểm dòng của `pv1`

`E5/guard_audit.py` ("Tier 2a of localise, then audit the guards"). Không train. Lấy k=5 dòng code điểm cao nhất của `pv1` làm ứng viên sink; sink "được guard" tới mức các identifier của nó xuất hiện trong một dòng guard phía trước (if / while / for / assert / `?:` / early return, bằng regex). Bảy score hàm:

- `max_logit` (score gốc của model), `topk_mean_p`.
- `unguarded_max` = max p_i·(1−g_i); `unguarded_sum`; `unguarded_count` (số sink có g_i < 0.5).
- `guard_density` = −(#dòng guard / #dòng code) và `neg_guard_count` = −#dòng guard: **không dùng model**, là đối chứng (cái sau dính độ dài).

Kiểm tra cơ chế (log trong `R/guard_audit_pv1/`): "pairs with a changed line: 357 | flaw line among the top-5 sinks: 50.4% | flaw line unguarded in vul: 44.8% | its counterpart guarded in fix: 61.3% | both (the audit's mechanism fires): 12.6%". Tức cơ chế mà luật giả định chỉ xảy ra ở **12.6% của 357 cặp có dòng bị sửa** (≈ 45 cặp trên 564).

`R/guard_audit_pv1/pair_protocol.md` (564 cặp):

| Score | all: rank [CI] / deb | all: Net @50% [CI] (P-C @50%) | LM-337: rank / deb; Net @50% | adds-482: rank / deb; Net @50% | removes-65: rank / deb; Net @50% |
|---|---|---|---|---|---|
| `guard_density` | 53.2 [49.8;56.6] / 49.8 | +2.8 [+0.9;+4.8] (4.4) | 50.9 / 49.6; +1.5 [−0.3;+3.6] | 51.6 / 47.3; +2.9 [+0.8;+5.2] | 66.9 [57.7;76.2] / 80.0; +1.5 [−3.1;+6.2] |
| `max_logit` | 47.6 [43.7;51.5] / 55.9 | −1.6 [−3.5;+0.4] (2.1) | 48.7 / 53.4; −1.5 | 45.5 / 55.6; −2.3 [−4.4;−0.2] | 56.9 [44.6;67.7] / 49.2; +3.1 [−3.1;+9.2] |
| `neg_guard_count` | 69.3 [67.1;71.6] / 48.0 | +3.0 [+1.4;+4.6] (3.4) | 64.8 / 41.4; +0.9 | 73.1 / 44.4; +3.7 [+2.3;+5.6] | 46.2 / 80.0; −3.1 [−7.7;+0.0] |
| `topk_mean_p` | 44.2 [40.3;48.2] / 56.7 | −1.4 [−3.2;+0.4] | 46.4 / 50.7; −1.5 | 43.2 / 59.3; −2.1 [−3.9;−0.4] | 53.1 / 41.5; +1.5 |
| `unguarded_count` | 51.2 [47.4;54.8] / 25.0 | +2.1 [−0.4;+4.6] (5.9) | 50.6 / 24.0; +2.7 [−0.6;+5.9] | 50.8 / 15.6; +0.8 | 53.1 / 86.2; +1.5 |
| `unguarded_max` | 52.0 [48.2;55.9] / 60.2 | +0.2 [−1.8;+2.1] (2.8) | 53.0 / 55.6; +2.7 [+0.3;+5.0] | 50.9 / 60.4; −0.4 | 59.2 [48.5;70.0] / 55.4; +4.6 [−1.5;+12.3] |
| `unguarded_sum` | 49.9 [45.9;53.8] / 54.9 | +0.4 [−1.6;+2.3] (3.0) | 48.1 / 50.3; +1.5 | 49.6 / 56.4; +0.0 | 52.3 / 43.1; +1.5 |

Tại ngưỡng 0: `max_logit` 0.7/2.1/97.0/0.2, Net +0.5 [−0.2;+1.4]; `topk_mean_p` 0.0/100.0/0.0/0.0; `unguarded_count` 0.4/98.6/0.9/0.2, Net +0.2. `neg_guard_count` có rank 69.3 vì bản fixed thường có thêm guard (và dài hơn); sau debias còn 48.0. Không score có model nào hơn đối chứng không model. Dump: `R/guard_audit_pv1/audit.json` (582 KB, bản ghi từng hàm).

### 4.4. `counterfactual_score.py` — chèn guard giả rồi đo độ giảm điểm

`E5/counterfactual_score.py`: với mỗi hàm, lấy K=8 dòng code điểm cao nhất; chèn `if (!IDENT) return;` (hoặc `if (error) return;`) phía trên từng dòng; chấm lại. Score: `base_max` (max line logit), `cf_max_drop`, `cf_sum_drop` (tổng các độ giảm dương), `cf_top1_drop`, `cf_mix` = base_max + max drop. Đánh giá trên 564 cặp PrimeVul và trên mẫu 695 hàm lỗi + 2,000 benign ngẫu nhiên.

`R/counterfactual_synth1.json` (checkpoint `synth1`):

| Score | Cặp, raw: ROC / pair_acc / ρ_len | Cặp, debias: ROC / pair_acc | Mẫu toàn tập, raw: ROC / ρ_len | Mẫu toàn tập, debias: ROC |
|---|---|---|---|---|
| `base_max` | 0.5210 / 59.57 / −0.054 (AUPRC 0.5221) | 0.5159 / 57.80 | 0.3968 / −0.353 (AUPRC 0.2157) | 0.4863 |
| `cf_max_drop` | 0.5130 / 54.34 / +0.389 | 0.5164 / 60.28 | 0.5647 / +0.136 | 0.4847 |
| `cf_sum_drop` | 0.4935 / 44.59 / +0.620 | 0.5055 / 51.51 | 0.7377 / +0.784 | 0.5054 |
| `cf_top1_drop` | 0.5143 / 52.04 | 0.5177 / 57.71 | 0.5307 / +0.038 | 0.4886 |
| `cf_mix` | 0.5193 / 57.80 | 0.5179 / 58.87 | 0.4610 | 0.4838 |

`full_sample.pairs_n` = 48. `cf_sum_drop` đạt ROC 0.7377 trên mẫu toàn tập chỉ vì nó tương quan +0.784 với độ dài; sau debias còn 0.5054. Hàng "(chỉ độ dài, CV) 0.516 / 84.2 / 0.793 / +0.99" của README là **chỉ có trong tài liệu** (script in ra nhưng không lưu vào JSON). Counterfactual chỉ được chạy với checkpoint `synth1`; không có file kết quả cho `pv1` hay checkpoint khác.

---

## 5. Nhãn và rò rỉ

### 5.1. Nhiễu nhãn dòng SecVulEval (`E5/LABEL_NOISE.md`, `R/label_noise_stats.md`)

| | train | valid | test |
|---|---|---|---|
| Hàm lỗi có nhãn dòng | 8,054 | 1,081 | 1,037 |
| Dòng nhãn 1 | 42,201 | 8,829 | 7,245 |
| Dòng nhãn 1 "rác" | 5,044 (11.95%) | 792 (8.97%) | 1,161 (16.02%) |
| — chỉ ngoặc nhọn | 4.83% | 3.1% | 7.2% |
| — chỉ comment | 4.17% | 3.09% | 4.61% |
| — dòng trống | 2.09% | 1.98% | 3.11% |
| — `else` trần | 0.8% | 0.6% | 1.08% |
| Hàm có mật độ nhãn > 0.5 (số dòng nhãn 1 trong đó) | 600 (14,696 = 35%) | 66 (4,303) | 50 (3,574) |
| Hàm lỗi còn 0 nhãn sau khi bỏ rác | 31 | 2 | 9 |
| Hàm lỗi 0 nhãn ngay từ đầu (add-only) | 790 | 12 | 24 |

- Độ dài dòng trung bình nhãn 1 / nhãn 0 (train): 34.86 / 24.83 ký tự → 37.65 / 24.74 sau khi bỏ rác. `ANALYSIS.md`: logit dòng tương quan khoảng 0.6 với độ dài dòng.
- hermes idx 16033: 2,753/2,753 dòng đều nhãn 1; nó chiếm 2,236 trong 3,737 dòng của metric `same_text` (`ANALYSIS.md`).
- Bản lọc: train bỏ 936 hàm, xóa 1,508 nhãn rác ở 774 hàm; valid bỏ 113 hàm, xóa 298 nhãn; test giữ nguyên byte. Run `_conv_clean` trên bản lọc: `LABEL_NOISE.md` ghi "chưa chạy"; không có thư mục kết quả.
- Nhãn mâu thuẫn: comment trong `train_lines.py` (`--mask_contradict`) ghi 39% flaw line của SecVulEval train có text trùng một dòng trong bản fixed. `TONG_KET_24-25_10.md`: mask này đã bị bỏ; loại 19% hàm test đáng ngờ chỉ nâng Top-5 thêm 0.3–0.7 (chỉ có trong tài liệu).

### 5.2. Nhãn PrimeVul

- 207/564 cặp test (36.7%) là add-only: bản vulnerable không có dòng nào bị xóa/sửa nên không có flaw line (`R/gd3_0_audit/primevul_audit.md`; exp1 ghi "fix adds lines only 36.70%"). Train sạch: 2,923 changed / 1,424 add-only trên 4,347 cặp.
- Phân loại bằng tay 40 cặp test (`R/patch_taxonomy/manual_labels_test40.json`; "Labelled by Claude on 2026-10-25, one pass, no second annotator"): a_to_b 29; a_to_b cần thông tin ngoài hàm 12 (+2 mơ hồ/field); a_to_b local 15; không phải a_to_b 11 (3 trong đó cần ngoài hàm). README: 12/40 = 30% (CI 18–45%) cần thông tin ngoài hàm; 15/40 quyết định được trong hàm.
- Phân loại bằng regex (`R/patch_taxonomy/patch_taxonomy.json`, test 564 cặp): modify 58.2%, add_only 36.3%, trivial 3.0%, del_only 2.5%; a_to_b 62.8%; a_to_b_local_only 5.9%; a_to_b_needs_outside 52.5%. README tự đánh giá regex không dùng được: chỉ khớp nhãn tay 17/40 và đếm 52% so với 30%.
- Độ dài: 18.26% hàm cặp test dài hơn 2048 token (tokenizer Qwen2.5-Coder-7B), 10.82% hơn 3072, 8.33% hơn 4096; median 724, p90 3325 (`R/gd3_0_audit/primevul_audit.md`). Với LLM: 49 hàm bị cắt ở 24,000 ký tự.

### 5.3. Lối tắt độ dài (dạng "rò rỉ" qua cấu trúc dữ liệu)

| Sự kiện | Số | Nguồn |
|---|---|---|
| PrimeVul cặp test: bản fixed dài hơn | 86.97% (482 dài hơn, 65 ngắn hơn, 17 bằng) | `R/eval_pv1_best/pair_protocol.json`, `R/gd3_0_audit/primevul_audit.md` |
| — trong 337 cặp chênh < 5% | 83.83% (274 vs 46) | như trên |
| PrimeVul train sạch / valid sạch: "ngắn hơn = vulnerable" | 83.78% / 86.21% | `R/gd3_0_audit/primevul_audit.md` |
| PrimeVul full test: token trung vị vulnerable vs benign | 1,104 vs 216; trên 510 token: 72.95% vs 25.04% | `X1/results/results.json` |
| PrimeVul full test: chỉ độ dài | ROC 0.8057, AUPRC 0.1233 (`debias.json`); exp3 `length` ROC 0.8135, AUPRC 0.1303 | `R/cmp_base2_vs_conv/debias.json`, `X3/results/length/results.json` |
| SecVulEval: bản fixed dài hơn | 74.29% trên 10,024 cặp; 81.15% trên 979 cặp test | `X4/results/secvuleval_stats.json`, `R/cmp_base2_vs_conv/debias.json` |
| SecVulEval test: chỉ độ dài | pair 61.59 (logistic CV), 72.27 (controls.json), ROC 0.5069 | `R/cmp_base2_vs_conv/debias.json`, `R/controls.json` |

Hệ quả có số: trên PrimeVul hai tín hiệu độ dài **ngược chiều nhau** — toàn tập thì hàm lỗi dài hơn (ROC 0.81 cho "dài = lỗi"), trong cặp thì hàm lỗi ngắn hơn (87% cho "ngắn = lỗi"). `length_only` fit trên cặp (Tier 1) có rank cặp 76.4 nhưng ROC toàn tập 0.1952; `pv1` có ROC toàn tập 0.785 nhưng rank cặp 47.61.

### 5.4. Rò rỉ train/test

| Kiểm tra | Kết quả | Nguồn |
|---|---|---|
| SecVulEval train+valid → SecVulEval test | 0 commit chung (725 commit test) | `R/leak_audit.json` |
| SecVulEval train+valid → PrimeVul test pairs | 20 commit chung, 21 cặp test | như trên |
| PrimeVul train+valid → PrimeVul test pairs | 5 commit, 5 cặp | như trên |
| Hàm SecVulEval train còn giữ từ commit của PrimeVul test | 34 | như trên (`secvul_train_kept_functions_from_primevul_test_commits`) |
| Hàm train bị bỏ vì trùng PrimeVul test | 679 (kể cả partner) | `SL/s0_conv/train.log` dòng 2 |
| Bỏ cặp rò rỉ thì số đổi bao nhiêu | `s0_conv` 62.5 → 61.97 (n 543); `s13_conv` 64.80 → 64.83; `contrast03_conv` 60.64 → 60.22; `pv1` 47.61 → 47.41 (n 559) | `R/leak_audit.json` |
| SecVulEval ↔ PrimeVul trùng text | PrimeVul train 6,159 dòng (2,087 lỗi); valid 803; test 773 (251 lỗi); test_paired 481/1,128 (203/564 lỗi) | `X4/results/secvuleval_stats.json` |
| SecVulEval test nằm trong PrimeVul train | 757/2,606 (29%); 216 nằm trong PrimeVul test | `E5/TONG_KET_24-25_10.md` (chỉ có trong tài liệu) |
| OpenVul SFT: cặp test chung commit với tập train SFT | 156/564 (27.66%) → CLEAN 408 | `R/leak_audit_openvul.json` |
| OpenVul GRPO: hợp SFT ∪ RL | 168/564 (29.79%) → CLEAN 396 (RL riêng 15) | `R/gd0_audit/leak_audit_openvul_grpo.json` |
| PrimeVul project: train 592, test 200, chung 119 | cặp test thuộc project đã thấy 455 / chưa thấy 109 | `R/gd3_0_audit/primevul_audit.md` |

Ảnh hưởng của rò rỉ OpenVul lên Net@t0 (`R/openvul_rescore_summary.md`): `plain` CLEAN +9.31 vs LEAKED +8.97 (không chênh); `audit` +0.49 vs +9.62; `audit_hint` +5.39 vs +13.46.

Quan sát R1 (không phải kết luận của tài liệu): Qwen3.5-9B, model không train trên dữ liệu OpenVul, cũng cao hơn ở tập "LEAKED". `R/joint_rescore_summary.md`: `plain` CLEAN +2.70 [−1.5;7.1] vs LEAKED +9.62 [2.6;16.7]; `audit` +3.68 vs +9.62. Với phân hoạch GRPO 396/168 (`R/gd0_audit/pair_protocol_check.json`): `plain` clean 3.03 [−1.52;7.58] vs leaked 7.74 [1.19;14.29]; `audit` 4.29 [−1.01;9.85] vs 7.14; `audit_hint` 5.05 [−0.51;10.61] vs 10.12; `audit_rand` 6.82 [0.51;13.13] vs 5.95; `audit_hint_nt` 4.04 vs 3.57. Vậy chênh CLEAN/LEAKED không thể quy hết cho việc OpenVul nhớ dữ liệu; tập LEAKED có thể tự nó dễ hơn. Trên CLEAN, **không arm Qwen nào trừ `audit_rand` có CI của Net@t0 loại 0**.

Rò rỉ khác được ghi nhận: `pv1` có thể đã thấy một phần SecVulEval test (`TONG_KET`); commit message, CVE text và đường dẫn file bị bỏ có chủ đích khỏi dữ liệu (`prepare_secvuleval.py` docstring).

---

## 6. Ensemble / kết hợp

| Kiểu | Thành phần | Kết quả | So với thành phần tốt nhất / baseline | Nguồn |
|---|---|---|---|---|
| MEAN (z-score điểm dòng; trên PrimeVul là mức hàm) | ModernBERT + UniXcoder | Top-10 SEC 69.1; deb pair SEC 50.8; deb pair PV 54.5; PV full ROC debias 0.49 | −0.9 [−2.7;+0.7]; −0.2 [−3.9;+2.9]; +1.2 [−2.4;+4.1] | `E5/README.md` — chỉ có trong tài liệu |
| MEAN | A + B (λ=1) | 66.5; 61.2; 58.8; 0.50 | −2.2 [−4.0;−0.5]; +0.5 [−2.6;+3.1]; +0.6 [−2.2;+3.2] | như trên |
| MEAN | cả bốn run | 69.9; 57.8; 59.8; 0.49 | −0.1 [−3.6;+2.2]; −2.9 [−6.1;−0.4]; +1.1 [−2.2;+4.3] | như trên |
| Gộp dòng → hàm (9 cách) | từng run riêng | ROC toàn tập debias 0.50–0.53 mọi cách | length control 0.507 | `E5/README.md` — chỉ có trong tài liệu |
| MEAN score LLM (`llm_mean`), Qwen3.5-9B | `plain` + `audit` + `audit_hint` + `audit_rand` | Net@t0 8.87 [4.43;13.3]; rank 56.83 [52.93;60.55]; hòa 4.43%; LM-337 Net 5.93 [0.59;11.57], rank 52.08; add_only Net 13.04 [5.8;20.77] | `llm_mean − plain`: Net +4.43 [−0.35;9.22], rank +2.39 [−1.86;6.47]; add_only Net +10.63 [2.89;19.32]; changed +0.84; LM +1.48 | `R/llm_full_a100/compare_arms.json` |
| như trên, trên 550 cặp của `b8k` | như trên | Net 9.64 [5.09;14.0]; rank 57.18 | | `R/b8k_testpairs/compare_arms.json` |
| MEAN score LLM, OpenVul-4B | `plain` + `audit` + `audit_hint` | Net@t0 5.32 [1.42;9.40]; rank 59.22 [55.32;63.12]; hòa 10.64%; LM-337 Net 1.78 [−3.26;6.53], rank 56.53 [51.63;61.42] | `llm_mean − plain`: Net −4.08 [−8.52;0.18], rank +3.55 [−0.18;7.18]; add_only rank +7.25 [1.21;13.29] | `R/openvul_test/compare_arms.json` |
| AND trong một arm (`joint_rescore.py`) | verdict ∧ `prob ≥ 85%` ∧ sink "missing" nằm trong gợi ý | Qwen `audit_hint`: +8.51 [4.3;12.8]; LM +7.01 [0.9;13.1]; OpenVul: +3.90 [−0.4;8.5] | Qwen `audit_hint` t0 +6.38; `audit` ≥85% không gợi ý +7.62 | `R/joint_rescore_summary.md`, `R/openvul_rescore_summary.md` |
| "OR" ngầm (budget 8K: nhiều sink hơn → dễ flag hơn) | `audit_8k` | flag 89.55; Net 3.45 [0.55;6.55]; sink "missing"/hàm 2.94 (so với 1.99) | `audit_8k − audit` −1.64 [−6.55;3.27] | `R/b8k_testpairs/` |

Những điều cần lưu ý khi đọc bảng:

- `llm_mean` được script tự gọi là "exploratory" (`compare_arms.py` dòng 107–112). Ở Qwen nó là số Net@t0 cao nhất của họ model này (8.87), nhưng contrast với `plain` có CI chạm 0 (+4.43 [−0.35;9.22]). Ở OpenVul nó **giảm** Net so với `plain` (−4.08) trong khi tăng rank (+3.55): trung bình hóa giúp thứ tự nhưng ngưỡng 0 không còn là ngưỡng tốt.
- Không có kết hợp chéo họ model: không có LLM + encoder/probe, không có Qwen + OpenVul, không có stacker học được, không có AND/OR giữa hai model khác nhau. `plain − line_model` chỉ là một contrast, không phải ensemble.
- Bộ lọc `≥85%` và `Sink-in-Hint` được chọn sau khi nhìn test; không có lần chạy LLM nào trên valid để chọn ngưỡng (xem mục 8).

---

## 7. Line-level (ngắn)

### 7.1. Số chính

SecVulEval test, 1,037 hàm lỗi có flaw line (Exact Top-1/5/10):

| Run | Top-1/5/10 | Nguồn |
|---|---|---|
| ngẫu nhiên | 11.57/35.39/48.22 | `R/controls.json` |
| dòng dài nhất (longest-line) | 20.15/48.22/62.01 | `R/controls.json` |
| `s0_conv` | 27.48/53.62/68.76 | `R/cmp_base2_vs_conv/bootstrap.json` |
| `s0_base2` / `s1_base2` | 27.87/56.12/69.62 và 29.12/54.39/68.95 | như trên |
| `s0_lw` | 30.28/58.05/70.78 | `R/cmp_lw_vs_base2/bootstrap_vs_s0.json` |
| `s13_conv` | 28.0/56.3/71.5 (Top-10 71.46) | `R/gd0_audit/nms_hunk_rescore.md`, `R/transfer_analysis.json` |
| unixcoder 1024 | 28.1/55.7/70.0 | `E5/README.md`; Top-10 70.01 trong `transfer_analysis.json` |
| `contrast_conv` / `contrast03_conv` | 25.7/50.0/62.9 và 25.2/51.6/66.2 | `E5/README.md`; Top-10 62.87 / 66.15 trong `transfer_analysis.json` |

Mức tăng thực so với longest-line ở Top-10 là khoảng +7 đến +9.5 điểm. Bootstrap (theo project): `base2 s0 − conv` Top-5 +2.51 [−0.38;4.72]; `lw − base2 s1` Top-5 +3.66 [1.12;7.10]; `contrast_conv − conv` Top-10 −5.88 [−8.50;−3.44]. Với NMS r=3 và tiêu chí Hunk±2 (`R/gd0_audit/nms_hunk_rescore.md`): `s0_base2` Top-5 66.2 → 74.3, Top-10 85.2; `s13_conv` Top-10 87.0; longest (không NMS) Hunk±2 62.9 / 76.5.

PrimeVul test, 357 hàm lỗi có flaw line:

| Run | Exact Top-1/3/5/10 | Ghi chú | Nguồn |
|---|---|---|---|
| ngẫu nhiên | 6.96/17.59/26.01/41.52 | MFR 46.26 | `R/controls_primevul_lines.json` |
| longest_line | 10.36/26.05/35.29/52.38 | line ROC 0.6269 | như trên |
| `pv1` (train trên PrimeVul) | 18.21/43.1/50.14/61.62 (`eval.log`); 18.77/43.14/50.42/61.62 (`lines_anvil_style`) | median IFA 4; line ROC 0.7473; nhóm A (n 103) Top-10 90.29, B (122) 61.48, C (132) 39.39 | `R/eval_pv1_best/{eval.log, pair_protocol.json}` |
| `pv1` + NMS r3, Hunk±2 | Top-3/5/10 56.3/68.3/82.1 (raw Hunk±2 53.5/61.6/72.5; longest Hunk±2 40.1/49.6/66.1) | add-only (n 204, anchor "after"): Hunk±2 Top-5 55.9 vs longest 38.7 | `R/gd0_audit/nms_hunk_rescore.md` |
| SecVulEval-trained → PrimeVul (transfer) | Top-10: `s13_conv` 58.82; `lw` 61.62; unixcoder 60.78; `base2` 58.54 / 57.70; `s0_conv` 59.38; `contrast03_conv` 50.42; `synth1` 51.82 | `s13_conv` Top-1/3/5 16.81/32.49/45.10, line ROC 0.7538 | `R/transfer_analysis.json`, `R/pair_protocol.json` |

LLM ở mức dòng (Qwen, 356 hàm): `any_sink_is_a_flaw_line` 32.3 (`audit`) / 41.0 (`audit_hint`) / 29.5 (`audit_rand`) — `R/llm_full_a100/scores/summary.json`. Hàng ANVIL và các số văn liệu trong `E5/README.md` là chỉ có trong tài liệu.

### 7.2. Model dòng được train thế nào (`E5/train_lines.py`, `E5/prepare_primevul_lines.py`, `E5/prepare_secvuleval.py`)

**Nhãn.** Docstring `train_lines.py`: "lines of the vulnerable version touched by the fix are 1, every other line - of the vulnerable version, of its fixed version and of unrelated benign functions - is 0."

**Kiến trúc.** Encoder → dropout 0.1 → mean-pool token của từng dòng (tùy chọn `--arch norm_maxmean`) → `Linear(h,h) → Tanh → Dropout(0.1) → Linear(h,1)` → một logit mỗi dòng. **Không có đầu ra mức hàm riêng.**

**Score mức hàm.** `score_rows`: "function logit = max line logit" (`fn = [float(s.max()) ...]`). Dòng được nhiều cửa sổ nhìn thấy giữ giá trị max. Mọi số mức hàm của exp5 (ROC, AUPRC, pairs, P-C…) đều là max logit dòng này, trừ khi ghi là gộp hậu xử lý.

**Model được train trên những hàm nào.** Luật trong code:

```
train_rows = [r for r in train_all if r["idx"] not in leak
              and (pair_mode or not (r["target"] == 1 and not r["flaw_lines"]))]
pair_mode = args.lam_line > 0 or args.lam_fn > 0 or args.pair_batches
```

| Loại hàm | BCE thuần (`lam_line` = `lam_fn` = 0) | Pair mode (`lam_*` > 0) |
|---|---|---|
| Hàm lỗi có flaw line | có; flaw line = 1, dòng khác = 0 | có |
| Hàm lỗi add-only (không flaw line) | **bị bỏ** | giữ; chỉ chịu function hinge, line BCE bị che (`"bce": bool(r["flaw_lines"])`) |
| Bản fixed của cặp (kể cả partner của hàm add-only đã bị bỏ) | có; mọi dòng = 0 | có; mọi dòng = 0 |
| Hàm benign không cặp | có; mọi dòng = 0 | có |
| Hàm trùng PrimeVul test (`in_primevul_test`) và partner | bị bỏ | bị bỏ |

Số hàm thực tế (dòng log đầu của `train.log`):

- `s0_conv` (SecVulEval, BCE): "dropped 679 train functions overlapping the PrimeVul test set"; "train 18795 functions (add-only fixes dropped) | valid 2584 | test 2606" — `SL/s0_conv/train.log` dòng 2–3.
- `s0_contrast03_conv` (SecVulEval, pair mode): "train 19571 functions" (giữ thêm 776 hàm add-only) — `SL/s0_contrast03_conv/train.log` dòng 6.
- `s0_pv1` (PrimeVul, BCE): "dropped 0 train functions"; "train 87247 functions (add-only fixes dropped) | valid 4124 | test 1128" — `SL/s0_pv1/train.log` dòng 4–5.

SecVulEval (`prepare_secvuleval.py`): giữ mọi hàm của dataset; `pair_idx` là null với hàm không có partner; chia theo project. Nên tập train SecVulEval gồm cả ba loại: hàm lỗi, bản fixed, và hàm không lỗi không cặp.

PrimeVul (`prepare_primevul_lines.py`): train/valid/test lấy từ `primevul_{train,valid,test}_paired.jsonl` (split thời gian của PrimeVul; test = đúng 564 cặp). Flaw line = dòng của bản vulnerable mà bản vá xóa hoặc sửa (difflib). Mỗi cặp ghi hai dòng dữ liệu: bản lỗi (target 1) và bản fixed (target 0, `flaw_lines = []`). `--extra_benign N` thêm N hàm benign không cặp của `primevul_train` làm dòng target 0; hàm benign trùng text với hàm test không bao giờ được dùng; dòng train/valid chung commit hoặc text với test bị bỏ cùng partner. Preset `prep_pv_b80k` ghi "PrimeVul pairs + 80k benign (the pv1 data)". Kiểm tra chéo của R1: 4,347 cặp sạch × 2 − 1,424 hàm lỗi add-only + 80,000 = 87,270, gần với 87,247 trong log (chênh 23, có thể do bước làm sạch của script khác với `gd3_0_audit`; tôi không có file thống kê của bước prepare để khẳng định).

**Loss.** BCE từng dòng với `pos_weight = min(20, n_neg / n_pos)`. Tùy chọn: line hinge (flaw line trong bản lỗi phải hơn dòng tương ứng trong bản fixed một `margin`), function hinge (logsumexp các dòng của hàm lỗi phải hơn của hàm fixed), `--loss listwise` (softmax trên các dòng của hàm + `lam_bce` × BCE), `--mask_contradict`, `--balance_length`, `--collar_radius`, `--extra_train`. Chọn epoch theo `--select` (`top5_same_text` mặc định, `top5_pair_debias`, `top5_top10`) — đều là tiêu chí mức dòng hoặc cặp, không có tiêu chí ROC/AUPRC mức hàm.

**Hệ quả cho câu hỏi mức hàm (có số).** `pv1` chỉ có BCE dòng; mọi dòng của bản fixed và của 80k hàm benign đều là âm. Score hàm của nó (max logit) có ROC toàn tập 0.785 nhưng tại ngưỡng 0 chỉ flag 2.57% hàm cặp (P-B 96.99%) và rank cặp 47.61. Không có run nào train `pv1`-kiểu với function hinge trên PrimeVul.

---

## 8. Chưa từng thử (ở mức hàm) — chỉ liệt kê khoảng trống có bằng chứng

Tôi không đánh giá giá trị của từng mục. "Bằng chứng" = vì sao tôi tin là chưa có.

| # | Khoảng trống | Bằng chứng |
|---|---|---|
| 1 | **Oracle / gold-line hint** (đưa đúng dòng bị sửa làm gợi ý) → mức hàm | `ARMS` trong `E5/llm_audit.py` không có arm nào dùng `flaw_lines`; grep `oracle\|gold\|ground truth` trên `E5/*.py`, `E5/*.md` không ra arm nào. Không có cận trên cho "localise rồi audit". |
| 2 | `plain_hint`, `plain_hint_nms`, `plain_rand` (gợi ý với prompt `plain`) | Đã code; contrast đã khai báo trong `compare_arms.py` dòng 31–33; `FINAL_REPORT.md` §4 đề xuất; không có thư mục kết quả. Preset `gd1_smoke50` có nhắc `plain_hint_nms.jsonl` nhưng không có file đó trong `R/`. |
| 3 | `debate_rand`, `debate_none`; `debate_nms` ở quy mô thật | Đã code; `debate_nms` chỉ có 4 hàm (`R/gd1_sanity/`). |
| 4 | `audit_rand` trên OpenVul | `R/openvul_test/` chỉ có `plain`, `audit`, `audit_hint`. Nên hiệu ứng gợi ý trên OpenVul chưa có đối chứng ngẫu nhiên. |
| 5 | Ngữ cảnh ngoài hàm trên OpenVul; ngữ cảnh với prompt `plain` (bất kỳ model nào) | `R/llm_ctx_test/` chỉ có 3 arm Qwen; `ARMS` không có `plain_ctx`. `partial_eval_vs_sft.json` chỉ dùng lại `audit_ctx` của Qwen trên 25–50 cặp. |
| 6 | Think budget lớn hơn cho arm gợi ý / rand / ctx / OpenVul | Chỉ có `R/b8k_testpairs/` (Qwen `audit`, 8192). `FINAL_REPORT.md` §4 đề xuất 4096 hoặc 6144 để `think_forced` < 5%; chưa chạy; ngay ở 8192 vẫn 37.1% forced. Các arm ctx chạy với 89–92% câu trả lời bị ép. |
| 7 | Self-consistency (`--n_samples` > 1) ở quy mô đủ lớn; lặp lại có chủ đích để đo nhiễu chạy lại | Chỉ có smoke GRPO dở dang (n=3, 51 hàm). Lần lặp duy nhất là `audit` vô tình chạy hai lần. |
| 8 | Đánh giá OpenVul GRPO đầy đủ | Chỉ sanity 4 hàm và 51 hàm / 25 cặp. |
| 9 | Bất kỳ arm LLM sinh văn bản nào trên **toàn bộ test 25,911 hàm** | Mọi thư mục LLM có n = 1,126 (hoặc ít hơn). Vì vậy không có ROC / AUPRC / F1 / VD-S toàn tập cho `plain` OpenVul, arm có Net cặp tốt nhất. Chỉ `zero_shot_yesno` của Tier 1 (đọc logit yes/no, Qwen2.5-Coder-7B) có ước lượng toàn tập. |
| 10 | Chọn ngưỡng / bộ lọc LLM trên valid | Không có thư mục kết quả LLM nào trên valid dù `compare_arms.py` có `--paired primevul_valid_paired.jsonl` và có `E5/inputs/valid_pairs.jsonl`, `ctx_valid_pairs.jsonl`. `t_median` và `prob ≥ 85%` đều tính / chọn trên test. |
| 11 | Tier 2 QLoRA có số test | `R/gd3_2_lora_sanity/t2_results.json`: `test_pairs`, `test_fulltest`, `gate` đều null. Preset `gd3_2_lora_nohint`, `gd3_2_head_only`, `gd3_2_head_only_sanity` có trong `presets.py` (dòng 386–399) nhưng không có thư mục kết quả. |
| 12 | Encoder train trên PrimeVul với pair loss / listwise / nhãn sạch | `pv1` là BCE thuần (`lam_line` 0.0, `lam_fn` 0.0). Preset `pv_lw_clean`, `pv_mix` ("never run") không có thư mục kết quả. |
| 13 | Encoder 2048 token có **đầu ra mức hàm riêng** hoặc loss mức hàm trên toàn bộ phân bố | Score hàm luôn là max logit dòng. Train nhãn hàm chỉ có exp3 (512 token, 1:5, 1 seed). `TONG_KET` nhắc ticket "Thử model hai đầu ra" nhưng không có run. |
| 14 | Các run SecVulEval đã lên kế hoạch | `_conv_clean` ("chưa chạy"), `_mix_conv` ("never run"), `_secvul_lw_clean`, `s13b` (bỏ dở): không có thư mục kết quả. Seed thứ hai cho A/B theo công thức conv: chưa chạy (`ANALYSIS.md` đề xuất). |
| 15 | Ngữ cảnh ngoài hàm cho encoder hoặc probe; dùng trường `context` của SecVulEval | `HANDOFF.md`: input chỉ là code; mọi encoder / probe nhận một hàm. |
| 16 | Kết hợp chéo họ model (LLM + probe / encoder; Qwen + OpenVul; stacker) | Chỉ có `llm_mean` trong cùng một model và ensemble z-mean giữa encoder (mục 6). |
| 17 | Một score vừa tốt trên cặp vừa tốt trên toàn tập | Không phải thí nghiệm bị thiếu mà là kết quả vắng mặt: xem 1.K. Chưa có thử nghiệm nào tối ưu đồng thời hai mục tiêu (ví dụ probe train trên cặp + benign với ràng buộc độ dài) ngoài `probe_mixed_benign` và `mlp_len_orth`. |
| 18 | Phân tích theo CWE / theo project cho các arm LLM | Các file `pair_protocol.json` và `compare_arms.json` chỉ có tập con all / length_matched / adds / removes / changed / add_only / clean / leaked. (Giới hạn: tôi chỉ khẳng định cho các file đã đọc.) |
| 19 | Model lớn hơn 9B hoặc model API | Không có thư mục kết quả; các số GPT-4 / VulTriage trong `E5/README.md` là trích văn liệu. |

Hai mục **đã thử** dù dễ tưởng là chưa: ngữ cảnh ngoài hàm thật vs giả (`llm_ctx_test`, mục 2.4) và think budget 8K (`b8k_testpairs`, mục 1.G).

---

## 9. Mâu thuẫn / số không khớp

Xếp theo mức ảnh hưởng tới kết luận mức hàm.

1. **`FINAL_REPORT.md` Bảng 2.1 không khớp JSON mà nó trích** (`R/llm_full_a100/pair_protocol.json`). Chỉ hàng `audit` khớp. Net@t0 của `plain`, `audit_rand`, `audit_hint` khớp, nhưng:
   - `plain`: tài liệu P-C/P-V/P-B/P-R 13.3/60.5/17.2/8.9, JSON 12.94/62.77/15.78/8.51; debiased 49.0% vs 59.04 (hoặc 56.03 theo biến thể giữ hòa); CI Net [+0.5;+8.3] vs [0.71;8.16].
   - `audit_rand`: 19.0/41.0/27.7/12.4 vs 22.7/37.06/24.11/16.13; debiased 49.6% vs 41.58; flag 56.6 vs 56.47.
   - `audit_hint`: 19.0/47.2/21.5/12.4 vs 19.68/46.28/20.92/13.12; debiased 49.1% vs 43.62; flag 62.9 vs 62.68.
   - `audit_hint_nt`: mọi số khác — tài liệu flag 78.5, 13.8/64.5/9.9/11.7, Net@t0 +2.13 [−2.0;+6.2], Net@t_median +4.26 [+0.0;+8.7], rank 52.3 [48.9;55.6], debiased 47.5; JSON 75.18, 15.43/61.7/11.35/11.52, +3.9 [−0.18;7.98], +1.95 [−0.18;4.26], 53.63 [50.89;56.47], 54.08.
   Ba bản `FINAL_REPORT.md` (gốc repo, `E5/`, `X6/README.md`) giống hệt nhau theo md5 nên cùng sai.
2. **Hai định nghĩa "debiased rank" lẫn nhau.** `pair_protocol.json` đã lưu chỉ có `rank_acc_debiased`, giá trị bằng `rank_acc_debiased_tiebreak` của `compare_arms.json` (bản script cũ). Bản `pair_protocol.py` hiện tại định nghĩa `rank_acc_debiased` là biến thể giữ hòa 0.5. Ví dụ Qwen `audit`: 46.99 (tb) vs 56.56 (0.5); `audit_rand` 41.58 vs 53.55. Chỉ `R/gd0_audit/pair_protocol_check.json` có cả hai khóa. Các câu "sau debias LLM dưới 50%" dựa trên biến thể tb là do cặp hòa bị độ dài quyết định, không phải do model.
3. **`t_median` không phải "flag rate 50%".** `FINAL_REPORT.md` và docstring gọi vậy; flag rate thực: OpenVul 27.7–29.5% (ngưỡng 1.25); Qwen 28.9–42.9% (ngưỡng 1.35) và 5.94% cho `audit_hint_nt` (ngưỡng 1.45); lần chạy ctx 38.0–47.9%. Do score rời rạc và phép so là `>` chặt.
4. **Cùng arm `audit`, hai lần chạy cho số khác nhau** (cùng prompt, cùng budget, cùng model): `llm_full_a100` flag 76.15, Net@t0 5.14, Net@t_median 10.99, think_forced 94.0%; `llm_ctx_test` flag 85.28, Net@t0 6.03, Net@t_median 9.57, think_forced 89.4%. Chênh flag rate 9 điểm lớn hơn nhiều hiệu ứng giữa các arm.
5. **K gợi ý khác nhau giữa hai model**: K=5 ở Qwen (`llm_full_a100`), K=3 ở OpenVul (`openvul_test`). `FINAL_REPORT.md` so hai lần chạy mà không nêu.
6. **`FINAL_REPORT.md` về ADD_ONLY**: viết rằng "ngay cả khi áp bộ lọc này" `audit_rand` đạt +13.04% so với `audit_hint` +12.08%. Thực tế `joint_rescore.py` chỉ chấm `audit_rand` ở "Default t0" (không lọc); +12.08% của `audit_hint` là có lọc. Ở t0 không lọc `audit_hint` ADD_ONLY là +8.21 (`joint_rescore`) / +7.73 (`compare_arms`).
7. **`joint_rescore` vs `pair_protocol` cho cùng arm** (luật quyết định khác nhau): Qwen `plain` +4.61 vs +4.43; `audit` +5.32 vs +5.14; `audit_hint` +6.38 (19.7/45.9/21.1/13.3) vs +6.56 (19.68/46.28/20.92/13.12); OpenVul `plain` +9.22 vs +9.40. `joint_rescore.py` luôn nạp arm ctx từ `R/llm_ctx_test` (Qwen), nên các hàng `audit_ctx`/`audit_ctxfake` trong `openvul_rescore_summary` nếu có cũng là của Qwen.
8. **`llm_mean` không cùng thành phần ở hai model**: Qwen = trung bình 4 arm (có `audit_rand`), OpenVul = 3 arm.
9. **`pv1` bị mô tả sai ở hai chỗ**: `SL/s0_pv1/primevul_results.json` ghi `trained_on: "SecVulEval (exp5)"` trong khi `args.data` là `primevul_lines_b80k`; bảng thuật ngữ của `TONG_KET_24-25_10.md` ghi pv1 dùng "nhãn function" trong khi code và chuỗi `experiment` là nhãn dòng.
10. **Top-1/5 của `pv1` có hai bộ số**: 18.21 / 50.14 (`eval.log`, `results.json`; README gốc sau lần sửa 21/11) vs 18.77 / 50.42 (`lines_anvil_style` trong `pair_protocol.json`, `leak_audit.json`). Hai quy ước chấm; README trước 21/11 dùng 18.8 và 50.4.
11. **Chỉ độ dài trên PrimeVul full test đổi dấu theo nơi fit**: ROC 0.8057 khi fit trên phân bố toàn tập (`debias.json`; exp3 `length` 0.8135) vs 0.1952 cho `length_only` của Tier 1 (fit trên cặp). Không phải lỗi, nhưng hai số cùng tên "length_only" trái ngược nhau.
12. **Số debias cho cùng một run khác nhau theo phương pháp**: `s0_conv` PrimeVul pairs 53.28 (`debias_same`), 54.26 (`debias_xfer`), 54.7 (`R/pair_protocol.json`); README dùng 53.3 ở một bảng và 54.3 ở bảng khác. `s13_conv` 50.5 vs 51.77; `synth1` 54.8 vs 54.96. Số raw cũng lệch nhẹ: `s0_conv` 62.41 (`primevul_results.json`) vs 62.5 (`pair_protocol.json`, `debias.json`); unixcoder 59.93 vs 59.75.
13. **exp2 `ranking_accuracy_pct`** trong `X2/results/results.json` (head 52.13, headtail 59.57, slice 58.51) vs `ranking_check.json` (47.70 / 51.06 / 50.44). README giải thích nhiễu fp32/fp16; CSV dùng số đã sửa.
14. **exp1 head vs exp2/head** (cùng cấu hình): rank 47.25 vs 47.70; Top-10 dòng 43.98 vs 44.26; Top-1 10.64 vs 10.92.
15. **Luật độ dài**: exp1 "shorter is vulnerable" 85.46% (chars) / 84.22% (tokens) vs `pair_protocol` "longer is fixed" 86.97%; `X4/README.md` "~86%"; `HANDOFF.md` viết "trong PrimeVul hàm lỗi dài hơn" (đúng cho toàn tập, sai cho cặp).
16. **SecVulEval "fixed dài hơn"**: 74.29% trên 10,024 cặp (`X4`) vs 81.2% / 81.15% trên cặp test.
17. **Hai định nghĩa length-matched**: `ANALYSIS.md` abs(Δchars) ≤ 20 (344 cặp SecVulEval) vs `test.extra` của base2 `n_length_matched` 636 (< 5%). Trên PrimeVul luôn là < 5% (337).
18. **`TRANSFER_ANALYSIS.md` "11/11 run"** dưới prevalence trong khi bảng có 13 run: `pv1` (+5.77) và pilot contrast (n.a.) bị loại ngầm.
19. **Số trùng SecVulEval–PrimeVul theo hướng đếm**: `TONG_KET` 757 / 216 hàm SecVulEval test vs `X4` 773 dòng PrimeVul test.
20. **Project đã thấy / chưa thấy của cặp test**: 455 / 109 (`gd3_0_audit`, `t1_report`) vs 266 / 298 trong `t2_results.json` (sanity chỉ train 200 cặp nên ít project được tính là đã thấy).
21. **Rò rỉ**: `E5/README.md` nói bỏ "679 hàm"; `leak_audit.json` vẫn báo 34 hàm train giữ lại từ commit của PrimeVul test. `ANALYSIS.md` "No leakage found" chỉ nói về SecVulEval train vs test; không bao gồm 757/2,606 hàm SecVulEval test nằm trong PrimeVul train.
22. **README gốc: `longest`+NMS Hunk±2 = 42.9/58.3/75.1** — `R/gd0_audit/nms_hunk_rescore.{md,json}` chỉ có `longest` không NMS (40.1/49.6/66.1); khóa JSON của PrimeVul là `raw`, `nms_r3`, `longest`, `anchor`. → chỉ có trong tài liệu. Do đó "mức tăng thực +13.4/+10.0/+7.0" cũng chỉ có trong tài liệu.
23. **Ngẫu nhiên Top-10 SecVulEval**: 48.22 (`R/controls.json`, `E5/README.md`) vs 48.7 (`ANALYSIS.md`, `TONG_KET`); Top-1 11.57 vs 11.4.
24. **Counterfactual**: hàng "(chỉ độ dài, CV)" có trong README nhưng không có trong JSON; `cf_mix` có trong JSON nhưng không có trong README.
25. **"356 hàm lỗi có nhãn dòng"** (`FINAL_REPORT.md`) vs 357: 356 là `n_vul_with_flaw_lines` — số hàm lỗi có flaw line **và** có danh sách sink đọc được, khác nhau theo arm (339–356 ở Qwen; 346 / 350 ở OpenVul).
26. **n = 1126 vs 1128**: 1,128 dòng được chấm nhưng idx 349259 và 439495 lặp; `score` giữ dòng cuối. `b8k` có n = 1108 (8 lỗi HTTP 400) → 550 cặp.
27. **OpenVul `plain` deb(0.5) 56.03 trùng đúng Qwen `plain` 56.03**: đã kiểm tra hai file `compare_arms.json`, đây là trùng hợp thật (tb khác nhau: 53.01 vs 59.04).
28. Không tìm thấy JSON cho: ensemble (`ensemble_scores.py`), gộp dòng→hàm (`aggregate_scores.py`), probe guard (`probe_guards.py`), debias của các run ngoài `s0_conv`/`s0_base2`. Mọi số của chúng trong README là chỉ có trong tài liệu.

---

## 10. Tóm tắt số then chốt cho câu hỏi "mức hàm còn cải thiện được không"

Chỉ là sắp xếp lại số ở trên, không thêm suy đoán.

1. Tín hiệu độ dài mạnh và ngược chiều giữa hai cách đánh giá: toàn tập ROC 0.8057 cho "dài = lỗi"; trong cặp 86.97% cho "ngắn = lỗi".
2. Encoder tốt nhất train trên PrimeVul (`pv1`): ROC toàn tập 0.785 (dưới chỉ-độ-dài), AUPRC 0.0845, rank cặp 47.61, Net@t0 +0.53.
3. Mọi encoder train trên SecVulEval: AUPRC PrimeVul dưới prevalence; ROC sau debias 0.47–0.49.
4. Net@t0 tốt nhất trên 564 cặp: OpenVul-4B `plain` +9.40 [5.14;13.83] (CLEAN +9.31); Tier 1 `probe_std` +10.1 (nhưng ROC toàn tập 0.33).
5. Gợi ý dòng: `audit_hint − audit_rand` = 0.0 [−6.74;6.91] trên Qwen. Oracle hint chưa từng thử.
6. Ngữ cảnh ngoài hàm: real − fake +2.08 [−2.93;7.66] tại t0 trên 337 cặp; real − none −0.30. Không đạt; ~90% câu trả lời bị ép kết thúc.
7. Think budget 8K: think_forced 94.0% → 37.1%, flag 76 → 89.6, Net 5.09 → 3.45.
8. Kết hợp: `llm_mean` Qwen 8.87 [4.43;13.3] (so với `plain` +4.43 [−0.35;9.22]); trên OpenVul nó giảm Net (−4.08).
9. Nhiễu chạy lại của một arm (flag rate lệch 9 điểm) cùng cỡ hoặc lớn hơn mọi hiệu ứng giữa các arm LLM đã báo cáo.
10. Chưa có: LLM sinh văn bản trên toàn bộ 25,911 hàm; ngưỡng chọn trên valid; Tier 2 có số test; encoder PrimeVul với pair loss; kết hợp chéo họ model.
