# 5o – Sửa thử rồi so: mô hình tự viết bản sửa của một hàm rồi tự so (bước E4 của lộ trình)

> Trạng thái: **xong (12/12/2026) – vùng giữa: tín hiệu thật trên cặp mới (+11,7), dưới cổng +14** – tác tử quyết chạy theo ủy quyền 11/12/2026, sau khi E3 qua cổng · Trần chi phí: **6 CU** (L4) · Kết quả: `results/`

Đây là bước **E4** trong lộ trình của [docs/DINH_HUONG.md](../../../../docs/DINH_HUONG.md), phép thử phân xử giả thuyết **H10**. Bước trước [5n](../5n_so_cap_canh_nhau/README.md) cho thấy: thấy cả hai bản thì mô hình chỉ đúng bản lỗi 93–96%, nhưng chấm một hàm riêng thì gần như đoán mò ([5m](../5m_qwen38_27b_khong_huan_luyen/README.md)).

## Câu hỏi nghiên cứu

Chỉ thấy **một** hàm (đúng điều kiện dùng thật), nếu `Qwen3.8-27B` 4-bit tự viết bản đã sửa rồi so hàm gốc với bản sửa bằng bộ so sánh của E3, thì điểm hàm có tách được bản lỗi với bản vá trên cặp vá mới không?

## Cách làm

Chốt trước khi có điểm nào. Thí điểm chỉ dùng để kiểm kỹ thuật; tác tử không xem Net của thí điểm.

**Dữ liệu:** 190 cặp `e7_post` (45 của bộ 148 + 145 cặp `ext` của 5m) = 380 hàm. Thí điểm: 45 cặp của bộ 148 (90 hàm), kết quả giữ lại làm một phần của lượt đủ (không chạy lại).

**Bước 1 – sửa thử** (không suy nghĩ, nhiệt độ 0, tối đa số token của hàm + 512):

```
Here is a C/C++ function. You only see this function, not the rest of its project.

```<c|cpp>
<thân hàm>
```

If this function contains a security vulnerability, rewrite it with the smallest change that fixes the vulnerability.
If it contains no security vulnerability, return it exactly unchanged. Reply with only the complete function in one code block.
```

Lấy khối mã cuối cùng trong câu trả lời làm bản sửa `g(f)`.

**Bước 2 – so** (đề của E3, nhánh `direct`, hai thứ tự): A/B = hàm gốc và bản sửa. Điểm hàm `s(f) = (điểm thô khi A = f − điểm thô khi A = g(f)) / 2`, tức mức mô hình cho rằng **hàm gốc** là bản có lỗ hổng. Nếu `g(f)` giống hệt `f` khi bỏ khoảng trắng, hoặc không trích được mã, thì `s(f) = −100` (mô hình coi là không có gì để sửa).

Hai bản của một cặp được chấm **riêng rẽ**, không bao giờ cùng một đề. Net@med và các bảng chấm như E1 (`score_post148`).

**Báo kèm (mô tả, không phải cổng):** tỉ lệ hàm bị sửa ở bản lỗi và ở bản vá (bản vá bị sửa = rủi ro báo nhầm); với bản lỗi, tỉ lệ bản sửa chạm vùng diff thật (±2 dòng); tỉ lệ không trích được mã.

## Cổng qua, luật dừng và quyết định

Chép từ bước E4 ở [DINH_HUONG.md](../../../../docs/DINH_HUONG.md) mục 5.

| Kết cục trên 190 cặp `e7_post` | Quyết định |
|---|---|
| Net@med **≥ +14**, cận dưới khoảng tin cậy **> 0**, hơn luật độ dài **và** hơn E1 `cot` (+6,3 trên cùng 190 cặp) với cận dưới khoảng tin cậy của hiệu > 0 | **Qua.** Lần đầu dự án có cách phán mức hàm vừa máy 15–20 GB vượt cổng trên dữ liệu mới. Bước sau (đề xuất): lặp lại hạt giống/biến thể đề, đo trên PrimeVul và `e5_post`. |
| Net@med **< +10** | **Luật dừng.** Đóng H10; ghi kèm tỉ lệ bản vá bị "sửa" để biết hỏng ở bước sửa hay bước so. |
| Còn lại | Báo người dùng kèm số. |

**Cổng kỹ thuật ở thí điểm:** trích được mã ở ≥ 95% hàm; `P(A) + P(B) ≥ 0,5` ở ≥ 90% đề so sánh; ngoại suy chi phí cả lượt ≤ 6 CU (nếu vượt: dừng, báo người dùng).

## Thí điểm (12/12/2026, 45 cặp `e7_post` của bộ 148 = 90 hàm)

Chỉ xem chỉ số kỹ thuật; Net của thí điểm chưa tính ([run_meta.json](results/e4_repair_s0/run_meta.json)).

