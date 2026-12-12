# Final v1 – Định vị lỗ hổng mức dòng (Line-Level)

> Trạng thái: **hoàn thành mốc v1 (đạt tiêu chí định vị dòng của [DINH_HUONG.md](DINH_HUONG.md), mục 1)** · Ngày tổng hợp: 23/11/2026 · Điều kiện xuyên suốt: **chỉ nhìn mã nguồn của một hàm** lúc suy luận (không dùng thông điệp commit, mô tả CVE, mã CWE hay bản vá).
>
> Mốc chủ lực v1: **`eval_pv1_best`** — `ModernBERT-base` (~150 triệu tham số), cửa sổ trượt 2048 token, giám sát nhị phân từng dòng (BCE) trên `primevul_lines_b80k`, hậu xử lý bỏ dòng rác và chọn vùng bằng NMS (`r = 3`).

Tài liệu này tổng kết **toàn bộ phần đã hoàn thành ở mức dòng** (`exp1` → `5f`, kèm ghi nhận dữ liệu lưu từ `5h`), đặt rõ ranh giới giữa những gì làm được và không làm được, rồi rút ra **suy luận về đóng góp** của mốc `Final v1` (tách riêng khỏi dữ kiện đã đo). Giải thích thuật ngữ và bộ đo: [BO_DO.md](BO_DO.md).

---

## 0. Tóm tắt kết luận

1. **Đạt mục tiêu định vị dòng trên cả hai bộ dữ liệu, vượt rõ đối chứng cùng xử lý.** Trên `357` hàm lỗi có dòng bị sửa/xoá của PrimeVul test, `eval_pv1_best + NMS` đạt **Hunk±2 Top-1 / 3 / 5 / 10 = `31,6 / 56,3 / 68,3 / 82,1%`**, hơn đối chứng "dòng dài nhất + NMS" **`+13,2 / +13,4 / +10,1 / +7,0` điểm** và hơn "ngẫu nhiên + NMS" **`+12,1 / +13,5 / +12,7 / +9,3` điểm**; trung vị số dòng phải đọc trước khi trúng vùng lỗi (IFA Hunk±2) là **`2` dòng** ([nms_hunk_rescore.md](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/nms_hunk_rescore/nms_hunk_rescore.md)).
2. **Giải quyết trực diện điểm mù hàm dài của encoder 512 token.** Ở nhóm hàm dài nhất mà LineVul gốc bị cắt mất 100% dòng lỗi (nhóm C, `n = 132`, Top-10 = `0,0%`, IFA = `79`), `eval_pv1_best + NMS` đạt Exact Top-10 **`40,9%`** và Hunk±2 Top-10 **`62,9%`** (hơn "dòng dài nhất + NMS" `+14,4` điểm, IFA Hunk±2 giảm xuống `6` dòng) ([nms_hunk_rescore.json](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/nms_hunk_rescore/nms_hunk_rescore.json)).
3. **Mô hình nhỏ 150M tham số thắng cả mô hình 7B tinh chỉnh LoRA ở mức dòng.** Trên cùng `357` hàm và cùng NMS, `eval_pv1_best` (`56,3%` Hunk±2 Top-3) cao hơn cả trọng số chú ý (`52,4%`) lẫn che từng dòng (`45,9%`) của Qwen2.5-Coder-7B LoRA ở `5f`, và trộn hai mô hình không cải thiện (`54,9–55,7%`) ([qwen_line_occlusion.md](../experiments/exp5_line_labels/thu_nghiem/5f_qwen7b_tang2_lora/results/gd3_2_lora_siamese_bf16/qwen_line_occlusion.md)).
4. **Ranh giới cứng đã chứng minh:** mốc `Final v1` **chỉ giải bài toán "nếu hàm có lỗi, nên nhìn vào đâu trước"**, **không** giải bài toán "hàm này có lỗi hay không". Điểm dòng cao nhất không tách được cặp lỗi/vá trên PrimeVul (`Net@t0 +0,5`, `Net@med −1,6`, xếp hạng cặp `47,6%`) hay trên cặp vá mới `e7_post` (`Net@med −2,2`, xếp hạng khử độ dài `50,0%`), và gợi ý dòng không làm tăng `Net` mức hàm cho LLM 9B (`ΔNet 0,00 [−6,74; +6,91]`).

---

## 1. Tiến trình hoàn thành (`exp1` → `5f`)

Mốc `Final v1` được xây qua 5 bước thực nghiệm nối tiếp; mỗi bước trả lời một câu hỏi kỹ thuật cụ thể:

