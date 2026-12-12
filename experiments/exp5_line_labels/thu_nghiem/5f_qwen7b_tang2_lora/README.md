# 5f – Tinh chỉnh LoRA theo cặp trên Qwen2.5-Coder-7B (Plan v3, Tầng 2)

> Trạng thái: **đã đóng** – trượt 4/5 cổng đặt trước, nhánh "huấn luyện bằng nhãn 0/1" dừng ở đây · Thời gian chạy: 20–22/11/2026 · Kết quả lưu ở: `results/`

## Câu hỏi nghiên cứu

Ở [5e](../5e_qwen7b_tang1_probe/README.md), mô hình 7B đóng băng chỉ "đúng hướng" trong cặp nhưng không đổi được phán quyết. Nếu **cho mô hình học thêm** (LoRA) bằng hàm mất mát theo cặp và các biện pháp chống lối tắt độ dài, khoảng cách điểm giữa bản lỗi và bản vá có giãn ra đủ để phán quyết đúng không?

## Cách làm (tóm tắt)

- **Mô hình:** `Qwen/Qwen2.5-Coder-7B-Instruct`, đọc tối đa 2048 token, chỉ thấy thân hàm.
- **Phần học:** LoRA hạng 16 gắn vào các tầng 12..27, cộng một đầu phân loại nhỏ đọc tầng 13 và 27.
- **Hàm mất mát theo cặp:** phạt khi điểm bản lỗi không cao hơn điểm bản vá ít nhất 1 đơn vị, cộng BCE thường và thêm hàm lành ngoài cặp.
- **Chống lối tắt độ dài:** hàm lành ngoài cặp được chọn có độ dài khớp với cặp; cặp "bản vá ngắn hơn" được tăng trọng số.
- **Đối chứng `head_only`:** giữ nguyên mọi thứ nhưng không cho LoRA học, để biết phần nào là do LoRA.
- **Cổng đặt trước khi chạy** (mục 2 của [PLAN_V3_BREAKTHROUGH.md](../../../../docs/lich_su/PLAN_V3_BREAKTHROUGH.md)): Net ≥ +14, PatchRemoves ≥ 58%, dự án chưa thấy ≥ 65%, ROC khử độ dài toàn tập test ≥ 0,65, |Spearman với độ dài| < 0,25. Nếu Net vẫn ≤ +10 thì coi là chạm trần "chỉ thân hàm".

Giải thích chỉ số ở [docs/BO_DO.md](../../../../docs/BO_DO.md).

## Kết quả chính

Nguồn: [LoRA – t2_report.md](results/gd3_2_lora_siamese_bf16/t2_report.md), [head_only – t2_report.md](results/gd3_2_head_only_mha_bf16/t2_report.md).

**Trên 564 cặp test và toàn tập test**

| Chỉ số | Cổng | LoRA (`gd3_2_lora_siamese_bf16`) | head_only (`gd3_2_head_only_mha_bf16`) | Đối chứng `length_only` của 5e |
|---|---:|---:|---:|---:|
| Net@t0 / Net@med | ≥ +14 | +0,0 / +1,1 | +0,5 / +0,3 | +2,1 / +1,4 |
| Xếp hạng cặp (thô / khử độ dài) | – | 61,2 / 62,4 | 57,3 / 62,1 | 76,4 / 53,2 |
| Cặp hoà điểm | – | 17,0% | 11,7% | 2,5% |
| PatchRemoves | ≥ 58 | 53,1 | 44,6 | 20,0 |
| Dự án chưa thấy | ≥ 65 | 59,3 | 60,2 | 80,3 |
| ROC thô, toàn tập test | – | 0,6700 | 0,8009 | 0,1952 |
| ROC khử độ dài, toàn tập test | ≥ 0,65 | 0,6416 | 0,6587 | 0,5087 |
| Spearman với độ dài, toàn tập test | < 0,25 | +0,149 | +0,637 | −0,984 |
| VD-S (càng thấp càng tốt) | – | 95,11% | 97,55% | 100,00% |
| Số cổng qua | 5 | 1 | 1 | – |

