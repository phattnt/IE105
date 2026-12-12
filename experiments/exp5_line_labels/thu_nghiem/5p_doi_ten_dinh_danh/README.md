# 5p – Đổi tên định danh: 27B nhận ra bản vá nhờ tên gọi hay nhờ cấu trúc mã? (bước E5 của lộ trình)

> Trạng thái: **xong (12/12/2026)** · người dùng duyệt ("ok cho phép bạn thử") · Chi phí: **3,35 CU** (trần 3 CU, vượt 0,35 CU) · Kết quả: `results/`

Đây là bước **E5** trong lộ trình của [docs/DINH_HUONG.md](../../../../docs/DINH_HUONG.md) (mục 5). Nó đo bản chất tín hiệu của E3 ([5n](../5n_so_cap_canh_nhau/README.md)).

## Câu hỏi nghiên cứu

Ở E3, khi thấy cả bản lỗi lẫn bản vá, `Qwen3.8-27B` 4-bit chỉ đúng bản lỗi **92,9%** (nhánh `direct`) trên 190 cặp vá mới ([e3_report.md](../5n_so_cap_canh_nhau/results/e3_report/e3_report.md)). Mô hình làm được nhờ **tên gọi** hay nhờ **cấu trúc mã**?

- **Tên gọi:** tên biến như `len`, `buf_size`; tên hàm của dự án như `av_malloc`; chú thích như `/* check overflow */`; chuỗi báo lỗi như `"invalid size"`; tên hàm thư viện như `memcpy`.
- **Cấu trúc mã:** luồng dữ liệu, phép kiểm, phép toán, thứ tự câu lệnh.

Câu này trả lời bằng số câu hỏi của người dùng: "mô hình chỉ đang dựa vào kiến thức?". Phép thử không loại được mọi kiến thức. Nó chỉ tách phần kiến thức đi qua **tên gọi** khỏi phần đi qua **cấu trúc**.

## Cách làm

**Giữ nguyên nhánh `direct` của E3:** `RedHatAI/Qwen3.8-27B-INT4`, vLLM 0.35.0 trên L4, không suy nghĩ, nhiệt độ 0, cùng prompt "bản A hay bản B có lỗ hổng", hỏi cả hai thứ tự. Điểm cặp s = (raw[A = bản lỗi] − raw[A = bản vá]) / 2; cặp đúng khi s > 0 (hoà tính 0,5). Script chạy trên máy ảo là `run_e3_pairs.py` của 5n, không sửa.

**Tập:** 190 cặp `e7_post` (45 của bộ 148 + 145 cặp `ext`). Bỏ 45 cặp nhân Linux để tiết kiệm.

**Ba mức đổi tên, chồng lên nhau:**

| Mức | Đổi gì | Giữ gì |
|---|---|---|
| `a1_ten` | mọi tên không thuộc thư viện chuẩn: biến, tham số, trường, hàm và macro của dự án, kiểu do dự án định nghĩa, nhãn `goto`, tên của chính hàm | từ khoá C/C++, tên thư viện chuẩn C, POSIX và tên đứng sau `std::`; chú thích; chuỗi |
| `a2_chu` | như `a1_ten`, thêm: bỏ chú thích, thay mỗi chuỗi khác nhau bằng `"s<k>"` | từ khoá, tên thư viện chuẩn |
| `a3_api` | như `a2_chu`, thêm: đổi cả tên thư viện chuẩn (`memcpy`, `malloc`, `EINVAL`, `INT_MAX`, …) | chỉ từ khoá và kiểu cơ bản (`int`, `size_t`, `uint8_t`, `NULL`, …) |

- **Bảng đổi tên:** mỗi cặp một bảng chung cho hai bản. Số thứ tự xáo theo hạt giống cố định từ `pair_id`, để số không lộ bản nào thêm tên mới. Tiền tố theo vai trò cú pháp: `fn` (đứng trước `(`), `K` (toàn chữ in hoa), `T` (sau `struct`, `union`, `enum`, `class`), `v` (còn lại). Danh sách giữ nguyên nằm ở [rename_ids.py](../../rename_ids.py).
- **Kiểm bộ đổi tên trên máy, trước khi bật Colab** (lưu ở `results/e5_inputs/audit.json`): trên mọi cặp và mọi mức, (1) chuỗi loại token giữ nguyên; (2) các phép sửa giữa hai bản, so trên token, giữ nguyên; (3) không còn tên gốc nào ngoài danh sách giữ; (4) hai bản vẫn khác nhau. Cộng bộ test `test_rename_ids.py`.
- **Mốc gốc:** điểm `e3_direct_s0` của 5n trên đúng 190 cặp, không chạy lại.
- **Đối chứng cùng cặp (không cần mô hình):**
  - luật độ dài trên mã của từng mức: "bản ngắn hơn là bản lỗi";
  - luật phép kiểm: "bản có ít phép kiểm hơn là bản lỗi", đếm `if` cộng phép so sánh (`<`, `>`, `<=`, `>=`, `==`, `!=`) ngoài chú thích và chuỗi. Đổi tên không làm đổi luật này.