| Giai đoạn | Câu hỏi mức dòng | Kết quả chính đã đo | Kết luận chuyển sang bước sau | Nguồn |
|---|---|---|---|---|
| **exp1** | LineVul gốc (CodeBERT 512 token, train Big-Vul) định vị dòng ra sao trên PrimeVul? | Chỉ **`43,4%`** dòng lỗi nằm trong 512 token đầu; Exact Top-10 toàn bộ `44,0%`, nhóm B `56,6%`, **nhóm C `0,0%`** (`n = 132`). | Cửa sổ 512 token tạo điểm mù lớn ở hàm dài; attention từ bộ phân loại hàm quá yếu khi chuyển sang PrimeVul. | [exp1/README.md](../experiments/exp1_linevul_on_primevul/README.md), [RESULTS.md](../experiments/RESULTS.md) |
| **exp2** | Đổi cách đưa hàm dài (`headtail`, `slide`, `slice`) mà không train lại có cứu được nhóm C không? | `slide` thấy **`100,0%`** dòng lỗi, cứu nhóm C từ `0,0% → 28,8%` Exact Top-10 (IFA `79 → 26`), nâng toàn bộ `44,3% → 50,7%`. Nhưng nhóm B tụt (`57,4% → 45,1%`) do lệch phân bố train. | Cần **huấn luyện trực tiếp với cửa sổ trượt dài hơn** và giám sát thẳng ở mức dòng thay vì dùng attention của bộ phân loại hàm. | [exp2/README.md](../experiments/exp2_context_strategies/README.md), [RESULTS.md](../experiments/RESULTS.md) |
| **exp4** | SecVulEval dùng được tới đâu để học nhãn dòng? | `25.440` hàm (`10.024` cặp), tìm lại được `100%` câu lệnh nhãn trong thân hàm; chỉ `7,5%` hàm lỗi thiếu nhãn (so với `37%` ở PrimeVul). Phát hiện trùng `481/1.128` hàm với cặp test PrimeVul. | Dựng bộ huấn luyện nhãn dòng sạch theo project trên SecVulEval (bỏ hàm trùng test PrimeVul), đồng thời dựng bộ nhãn diff trên PrimeVul (`pv1`). | [exp4/README.md](../experiments/exp4_secvuleval/README.md) |
| **5a** | ModernBERT-base 2048 token + cửa sổ trượt + nhãn từng dòng đạt bao nhiêu, và cải thiện có chuyển miền không? | Đạt mốc chính trên cả SecVulEval (`1.037` hàm dự án chưa thấy) và PrimeVul (`357` changed + `204` add-only). Chuẩn hoá bộ đối chứng đi qua **cùng NMS (`r = 3`)**. Chứng minh điểm dòng không phán được mức hàm. | Chốt **`eval_pv1_best`** làm mốc `Final v1` cho mức dòng; đóng nhánh dùng điểm dòng phán hàm. | [5a/README.md](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/README.md), [nms_hunk_rescore.md](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/nms_hunk_rescore/nms_hunk_rescore.md) |
| **5b, 5c, 5f** | Gợi ý dòng từ v1 có giúp LLM nhỏ không? Mô hình 7B LoRA có định vị dòng tốt hơn v1 không? | Gợi ý dòng kéo LLM chỉ trúng dòng lỗi thật nhiều hơn (`29,5% → 41,0%` ở 5b; `21,1% → 28,0%` ở 5c), nhưng không tăng `Net` mức hàm (`ΔNet 0,00` ở 5b). Ở 5f, Qwen-7B LoRA không vượt v1 (`52,4%` vs `56,3%` Hunk±2 Top-3), trộn hai bên không tăng. | Xác nhận vị trí của v1: gọn nhẹ, dẫn đầu trong repo ở mức dòng, nhưng tách biệt với năng lực xác minh mức hàm. | [5b/README.md](../experiments/exp5_line_labels/thu_nghiem/5b_llm_audit_qwen35_9b/README.md), [5c/README.md](../experiments/exp5_line_labels/thu_nghiem/5c_openvul_4b/README.md), [5f/README.md](../experiments/exp5_line_labels/thu_nghiem/5f_qwen7b_tang2_lora/README.md) |

---

## 2. Kết quả định lượng của `Final v1` (dữ kiện đã kiểm chứng)

### 2.1. Bảng chính trên PrimeVul (`changed_357`, 357 hàm lỗi có dòng bị sửa/xoá)

Mọi phương pháp đều chỉ nhìn thân hàm lỗi. Quy ước NMS (`diverse_topk_order` trong [clean_diff_labels.py](../experiments/exp5_line_labels/clean_diff_labels.py)): đẩy dòng rác (dòng trống, chỉ chú thích, `{`, `}`, `else` trần) xuống cuối rồi chọn tham lam với bán kính loại trừ `r = 3` dòng để `K` gợi ý phủ `K` vùng khác nhau. Vì bản thân NMS tự làm tăng độ phủ Hunk±2 cho mọi thứ hạng, **mô hình + NMS chỉ được so với đối chứng đi qua cùng NMS**.

Nguồn: [nms_hunk_rescore.md](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/nms_hunk_rescore/nms_hunk_rescore.md).

| Cách xếp dòng | Exact Top-1 / 3 / 5 / 10 (%) | Hunk±2 Top-1 / 3 / 5 / 10 (%) | IFA trung vị (Exact / Hunk±2) |
|---|---|---|---:|
| **`eval_pv1_best` (raw)** | **18,2 / 43,1 / 50,1 / 61,6** | 31,4 / 53,5 / 61,6 / 72,5 | **4 / 2** |
| **`eval_pv1_best` + NMS (`r = 3`)** | 18,5 / 37,8 / 46,2 / 61,1 | **31,6 / 56,3 / 68,3 / 82,1** | 6 / **2** |
| Đối chứng: dòng dài nhất (`longest`, raw) | 9,8 / 23,8 / 31,4 / 48,7 | 18,8 / 40,1 / 49,6 / 66,1 | 10 / 5 |
| Đối chứng: dòng dài nhất + NMS (`longest_nms_r3`) | 10,4 / 25,2 / 37,2 / 53,2 | 18,5 / 42,9 / 58,3 / 75,1 | 8 / 3 |
| Đối chứng: ngẫu nhiên (`random`, TB 20 hạt giống) | 5,5 / 14,9 / 22,8 / 36,5 | 18,7 / 38,2 / 50,2 / 65,9 | 20 / 7 |
| Đối chứng: ngẫu nhiên + NMS (`random_nms_r3`) | 7,8 / 20,0 / 29,6 / 45,8 | 19,5 / 42,8 / 55,7 / 72,7 | 14 / 4 |
| Đối chứng: mỏ neo cú pháp (`anchor`, raw) | 7,0 / 17,9 / 28,6 / 46,5 | 14,0 / 27,4 / 40,9 / 57,1 | 12 / 7 |

**Chênh lệch `eval_pv1_best` trừ đối chứng cùng xử lý (Hunk±2, điểm phần trăm):**

| Phép so (trên `changed_357`) | Top-1 | Top-3 | Top-5 | Top-10 |
|---|---:|---:|---:|---:|
| `raw − longest` | +12,6 | +13,4 | +12,0 | +6,4 |
| **`nms_r3 − longest_nms_r3`** | **+13,2** | **+13,4** | **+10,1** | **+7,0** |
| `raw − random` | +12,7 | +15,3 | +11,4 | +6,6 |
| **`nms_r3 − random_nms_r3`** | **+12,1** | **+13,5** | **+12,7** | **+9,3** |

**Chấm theo quy ước chỉ xếp dòng mã (kiểu ANVIL, kèm khoảng tin cậy 95% trên `357` hàm, `1.301` dòng lỗi):** nguồn [eval_pv1_best/pair_protocol.json](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/eval_pv1_best/pair_protocol.json) và [controls_primevul_lines.json](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/controls_primevul_lines.json).

