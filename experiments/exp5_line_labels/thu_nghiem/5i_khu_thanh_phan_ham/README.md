# 5i – Khử phần "đây là hàm nào" khỏi điểm của đầu dò (bước B3 của lộ trình)

**Trạng thái:** đã viết câu hỏi và cổng, **chưa chạy**. Người dùng duyệt ngày 22/11/2026, cho dừng cùng ngày khi đang đẩy dữ liệu lên máy CPU Colab (tốn 0,01 CU, [SO_CU.md](../../../../docs/SO_CU.md)), và **đã bỏ** theo quyết định ngày 25/11/2026 (chuyển hướng sang mục tiêu máy phổ thông VRAM 15–20 GB). Chưa khớp hướng Fisher nào, chưa có số nào.

Bước B3 trong [docs/DINH_HUONG.md](../../../../docs/DINH_HUONG.md), mục 5. Thử giả thuyết H5 (mục 4 của file đó).

## Câu hỏi nghiên cứu

Đầu dò trên Qwen2.5-Coder-7B đóng băng xếp đúng thứ tự trong cặp khá thường xuyên, nhưng Net thấp. Lý do đo được: điểm của hai bản trong một cặp gần như bằng nhau (tương quan 0,87 đến 0,97), vì điểm chủ yếu nói "đây là hàm nào" chứ không nói "bản này có lỗi" (dữ kiện 11 và 16 của `DINH_HUONG.md`).

Câu hỏi: **nếu chủ động khử phần "đây là hàm nào", Net của đầu dò có lên tới cổng không, mà không nhờ độ dài?**

- Nếu có: H5 được ủng hộ. Tín hiệu đã có sẵn trong đặc trưng, chỉ bị che.
- Nếu không: với cách đọc tuyến tính, tín hiệu trong cặp và phần "đây là hàm nào" không tách được. Nhánh đầu dò đóng hẳn.

## Cách làm (tóm tắt)

Không chạy mô hình ngôn ngữ. Dùng lại đặc trưng đã lưu của bước B1 (15.066 hàm PrimeVul và 296 hàm của 148 cặp vá mới; 2 kiểu gộp × 4 tầng × 3.584 chiều).

`d` là chỉ số Net@med đi theo: trung bình (điểm bản lỗi − điểm bản vá), chia độ lệch chuẩn của điểm trên mọi hàm. Cổng Net@med ≥ +14 ứng với d ≥ 0,353 ([kiem_cong_thuc.md](../_so_sanh_chung/results/so_sanh_kiem_cong_thuc/kiem_cong_thuc.md)).

Với điểm tuyến tính `s = w·x`, hướng `w` cho `d` lớn nhất có công thức đóng (hướng Fisher):

```
w = (Σ + λ·I)⁻¹ · μ
μ = trung bình của (x_lỗi − x_vá) trên các cặp train
Σ = hiệp phương sai của x trên mọi hàm trong các cặp train   ← chính là phần "đây là hàm nào"
λ = mức làm trơn
```

Chia cho `Σ` nghĩa là: hướng nào thay đổi nhiều giữa các hàm thì bị giảm trọng số. Đây là cách khử tuyến tính tốt nhất có thể đối với `d`.

| Nhánh | Đặc trưng | Trọng số cặp | Chọn cấu hình bằng | Vai trò |
|---|---|---|---|---|
| `fisher_len_orth` | đã khử độ dài (như `probe_len_orth` của 5e) | cân bằng 50/50 giữa cặp "bản vá dài hơn" và "bản vá ngắn hơn" | `d` trên valid, có cân bằng | **nhánh chính, đặt trước; cổng áp vào nhánh này** |
| `fisher_std` | chuẩn hoá thường | đều nhau | `d` trên valid | tham khảo, không áp cổng |

Cố định trước khi khớp:

- Lưới: 2 kiểu gộp (`last`, `mean`) × 4 tầng (13, 19, 23, 27) × λ ∈ {0,1; 1; 10; 100; 1000}. Tổng 40 cấu hình mỗi nhánh.
- Khớp trên 4.347 cặp train. Chọn một cấu hình trên 562 cặp valid. **Đọc test đúng một lần** với cấu hình đó.
- Điểm được trừ trung vị trên valid, nên ngưỡng 0 có nghĩa.
- 148 cặp vá mới không dùng để khớp hay chọn gì.

**Đối chứng đi cùng:** `length_only`, `tfidf_word`, `zero_shot_yesno` chạy lại trong cùng lượt. `probe_std` và `probe_len_orth` lấy từ lượt B1 (`b1_probe_qwen25_7b`): cùng file đặc trưng, cùng cách chia dữ liệu, cùng hàm chấm.