## Cổng qua, luật dừng và quyết định

Đây là phép đo, không có cổng qua và không đóng hay mở hướng nào. Cách đọc chốt trước khi có số:

**Câu 1 – có dựa vào tên không** (mức chính `a1_ten`). D1 = độ chính xác gốc − độ chính xác `a1_ten`, tính trên cùng 190 cặp, khoảng tin cậy 95% bootstrap ghép cặp (2.000 lần, hạt giống 0).

| Kết quả | Cách ghi |
|---|---|
| cận trên của D1 < 10 điểm | "không dựa vào tên" |
| D1 ≥ 20 điểm | "dựa nhiều vào tên" |
| còn lại | "dựa một phần" |

Cùng cách đọc cho D2 = `a1_ten` − `a2_chu` (chữ tự nhiên: chú thích, chuỗi) và D3 = `a2_chu` − `a3_api` (tên thư viện chuẩn).

**Câu 2 – có hơn luật cấu trúc đơn giản không.** Ở mỗi mức (kể cả gốc): độ chính xác của mô hình trừ luật độ dài, và trừ luật phép kiểm, trên cùng cặp. Cả hai hiệu có cận dưới > 0 thì ghi "hơn luật cấu trúc đơn giản"; không thì ghi "chưa phân biệt được với luật".

**Báo kèm (chỉ mô tả, không dùng để kết luận):** 145 cặp `ext`; 20 cặp bản vá ngắn hơn; nhóm cặp mà luật phép kiểm chọn sai hoặc hoà.

**Kết cục dẫn tới quyết định gì:**

| Kết cục | Quyết định |
|---|---|
| `a1_ten` "không dựa vào tên" và hơn luật | Mô hình nhận ra bản vá qua cấu trúc. Nút thắt của E4 là tự tìm chỗ thiếu, không phải kiến thức bề mặt. Đề xuất (chưa chạy): đổi tên trên E4 (một hàm). |
| `a1_ten` "dựa nhiều vào tên" | Khả năng nhận ra bản vá chủ yếu là khớp tên gọi. Tự suy luận trên mô hình 15–20 GB khó thành; đề xuất ưu tiên hướng có kiểm chứng bằng chạy mã. |
| `a1_ten` giữ được nhưng không hơn luật phép kiểm | Ghi "chưa phân biệt được với luật nhiều phép kiểm hơn là bản vá": mô hình có thể chỉ đếm phép kiểm. |
| `a3_api` tụt mạnh so với `a2_chu` | Mô hình cần biết nghĩa của hàm thư viện (ví dụ `memcpy` chép bộ nhớ). Đây là kiến thức chung về lỗ hổng, được phép. |

**Cổng kỹ thuật (chạy thử 10 cặp = 60 đề):** logprob hợp lệ (P(A) + P(B) ≥ 0,5) ở ≥ 90% đề; ngoại suy tổng ≤ 3 CU. Vượt 3 CU thì bỏ `a3_api` (thứ tự ưu tiên `a1_ten`, `a2_chu`, `a3_api`).

## Kiểm trước khi chạy thật

- **Bộ đổi tên** ([audit.json](results/e5_inputs/audit.json)): cả 190 cặp qua mọi phép kiểm ở cả ba mức, không lỗi nào. Ở `a1_ten`, trung vị 38,5 trên 43,5 tên mỗi cặp bị đổi (92,6% số tên); 7,4% còn lại là tên thư viện chuẩn. Mã sau đổi tên ngắn hơn: tỉ lệ ký tự trung vị 0,741 (`a1_ten`), 0,601 (`a2_chu`), 0,594 (`a3_api`). Chiều của luật độ dài giữ nguyên ở 179/190 cặp (`a1_ten`) và 177/190 (`a2_chu`, `a3_api`), nên luật độ dài được tính lại trên mã của từng mức. Số phép kiểm (`if` + phép so sánh) không đổi ở 190/190 cặp.
- **Chạy thử 10 cặp, 60 đề** ([run_meta.json](results/e5_smoke_direct_s0/run_meta.json)): logprob hợp lệ 100%, 1,13 giây mỗi đề. Ngoại suy lượt chính theo số ký tự của đề và tốc độ `direct` của E3: khoảng 32 phút, khoảng 1,5 CU; cộng phần đã tiêu khoảng 2,5 CU, dưới trần 3 CU → chạy đủ ba mức.
- **Ghi chú trước khi có số của E5:** ở mức `goc` (điểm E3 đã có), mô hình đạt 92,9% so với luật độ dài 87,9%. Trong lúc chạy thử script chấm trên dữ liệu giả, dòng `goc` (là số thật của E3) cho hiệu +5,0 [−0,3; +9,7]: trên 190 cặp, nhánh `direct` của E3 **chưa phân biệt được với luật độ dài**. Bằng chứng nó không chỉ đếm độ dài là nhóm 20 cặp bản vá ngắn hơn (85,0% so với 0%). Số chính thức trong [e5_report.md](results/e5_report/e5_report.md) là +5,0 [−0,5; +10,3] (2.000 lần bootstrap; lúc chạy thử script là 300 lần).