| Cách xếp (chỉ dòng code, không NMS) | Exact Top-1 [CI 95%] | Exact Top-3 [CI 95%] | Exact Top-5 [CI 95%] | Exact Top-10 [CI 95%] | MFR | N-MFR | ROC-AUC dòng |
|---|---|---|---|---|---:|---:|---:|
| **`eval_pv1_best`** | **18,8** [14,8; 22,7] | **43,1** [38,1; 48,2] | **50,4** [45,4; 55,5] | **61,6** [56,9; 66,7] | **22,8** | **0,188** | **0,747** |
| Đối chứng: nhiều token nhất (`most_tokens`) | 12,0 [8,7; 15,4] | 27,7 [23,2; 32,5] | 36,4 [31,4; 41,5] | 50,1 [45,4; 55,2] | 26,6 | 0,243 | 0,642 |
| Đối chứng: dòng dài nhất (`longest_line`) | 10,4 [7,3; 13,4] | 26,1 [21,6; 30,8] | 35,3 [30,3; 40,1] | 52,4 [47,3; 57,7] | 28,8 | 0,261 | 0,627 |
| Đối chứng: ngẫu nhiên (kỳ vọng) | 7,0 | 17,6 | 26,0 | 41,5 | 46,3 | – | 0,500 |

Các khoảng tin cậy của `eval_pv1_best` tách hẳn khỏi hai đối chứng độ dài dòng ở Top-1, Top-3, Top-5 và cao hơn rõ ở ROC-AUC dòng (`0,747` so với `0,642` và `0,627`), đồng thời giảm một nửa thứ hạng trúng đầu tiên trung bình (`MFR 22,8` so với ngẫu nhiên `46,3`).

### 2.2. Hiệu năng theo độ dài hàm (nhóm A / B / C theo mốc cắt 512 token)

Chia `357` hàm lỗi PrimeVul theo đúng định nghĩa của `exp1`/`exp2`: **A** (`n = 103`, vừa ≤ 510 token), **B** (`n = 122`, bị cắt ở 510 token nhưng vẫn còn thấy ít nhất một dòng lỗi), **C** (`n = 132`, bị cắt và mất hết dòng lỗi nếu chỉ đọc 510 token đầu). Nguồn: [nms_hunk_rescore.json](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/nms_hunk_rescore/nms_hunk_rescore.json), [exp2/README.md](../experiments/exp2_context_strategies/README.md).

| Nhóm (n) | Phương pháp | Exact T1 / T3 / T5 / T10 (%) | Hunk±2 T1 / T3 / T5 / T10 (%) | IFA trung vị (Ex / H2) |
|---|---|---|---|---:|
| **A** (103) | `eval_pv1_best` + NMS | 38,8 / 60,2 / 71,8 / 89,3 | **62,1 / 88,4 / 95,2 / 100,0** | 2,0 / **0,0** |
| A (103) | `longest_nms_r3` | 16,5 / 43,7 / 58,3 / 82,5 | 31,1 / 68,9 / 91,3 / 100,0 | 3,0 / 1,0 |
| A (103) | `random_nms_r3` | 13,6 / 34,4 / 51,8 / 76,3 | 36,3 / 73,8 / 89,4 / 98,5 | 4,9 / 1,5 |
| **B** (122) | `eval_pv1_best` + NMS | 16,4 / 40,2 / 45,1 / 59,0 | **28,7 / 59,0 / 71,3 / 87,7** | 6,5 / **1,0** |
| B (122) | `longest_nms_r3` | 12,3 / 27,1 / 36,9 / 53,3 | 18,9 / 48,4 / 59,0 / 82,8 | 8,0 / 3,0 |
| B (122) | `random_nms_r3` | 8,9 / 21,3 / 29,9 / 45,3 | 20,1 / 43,2 / 58,0 / 78,4 | 14,7 / 4,3 |
| **C** (132) | LineVul `head` (exp1/exp2, tham chiếu) | – / – / 0,0 / 0,0 | – | 79,0 / – |
| **C** (132) | LineVul `slide` không train lại (exp2) | – / – / 18,9 / 28,8 | – | 26,0 / – |
| **C** (132) | **`eval_pv1_best` + NMS** | **4,6 / 18,2 / 27,3 / 40,9** | **10,6 / 28,8 / 44,7 / 62,9** | **14,0 / 6,0** |
| C (132) | `longest_nms_r3` | 3,8 / 9,1 / 21,2 / 30,3 | 8,3 / 17,4 / 31,8 / 48,5 | 25,0 / 10,5 |
| C (132) | `random_nms_r3` | 2,2 / 7,7 / 12,0 / 22,5 | 5,9 / 18,1 / 27,2 / 47,4 | 35,3 / 11,7 |

Điểm nổi bật nằm ở **nhóm C (132 hàm dài khó nhất)**: cửa sổ trượt 2048 token học trực tiếp từng dòng giúp `eval_pv1_best + NMS` vượt `longest_nms_r3` tới **`+11,4 / +12,9 / +14,4` điểm** ở Hunk±2 Top-3 / 5 / 10 và rút trung vị IFA Hunk±2 từ `10,5` xuống `6,0` dòng (Exact IFA từ `25,0` xuống `14,0`, so với `79,0` của LineVul gốc).

### 2.3. Nhóm bản vá chỉ thêm dòng (`add_only`) và toàn bộ cặp có neo (`all_anchored_after`)

Trong 564 cặp test PrimeVul có 207 cặp mà bản vá **chỉ chèn thêm dòng** (thường là chèn `if` kiểm tra) nên không có dòng nào của bản lỗi bị xoá/sửa. `audit_gd0_cpu.py` chấm bằng **dòng neo liền sau chỗ chèn** (`add_only_after_207`, 204/207 hàm có neo) và **hai dòng neo kẹp hai bên chỗ chèn** (`add_only_both_207`, `n = 204`). Nguồn: [nms_hunk_rescore.md](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/nms_hunk_rescore/nms_hunk_rescore.md).

| Tập con (n) | Phương pháp | Hunk±2 Top-1 / 3 / 5 / 10 (%) | Hiệu so với `longest_nms_r3` (T1 / T3 / T5 / T10) | Hiệu so với `random_nms_r3` (T1 / T3 / T5 / T10) |
|---|---|---|---|---|
| `add_only_after_207` (204) | `eval_pv1_best` + NMS | 18,6 / 42,2 / 55,9 / 66,2 | +5,4 / +9,8 / +7,8 / **−3,4** | +3,6 / +7,4 / +8,7 / **−0,8** |
| `add_only_both_207` (204) | `eval_pv1_best` + NMS | 22,6 / 47,1 / 65,2 / 75,5 | +3,9 / +6,9 / +10,8 / +1,0 | +2,8 / +5,1 / +9,9 / +1,8 |
| **`all_anchored_after_564` (561)** | **`eval_pv1_best` + NMS** | **26,9 / 51,2 / 63,8 / 76,3** | **+10,3 / +12,1 / +9,3 / +3,2** | **+9,1 / +11,3 / +11,2 / +5,7** |