### Điều biết trước khi chạy

`probe_std` của 5e (hồi quy logistic trên từng hàm) về mặt toán đã gần với mục tiêu này: với hai lớp, hồi quy logistic và hướng Fisher cho hướng gần nhau, chỉ khác cách làm trơn. Vì vậy dự đoán thật thà là `fisher_std` sẽ ra gần `probe_std` (Net@med +10,6; PatchRemoves 50,8%). Phần mới của thử nghiệm:

1. Nhánh chính kết hợp mục tiêu `d` với khử độ dài và cân bằng cặp. 5e chưa có nhánh nào như vậy (`probe_len_orth` tối ưu thứ tự trong cặp, không tối ưu `d`).
2. Chọn cấu hình bằng `d`, không bằng xếp hạng cặp.
3. Có nhật ký `d` trên train và valid cho cả 40 cấu hình, tức biết luôn trần của cách đọc tuyến tính.

## Cổng qua, luật dừng và quyết định theo từng kết cục

Chép từ bước B3 của lộ trình. Áp cho **`fisher_len_orth` trên 564 cặp test PrimeVul**. Hai ngưỡng là của mục 1 trong `DINH_HUONG.md`, giữ nguyên.

| Kết cục | Quyết định |
|---|---|
| Net@med ≥ +14 **và** PatchRemoves ≥ 58% | Qua cổng của B3. H5 được ủng hộ cho cách đọc tuyến tính. Chưa phải kết quả dương của dự án: còn ba cổng khác của mục 1 (dự án chưa thấy, ROC khử độ dài, Spearman) và số trên cặp vá mới. Báo người dùng trước khi làm gì tiếp. |
| +10 ≤ Net@med < +14 **và** PatchRemoves ≥ 58% | Không qua cổng, không chạm luật dừng. Ghi "chưa đạt". Không thêm biến thể nếu người dùng không mở. |
| Net@med < +10 **hoặc** PatchRemoves < 58% | **Luật dừng.** Đóng hẳn nhánh đầu dò, không thêm biến thể. H5 ở dạng "khử tuyến tính thì Net lên" bị bác trên đặc trưng này. |

Trên 45 cặp `e7_post`: chỉ báo Net@med kèm khoảng tin cậy, cạnh `probe_len_orth`, `probe_std` và luật độ dài trên cùng cặp. Không đặt cổng vì 45 cặp là quá ít (ở n = 45, một hiệu +11 có khoảng tin cậy chứa 0).

Báo thêm, không phải cổng: ba chỉ số còn lại của mục 1, và `d`, tương quan, `d_z` của mọi nhánh.

## Chi phí ước lượng

| Khoản | Ước lượng |
|---|---|
| Máy | CPU Colab (phiên `exp5cpu`), không dùng GPU |
| Việc nặng nhất | 16 lần phân rã ma trận 3.584 × 3.584 |
| Thời gian chạy | khoảng 10–20 phút |
| Đẩy dữ liệu lên | 881 MB đặc trưng, chia khúc 40 MB |
| CU | ≤ 0,1 CU (một lượt kiểm toán CPU ngắn trước đây tốn 0,01–0,02 CU, [SO_CU.md](../../../../docs/SO_CU.md)) |

Việc khớp chạy trên Colab chứ không trên máy cá nhân theo [AGENTS.md](../../../../AGENTS.md) mục 7.

## Kết quả chính

Chưa có.

## Kết luận

Chưa có.

## Hạn chế và điều chưa kiểm

- Chỉ thử cách đọc **tuyến tính**. Kết quả âm không nói gì về cách đọc phi tuyến hay về việc học lại đặc trưng.
- Một bộ đặc trưng (Qwen2.5-Coder-7B, cắt 2048 token, 4 tầng). Phép khớp là tất định, không có hạt giống để lặp.
- PrimeVul không tách được "đọc ra" với "nhớ ra" (dữ kiện 5); số trên cặp vá mới chỉ có 45 + 45 cặp.

## Các lần chạy

| Run | Việc | Nơi chạy | Trạng thái |
|---|---|---|---|
| `h5_fisher_qwen25_7b` | khớp hai nhánh Fisher, chấm test và 148 cặp | Colab CPU | chưa chạy |
| `h5_post148_report` | hai nhánh Fisher cạnh các nhánh B1 và luật độ dài trên 148 cặp | máy cá nhân | chưa chạy |

## Đọc thêm

- Cách chạy lại: [PIPELINE.md](PIPELINE.md).
- Bước B1 và file đặc trưng: [5h](../5h_do_tren_cap_va_moi/README.md).
- Đầu dò gốc: [5e](../5e_qwen7b_tang1_probe/README.md).
