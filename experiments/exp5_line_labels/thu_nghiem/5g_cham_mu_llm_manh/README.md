# 5g – Chấm mù bằng LLM mạnh và thước đo sau mốc kiến thức

> Trạng thái: đã xong phần đo; phần "chưng cất lập luận" (Bước C) mới là đề xuất, chưa chạy · Thời gian: 21–22/11/2026 · Chi phí: 0 CU Colab (chỉ tốn token của giám khảo) · Kết quả lưu ngay trong thư mục này

## Câu hỏi nghiên cứu

1. Bài toán "chỉ nhìn thân hàm, phân biệt bản lỗi với bản vá" có **còn chỗ để làm tốt hơn** không, hay thân hàm vốn không chứa đủ thông tin?
2. Điểm cao của LLM mạnh trên PrimeVul là do **đọc ra** hay **nhớ ra** (đã thấy bản vá lúc tiền huấn luyện)?
3. Các chỉ số trên toàn tập test (ROC, VD-S, F1) đo năng lực thật hay đo **độ dài hàm**?

## Cách làm (tóm tắt)

- **Giám khảo mù:** một LLM mạnh (Fable 5.2, mốc kiến thức 06/2026) đọc từng hàm và phán "có lỗi / không". Mỗi lô là một phiên mới; hai bản của cùng một cặp không bao giờ nằm chung lô; giám khảo không thấy nhãn, tên CVE hay thông điệp commit.
- **Dữ liệu sau mốc kiến thức:** tự thu các cặp (bản lỗi, bản vá) từ commit vá CVE công bố sau 06/2026 – nhân Linux (E5) và 29 dự án C/C++ khác (E7) – để giám khảo không thể đã thấy bản vá.
- **Ghi thiết kế và luật kết luận trước khi chấm**, từng bước trong [NHAT_KY.md](NHAT_KY.md).
- **Phân tích lại số liệu sẵn có** (E1, E3, E4): không chạy mô hình, chỉ đọc các file điểm của 5a–5e.

Giải thích chỉ số ở [docs/BO_DO.md](../../../../docs/BO_DO.md).

## Kết quả chính

### Giám khảo mạnh, chỉ thân hàm

Có **hai đợt chấm** trên cùng các cặp sau mốc. Đợt 1 trộn cặp trước mốc và sau mốc trong cùng lô; đợt 2 ("Chặng A") chỉ có cặp sau mốc, đúng 9 hàm một lô. Hai đợt cho số khác nhau, nên phải đọc cả hai.

| Dữ liệu (45 cặp mỗi nhóm) | Net đợt 1 | Net đợt 2 (Chặng A) [khoảng tin cậy 95%] |
|---|---:|---:|
| Nhân Linux, vá **trước** mốc (12/2024–04/2025) | +75,6 | không chấm lại |
| Nhân Linux, vá **sau** mốc (08–10/2026) | +6,7 | +20,0 [+4,4; +35,6] |
| 29 dự án ngoài nhân Linux, vá sau mốc (08–11/2026) | +37,8 | +44,4 [+26,7; +60,0] |
| 120 cặp PrimeVul (CVE trước 2024) | +66,7 | – |

Nguồn: đợt 1 – [e5_score.out.txt](e5_score.out.txt), [e7_score.out.txt](e7_score.out.txt), [e2_score.out.txt](e2_score.out.txt), tổng hợp ở [KET_LUAN.md](KET_LUAN.md); đợt 2 – [changa_report.txt](changa_report.txt).

### Thêm ngữ cảnh cùng file

| So sánh trên cùng 45 cặp | Chênh lệch Net |
|---|---:|
| Đợt 1, nhân Linux: thân hàm + khoảng 100 dòng cùng file so với chỉ thân hàm | +31,1 [+17,8; +46,7] ([e6_compare.out.txt](e6_compare.out.txt)) |
| Chặng A, nhân Linux: có ngữ cảnh so với không | +6,7 [−13,3; +26,7] |
| Chặng A, ngoài nhân Linux: ngữ cảnh thật so với không | +11,1 [−6,7; +28,9] |
| Chặng A, ngoài nhân Linux: ngữ cảnh thật so với ngữ cảnh giả | +11,1 [−6,7; +31,1] |
| Chặng A, ngoài nhân Linux: ngữ cảnh giả so với không | +0,0 [−17,8; +20,0] |

Bốn dòng Chặng A lấy từ [changa_report.txt](changa_report.txt).

### Phân tích lại số liệu sẵn có (0 CU)

| Phát hiện | Số | Nguồn |
|---|---|---|
| Luật chỉ dùng số ký tự của hàm, trên toàn tập test | ROC 0,8121; VD-S 94,10%; F1 tốt nhất 20,96 | [e4_fulltest_trivial.out.txt](e4_fulltest_trivial.out.txt) |
| Cùng luật đó sau khi phân tầng theo độ dài (20 tầng) | ROC 0,5513 | [e4b_length_stratified.out.txt](e4b_length_stratified.out.txt) |
| Đầu dò Qwen2.5-7B: đúng hướng trong cặp nhưng hiếm khi đổi phán quyết | xem bảng "nhạy / đúng chiều" | [e1_cross_arm.out.txt](e1_cross_arm.out.txt) |
| VD-S toàn tập test bị trói vào việc tách cặp | xem bảng | [e3_vds_coupling.out.txt](e3_vds_coupling.out.txt) |