| Cổng kỹ thuật | Kết quả |
|---|---|
| Trích được mã sửa | 100% (90/90); không hàm nào hết token |
| `P(A) + P(B) ≥ 0,5` ở đề so sánh | 100% |
| Ngoại suy chi phí | 1,53 CU/100 hàm (khoảng 21 giây mỗi hàm). 290 hàm còn lại khoảng 4,5 CU, cộng mở máy lại khoảng 0,5 CU → **E4 tổng khoảng 7,1 CU, vượt trần 6 CU** |

Theo luật đã ghi (ngoại suy vượt trần thì dừng, báo người dùng): đã tắt máy sau thí điểm (thí điểm tốn 2,09 CU) và chờ người dùng quyết có chạy nốt không. Kết quả thí điểm được giữ; lượt đủ sẽ chạy tiếp từ hàm thứ 91.

Mô tả hành vi bước sửa trong thí điểm (báo kèm, không phải cổng): mô hình sửa 26/45 bản lỗi và 10/45 bản vá.

## Lượt đủ (người dùng duyệt 12/12/2026: "vậy thử kỹ đi")

Chạy nốt 290 hàm của 145 cặp `ext`, tiếp nối thí điểm (90 hàm đã có được giữ nguyên, không chạy lại).

**Điều kiện thêm, ghi trước khi chạy:** vì Net của 45 cặp thí điểm đã được xem, và chính 45 cặp này từng cho E1 kết quả "may", kết luận dương cần **cả hai**:
1. cổng gốc trên 190 cặp (không đổi);
2. riêng **145 cặp `ext`**: Net@med ≥ +14, cận dưới khoảng tin cậy > 0, và hơn E1 `cot` trên cùng 145 cặp (+2,1) với cận dưới khoảng tin cậy của hiệu > 0.

Nếu 145 cặp `ext` có Net@med < +10 thì đóng H10, bất kể tổng 190 cặp.

## Chi phí (ước lượng)

| Việc | Ước lượng |
|---|---:|
| Mở L4, cài vLLM, tải mô hình | 0,3–0,6 CU |
| Bước 1, 380 hàm (mỗi hàm sinh lại khoảng 1.000 token) | 2,5–3,5 CU |
| Bước 2, 760 đề so sánh | khoảng 1,4 CU |
| **Tổng** | **4–5,5 CU, trần 6 CU** |

Đã tiêu trong đợt tự quyết: 20,93 CU; trần đợt 30 CU.

## Kết quả chính

**Kết cục theo luật đặt trước: vùng giữa ("báo người dùng").** Cổng 190 cặp qua, nhưng điều kiện riêng của 145 cặp `ext` (phép thử sạch) dừng ở +11,7, dưới +14 ([e4_summary.json](results/e4_report/e4_summary.json)).

| Bộ cặp `e7_post` | E4 Net@med [CI 95%] | `chars_shorter` | E1 `cot` cùng cặp | E4 − E1 `cot` [CI] |
|---|---:|---:|---:|---:|
| **145 cặp `ext`** (chưa từng xem trước) | **+11,7** [+4,8; +18,6] | +2,1 | +2,1 | +9,7 [+0,7; +18,6] |
| 45 cặp thí điểm | +35,6 [+17,8; +51,1] | +2,2 | +33,3 | +2,2 [−15,6; +22,2] |
| 190 cặp gộp | **+17,4** [+11,1; +24,2] | +2,1 | +6,3 | +11,1 [+3,2; +19,0] |

Nguồn từng lát: [e7_post_ext145.md](results/e4_report/e7_post_ext145.md), [e7_post_main45.md](results/e4_report/e7_post_main45.md), [e7_post_190.md](results/e4_report/e7_post_190.md).

- Hơn cả hai luật độ dài trên 190 cặp (`chars_shorter` +15,3 [+8,4; +22,1], `chars_longer` +19,5 [+12,6; +26,3]).
- **Bước sửa trên 190 cặp:** sửa **41,6%** bản lỗi và **24,2%** bản vá; 62,0% chỗ sửa ở bản lỗi chạm vùng diff thật. 54,2% hàm hoà điểm vì được giữ nguyên.
- Công thức Net ≈ p_lỗi·(1 − p_vá) − (1 − p_lỗi)·p_vá với p = tỉ lệ bị sửa cho 0,416·0,758 − 0,584·0,242 ≈ +17,4, khớp số đo: Net gần như do hai tỉ lệ sửa quyết định.
- 20 cặp bản vá ngắn hơn: +20,0 [−5,0; +45,0], chưa phân biệt được.

### Kiểm thêm sau lượt đủ (12/12/2026, 0 CU, không phải cổng)

Hai điểm còn ngờ, tính bằng `score_e4.py` trên kết quả đã có ([e4_summary.json](results/e4_report/e4_summary.json), mục `slice_net_med` và `repair_behaviour`):

