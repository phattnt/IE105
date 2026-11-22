# Sổ ngân sách Colab

CU (compute unit) là đơn vị tính tiền của Colab Pro. Mỗi lần dùng máy ảo xong, thêm **một dòng** vào bảng "Nhật ký" bên dưới: số dư trước, số dư sau, đọc bằng lệnh `colabctl.py usage`.

Quy tắc: việc nào tốn CU đáng kể thì ước lượng trước, ghi vào README của thử nghiệm, và hỏi người dùng trước khi chạy ([AGENTS.md](../AGENTS.md), mục 4).

## Số dư hiện tại

| Ngày đo | Số dư | Máy ảo đang chạy | Cách đo |
|---|---:|---:|---|
| 22/11/2026 | 237,22 CU | 0 | `colabctl.py usage` |

Số dư đã tăng so với dòng cuối của nhật ký (60,47) vì tài khoản được nạp thêm. Lượng nạp và chi phí riêng của các lượt 5f chạy `bf16` (20–22/11/2026) **không được ghi lại**, nên không tách ra được từ hai con số này.

## Giá tham khảo

| Loại máy | Giá | Nguồn |
|---|---|---|
| L4 | 1,94 CU/giờ | [PLAN_V3_BREAKTHROUGH.md](lich_su/PLAN_V3_BREAKTHROUGH.md), mục 6.2 |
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

Chi phí của các thử nghiệm trước 20/11/2026 (exp1–exp4, 5a, 5b, 5c) không có sổ; đừng suy ra từ bảng này.

## Mẫu dòng mới

```
| <ngày> | <phiên colabctl> | <mã thử nghiệm> – <việc> | <loại máy> | <số dư trước> | <số dư sau> | <chi phí> |
```

Khi nạp thêm CU, ghi một dòng riêng, để sau này vẫn cộng được tổng CU đã tiêu của từng giai đoạn:

```
| <ngày> | – | nạp thêm +<X> CU | – | <số dư trước> | <số dư sau> | – |
```
