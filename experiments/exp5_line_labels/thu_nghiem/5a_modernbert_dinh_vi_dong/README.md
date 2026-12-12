# 5a – ModernBERT định vị dòng lỗi bằng nhãn từng dòng

> Trạng thái: đã xong. Phần "chấm hàm bằng điểm dòng" đã đóng (kết quả âm). Mô hình `eval_pv1_best` đang dùng làm mốc định vị dòng và làm nguồn gợi ý dòng cho 5b/5c · Thời gian chạy: 10/2026, chấm lại trên CPU 11/2026 · Kết quả lưu ở: `results/`

Quy ước trong file này: số thập phân viết bằng dấu phẩy, làm tròn 1 chữ số từ file nguồn (ROC/AUPRC: 3 chữ số). Tên run rút gọn, ví dụ `s0_conv` là thư mục `results/slide_ModernBERT-base_2048_s0_conv/`.

## Câu hỏi nghiên cứu

1. Nếu dạy mô hình bằng nhãn **từng dòng** (dòng của bản lỗi bị bản vá xóa hoặc sửa = 1, mọi dòng khác = 0), nó có chỉ đúng dòng lỗi tốt hơn các đối chứng đơn giản (dòng ngẫu nhiên, dòng dài nhất) không?
2. Điểm dòng đó có dùng được để nói "hàm này có lỗi", hoặc phân biệt bản lỗi với bản đã vá, sau khi loại lối tắt độ dài không?
3. Cải thiện trên SecVulEval có chuyển sang PrimeVul không? Train thẳng trên PrimeVul (`pv1`) có hơn không?

## Cách làm (tóm tắt)

- **Dữ liệu.** SecVulEval: nhãn dòng lấy từ bản vá, chia theo project (test là project chưa thấy). PrimeVul: nhãn dòng lấy từ cặp lỗi/vá bằng `difflib`; tập `pv1` thêm 80.000 hàm lành.
- **Mô hình.** ModernBERT-base, cửa sổ trượt 2048 token. Trung bình token của mỗi dòng → một logit cho dòng. Điểm hàm = logit dòng cao nhất.
- **Loss.** BCE theo dòng. Biến thể: hinge so bản lỗi với bản vá (`contrast`), listwise (`lw`), học sơ bộ trên cặp tự tạo "rút guard" rồi dạy tiếp (`synth1` → `s13`), cân độ dài (`s13bal`), đổi backbone (UniXcoder).
- **Chấm và kiểm chứng.** Đối chứng dòng ngẫu nhiên / dòng dài nhất, khử thiên lệch độ dài, bootstrap theo project, kiểm rò rỉ theo commit, giao thức cặp của PrimeVul. Chi tiết ở [PIPELINE.md](PIPELINE.md).

Chỉ số dùng trong bảng (định nghĩa đầy đủ ở [docs/BO_DO.md](../../../../docs/BO_DO.md)):

- **Top-K Exact**: % hàm lỗi có ít nhất một dòng lỗi thật nằm trong K dòng điểm cao nhất.
- **Hunk±2**: tính là trúng nếu dòng được chọn cách dòng lỗi thật tối đa 2 dòng.
- **NMS (r=3)**: khi lấy Top-K, bỏ các dòng nằm trong vòng 3 dòng quanh một dòng đã chọn, để K dòng rơi vào K vùng khác nhau.
- **Xếp đúng cặp**: % cặp (bản lỗi, bản vá) mà bản lỗi được điểm cao hơn. "Sau trừ độ dài" = sau khi trừ phần điểm đoán được chỉ từ độ dài hàm.
- **P-C, P-R, net**: P-C = gắn cờ bản lỗi và không gắn cờ bản vá; P-R = ngược lại; net = P-C − P-R (0 nghĩa là không có tín hiệu).
- **ROC-AUC, AUPRC**: đo khả năng tách hàm lỗi khỏi hàm lành trên toàn tập. ROC 0,5 là ngẫu nhiên; AUPRC ngẫu nhiên bằng tỉ lệ hàm lỗi.

## Kết quả chính

**Bảng 1 – Định vị dòng trên PrimeVul, mô hình `eval_pv1_best` (train trên PrimeVul), 357 hàm lỗi có nhãn dòng.** Nguồn cả bảng: [results/nms_hunk_rescore/nms_hunk_rescore.md](results/nms_hunk_rescore/nms_hunk_rescore.md).