| Phép kiểm | Kết quả |
|---|---|
| Bỏ 65 cặp FFmpeg khỏi 145 cặp `ext` (còn 80 cặp) | E4 **+15,0** [+5,0; +26,3]; E1 `cot` cùng cặp +10,0 |
| Bỏ FFmpeg khỏi 190 cặp (còn 121 cặp) | E4 +21,5 [+12,4; +31,4]; E1 `cot` +9,1 |
| Chỉ dùng "mô hình có sửa hàm hay không" (điểm 1/0, bỏ bước so) | **trùng khít E4 ở mọi lát** (+11,7 trên `ext`, +17,4 trên 190 cặp) |
| Bộ so sánh nói hàm gốc là bản lỗi (khi hàm bị sửa) | 97,5% với bản lỗi, 97,8% với bản vá |
| 38 cặp mà cả hai bản đều bị sửa: bộ so sánh xếp bản lỗi cao hơn | 52,6% (ngang đoán mò) |

- **FFmpeg không phải nguồn của tín hiệu:** bỏ FFmpeg thì tín hiệu còn cao hơn.
- **Bước "so" không đóng góp vào Net@med:** bộ so sánh gần như luôn cho rằng bản do mô hình sửa an toàn hơn, dù hàm gốc là bản lỗi hay bản vá. Khả năng 95,8% ở E3 (so với **bản vá thật**) không chuyển sang việc so với **bản do chính mô hình viết**. Toàn bộ tín hiệu của E4 đến từ **quyết định sửa hay giữ nguyên** của mô hình.

## Kết luận

- **Chốt 12/12/2026:** người dùng quyết dừng hướng 27B. Không chạy đổi tên trên E4, không phát triển hai đòn bẩy dưới đây; chúng chỉ còn là ghi chú cho người làm sau. Lý do thêm: ở bước E5 ([5p](../5p_doi_ten_dinh_danh/README.md)), khả năng so hai bản của chính mô hình này đi qua chữ khoảng một nửa.

- **Cơ chế thật khác giả thuyết:** tín hiệu không đến từ "so" mà từ việc mô hình **chọn sửa hay không**. Yêu cầu "hãy sửa lỗ hổng nếu có" cho tín hiệu tốt hơn hẳn câu hỏi "có lỗ hổng không" trên cùng mô hình, cùng cặp (+11,7 so với +2,1).
- **Lần đầu dự án có cách phán một hàm rời, chạy trên máy 15–20 GB, giữ được tín hiệu trên cặp vá mới:** +11,7 trên 145 cặp chưa từng xem, khoảng tin cậy trên 0, hơn E1 `cot` (+2,1) và luật độ dài trên cùng cặp. Mọi mô hình trước trên cặp mới chỉ −2 đến +7.
- **Chưa đạt cổng +14** trên phép thử sạch, nên theo luật: báo người dùng, không ghi là qua.
- Thí điểm 45 cặp (+35,6) cao hơn nhiều so với 145 cặp mới: lại thêm một lần 45 cặp này cho số lạc quan.
- Nút thắt còn lại đo được: mô hình sửa nhầm 24,2% bản đã vá và chỉ sửa 41,6% bản lỗi. Theo công thức trên, giảm sửa nhầm xuống 10% (giữ 41,6%) cho khoảng +32; tăng sửa bản lỗi lên 60% (giữ 24,2%) cho khoảng +36. Đây là hai đòn bẩy cho vòng phát triển sau (đề xuất, chưa chạy). Vì bước so không đóng góp, vòng sau có thể bỏ nó và chỉ yêu cầu mô hình trả lời bằng bản vá ngắn hoặc "không cần sửa", rẻ hơn nhiều so với viết lại cả hàm.

## Hạn chế và điều chưa kiểm

- Một đề sửa, một lần lấy mẫu (nhiệt độ 0), một bộ so sánh.
- Bộ so sánh là chính mô hình đã sửa; nó có thể ưu ái bản do chính nó viết.

## Các lần chạy

| Run | Là gì | Trạng thái |
|---|---|---|
| `e4_inputs` | danh sách 380 hàm | xong |
| `e4_repair_s0` | bản sửa, đề so sánh, điểm của 380 hàm (thí điểm 90 + lượt đủ 290, L4) | xong |
| `e4_pilot_report` | khảo sát trên 45 cặp thí điểm (không phải cổng) | xong |
| `e4_report` | chấm 190 cặp, kiểm cổng (gồm điều kiện riêng 145 cặp) | xong (`MIDDLE`) |

## Đọc thêm

- [PIPELINE.md](PIPELINE.md) · bước trước: [5n](../5n_so_cap_canh_nhau/README.md) · lộ trình: [docs/DINH_HUONG.md](../../../../docs/DINH_HUONG.md)