Dù `eval_pv1_best` bị loại hoàn toàn nhóm `add_only` lúc huấn luyện (`add-only fixes dropped`, [train.log](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/slide_ModernBERT-base_2048_s0_pv1/train.log)), nó vẫn chỉ đúng vùng chèn tốt hơn hai đối chứng ở Top-1/3/5 (`+5,4` đến `+9,8` điểm so với `longest_nms_r3`). Tuy nhiên lợi thế mất dần ở Top-10 trên `add_only_after` (`−3,4` điểm) — dấu hiệu rõ rằng nhóm thiếu chốt chặn cần nhãn chuyên biệt nếu muốn đẩy xa hơn.

### 2.4. Tổng quát hoá trên SecVulEval (dự án chưa thấy) và chuyển miền sang PrimeVul

Tập test SecVulEval gồm `1.037` hàm lỗi thuộc các dự án không có trong train (0/725 commit trùng, [leak_audit.json](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/leak_audit.json)). Bảng sau tóm tắt các biến thể huấn luyện chính của `5a` kèm đối chứng cùng miền và chuyển miền sang `357` hàm PrimeVul (không NMS ở cột Exact, nguồn: [5a/README.md](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/README.md), [nms_hunk_rescore.md](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/nms_hunk_rescore/nms_hunk_rescore.md), [TRANSFER_ANALYSIS.md](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/TRANSFER_ANALYSIS.md)):

| Run / Đối chứng | Công thức | SecVulEval Exact T1 / T5 / T10 (`n = 1.037`) | SecVulEval Hunk±2 + NMS T1 / T5 / T10 | PrimeVul Exact T1 / T5 / T10 (`n = 357`) |
|---|---|---|---|---|
| Ngẫu nhiên (`random` / `random_nms_r3`) | – | 11,6 / 35,4 / 48,2 | 28,9 / 64,6 / 79,2 | 5,9 / 22,6 / 36,7 |
| Dòng dài nhất (`longest` / `longest_nms_r3`) | – | 20,2 / 48,2 / 62,0 | 33,9 / 67,2 / 81,6 | 9,8 / 31,4 / 48,7 |
| `s0_conv` | BCE thuần (SecVulEval) | 27,5 / 53,6 / 68,8 | 37,1 / 73,6 / 85,3 | 19,3 / 41,2 / 59,4 |
| `s0_base2` / `s1_base2` | 2 epoch, 2 hạt giống | 27,9–29,1 / 54,4–56,1 / 68,9–69,6 | 39,6–39,9 / 74,1–74,3 / 85,0–85,2 | 16,5–16,8 / 42,9–45,1 / 57,7–58,5 |
| `s0_lw` | listwise + 0,3 BCE | **30,3 / 58,1 / 70,8** | **41,0 / 74,2** / 86,5 | **20,4** / 45,9 / **61,6** |
| `s0_s13_conv` | học sơ bộ cặp tự tạo "rút guard" → SecVulEval | 28,0 / 56,3 / **71,5** | 39,7 / 73,2 / **87,0** | 16,2 / 44,5 / 58,8 |
| `unixcoder_1024_s0_conv` | UniXcoder, 1024 token | 28,1 / 55,7 / 70,0 | 39,0 / 73,9 / 84,4 | 18,2 / 44,3 / 60,8 |
| `s0_contrast_conv` | thêm hinge lỗi–vá (`λ = 1`) | 25,7 / 50,0 / 62,9 | – | 12,6 / 36,1 / 49,9 |
| **`eval_pv1_best` (mốc v1)** | BCE thuần (train PrimeVul `b80k`) | *(không chấm do trùng train PrimeVul)* | *(không chấm)* | 18,2 / **50,1 / 61,6** |

**Các dữ kiện rút ra từ loạt biến thể `5a`:**

- **Học nhãn dòng chuyển miền được sang PrimeVul:** mọi run hội tụ train trên SecVulEval đều vượt đối chứng trên PrimeVul từ `+13,2` đến `+24,9` điểm Exact Top-10 trên ngẫu nhiên ([TRANSFER_ANALYSIS.md](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/TRANSFER_ANALYSIS.md)). Riêng `s0_lw` đạt Exact Top-10 `61,6%` bằng `eval_pv1_best` (dù Top-5 vẫn kém hơn: `45,9%` so với `50,1%`).
- **Nhưng run thắng trong miền không tự động thắng ngoài miền:** tương quan thứ hạng Top-10 giữa hai bộ là Spearman `0,800` (9 run hội tụ), nhưng `s0_s13_conv` dẫn đầu SecVulEval (`+2,70` điểm Top-10 so với `s0_conv`) lại giảm `−0,56` điểm khi sang PrimeVul ([TRANSFER_ANALYSIS.md](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/TRANSFER_ANALYSIS.md)).
- **Đánh đổi cứng với mất mát mức hàm:** ép thêm hinge lỗi–vá mạnh (`λ = 1`) kéo tụt định vị dòng có ý nghĩa thống kê: Top-10 **`−5,9 [−8,5; −3,4]`**, Top-5 **`−3,7 [−7,8; −0,7]`** (bootstrap theo project trên SecVulEval, [bootstrap_conv_vs_contrast_conv.json](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/bootstrap_conv_vs_contrast_conv.json)).
- **Listwise chỉ cải thiện nhẹ và không ổn định qua 2 hạt giống:** `s0_lw − s0_base2` Top-5 `+1,9 [−0,9; +5,2]` (CI chứa 0); `s0_lw − s1_base2` Top-5 `+3,7 [+1,1; +7,1]` ([bootstrap_vs_s0.json](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/cmp_lw_vs_base2/bootstrap_vs_s0.json), [bootstrap_vs_s1.json](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/cmp_lw_vs_base2/bootstrap_vs_s1.json)).
- **Nhóm C trên SecVulEval cũng cải thiện mạnh với NMS:** `s0_conv + NMS` đạt Hunk±2 Top-5 / 10 = **`43,3 / 59,7%`**, so với `longest_nms_r3` **`26,0 / 46,3%`** và `random_nms_r3` **`24,7 / 42,6%`** ([nms_hunk_rescore.md](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/nms_hunk_rescore/nms_hunk_rescore.md)).