Cột đối chứng lấy từ [t1_report.md của 5e](../5e_qwen7b_tang1_probe/results/gd3_1_probe_qwen25_7b/t1_report.md): cùng 564 cặp, cùng mẫu toàn tập test. Đối chứng này học trên cặp ("ngắn hơn = lỗi") nên ngược chiều trên toàn tập test. Mốc độ dài đúng chiều cho toàn tập test là luật đếm ký tự: **ROC 0,8121, VD-S 94,10%** ([e4](../5g_cham_mu_llm_manh/e4_fulltest_trivial.out.txt)); cả hai mô hình 5f đều dưới mốc này ở ROC thô và VD-S. Xem "Độ dài đổi dấu" ở [docs/BO_DO.md](../../../../docs/BO_DO.md).

**Vì sao không đổi được phán quyết** (LoRA): điểm của bản lỗi và bản vá gần như trùng nhau, tương quan `corr(sv, sf)` = 0,9857, khoảng cách chuẩn hoá `d_effect` = 0,0389. Mô hình chấm "hàm này trông thế nào" chứ không chấm "bản này có lỗi không".

**Đường cong valid của LoRA:** xếp hạng cân bằng 52,9 → 62,8 → 60,2 → 61,1; Net@med +0,2 → +0,7 → +2,3 → +3,2 qua 2 vòng. Không có dấu hiệu còn tăng mạnh nếu học thêm.

**Trên 148 cặp vá mới** (mục 5 của hai báo cáo; mỗi ô là Net@med / xếp hạng cặp thô). "Trước / sau mốc" tính theo mốc 06/2026 của giám khảo ở 5g.

| Nhóm | n | LoRA | head_only | LLM mạnh chấm mù ([5g](../5g_cham_mu_llm_manh/README.md)) |
|---|---:|---:|---:|---:|
| `e7_post`: ngoài nhân Linux, sau mốc | 45 | +2,2 / 61,1 | +6,7 / 65,6 | +37,8 đến +44,4 |
| `e5_post`: nhân Linux, sau mốc | 45 | +0,0 / 52,2 | +0,0 / 46,7 | +6,7 đến +20,0 |
| `e7_pre`: ngoài nhân Linux, trước mốc | 13 | +7,7 / 65,4 | +7,7 / 73,1 | – |
| `e5_pre`: nhân Linux, trước mốc | 45 | +8,9 / 51,1 | +2,2 / 46,7 | +75,6 |
| `all_post_90` | 90 | +2,2 / 56,7 | +0,0 / 56,1 | – |
| `all_148` | 148 | +1,4 / 55,7 | +1,4 / 54,7 | – |

Tức ngoài PrimeVul hai mô hình cũng không tách được, kể cả ở nhóm `e7_post` nơi người đọc mạnh làm được chỉ với thân hàm. Cột LLM mạnh là Net ở ngưỡng của chính giám khảo, khác giao thức với Net@med; chỉ để thấy bậc độ lớn.

**F1 toàn tập test** ([fulltest_f1.md](../_so_sanh_chung/results/fulltest_f1.md)): LoRA 5,5 ở ngưỡng mặc định, 8,0 ở mức báo nhầm 0,5%; luật chỉ dùng độ dài đạt 9,5 ở cùng mức báo nhầm.

**Định vị dòng bằng mô hình LoRA** ([qwen_line_occlusion.md](results/gd3_2_lora_siamese_bf16/qwen_line_occlusion.md), 357 hàm có dòng lỗi bị sửa, Hunk±2 Top-3, đều qua NMS r=3):

| Cách xếp hạng dòng | Hunk±2 Top-3 | So với "dòng dài nhất" |
|---|---:|---:|
| Dòng dài nhất (đối chứng) | 42,9 | 0 |
| Ngẫu nhiên (đối chứng) | 42,8 | −0,1 |
| Che từng dòng rồi xem điểm đổi (`qwen_occ`) | 45,9 | +3,1 |
| Trọng số chú ý của đầu phân loại (`qwen_attn`) | 52,4 | +9,5 |
| ModernBERT của [5a](../5a_modernbert_dinh_vi_dong/README.md) | 56,3 | +13,4 |
| Trộn ModernBERT + Qwen (4 mức trộn) | 54,9 – 55,7 | +12,0 – +12,9 |

