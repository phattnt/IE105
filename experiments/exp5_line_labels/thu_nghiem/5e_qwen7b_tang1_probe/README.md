# 5e – Đầu dò trên Qwen2.5-Coder-7B đóng băng (Plan v3, Tầng 1)

> Trạng thái: đã xong, qua cổng cặp nhưng trượt cổng toàn tập test · Thời gian chạy: 20/11/2026 · Chi phí: 3,22 CU (0,01 kiểm toán + 3,21 đầu dò) · Kết quả lưu ở: `results/`

## Câu hỏi nghiên cứu

Một LLM mã nguồn 7 tỉ tham số, **không huấn luyện thêm**, có sẵn tín hiệu phân biệt bản lỗi với bản vá hay không? Và tín hiệu đó có còn sau khi loại bỏ lối tắt độ dài (bản vá thường dài hơn bản lỗi)?

## Cách làm (tóm tắt)

1. **Kiểm toán dữ liệu (GĐ 3.0, CPU).** Loại cặp train trùng test, đo mức lệch độ dài, đếm dự án đã thấy / chưa thấy.
2. **Phân loại bản vá (`patch_taxonomy`).** Gắn nhãn mỗi cặp: bản vá thêm mã, bớt mã, lỗi "tại chỗ" hay "ngoài hàm". Nhóm *PatchRemoves* (bản vá ngắn hơn bản lỗi, 65 cặp test) là phép thử chống lối tắt độ dài quan trọng nhất.
3. **Trích đặc trưng.** Cho từng hàm qua `Qwen/Qwen2.5-Coder-7B-Instruct` (tối đa 2048 token), lấy trạng thái ẩn ở 4 tầng (13, 19, 23, 27), hai cách gộp (`last`, `mean`).
4. **Huấn luyện đầu dò nhỏ** (hồi quy logistic hoặc MLP) trên đặc trưng đó, 9 biến thể kể cả đối chứng: chỉ độ dài, TF-IDF, hỏi thẳng Yes/No, đầu dò thường, đầu dò khử độ dài (`*_len_orth`), đầu dò thêm hàm lành ngoài cặp.
5. **Chấm bằng ma trận 5 cổng** trên 564 cặp test và trên toàn bộ 25.911 hàm test (ước lượng có trọng số).

Giải thích chỉ số ở [docs/BO_DO.md](../../../../docs/BO_DO.md).

## Kết quả chính

Nguồn của mọi số trong hai bảng: [results/gd3_1_probe_qwen25_7b/t1_report.md](results/gd3_1_probe_qwen25_7b/t1_report.md).

**Trên 564 cặp test**

| Phương pháp | Net@t0 / Net@med | Xếp hạng cặp (thô / khử độ dài) | PatchRemoves (n=65) | Dự án chưa thấy | Spearman với độ dài |
|---|---:|---:|---:|---:|---:|
| `length_only` (đối chứng) | +2,1 / +1,4 | 76,4 / 53,2 | 20,0 | 80,3 | −0,968 |
| `tfidf_word` (đối chứng) | +5,7 / +3,2 | 73,7 / 69,8 | 53,1 | 76,2 | −0,398 |
| `zero_shot_yesno` | +0,0 / +1,4 | 51,3 / 61,8 | 60,0 | 53,2 | +0,520 |
| `probe_std` | +10,1 / +10,6 | 77,5 / 76,1 | 50,8 | 80,7 | −0,273 |
| `probe_len_orth` | +6,7 / +6,7 | 77,2 / 78,8 | 64,6 | 78,9 | −0,129 |
| `mlp_len_orth` | +5,0 / +5,0 | 72,2 / 75,3 | 69,2 | 70,6 | +0,265 |

**Trên toàn bộ tập test (25.911 hàm, 2,68% là lỗi)**

| Phương pháp | ROC | ROC khử độ dài | VD-S (càng thấp càng tốt) |
|---|---:|---:|---:|
| Luật đếm ký tự `chars` (đối chứng, dài hơn = lỗi) | 0,8121 | – | 94,10% |
| `length_only` (đối chứng, học trên cặp: ngắn hơn = lỗi) | 0,1952 | 0,5087 | 100,00% |
| `probe_len_orth` | 0,4303 | 0,4548 | 98,42% |
| `probe_mixed_benign` | 0,7811 | 0,5888 | 97,55% |
| `mlp_len_orth` | 0,7477 | 0,5825 | 97,70% |