## Chi phí (ước lượng)

- 3 mức × 190 cặp × 2 thứ tự = 1.140 đề. Nhánh `direct` của E3 chạy 2,44 giây mỗi đề ([run_meta.json](../5n_so_cap_canh_nhau/results/e3_direct_s0/run_meta.json)), tức khoảng 46 phút, khoảng 2,1 CU ở 2,73 CU/giờ.
- Nạp máy, tải mô hình, chạy thử: khoảng 0,5 CU.
- Tổng khoảng 2,6 CU, **trần 3 CU**. Chấm điểm trên máy cá nhân: 0 CU.

**Thực tế:** 3,35 CU (số dư 202,29 → 198,94, `colabctl.py usage`), vượt trần 0,35 CU. Lượt chính chạy 2,6–2,9 giây mỗi đề chứ không khoảng 1,7 như ngoại suy theo số ký tự lúc chạy thử. Khi thấy chậm, tác tử báo người dùng giữa chừng và để chạy hết vì mức `a3_api` chạy cuối và phần vượt nhỏ.

## Kết quả chính

Nguồn: [e5_report.md](results/e5_report/e5_report.md) (190 cặp `e7_post`, nhánh `direct`, một lượt).

| Mức | Bỏ gì so với mã gốc | Độ chính xác [CI] | Luật độ dài | Luật phép kiểm | Mô hình − luật độ dài [CI] | Mô hình − luật phép kiểm [CI] |
|---|---|---:|---:|---:|---:|---:|
| `goc` (E3) | – | **92,9** [88,9; 96,3] | 87,9 | 74,2 | +5,0 [−0,5; +10,3] | +18,7 [+13,7; +23,4] |
| `a1_ten` | tên do dự án đặt | **83,4** [77,9; 88,7] | 86,8 | 74,2 | −3,4 [−10,0; +2,9] | +9,2 [+3,2; +15,3] |
| `a2_chu` | + chú thích, chuỗi | **71,1** [64,7; 77,4] | 85,8 | 74,2 | −14,7 [−22,6; −7,1] | −3,2 [−10,3; +3,7] |
| `a3_api` | + tên thư viện chuẩn | **70,5** [63,9; 76,8] | 85,8 | 74,2 | −15,3 [−23,2; −7,1] | −3,7 [−10,8; +3,7] |

| Bước (ghép cặp) | Tụt [CI] | Đọc theo luật đặt trước | Đúng → sai | Sai → đúng |
|---|---:|---|---:|---:|
| D1: `goc` → `a1_ten` | 9,5 [5,3; 14,2] | dựa một phần | 19 | 1 |
| D2: `a1_ten` → `a2_chu` | 12,4 [7,6; 17,4] | dựa một phần | 23 | 2 |
| D3: `a2_chu` → `a3_api` | 0,5 [−3,4; 4,2] | không dựa vào tên | 7 | 5 |
| `goc` → `a2_chu` (tham khảo, không có cách đọc đặt trước) | 21,8 [16,1; 27,9] | – | 41 | 1 |

- Logprob hợp lệ 100% ở mọi mức. Lựa chọn của mô hình trùng với luật phép kiểm ở 90,6% cặp (`goc`), 86,8% (`a1_ten`), 72,6% (`a2_chu`, `a3_api`).
- Nhóm con, chỉ mô tả: 20 cặp bản vá ngắn hơn giữ 85,0 / 80,0 / 85,0 / 80,0% qua bốn mức (luật độ dài 0–12,5%). 91 cặp mà luật phép kiểm chọn sai hoặc hoà: 87,9 → 74,2 → 64,3 → 64,8%. 145 cặp `ext`: 94,5 → 85,2 → 73,1 → 72,8%.

## Kết luận

