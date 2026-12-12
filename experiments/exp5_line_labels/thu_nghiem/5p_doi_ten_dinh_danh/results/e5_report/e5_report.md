# E5: đổi tên định danh (Qwen3.8-27B INT4, nhánh `direct` của E3)

File sinh tự động bởi `score_e5.py`. Không sửa tay.

Run `e5_direct_s0`, 190 cặp `e7_post`. Độ chính xác = % cặp mô hình chỉ đúng bản lỗi (khoảng tin cậy 95%, bootstrap trên cặp). `goc` là điểm E3 gốc (`e3_direct_s0`) trên cùng cặp. Luật độ dài: bản ngắn hơn là bản lỗi (trên mã của từng mức). Luật phép kiểm: bản có ít `if` + phép so sánh hơn là bản lỗi. Hoà tính 0,5.

## Độ chính xác theo mức

| Mức | Độ chính xác [CI] | Luật độ dài | Luật phép kiểm | Mô hình − luật độ dài [CI] | Mô hình − luật phép kiểm [CI] | Đọc | Logprob hợp lệ % | Trùng lựa chọn với luật phép kiểm % |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| `goc` | 92.9 [88.9, 96.3] | 87.9 | 74.2 | 5.0 [-0.5, 10.3] | 18.7 [13.7, 23.4] | chưa phân biệt được với luật | 100.0 | 90.6 |
| `a1_ten` | 83.4 [77.9, 88.7] | 86.8 | 74.2 | -3.4 [-10.0, 2.9] | 9.2 [3.2, 15.3] | chưa phân biệt được với luật | 100.0 | 86.8 |
| `a2_chu` | 71.1 [64.7, 77.4] | 85.8 | 74.2 | -14.7 [-22.6, -7.1] | -3.2 [-10.3, 3.7] | chưa phân biệt được với luật | 100.0 | 72.6 |
| `a3_api` | 70.5 [63.9, 76.8] | 85.8 | 74.2 | -15.3 [-23.2, -7.1] | -3.7 [-10.8, 3.7] | chưa phân biệt được với luật | 100.0 | 72.6 |

## Mức tụt giữa các mức (điểm %, ghép cặp)

| Bước | Từ → đến | Tụt [CI] | Đọc (luật đặt trước) | Đúng → sai | Sai → đúng |
|---|---|---:|---|---:|---:|
| `D1_ten` | `goc` → `a1_ten` | 9.5 [5.3, 14.2] | dựa một phần | 19 | 1 |
| `D2_chu` | `a1_ten` → `a2_chu` | 12.4 [7.6, 17.4] | dựa một phần | 23 | 2 |
| `D3_api` | `a2_chu` → `a3_api` | 0.5 [-3.4, 4.2] | không dựa vào tên | 7 | 5 |
| `goc_minus_a2` | `goc` → `a2_chu` | 21.8 [16.1, 27.9] | dựa nhiều vào tên | 41 | 1 |
| `goc_minus_a3` | `goc` → `a3_api` | 22.4 [16.6, 28.2] | dựa nhiều vào tên | 42 | 1 |

Chỉ `D1_ten`, `D2_chu`, `D3_api` có cách đọc đặt trước; hai dòng `goc_minus_*` để tham khảo.

## Nhóm con (chỉ mô tả)

| Mức | Nhóm | n | Độ chính xác [CI] | Luật độ dài | Luật phép kiểm |
|---|---|---:|---:|---:|---:|
| `goc` | `e7_post_190` | 190 | 92.9 [88.9, 96.3] | 87.9 | 74.2 |
| `goc` | `e7_post_ext145` | 145 | 94.5 [90.3, 97.9] | 86.6 | 75.5 |
| `goc` | `e7_post_main45` | 45 | 87.8 [77.8, 95.6] | 92.2 | 70.0 |
| `goc` | `fix_shorter` | 20 | 85.0 [70.0, 100.0] | 0.0 | 37.5 |
| `goc` | `checks_rule_wrong_or_tie` | 91 | 87.9 [80.2, 94.5] | 74.7 | 46.2 |
| `a1_ten` | `e7_post_190` | 190 | 83.4 [77.9, 88.4] | 86.8 | 74.2 |
| `a1_ten` | `e7_post_ext145` | 145 | 85.2 [79.0, 90.7] | 86.6 | 75.5 |
| `a1_ten` | `e7_post_main45` | 45 | 77.8 [64.4, 88.9] | 87.8 | 70.0 |
| `a1_ten` | `fix_shorter` | 20 | 80.0 [60.0, 95.0] | 12.5 | 37.5 |
| `a1_ten` | `checks_rule_wrong_or_tie` | 91 | 74.2 [64.3, 82.4] | 72.5 | 46.2 |
| `a2_chu` | `e7_post_190` | 190 | 71.1 [64.7, 77.6] | 85.8 | 74.2 |
| `a2_chu` | `e7_post_ext145` | 145 | 73.1 [66.2, 80.0] | 86.6 | 75.5 |
| `a2_chu` | `e7_post_main45` | 45 | 64.4 [51.1, 77.8] | 83.3 | 70.0 |
| `a2_chu` | `fix_shorter` | 20 | 85.0 [65.0, 100.0] | 12.5 | 37.5 |
| `a2_chu` | `checks_rule_wrong_or_tie` | 91 | 64.3 [54.4, 73.6] | 70.3 | 46.2 |
| `a3_api` | `e7_post_190` | 190 | 70.5 [64.5, 77.1] | 85.8 | 74.2 |
| `a3_api` | `e7_post_ext145` | 145 | 72.8 [65.5, 80.0] | 86.6 | 75.5 |
| `a3_api` | `e7_post_main45` | 45 | 63.3 [48.9, 76.7] | 83.3 | 70.0 |
| `a3_api` | `fix_shorter` | 20 | 80.0 [65.0, 95.0] | 12.5 | 37.5 |
| `a3_api` | `checks_rule_wrong_or_tie` | 91 | 64.8 [54.9, 74.2] | 70.3 | 46.2 |