| Cách xếp dòng | Exact Top-1 / 3 / 5 / 10 | Hunk±2 Top-1 / 3 / 5 / 10 |
|---|---|---|
| Mô hình | 18,2 / 43,1 / 50,1 / 61,6 | 31,4 / 53,5 / 61,6 / 72,5 |
| Mô hình + NMS | 18,5 / 37,8 / 46,2 / 61,1 | 31,6 / 56,3 / 68,3 / 82,1 |
| Dòng dài nhất | 9,8 / 23,8 / 31,4 / 48,7 | 18,8 / 40,1 / 49,6 / 66,1 |
| Dòng dài nhất + NMS | 10,4 / 25,2 / 37,2 / 53,2 | 18,5 / 42,9 / 58,3 / 75,1 |
| Ngẫu nhiên (trung bình 20 lần) | 5,5 / 14,9 / 22,8 / 36,5 | 18,7 / 38,2 / 50,2 / 65,9 |
| Ngẫu nhiên + NMS | 7,8 / 20,0 / 29,6 / 45,8 | 19,5 / 42,8 / 55,7 / 72,7 |

NMS làm mọi cách xếp tăng Hunk±2, nên phải so với đối chứng cũng qua NMS. Mô hình + NMS hơn "dài nhất + NMS" +13,2 / +13,4 / +10,1 / +7,0 điểm và hơn "ngẫu nhiên + NMS" +12,1 / +13,5 / +12,7 / +9,3 điểm (Hunk±2 Top-1/3/5/10, cùng file trên).

**Bảng 2 – Top-1 / 5 / 10 Exact: test SecVulEval (1.037 hàm lỗi có nhãn dòng) và chuyển sang PrimeVul (357 hàm).** Cột nguồn: `sec` = `results.json` của run, `pv` = `primevul_results.json` của run.

| Run | Khác gì | SecVulEval | PrimeVul | Nguồn |
|---|---|---|---|---|
| Ngẫu nhiên | – | 11,6 / 35,4 / 48,2 | 5,9 / 22,6 / 36,7 | [controls.json](results/controls.json) · [pv](results/eval_pv1_best/results.json) (`rand_top*`) |
| Dòng dài nhất | – | 20,2 / 48,2 / 62,0 | 9,8 / 31,4 / 48,7 | [controls.json](results/controls.json) (`length`) · [nms_hunk_rescore.md](results/nms_hunk_rescore/nms_hunk_rescore.md) |
| `s0_conv` | BCE thuần, run gốc | 27,5 / 53,6 / 68,8 | 19,3 / 41,2 / 59,4 | [sec](results/slide_ModernBERT-base_2048_s0_conv/results.json) · [pv](results/slide_ModernBERT-base_2048_s0_conv/primevul_results.json) |
| `s0_base2` | 2 epoch, seed 0 | 27,9 / 56,1 / 69,6 | 16,8 / 42,9 / 58,5 | [sec](results/slide_ModernBERT-base_2048_s0_base2/results.json) · [pv](results/slide_ModernBERT-base_2048_s0_base2/primevul_results.json) |
| `s1_base2` | như trên, seed 1 | 29,1 / 54,4 / 68,9 | 16,5 / 45,1 / 57,7 | [sec](results/slide_ModernBERT-base_2048_s1_base2/results.json) · [pv](results/slide_ModernBERT-base_2048_s1_base2/primevul_results.json) |
| `s0_lw` | listwise + 0,3 BCE | 30,3 / 58,1 / 70,8 | 20,4 / 45,9 / 61,6 | [sec](results/slide_ModernBERT-base_2048_s0_lw/results.json) · [pv](results/slide_ModernBERT-base_2048_s0_lw/primevul_results.json) |
| `s0_s13_conv` | học sơ bộ cặp tự tạo | 28,0 / 56,3 / 71,5 | 16,2 / 44,5 / 58,8 | [sec](results/slide_ModernBERT-base_2048_s0_s13_conv/results.json) · [pv](results/slide_ModernBERT-base_2048_s0_s13_conv/primevul_results.json) |
| `s0_contrast_conv` | hinge lỗi–vá, λ = 1 | 25,7 / 50,0 / 62,9 | 12,6 / 36,1 / 49,9 | [sec](results/slide_ModernBERT-base_2048_s0_contrast_conv/results.json) · [pv](results/slide_ModernBERT-base_2048_s0_contrast_conv/primevul_results.json) |
| `unixcoder_1024_s0_conv` | backbone UniXcoder | 28,1 / 55,7 / 70,0 | 18,2 / 44,3 / 60,8 | [sec](results/slide_unixcoder-base_1024_s0_conv/results.json) · [pv](results/slide_unixcoder-base_1024_s0_conv/primevul_results.json) |
| `s0_pv1` | train trên PrimeVul | – | 18,2 / 50,1 / 61,6 | [pv](results/slide_ModernBERT-base_2048_s0_pv1/primevul_results.json) |