Dòng `chars` lấy từ [e4_fulltest_trivial.out.txt](../5g_cham_mu_llm_manh/e4_fulltest_trivial.out.txt) (không có số khử độ dài). Độ dài đổi dấu giữa cặp và toàn tập test, nên đối chứng `length_only` học trên cặp cho ROC dưới 0,5 ở đây; xem [docs/BO_DO.md](../../../../docs/BO_DO.md). Không đầu dò nào vượt luật đếm ký tự ở ROC thô hay VD-S.

**Dữ liệu sau kiểm toán** ([results/gd3_0_audit/primevul_audit.md](results/gd3_0_audit/primevul_audit.md)): 4.347 cặp train sạch (bỏ 7 cặp trùng test), 562 cặp valid, 564 cặp test; bản vá dài hơn ở 86,97% cặp test; ngay cả khi hai bản dài gần bằng nhau (chênh dưới 5%) thì "bản ngắn hơn là bản lỗi" vẫn đúng 83,83%; 455/564 cặp test thuộc dự án đã có trong train.

## Kết luận

- **Có tín hiệu thật trong cặp.** `probe_len_orth` xếp hạng đúng 78,8% cặp sau khi khử độ dài và 64,6% ở nhóm PatchRemoves, nơi luật "ngắn hơn là lỗi" chỉ đúng 20,0%.
- **Đầu dò thường thắng nhờ độ dài.** `probe_std` có Net cao nhất (+10,1) nhưng ở PatchRemoves chỉ 50,8%, tức ngang đoán mò. Không được báo số của nó như một thành công.
- **Tín hiệu không đổi được thành phán quyết.** Net tốt nhất sau khi khử độ dài chỉ +5 đến +7. Mô hình chỉ đúng hướng nhưng hai điểm số của một cặp quá sát nhau.
- **Trượt hoàn toàn trên toàn tập test.** ROC khử độ dài cao nhất 0,5888, dưới cổng 0,65; VD-S 97,55–98,42%, tức ở mức báo nhầm 0,5% thì gần như không bắt được lỗi nào.
- Vì thế dự án bỏ Tầng 1B và đi thẳng sang Tầng 2 (tinh chỉnh LoRA), xem [5f](../5f_qwen7b_tang2_lora/README.md).

## Hạn chế và điều chưa kiểm

- 13,14% số hàm bị cắt ở 2048 token (nguồn: `t1_report.md`).
- Cấu hình tốt nhất của từng đầu dò được chọn trên valid, nhưng bảng quét tầng/gộp ở mục 3 của báo cáo có in cả số test; không dùng bảng đó để chọn cấu hình.
- Giải thích "lối tắt cú pháp vá" cho việc hàm lành ngoài cặp có điểm cao hơn hàm lỗi mới là giả thuyết, chưa có thử nghiệm tách riêng.
- Chưa chấm các đầu dò này trên 148 cặp sau mốc kiến thức (việc đang chờ quyết định).

## Các lần chạy

| Thư mục trong `results/` | Là gì | File nên mở trước |
|---|---|---|
| `gd3_0_audit/` | Kiểm toán dữ liệu PrimeVul: cặp sạch, độ dài, rò rỉ, dự án trùng | `primevul_audit.md` |
| `patch_taxonomy/` | Nhãn loại bản vá cho từng cặp + 40 cặp gán tay | `patch_taxonomy_examples.md` |
| `gd3_1_probe_qwen25_7b/` | Lượt chạy chính: 9 phương pháp, điểm từng hàm ở `scores/<phương pháp>/` | `t1_report.md` |

## Đọc thêm

- Kế hoạch, cổng đặt trước và nhật ký gốc: [docs/lich_su/PLAN_V3_BREAKTHROUGH.md](../../../../docs/lich_su/PLAN_V3_BREAKTHROUGH.md) (mục 2, 3, 4).
- Phân tích lại vì sao "đúng hướng nhưng không đổi phán quyết": [5g – E1](../5g_cham_mu_llm_manh/e1_cross_arm.out.txt).
- Các bước chạy: [PIPELINE.md](PIPELINE.md).