### 2.5. So sánh trực tiếp với Qwen2.5-Coder-7B LoRA (`5f`) và tác động khi làm gợi ý cho LLM (`5b`, `5c`)

**So với mô hình lớn hơn gấp ~47 lần (`5f`):** trên cùng `357` hàm `changed` và `204` hàm `add_only_after`, cùng xử lý `NMS r = 3`, nguồn [qwen_line_occlusion.md](../experiments/exp5_line_labels/thu_nghiem/5f_qwen7b_tang2_lora/results/gd3_2_lora_siamese_bf16/qwen_line_occlusion.md):

| Phương pháp (đều qua `NMS r = 3`) | Cỡ mô hình | `changed` (`n = 357`) Hunk±2 T1 / T3 / T5 / T10 | `all_anchored_after` (`n = 561`) Hunk±2 T3 / T5 / T10 | Hiệu Hunk±2@T3 vs `longest` (`changed`) |
|---|---|---|---:|---:|
| `longest_nms_r3` (đối chứng) | – | 18,5 / 42,9 / 58,3 / 75,1 | 39,0 / 54,5 / 73,1 | +0,0 |
| `random_nms_r3` (đối chứng) | – | 19,5 / 42,8 / 55,7 / 72,7 | 39,9 / 52,6 / 70,6 | −0,1 |
| Qwen-7B LoRA che từng dòng (`qwen_occ`) | 7B | 23,2 / 45,9 / 56,9 / 74,0 | 43,5 / 54,9 / 72,0 | +3,1 |
| Qwen-7B LoRA trọng số chú ý (`qwen_attn`) | 7B | 25,5 / 52,4 / 59,7 / 75,6 | 49,4 / 56,9 / 74,0 | +9,5 |
| **`eval_pv1_best` (mốc v1)** | **~150M** | **31,6 / 56,3 / 68,3 / 82,1** | **51,2 / 63,8 / 76,3** | **+13,4** |
| Trộn ModernBERT + Qwen (4 mức `λ = 0,15..0,50`) | 7B + 150M | 30,8–31,6 / 54,9–55,7 / 64,4–67,2 / 79,3–82,3 | 49,9–50,6 / 59,7–62,4 / 74,3–75,9 | +12,0 đến +12,9 |

Trên nhóm `add_only_after` (`n = 204`), `qwen_attn_nms_r3` nhỉnh hơn ở Top-3 (`44,1%` vs `42,2%`) và Top-10 (`71,1%` vs `66,2%`), nhưng ở Top-5 (`52,0%` vs `55,9%`) và trên toàn bộ `561` hàm gộp, **`eval_pv1_best` một mình vẫn cao nhất ở mọi mức Top-3/5/10** và rẻ hơn hẳn về VRAM (`~8 GB` khi train vs `15,8–18,4 GB` của Qwen-7B LoRA; [train.log](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/slide_ModernBERT-base_2048_s0_pv1/train.log), [5f/README.md](../experiments/exp5_line_labels/thu_nghiem/5f_qwen7b_tang2_lora/README.md)).

**Vai trò gợi ý dòng cho LLM (`5b`, `5c`):** khi đưa các dòng điểm cao nhất của `eval_pv1_best` vào prompt kiểm toán sink–guard, tỉ lệ hàm lỗi mà LLM chỉ đúng dòng lỗi thật tăng ở cả hai mô hình (không có khoảng tin cậy trong file nguồn):

| Thử nghiệm / Mô hình | Chỉ số mức dòng (% hàm lỗi có nhãn dòng) | Không gợi ý (`audit`) | Gợi ý ngẫu nhiên (`audit_rand`) | Gợi ý của v1 (`audit_hint`) | Nguồn |
|---|---|---:|---:|---:|---|
| 5b – Qwen3.5-9B (`n = 356`) | Có ≥ 1 sink trúng dòng lỗi thật | 32,3 | 29,5 | **41,0** | [5b/README.md](../experiments/exp5_line_labels/thu_nghiem/5b_llm_audit_qwen35_9b/README.md) |
| 5b – Qwen3.5-9B (`n = 356`) | Sink "thiếu guard" trúng dòng lỗi thật | 22,5 | 15,4 | **24,7** | [5b/README.md](../experiments/exp5_line_labels/thu_nghiem/5b_llm_audit_qwen35_9b/README.md) |
| 5c – OpenVul-4B SFT | Có ≥ 1 sink trúng dòng lỗi thật | 21,1 | *(không chạy)* | **28,0** | [5c/README.md](../experiments/exp5_line_labels/thu_nghiem/5c_openvul_4b/README.md) |
| 5c – OpenVul-4B SFT | Sink "thiếu guard" trúng dòng lỗi thật | 19,1 | *(không chạy)* | **23,4** | [5c/README.md](../experiments/exp5_line_labels/thu_nghiem/5c_openvul_4b/README.md) |

### 2.6. Kiểm chứng rò rỉ dữ liệu và chất lượng nhãn dòng

- **Rò rỉ commit rất nhỏ và không đổi kết luận** ([leak_audit.json](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/leak_audit.json)):
  - SecVulEval train/valid → SecVulEval test: **`0 / 725`** commit chung.
  - PrimeVul train/valid → PrimeVul test cặp: `5 / 564` cặp chung commit (`1 / 357` hàm có nhãn dòng). Bỏ cặp trùng, Exact Top-1 / 5 / 10 kiểu ANVIL của `eval_pv1_best` hầu như giữ nguyên: `18,8 / 50,4 / 61,6%` (`n = 357`) → **`18,8 / 50,6 / 61,8%`** (`n = 356`).
  - SecVulEval train/valid → PrimeVul test cặp: `21 / 564` cặp chung commit (`16 / 357` hàm có nhãn dòng). Bỏ 16 hàm này, `s0_s13_conv` giữ nguyên `16,8 / 45,1 / 59,4%` → `16,7 / 44,6 / 59,5%`.