**Bảng 3 – Mức hàm và mức cặp trên PrimeVul** (toàn tập test: 25.911 hàm, 695 hàm lỗi, AUPRC ngẫu nhiên 0,027; cặp: 564 cặp lỗi/vá).

| Phép đo | Kết quả | Nguồn |
|---|---|---|
| Toàn tập, `s0_conv` (train SecVulEval) | ROC 0,248; AUPRC 0,017; sau trừ độ dài ROC 0,489 | [debias.json](results/cmp_base2_vs_conv/debias.json) |
| Toàn tập, `pv1` (train PrimeVul) | ROC 0,785; AUPRC 0,084; tương quan điểm–số token +0,67 | [primevul_results.json](results/eval_pv1_best/primevul_results.json) |
| Toàn tập, chỉ dùng độ dài hàm | ROC 0,806; AUPRC 0,123 | [debias.json](results/cmp_base2_vs_conv/debias.json) |
| Cặp, luật "bản dài hơn là bản vá" | đúng 87,0% | [pair_protocol.json](results/eval_pv1_best/pair_protocol.json) |
| Cặp, `pv1` | xếp đúng 47,6 [43,7; 51,5]; sau trừ độ dài 55,9; net +0,5 [−0,2; +1,4] | [pair_protocol.json](results/eval_pv1_best/pair_protocol.json) |
| Cặp, `s0_conv` | xếp đúng 62,5 [58,7; 66,2]; sau trừ 54,7; net +1,1 [−1,1; +3,2] | [pair_protocol.json](results/pair_protocol.json) |
| Cặp, `s0_contrast03_conv` (hinge nhẹ) | xếp đúng 60,6; sau trừ 59,1; net +6,0 [+3,2; +8,9]; trên 337 cặp cân độ dài net +3,3 [+0,3; +6,2] | [pair_protocol.json](results/pair_protocol.json) |

**Các phép so có khoảng tin cậy (bootstrap theo project, test SecVulEval):**

- Hinge λ = 1 so với BCE thuần: Top-10 −5,9 [−8,5; −3,4] ([bootstrap_conv_vs_contrast_conv.json](results/bootstrap_conv_vs_contrast_conv.json)).
- `base2` so với `s0_conv`: Top-10 +0,9 [−1,4; +3,3] (seed 0) và +0,2 [−1,8; +2,1] (seed 1), tức ngang nhau ([bootstrap_2seeds.json](results/cmp_base2_vs_conv/bootstrap_2seeds.json)).
- Listwise so với `base2`: Top-5 +1,9 [−0,9; +5,2] (seed 0) và +3,7 [+1,1; +7,1] (seed 1); xếp đúng cặp −5,2 [−9,8; −1,6] so với seed 0 ([bootstrap_vs_s0.json](results/cmp_lw_vs_base2/bootstrap_vs_s0.json), [bootstrap_vs_s1.json](results/cmp_lw_vs_base2/bootstrap_vs_s1.json)).
- `s13_conv` so với `s0_conv`: Top-10 +2,70 điểm trên SecVulEval nhưng −0,56 trên PrimeVul ([TRANSFER_ANALYSIS.md](TRANSFER_ANALYSIS.md)).

**Các kiểm chứng khác:**