## Kết luận

- **LoRA không mở được nút thắt.** Net@med +1,1 so với cổng +14; còn thấp hơn cả đầu dò đóng băng của 5e (+5 đến +7).
- **Cổng duy nhất qua là "không dính độ dài"** (Spearman +0,149). Biện pháp chống lối tắt có tác dụng, nhưng khi bỏ được độ dài thì không còn tín hiệu nào đủ mạnh thay vào.
- **head_only cũng trượt**, và điểm của nó dính độ dài nặng (Spearman +0,637); ROC 0,8009 của nó chủ yếu là độ dài.
- **Định vị dòng:** mô hình 7B không hơn ModernBERT 150 triệu tham số; trộn hai bên không cải thiện.
- **Quyết định:** dừng nhánh "mô hình nhỏ + chỉ thân hàm + nhãn 0/1 trên PrimeVul". Hướng còn lại nêu ở [5g](../5g_cham_mu_llm_manh/README.md).

## Hạn chế và điều chưa kiểm

- Chỉ **một hạt giống, một lượt chạy** cho mỗi nhánh; chưa đo dao động giữa các lượt.
- Bảng 148 cặp **không có khoảng tin cậy và không có dòng đối chứng độ dài** (báo cáo không tính). Với n = 45, chênh vài điểm giữa LoRA và head_only (+2,2 so với +6,7) chưa phân biệt được.
- Đối chứng `head_only` dùng đầu `mha_mlp`, còn LoRA dùng đầu `siamese_res_mha`. Hai nhánh **không khớp hoàn toàn**; preset đối chứng khớp (`gd3_2_head_only_siamese_bf16`) chưa chạy. Vì vậy không kết luận được chính xác LoRA đóng góp bao nhiêu.
- 100/564 hàm bị cắt ở 2048 token khi chấm định vị dòng.
- Các mức trộn ModernBERT + Qwen được in cạnh nhau trên test; không được chọn mức tốt nhất rồi báo như kết quả.
- Một số con số từng được nhắc trong trao đổi (ví dụ `qwen_attn_perchar`) đến từ một lần kiểm ngoài repo và **không có file lưu**; tài liệu này không dùng chúng.

## Các lần chạy

| Thư mục trong `results/` | Là gì | File nên mở trước |
|---|---|---|
| `gd3_2_lora_sanity/` | Chạy thử 200 cặp, lượng tử hoá 4-bit; kiểm kỹ thuật (không OOM, mất mát ổn) | `t2_report.md` |
| `gd3_2_mha_bf16_speed/` | Đo tốc độ và VRAM với bf16 + đầu `mha_mlp`, 50 cặp | `t2_report.md` |
| `gd3_2_siamese_bf16_speed/` | Đo tốc độ với đầu `siamese_res_mha`, kèm thử định vị dòng 10 hàm | `t2_report.md` |
| `gd3_2_head_only_mha_bf16/` | Đối chứng đầy đủ: không cho LoRA học | `t2_report.md` |
| `gd3_2_lora_siamese_bf16/` | **Lượt chính** (A100, 7.247,7 giây huấn luyện, đỉnh VRAM 18,36 GB) | `t2_report.md`, `qwen_line_occlusion.md` |

Điểm từng hàm nằm ở `scores/<nhánh>/`: `primevul_test_scores.jsonl` (cặp), `fulltest_scores.jsonl` (toàn tập test), `extra_pair_scores.jsonl` (148 cặp sau mốc).

## Đọc thêm

- Thiết kế, nhật ký chạy thử và phân tích tốc độ: [docs/lich_su/PLAN_V3_BREAKTHROUGH.md](../../../../docs/lich_su/PLAN_V3_BREAKTHROUGH.md) (mục 5).
- Vì sao hướng "huấn luyện bằng nhãn" khó đột phá: [5g – KET_LUAN.md](../5g_cham_mu_llm_manh/KET_LUAN.md) (mục 3).
- Các bài tinh chỉnh trên PrimeVul để so sánh: [docs/tai_lieu/lit_1_primevul_pairs.md](../../../../docs/tai_lieu/lit_1_primevul_pairs.md).
- Các bước chạy: [PIPELINE.md](PIPELINE.md).