- **Kiểm định đúng mô hình cũ ở bước B1 (`5h`):** khi tải lại checkpoint `eval_pv1_best` chạy trên 1.128 hàm cặp test PrimeVul, `100,0%` hàm nằm trong ngưỡng `0,1` logit (lệch lớn nhất `0,084`, trung vị `0,0058`, ghép theo nhãn + nội dung hàm; [post148_report.md](../experiments/exp5_line_labels/thu_nghiem/5h_do_tren_cap_va_moi/results/b1_post148_report/post148_report.md)).
- **Định lượng nhãn dòng rác** ([label_noise_stats.md](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/label_noise_stats.md)): trên SecVulEval, **`11,95%`** dòng nhãn 1 ở train (`5.044 / 42.201`) và **`16,02%`** ở test (`1.161 / 7.245`) chỉ là dấu ngoặc `{`/`}`, dòng trống, chú thích hoặc `else` trần — đồng thời dòng nhãn 1 dài hơn dòng nhãn 0 rõ rệt (trung bình `33,5` vs `25,1` ký tự ở test). Điều này giải thích trực tiếp vì sao đối chứng `longest` mạnh tới `48,7%` Exact Top-10 trên PrimeVul và `62,0%` trên SecVulEval, và vì sao mọi báo cáo mức dòng bắt buộc phải so với `longest`.

---

## 3. Ranh giới đã đo: những gì `Final v1` KHÔNG làm được

Để tránh diễn giải quá phạm vi, kết quả mức hàm của chính `eval_pv1_best` (lấy điểm dòng cao nhất làm điểm hàm) phải luôn đi kèm đối chứng độ dài:

| Tập đo | Chỉ số | `eval_pv1_best` | Đối chứng độ dài tương ứng | Nguồn |
|---|---|---:|---:|---|
| 564 cặp test PrimeVul | Net@t0 / Net@med | +0,5 [−0,2; +1,4] / −1,6 [−3,5; +0,4] | `length_only`: +2,1 / +1,4 | [pair_protocol.json](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/eval_pv1_best/pair_protocol.json), [t1_report.md](../experiments/exp5_line_labels/thu_nghiem/5e_qwen7b_tang1_probe/results/gd3_1_probe_qwen25_7b/t1_report.md) |
| 564 cặp test PrimeVul | Xếp hạng cặp (thô / khử độ dài) | 47,6 [43,7; 51,5] / 55,9 | `length_only`: 76,4 / 53,2 | cùng nguồn trên |
| 564 cặp test PrimeVul | PatchRemoves (`n = 65`) | 56,9 [44,6; 67,7] (khử độ dài 49,2) | `length_only`: 20,0 | [pair_protocol.json](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/eval_pv1_best/pair_protocol.json), [t1_report.md](../experiments/exp5_line_labels/thu_nghiem/5e_qwen7b_tang1_probe/results/gd3_1_probe_qwen25_7b/t1_report.md) |
| Toàn tập test PrimeVul (25.911 hàm) | ROC-AUC / AUPRC | 0,785 / 0,084 (Spearman token `+0,67`) | Luật đếm ký tự `chars`: **0,812** / 0,123* | [primevul_results.json](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/eval_pv1_best/primevul_results.json), [e4](../experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/e4_fulltest_trivial.out.txt), [debias.json](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/cmp_base2_vs_conv/debias.json) |
| 45 cặp vá mới ngoài Linux (`e7_post`) | Net@med / Xếp hạng khử độ dài | **−2,2 [−11,1; +4,4]** / **50,0%** | `chars_shorter`: +2,2 [+0,0; +6,7] / – | [post148_report.md](../experiments/exp5_line_labels/thu_nghiem/5h_do_tren_cap_va_moi/results/b1_post148_report/post148_report.md) |
| 90 cặp vá mới sau mốc (`all_post_90`) | Net@med / Xếp hạng khử độ dài | +0,0 [−5,6; +5,6] / 54,4% | `chars_shorter`: +0,0 [+0,0; +0,0] / – | [post148_report.md](../experiments/exp5_line_labels/thu_nghiem/5h_do_tren_cap_va_moi/results/b1_post148_report/post148_report.md) |
| Gợi ý dòng cho Qwen3.5-9B (`5b`) | `ΔNet@t0 (audit_hint − audit_rand)` | **0,00 [−6,74; +6,91]** | đối chứng chính là `audit_rand` | [5b/README.md](../experiments/exp5_line_labels/thu_nghiem/5b_llm_audit_qwen35_9b/README.md) |

*\*Ghi chú nguồn:* ROC `0,8121` là của luật `chars` trong `e4`; ROC `0,806` và AUPRC `0,123` là của đối chứng độ dài trong `debias.json` của 5a. Hai cách tính cùng cho thấy điểm toàn tập của `eval_pv1_best` không vượt luật chỉ nhìn độ dài.

---

## 4. Suy luận về đóng góp của `Final v1`

> [!NOTE]
> **Tách bạch dữ kiện và suy luận:** Mục 1–3 ở trên là **dữ kiện đã đo trong repo**. Bốn mục dưới đây là **suy luận về giá trị khoa học và kỹ thuật** của mốc `Final v1` đặt trong bối cảnh các bài báo đã khảo sát ([khao_sat_tai_lieu.md](tai_lieu/khao_sat_tai_lieu.md), [lit_5_bai_bao_cuoi_2026.md](tai_lieu/lit_5_bai_bao_cuoi_2026.md)); mọi so sánh với bài báo ngoài đều khác giao thức và chỉ dùng để định vị bậc độ lớn.

### Đóng góp 1 – Một bộ định vị dòng gọn nhẹ (~150M tham số), phủ hàm dài, cạnh tranh trong nhóm chỉ nhìn mã nguồn

- Với cấu hình rất nhẹ (`ModernBERT-base` 150M tham số, ~8 GB VRAM lúc huấn luyện trên L4, suy luận `1.128` hàm trong `265` giây ≈ `4,3` hàm/giây theo [eval.log](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/eval_pv1_best/eval.log)), `eval_pv1_best` đạt `Hunk±2 Top-3 = 56,3%`, `Top-5 = 68,3%`, `Top-10 = 82,1%` và `ROC-AUC dòng = 0,747` trên PrimeVul.
- So với chính mô hình lớn hơn 47 lần trong cùng repo (`Qwen2.5-Coder-7B` LoRA ở `5f`), encoder 150M học trực tiếp nhãn dòng thắng rõ ở mọi chỉ số định vị dòng trên `changed_357` (`+3,9` đến `+10,4` điểm Hunk±2 Top-3). Điều này ủng hộ nhận định trong [khao_sat_tai_lieu.md](tai_lieu/khao_sat_tai_lieu.md) (mục 0.3): **định vị dòng là tác vụ mà encoder nhỏ có giám sát trực tiếp từng dòng giữ lợi thế chi phí/hiệu năng rõ rệt** so với lấy bản đồ chú ý hay che dòng từ LLM lớn học nhãn mức hàm.
- Đặt cạnh các mốc tham khảo đã công bố trên PrimeVul (tổng hợp ở [khao_sat_tai_lieu.md](tai_lieu/khao_sat_tai_lieu.md), mục 1.1; **lưu ý khác tập hàm và giao thức**): `eval_pv1_best` (`Top-1/3/5 = 18,8 / 43,1 / 50,4%`, `ROC dòng 0,747` trên `357` hàm) và ngay cả nhánh chuyển miền từ SecVulEval `s0_lw` (`Top-1/5/10 = 20,4 / 45,9 / 61,6%`) đều nằm trên các con số tham khảo của ANVIL (`11,7 / 31,3 / 41,4%`, `ROC 0,618` trên `273` hàm), LLMAO (`9,2 / 17,3 / 26,2%`, `ROC 0,518`), LineVD (`9,2 / 15,4 / 23,1%`, `ROC 0,496`) và LineVul (`4,0 / 17,0 / 30,0%`, `ROC 0,496`). *(Cần nhấn mạnh: chỉ là so bậc độ lớn vì chưa chấm cùng tập 273 hàm của ANVIL.)*