- Rò rỉ theo commit: train và test SecVulEval không chung commit nào (0 / 725 commit test). 21 cặp test PrimeVul chung commit với train SecVulEval, 5 cặp chung với train PrimeVul. Bỏ các cặp đó: `s0_conv` 62,5 → 62,0; `pv1` 47,6 → 47,4 ([leak_audit.json](results/leak_audit.json)).
- Nhãn dòng "rác" (`}`, dòng trống, chú thích...): 12,0% dòng nhãn 1 ở train, 16,0% ở test ([label_noise_stats.md](results/label_noise_stats.md)).
- Luật "sink không có guard" trên điểm dòng `pv1`: cơ chế chỉ khớp ở 12,6% trong 357 cặp có dòng bị sửa ([guard_audit_colab.log](results/guard_audit_pv1/guard_audit_colab.log)); điểm `unguarded_max` xếp đúng cặp 52,0 [48,2; 55,9] ([pair_protocol.md](results/guard_audit_pv1/pair_protocol.md)).
- Chấm hàm bằng "chèn guard rồi đo điểm tụt" (checkpoint `synth1`): sau trừ độ dài, ROC trên cặp 0,505–0,518 và trên mẫu toàn tập 0,484–0,505 ([counterfactual_synth1.json](results/counterfactual_synth1.json)).
- Dùng làm gợi ý cho LLM (thí nghiệm 5b): LLM chỉ trúng dòng lỗi thật ở 41,0% hàm khi được gợi ý dòng của `pv1`, so với 29,5% khi gợi ý dòng ngẫu nhiên ([summary.json của 5b](../5b_llm_audit_qwen35_9b/results/llm_full_a100/scores/summary.json)).

## Kết luận

- **Được:** nhãn từng dòng cho mô hình định vị dòng hơn rõ các đối chứng trên cả hai bộ dữ liệu. Trên PrimeVul, chấm Hunk±2 có NMS, mô hình hơn đối chứng cùng NMS 10–13 điểm ở Top-1/3/5 (Bảng 1).
- **Được một phần:** mô hình train trên SecVulEval vẫn hơn đối chứng khi chuyển sang PrimeVul, nhưng run thắng ở hai bộ không trùng nhau (`s13_conv` chỉ thắng trên SecVulEval). Train thẳng trên PrimeVul (`pv1`) có Top-10 bằng run chuyển miền tốt nhất `s0_lw` (61,6) và hơn ở Top-5 (50,1 so với 45,9).
- **Không được:** dùng điểm dòng để phát hiện hàm lỗi. Run train trên SecVulEval cho ROC dưới 0,5 trên PrimeVul và về mức ngẫu nhiên sau khi trừ độ dài. `pv1` có ROC 0,785 nhưng vẫn thấp hơn mô hình chỉ dùng độ dài (0,806), và xếp cặp chỉ 47,6%.
- **Chỉ là đánh đổi:** hinge lỗi–vá cho net cặp dương (+6,0 đến +6,7) nhưng làm tụt định vị dòng (Top-10 −5,9). Listwise tăng nhẹ Top-5 nhưng tụt xếp cặp, nên trượt luật đã đăng ký trước (theo tài liệu cũ, [TONG_KET_24-25_10.md](../../../../docs/lich_su/TONG_KET_24-25_10.md)).
- **Không giúp:** đổi backbone, ghép điểm nhiều mô hình, đổi cách gộp dòng → hàm, luật guard, chấm phản thực. Không cách nào tạo ra tín hiệu mức hàm còn lại sau khi trừ độ dài.
- Rò rỉ theo commit có nhưng nhỏ, không đổi kết luận (lệch tối đa 0,5 điểm ở các run đã kiểm).

## Hạn chế và điều chưa kiểm