- **Khoảng một nửa khả năng nhận ra bản vá của 27B đi qua chữ.** Phần hơn ngẫu nhiên giảm từ 42,9 điểm (92,9%) xuống 21,1 điểm (71,1%) khi bỏ tên do dự án đặt, chú thích và chuỗi. Mỗi bước đều là "dựa một phần" theo luật đặt trước: tên gọi 9,5 điểm, chú thích và chuỗi thêm 12,4 điểm. Mức tụt gần như một chiều: 41 cặp đúng thành sai, 1 cặp sai thành đúng.
- **Hiểu biết về hàm thư viện chuẩn không đo được tác dụng.** Đổi `memcpy`, `malloc`, `EINVAL`, `INT_MAX`… thành tên vô nghĩa không làm tụt thêm (0,5 [−3,4; 4,2]).
- **Khi chỉ còn cấu trúc, mô hình ngang một luật đếm.** 71% vẫn hơn ngẫu nhiên, nhưng thua luật độ dài 14,7 điểm và chưa phân biệt được với luật "bản có ít phép kiểm hơn là bản lỗi" (−3,2 [−10,3; +3,7]). Theo bảng quyết định: "chưa phân biệt được với luật nhiều phép kiểm hơn là bản vá".
- **Ngay mức gốc cũng chưa tách được khỏi luật độ dài** trên 190 cặp (+5,0 [−0,5; +10,3]). Dấu hiệu mô hình không chỉ đếm độ dài vẫn chỉ có nhóm 20 cặp bản vá ngắn hơn, quá nhỏ để kết luận.
- **Trả lời câu hỏi "mô hình chỉ đang dựa vào kiến thức?":** phần lớn kiến thức mà 27B dùng để nhận ra bản vá là kiến thức qua **chữ** (tên biến, tên hàm, chú thích, chuỗi báo lỗi), không phải suy luận trên luồng dữ liệu. Bỏ chữ đi, phần còn lại ở mức một luật đếm phép kiểm.
- **Quyết định:** đây là phép đo, không đóng hay mở hướng nào. Kết cục nằm giữa hai dòng đầu của bảng quyết định ("dựa một phần" ở cả D1 và D2) và khớp dòng thứ ba ở `a2_chu`, `a3_api`. Hệ quả cho lộ trình, ghi là **đề xuất, chưa chạy**: (1) tín hiệu +11,7 của E4 có thể cũng đi qua chữ, nên đổi tên trên E4 là phép kiểm rẻ tiếp theo trước khi phát triển H11; (2) hướng "mô hình tự suy luận" trên máy 15–20 GB thiếu năng lực suy luận cấu trúc; nếu đi tiếp nên kèm kiểm chứng bằng chạy mã.

## Hạn chế và điều chưa kiểm

- Đổi tên không xoá mọi kiến thức: vẫn giữ từ khoá, kiểu, phép toán, hằng số (ví dụ `4096`) và cấu trúc câu lệnh.
- Chỉ đo khả năng **nhận ra bản vá khi thấy hai bản** (E3), không đo phát hiện trên một hàm (E4).
- Chỉ nhánh `direct`, một lượt, nhiệt độ 0; không chạy nhánh có suy nghĩ.
- C++: tên phương thức thư viện chuẩn gọi qua dấu chấm (ví dụ `.size()`) bị đổi ở `a1_ten`; chỉ tên đứng sau `std::` được giữ. 21/190 cặp là C++.
- **Mã đổi tên kém tự nhiên.** Phần tụt có thể một phần do mã lạ mắt (mô hình ít gặp `v12->v10`) chứ không do mất nghĩa; phép thử này chưa tách được hai thứ đó. Bằng chứng ngược còn yếu: `a3_api` đổi thêm tên thư viện mà không tụt thêm, nhưng chỉ thêm khoảng 4% số tên.
- `a2_chu` bỏ chú thích và chuỗi cùng lúc, nên chưa biết phần nào của 12,4 điểm thuộc về chú thích. Chú thích khác nhau giữa hai bản ở 55/190 cặp (bản vá thêm hoặc sửa chú thích).
- Một lượt, một hạt giống; nhánh `direct` gần như tất định nên chưa chạy lặp.

## Các lần chạy

| Run | Nội dung |
|---|---|
| `e5_inputs` | chỉ số đề (không có mã) và kết quả kiểm bộ đổi tên |
| `e5_smoke_direct_s0` | chạy thử 10 cặp, 60 đề (cổng kỹ thuật) |
| `e5_direct_s0` | điểm ba mức đổi tên |
| `e5_report` | báo cáo so với mốc gốc và đối chứng |

## Đọc thêm

- [5n README](../5n_so_cap_canh_nhau/README.md): thiết kế và kết quả E3.
- [5o README](../5o_sua_thu_roi_so/README.md): E4, nơi tín hiệu một hàm đến từ quyết định sửa.