### Đóng góp 2 – Chuẩn hoá phương pháp đánh giá mức dòng chống "điểm đẹp giả"

Nếu nhìn như một đóng góp về phương pháp thực nghiệm, chuỗi `exp1 → 5a` dựng được **4 lớp kiểm soát** giải quyết các lỗ hổng phổ biến trong đánh giá định vị dòng:

1. **Tách nhóm A / B / C theo ngưỡng cắt 512 token:** tránh để hiệu năng cao trên hàm ngắn (`A`: Hunk±2 Top-5 `95,2%`) che lấp điểm mù `0,0%` trên hàm dài (`C`).
2. **Đối chứng cùng đi qua NMS (`longest_nms_r3`, `random_nms_r3`):** chỉ ra bằng con số rằng chỉ riêng việc bỏ dòng rác + NMS đã kéo `random` tăng từ `38,2% → 42,8%` (Hunk±2 Top-3) và `65,9% → 72,7%` (Top-10). Vì vậy, mọi so sánh dùng NMS hay cửa sổ vùng `±2` mà không cho đối chứng đi qua cùng hậu xử lý sẽ phóng đại lợi ích thực của mô hình.
3. **Định lượng dòng rác và đối chứng độ dài dòng:** chỉ ra `12–16%` nhãn dòng 1 là rác cú pháp và dòng lỗi dài hơn dòng thường (`33,5` vs `25,1` ký tự), khiến luật không cần học `longest` đã đạt `48,7%` Exact Top-10 trên PrimeVul (`62,0%` trên SecVulEval). Đóng góp thật của mô hình phải đo bằng phần dư **vượt trên `longest` và `most_tokens`**, không chỉ vượt `random`.
4. **Kiểm toán chuyển miền đồng thời trên hai bộ dữ liệu:** chứng minh bằng `s0_s13_conv` (`+2,70` trên SecVulEval nhưng `−0,56` trên PrimeVul) rằng đánh giá tối ưu trên một bộ dữ liệu duy nhất dễ dẫn tới kết luận sai về khả năng tổng quát hoá.

### Đóng góp 3 – Bằng chứng thực nghiệm tách rời "định vị chỗ nguy hiểm" khỏi "phán quyết có lỗ hổng"

Ghép `5a`, `5b`, `5f`, `5h` lại cho một kết quả phân tích rõ về bản chất bài toán:

- **Tín hiệu định vị dòng** trả lời câu hỏi *"dòng nào trong hàm mang mẫu thao tác hay gắn với lỗi (ví dụ ghi bộ đệm, giải phóng, xử lý con trỏ/độ dài)"* — encoder 150M học tốt tín hiệu này (`ROC dòng 0,747`, `+13,4` điểm trên đối chứng).
- **Tín hiệu phán quyết mức hàm** trả lời câu hỏi *"điều kiện bảo vệ xung quanh chỗ đó đã đủ ngăn khai thác hay chưa"*. Khi bản vá thêm chốt chặn ở nơi khác trong hàm, chính dòng thao tác nguy hiểm đó thường vẫn nằm nguyên trong bản vá (`eval_pv1_best` cho điểm bản lỗi cao hơn bản vá trên cùng dòng chữ ở chỉ `45,75%` trong 200 cặp, [eval_pv1_best/results.json](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/eval_pv1_best/results.json)).
- **Hệ quả thiết kế (giả thuyết cho bước kế tiếp):** cải thiện độ chính xác của bộ định vị dòng không tự động tạo ra bộ phát hiện mức hàm tốt hơn (thậm chí ép hai mục tiêu bằng hinge còn làm hỏng mức dòng `−5,9` điểm Top-10). Do đó, trong kiến trúc hệ thống thực tế, bộ định vị dòng nên được đặt đúng vai trò của nó: **tầng định hướng / thu hẹp phạm vi đọc**, tách biệt với tầng **xác minh** (con người, phân tích tĩnh/động hoặc mô hình suy luận chuyên biệt).

### Đóng góp 4 – Nền tảng kỹ thuật tái lập được và mô-đun sẵn dùng cho giai đoạn v2

- Về mặt sản phẩm kỹ thuật, dự án có đủ mã nguồn mở rộng và tái lập: chuỗi xử lý dữ liệu (`prepare_secvuleval.py`, `prepare_primevul_lines.py`), mô-đun làm sạch nhãn & đa dạng hoá gợi ý bằng NMS ([clean_diff_labels.py](../experiments/exp5_line_labels/clean_diff_labels.py), kèm lọc dòng rác và `variable_collar_lines` đã cài đặt sẵn), bộ chấm độc lập 0 CU ([audit_gd0_cpu.py](../experiments/exp5_line_labels/audit_gd0_cpu.py), [bootstrap_ci.py](../experiments/exp5_line_labels/bootstrap_ci.py)), và script chấm suy luận từng dòng trên bộ cặp mới ([score_extra_pairs_lines.py](../experiments/exp5_line_labels/score_extra_pairs_lines.py)).
- Ở góc độ ứng dụng thực tiễn (hỗ trợ kiểm toán viên hoặc tầng lọc trước cho công cụ phân tích sâu): khi một hàm đã được gắn cờ từ nguồn khác (cảnh báo tĩnh, báo cáo crash, commit nhạy cảm), `eval_pv1_best + NMS` giúp **giảm trung vị số dòng phải kiểm trước khi chạm vùng lỗi xuống còn `2` dòng** (`Hunk±2 Top-3 = 56,3%`, `Top-5 = 68,3%`, `Top-10 = 82,1%`) trên hàm sửa đổi trong PrimeVul.