## Kết luận

- **Ghi nhớ thổi phồng điểm trên PrimeVul.** Cùng nguồn, cùng luật chọn mẫu: bản vá trước mốc +75,6, sau mốc chỉ +6,7 đến +20,0. Chênh lệch nằm trong khoảng +56 đến +69 điểm tuỳ đợt chấm. Con số "+68,9" trong `KET_LUAN.md` là của riêng đợt 1.
- **Bài toán còn chỗ thật, nhưng tuỳ loại lỗi.** Ngoài nhân Linux (đa số là tràn bộ đệm, đọc ngoài biên trong mã phân tích dữ liệu), giám khảo đạt +37,8 đến +44,4 chỉ với thân hàm. Các mô hình của dự án đang ở +1 đến +9.
- **Với nhân Linux, chỉ thân hàm là yếu**: +6,7 đến +20,0.
- **Tác dụng của ngữ cảnh cùng file chưa chắc.** Đợt 1 thấy +31,1 và rõ ràng; Chặng A thấy +6,7 đến +11,1 với khoảng tin cậy chứa 0. Chưa được coi là đã chứng minh.
- **ROC, VD-S, F1 trên toàn tập test chủ yếu đo độ dài.** Một luật đếm ký tự ngang hoặc hơn mọi mô hình của dự án. Không dùng các chỉ số này làm bằng chứng tiến bộ nếu không kèm mốc độ dài.

## Hạn chế và điều chưa kiểm

- **Dao động giữa các lần chấm lớn.** Cùng 45 cặp nhân Linux sau mốc: +6,7 ở đợt 1, +20,0 ở Chặng A. Mỗi nhánh mới chấm **một lần, một giám khảo**; khoảng tin cậy chỉ phản ánh việc chọn mẫu cặp, không phản ánh dao động của giám khảo.
- Mỗi nhóm chỉ 45 cặp.
- Chỉ có một giám khảo (mô hình hàng đầu); chưa biết mô hình rẻ hơn có làm được không.
- E7 đợt 1 chạy ở mức suy luận thấp hơn E5/E6, nên số tuyệt đối hai bên không hoàn toàn cùng điều kiện.
- CVE ngoài nhân Linux có commit GitHub thiên về lỗi do fuzzing tìm ra, tức loại dễ thấy tại chỗ nhất.
- Hướng "chưng cất lập luận" (Bước C trong `KET_LUAN.md`) dựa trên tài liệu, **chưa có số nào của dự án ủng hộ**.
- Các checkpoint của dự án (ModernBERT 5a, đầu dò 5e) **chưa được chấm trên 148 cặp sau mốc**; mới có LoRA và head_only của 5f.

## Các thử nghiệm con

| Mã | Là gì | Script | Kết quả nên mở trước |
|---|---|---|---|
| E1 | So chéo mọi nhánh đã có điểm: độ nhạy và tỉ lệ đúng chiều | `e1_cross_arm.py` | `e1_cross_arm.out.txt` |
| E2, E2b | Giám khảo mù trên 120 cặp PrimeVul và trên hàm ngoài cặp | `e2_make_batches.py`, `e2_score.py`, `e2b_*.py` | `e2_score.out.txt`, `e2_out/` |
| E3 | VD-S có bị trói vào việc tách cặp không | `e3_vds_coupling.py` | `e3_vds_coupling.out.txt` |
| E4, E4b | Luật tầm thường (độ dài, số lời gọi...) trên toàn tập test | `e4_fulltest_trivial.py` | `e4_fulltest_trivial.out.txt`, `e4b_length_stratified.out.txt` |
| E5 | 45 + 45 cặp nhân Linux trước / sau mốc | `e5_collect.py`, `e5_make_batches.py`, `e5_score.py` | `e5_score.out.txt`, `e5_pairs.jsonl` |
| E6 | E5 sau mốc + ngữ cảnh cùng file | `e6_make_batches.py`, `e6_compare.py` | `e6_compare.out.txt` |
| E7 | 45 cặp sau mốc ngoài nhân Linux (+13 cặp trước mốc) | `e7_collect.py`, `e7_make_batches.py`, `e7_score.py` | `e7_score.out.txt`, `e7_pairs.jsonl` |
| Chặng A | Chấm lại 5 nhánh chỉ gồm cặp sau mốc; sinh bộ 148 cặp | `build_changa_and_post148.py`, `score_changa.py` | `changa_report.txt`, `changa_out/` |

Các file `*_key.json` và `changa_keys/` là **đáp án**; không bao giờ đưa cho giám khảo. `cache_files/` là mã nguồn tải về để dựng ngữ cảnh.

## Đọc thêm

- Kết luận đầy đủ và phương án A/B/C: [KET_LUAN.md](KET_LUAN.md). Lưu ý file này viết trước Chặng A.
- Nhật ký từng bước, có ghi thiết kế trước khi chấm: [NHAT_KY.md](NHAT_KY.md).
- Tài liệu liên quan: [docs/tai_lieu/](../../../../docs/tai_lieu/).
- Các bước chạy: [PIPELINE.md](PIPELINE.md).