- Hầu hết cấu hình chỉ có **1 seed**; chỉ `base2` có 2 seed. Theo [ANALYSIS.md](../../../../docs/lich_su/ANALYSIS.md), run thử và run hội tụ của cùng công thức lệch nhau 4–7 điểm.
- `pv1` có **hai bộ số Top-1/5**: 18,2 / 50,1 (xếp mọi dòng, [results.json](results/eval_pv1_best/results.json)) và 18,8 / 50,4 (chỉ xếp dòng code, kiểu ANVIL, [pair_protocol.json](results/eval_pv1_best/pair_protocol.json)). Hai quy ước chấm, không phải lỗi.
- Vài số lệch 0,1–0,5 điểm giữa các file do cách làm tròn hoặc cách lấy mẫu: `s0_lw` Top-5 là 58,1 theo `results.json` nhưng 58,0 trong `nms_hunk_rescore.md`; `s1_base2` Top-10 là 68,9 so với 69,0. Top-10 ngẫu nhiên trên SecVulEval là 48,2 (một lần xếp, [controls.json](results/controls.json)), 48,7 (kỳ vọng, `rand_top10` trong `results.json` các run) và 48,5 (trung bình 20 lần, `nms_hunk_rescore.md`).
- File `primevul_results.json` của `pv1` ghi `trained_on: "SecVulEval (exp5)"`. Đây là nhãn cứng trong script; dữ liệu train thật là `primevul_lines_b80k` (xem `args.data` trong [results.json](results/slide_ModernBERT-base_2048_s0_pv1/results.json)).
- Trên SecVulEval, khi chấm Hunk±2 Top-10 không NMS, `s0_base2` (77,2) gần bằng "dòng dài nhất" (76,5); khoảng cách chỉ rõ ở Exact hoặc khi cả hai qua NMS (85,2 so với 81,6) ([nms_hunk_rescore.md](results/nms_hunk_rescore/nms_hunk_rescore.md)).
- 207 cặp PrimeVul có bản vá **chỉ thêm dòng** nên không có nhãn dòng; `pv1` không học và không được chấm Exact trên nhóm này. Run `pv1_anch` (nhãn neo) chỉ còn file điểm dòng, chưa có bảng số tổng hợp.
- So với ANVIL chưa cùng tập hàm. Số của ta: Top-1/3/5 = 18,8 / 43,1 / 50,4, ROC-AUC dòng 0,747 ([pair_protocol.json](results/eval_pv1_best/pair_protocol.json)); số ANVIL 11,7 / 31,3 / 41,4 và 0,618 là theo tài liệu cũ ([README_exp5](../../../../docs/lich_su/README_exp5_2026-11-21.md)). Script `anvil_compare.py` để so cùng tập đã có, nhưng thư mục này không có kết quả của nó.
- Các số về ghép điểm, đổi cách gộp, phép thử guard (`probe_guards.py`) và CI của `s13_conv − s0_conv` (+2,7 [+0,7; +5,4]) chỉ có trong tài liệu cũ; file JSON gốc nằm ở `data/` (không commit).
- Chưa chạy: run nhãn sạch `conv_clean`, các seed 1–2 của `conv` / `contrast03` / `s13`, run trộn dữ liệu `mix`. Không có thư mục kết quả cho chúng.
- Chỉ số "cùng dòng chữ" (`same_text`) không đáng tin: một hàm bị viết lại toàn bộ chiếm 2.236 / 3.737 dòng của chỉ số (theo [ANALYSIS.md](../../../../docs/lich_su/ANALYSIS.md)).
- Theo [TONG_KET_24-25_10.md](../../../../docs/lich_su/TONG_KET_24-25_10.md), 757 / 2.606 hàm test SecVulEval có mặt trong train PrimeVul. Vì vậy không được chấm `pv1` trên test SecVulEval. Con số này chưa có file kết quả để đối chiếu.
- [TRANSFER_ANALYSIS.md](TRANSFER_ANALYSIS.md) viết "11/11 run" có AUPRC PrimeVul dưới mức ngẫu nhiên, trong khi bảng có 13 dòng: `pv1` và run thử `contrast` bị loại khỏi phép đếm.

## Các lần chạy

Tiền tố `S_` = `slide_ModernBERT-base_2048_`. Mọi đường dẫn nằm trong `results/`.