---

## 5. Hạn chế và điều chưa kiểm

Để mốc `Final v1` trung thực và đứng vững trước phản biện, các giới hạn sau phải luôn đi kèm khi trình bày kết quả:

1. **Một hạt giống cho mốc chính.** `eval_pv1_best` và hầu hết cấu hình của `5a` chỉ chạy **1 seed** (`seed = 0`); chỉ `base2` trên SecVulEval có 2 seed (`s0_base2`, `s1_base2`, lệch `1,7` điểm Top-5 và `0,7` điểm Top-10). Chưa có đo dao động nhiều seed cho `eval_pv1_best`.
2. **Chưa đo định vị dòng trên dữ liệu sau mốc kiến thức.** Trong bước B1 (`5h`), điểm từng dòng của `eval_pv1_best` trên **148 cặp vá mới (2024–2026)** đã được ghi sẵn ra file [extra_pair_lines.jsonl](../experiments/exp5_line_labels/thu_nghiem/5h_do_tren_cap_va_moi/results/b1_modernbert_pv1/extra_pair_lines.jsonl) (`282 KB`, 0 GPU để chấm tiếp), nhưng **chưa chạy script chấm định vị dòng** trên tập này. Vì vậy chưa có bằng chứng kiểm tra độ bền của mốc v1 trên CVE mới sau mốc kiến thức của ModernBERT.
3. **Chưa so trực tiếp trên cùng tập 273 hàm với ANVIL.** Con số ANVIL (`Top-1/3/5 = 11,7 / 31,3 / 41,4%`, `ROC 0,618`) là lấy từ tài liệu khảo sát cũ trên tập con lọc khác; `anvil_compare.py` có trong mã nhưng chưa có file kết quả chạy lưu trong repo ([5a/README.md](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/README.md)).
4. **Chưa có khoảng tin cậy cho hiệu `mô hình − đối chứng` trên PrimeVul ở bảng NMS.** Bootstrap theo project đã làm cho các phép so giữa mô hình trên SecVulEval, nhưng chưa có trên PrimeVul vì file chấm lưu ở `5a` không kèm tên project ([TRANSFER_ANALYSIS.md](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/TRANSFER_ANALYSIS.md)). (Trên PrimeVul chỉ mới có CI riêng cho từng đường cong ở quy ước chỉ dòng code trong `pair_protocol.json` và `controls_primevul_lines.json`.)
5. **Điểm yếu ở nhóm bản vá chỉ thêm dòng (`add_only`, `207/564` cặp ≈ 37%).** `eval_pv1_best` không được huấn luyện trên nhóm này; dù vẫn hơn đối chứng ở Hunk±2 Top-1/3/5, nó tụt nhẹ dưới `longest_nms_r3` ở Top-10 (`66,2%` vs `69,6%`). Biến thể huấn luyện kèm nhãn neo (`S_s0_pv1_anch`) chưa có bảng tổng hợp đầy đủ.
6. **Giới hạn vốn có của nhãn diff ("dòng bị bản vá sửa").** Khảo sát bài gốc `SBVUL` ([lit_5 §4.10](tai_lieu/lit_5_bai_bao_cuoi_2026.md)) chỉ ra trên 200 cặp PrimeVul có `56%` (113/200) bản vá giữ nguyên toàn bộ câu lệnh khai thác và chỉ `37%` câu lệnh lỗi thực sự bị bản vá sửa. Nói cách khác, mốc `Final v1` được đo trên nhãn thực dụng *"dòng mà bản vá sửa/xoá"* (vị trí cần can thiệp), không đồng nghĩa 100% với *"câu lệnh gốc gây khai thác"*.
7. **Các cải tiến nhãn sạch mới viết mã, chưa huấn luyện lại.** `clean_diff_labels.py` đã cài phần lọc 12–16% dòng rác và mặt nạ vùng cổ biến (`variable_collar_lines`), nhưng các lượt train lại với nhãn sạch (`conv_clean`, `pv1_clean`) chưa được chạy do dự án chuyển ưu tiên sang bài toán mức hàm.

---

## 6. Hồ sơ tái lập mốc `Final v1`

| Thành phần | Giá trị / Đường dẫn |
|---|---|
| Mô hình & chiến lược | `answerdotai/ModernBERT-base`, cửa sổ trượt `max_len = 2048`, `bf16`, trung bình token theo dòng → logit từng dòng |
| Dữ liệu huấn luyện | `primevul_lines_b80k`: `87.247` hàm train (`99.220` cửa sổ, `16.579` dòng lỗi / `4.643.460` dòng sạch, `pos_weight = 20,0`, bỏ hàm `add_only`), chọn checkpoint trên valid `4.124` hàm theo `top5 + top10` tại **epoch 1,0** (`step 7.246`, lr `2e-5`, `seed = 0`) ([train.log](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/slide_ModernBERT-base_2048_s0_pv1/train.log), [results.json](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/slide_ModernBERT-base_2048_s0_pv1/results.json)) |
| Hậu xử lý v1 | `diverse_topk_order(..., radius=3, mask_trivial=True)` trong [clean_diff_labels.py](../experiments/exp5_line_labels/clean_diff_labels.py) |
| File kết quả chính trong repo | [nms_hunk_rescore.md](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/nms_hunk_rescore/nms_hunk_rescore.md), [eval_pv1_best/results.json](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/eval_pv1_best/results.json), [eval_pv1_best/pair_protocol.json](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/eval_pv1_best/pair_protocol.json), [controls_primevul_lines.json](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/controls_primevul_lines.json), [leak_audit.json](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/leak_audit.json), [qwen_line_occlusion.md](../experiments/exp5_line_labels/thu_nghiem/5f_qwen7b_tang2_lora/results/gd3_2_lora_siamese_bf16/qwen_line_occlusion.md) |
| Điểm dòng đã lưu sẵn cho 148 cặp mới (chưa chấm) | [extra_pair_lines.jsonl](../experiments/exp5_line_labels/thu_nghiem/5h_do_tren_cap_va_moi/results/b1_modernbert_pv1/extra_pair_lines.jsonl) |
| Hướng dẫn chạy lại đầy đủ | [5a/PIPELINE.md](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/PIPELINE.md) |
