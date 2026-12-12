# Sổ ngân sách Colab

CU (compute unit) là đơn vị tính tiền của Colab Pro. Mỗi lần dùng máy ảo xong, thêm **một dòng** vào bảng "Nhật ký" bên dưới: số dư trước, số dư sau, đọc bằng lệnh `colabctl.py usage`.

Quy tắc: việc nào tốn CU đáng kể thì ước lượng trước, ghi vào README của thử nghiệm, và hỏi người dùng trước khi chạy ([AGENTS.md](../AGENTS.md), mục 4).

## Số dư hiện tại

| Ngày đo | Số dư | Máy ảo đang chạy | Cách đo |
|---|---:|---:|---|
| 12/12/2026, 11:10 (sau khi tắt phiên `exp5llm`) | 198,94 CU | 0 | `colabctl.py usage` |

Trước đợt B1, số dư đã tăng so với dòng 5f của nhật ký (60,47 → 237,22) vì tài khoản được nạp thêm. Lượng nạp và chi phí riêng của các lượt 5f chạy `bf16` (20–22/11/2026) **không được ghi lại**, nên không tách ra được từ hai con số này.

## Giá tham khảo

| Loại máy | Giá | Nguồn |
|---|---|---|
| L4 | 1,94 CU/giờ (20/11/2026); **2,73 CU/giờ** (11/12/2026, `colabctl usage` khi chỉ có một máy L4) | [PLAN_V3_BREAKTHROUGH.md](lich_su/PLAN_V3_BREAKTHROUGH.md), mục 6.2; `colabctl usage` |
| CPU | khoảng 0,01–0,02 CU cho một lượt kiểm toán ngắn | cùng nguồn |

Giá A100 chưa được ghi trong repo; đọc bằng `colabctl.py usage` khi máy đang chạy rồi bổ sung vào đây.

## Nhật ký

Các dòng tới 21/11/2026 chép từ mục 6.2 của [PLAN_V3_BREAKTHROUGH.md](lich_su/PLAN_V3_BREAKTHROUGH.md).

| Ngày | Phiên | Việc | Máy | Số dư trước | Số dư sau | Chi phí (CU) |
|---|---|---|---|---:|---:|---:|
| 20/11/2026 | `exp5cpu` | 5d – GĐ 0 kiểm rò rỉ và chấm lại | CPU | 67,29 | 67,27 | 0,02 |
| 20/11/2026 | `exp5llm` | 5d – GĐ 1 chạy thử (sanity) | L4 | 67,27 | 66,83 | 0,44 |
| 20/11/2026 | `exp5llm` | 5d – xin máy A100 / G4 không được (lỗi 503) | – | 66,83 | 66,83 | 0,00 |
| 20/11/2026 | `exp5llm` | 5d – GĐ 1A chạy dở | L4 | 66,83 | 65,23 | 1,60 |
| 20/11/2026 | `exp5cpu` | 5e – GĐ 3.0 kiểm toán dữ liệu | CPU | 65,23 | 65,22 | 0,01 |
| 20/11/2026 | `exp5llm` | 5e – đầu dò Tầng 1 | L4 | 65,22 | 62,01 | 3,21 |
| 20–21/11/2026 | `exp5llm` | 5f – chạy thử LoRA lần 1 | L4 | 62,01 | 61,29 | 0,72 |
| 20–21/11/2026 | `exp5llm` | 5f – chạy thử LoRA lần 2 | L4 | 61,29 | 60,47 | 0,82 |
| 21–22/11/2026 | `exp5llm` | 5f – các lượt `bf16` (thử tốc độ, LoRA, head_only, định vị dòng) | chưa ghi | 60,47 | chưa ghi | chưa ghi |
| 22/11/2026 | – | đọc số dư sau khi nạp thêm | – | – | 237,22 | – |
| 22/11/2026 | `exp5llm` | 5h – bước B1: chạy thử, ModernBERT và đầu dò Qwen-7B trên 148 cặp (15:12–17:07) | L4 | 237,22 | 233,61 | 3,61 |
| 22/11/2026 | `exp5cpu` | 5i – bước B3: mở máy, đẩy dữ liệu vào (17:58–18:11). Người dùng cho dừng khi đang đẩy file đặc trưng; **chưa chạy lượt nào**, không có kết quả | CPU | 233,61 | 233,60 | 0,01 |
| 25/11/2026 | `exp5d1` | 5k – bước D1: `d1_smoke` lần 1 (07:54–08:01; phát hiện cảnh báo VRAM, sửa token-bucketing trước khi chạy lại) | L4 | 233,60 | 233,41 | 0,19 |
| 25/11/2026 | `exp5d1` | 5k – bước D1: `d1_smoke` lần 2, `d1_valid_5a` (1.124 hàm valid), và `d1_s0` (3 mức `W`, kích hoạt luật dừng `D1_VALID_STOP`, 08:05–09:26) | L4 | 233,41 | 230,42 | 2,99 |
| 11/12/2026 | `exp5cpu` | 5l – bước E0: hai lượt `e0_smoke` và `e0_tools` (15:58–16:26). Số dư 230,30 đọc lúc 16:28 đã gồm 5 phút đầu của máy L4 `exp5llm`, nên đây là cận trên | CPU | 230,42 | 230,30 | ≤ 0,12 |
| 11/12/2026 | `exp5llm` | 5m – bước E1: cài vLLM, ba lượt `e1_smoke`, `e1_main` (nhánh `direct` 586 hàm, nhánh `cot` 296 hàm), 16:23–18:41 | L4 | 230,30 | 224,38 | 5,92 |
| 11/12/2026 | `exp5llm` | 5m – bước E1 lặp lại: `e1_rep` (nhánh `cot` hạt giống 1 trên 296 hàm, rồi hạt giống 0 trên 290 hàm `ext`), 18:48–22:31 | L4 | 224,38 | 214,46 | 9,92 |
| 11–12/12/2026 | `exp5llm` | 5n – bước E3: `e3_smoke`, chạy lại riêng `cot`, `e3_main` (470 + 190 đề), 22:57–00:50 | L4 | 214,46 | 209,49 | 4,97 |
| 12/12/2026 | `exp5llm` | 5o – bước E4 thí điểm: `e4_pilot` (90 hàm), 02:02–02:51; tắt máy vì ngoại suy vượt trần | L4 | 209,49 | 207,40 | 2,09 |
| 12/12/2026 | `exp5llm` | 5o – bước E4 lượt đủ: `e4_main` (290 hàm còn lại), 07:16–09:13 | L4 | 207,40 | 202,29 | 5,11 |
| 12/12/2026 | `exp5llm` | 5p – bước E5: `e5_smoke` (60 đề) + `e5_main` (1.140 đề), 10:00–11:10; vượt trần 3 CU 0,35 CU | L4 | 202,29 | 198,94 | 3,35 |

Chi phí của các thử nghiệm trước 20/11/2026 (exp1–exp4, 5a, 5b, 5c) không có sổ; đừng suy ra từ bảng này.

## Mẫu dòng mới

```
| <ngày> | <phiên colabctl> | <mã thử nghiệm> – <việc> | <loại máy> | <số dư trước> | <số dư sau> | <chi phí> |
```

Khi nạp thêm CU, ghi một dòng riêng, để sau này vẫn cộng được tổng CU đã tiêu của từng giai đoạn:

```
| <ngày> | – | nạp thêm +<X> CU | – | <số dư trước> | <số dư sau> | – |
```