| Thư mục / file | Là gì | Nên mở trước |
|---|---|---|
| `eval_pv1_best/` | checkpoint tốt nhất của `pv1` (epoch 1,0) chấm lại bằng `eval_ckpt.py`; **mốc đang dùng** | `results.json`, `pair_protocol.json` |
| `S_s0_pv1/` | run train trên PrimeVul (cặp + 80k hàm lành), BCE dòng, dừng sớm ở epoch 4 | `train.log`, `results.json` |
| `S_s0_pv1_anch/`, `pv1_rescore/` | chỉ có điểm từng dòng của 1.128 hàm trong cặp | `primevul_pair_lines.jsonl` |
| `nms_hunk_rescore/` | chấm lại NMS + Hunk±2 cho `eval_pv1_best` và 6 run SecVulEval | `nms_hunk_rescore.md` |
| `guard_audit_pv1/` | luật "sink không có guard" trên điểm dòng `pv1` | `pair_protocol.md` |
| `S_s0/`, `S_s0_contrast/` | hai run thử đầu tiên; `contrast` mất VM, số dựng lại từ log | `results.json` |
| `S_s0_conv/` | BCE thuần, 4 epoch, dừng sớm: run gốc để so | `results.json` |
| `S_s0_contrast_conv/`, `S_s0_contrast03_conv/` | thêm hinge lỗi–vá, λ dòng = 1 và 0,3 | `results.json` |
| `slide_unixcoder-base_1024_s0_conv/` | backbone UniXcoder, cửa sổ 1024 | `results.json` |
| `S_s0_synth1/`, `S_s0_s13_conv/`, `S_s0_s13bal_conv/` | học sơ bộ cặp tự tạo → dạy tiếp SecVulEval → thêm cân độ dài | `results.json` |
| `S_s0_base2/`, `S_s1_base2/` | baseline mới 2 epoch, 2 seed | `results.json`, `curve.json` |
| `S_s0_lw/` | listwise loss | `results.json` |
| `cmp_base2_vs_conv/`, `cmp_lw_vs_base2/`, `bootstrap_conv_vs_contrast_conv.json` | bootstrap theo project, khử độ dài | `bootstrap*.json`, `debias.json` |
| `controls.json`, `controls_primevul_lines.json` | đối chứng độ dài / mỏ neo / ngẫu nhiên (SecVulEval); dòng dài nhất (PrimeVul) | – |
| `pair_protocol.json` | giao thức cặp P-C / P-R cho 8 run train trên SecVulEval | – |
| `leak_audit.json` | rò rỉ theo commit | – |
| `label_noise_stats.md`, `label_filter_examples.md` | thống kê và ví dụ nhãn dòng rác | `label_noise_stats.md` |
| `counterfactual_synth1.json` | chấm hàm bằng chèn guard | – |
| `transfer_analysis.json` | số liệu của `TRANSFER_ANALYSIS.md` | [TRANSFER_ANALYSIS.md](TRANSFER_ANALYSIS.md) |
| `smoke/` | chạy thử 60 hàm để kiểm code, không dùng làm kết quả | – |

Thư mục `review/` (cạnh README này) giữ các script phân tích một lần của đợt 22/10. Chúng trỏ tới đường dẫn tuyệt đối của máy cũ nên **không chạy được nguyên trạng**; chỉ để tham khảo.

## Đọc thêm

- Tường thuật đầy đủ của exp5 (bản cũ, đường dẫn cũ): [docs/lich_su/README_exp5_2026-11-21.md](../../../../docs/lich_su/README_exp5_2026-11-21.md)
- So sánh BCE thuần với hinge lỗi–vá, có phản biện chéo: [docs/lich_su/ANALYSIS.md](../../../../docs/lich_su/ANALYSIS.md)
- Tổng kết đợt 24–25/10 (base2, listwise, bảng thuật ngữ): [docs/lich_su/TONG_KET_24-25_10.md](../../../../docs/lich_su/TONG_KET_24-25_10.md)
- Lọc nhãn dòng thừa: [docs/lich_su/LABEL_NOISE.md](../../../../docs/lich_su/LABEL_NOISE.md)
- Báo cáo tổng kết dùng gợi ý dòng cho LLM: [docs/lich_su/FINAL_REPORT.md](../../../../docs/lich_su/FINAL_REPORT.md)
- Kiểm toán chuyển miền (tự sinh): [TRANSFER_ANALYSIS.md](TRANSFER_ANALYSIS.md)
- Khảo sát tài liệu: [docs/tai_lieu/khao_sat_tai_lieu.md](../../../../docs/tai_lieu/khao_sat_tai_lieu.md), [docs/tai_lieu/lit_1_primevul_pairs.md](../../../../docs/tai_lieu/lit_1_primevul_pairs.md), [docs/tai_lieu/lit_3_training_recipes.md](../../../../docs/tai_lieu/lit_3_training_recipes.md)
- Cách chạy lại: [PIPELINE.md](PIPELINE.md)
