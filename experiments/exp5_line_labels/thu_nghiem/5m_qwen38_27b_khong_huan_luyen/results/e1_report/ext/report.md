# E1 (Qwen3.8-27B INT4, không huấn luyện) – lát `ext`

File sinh tự động bởi `score_post148.py`. Không sửa tay; sửa script rồi chạy lại.

- Số cặp: 145. Bootstrap 2000 lần trên cặp, hạt giống 0. Khoảng tin cậy 95%.
- Net = %cặp đúng cả hai − %cặp ngược cả hai. `@med`: ngưỡng là trung vị điểm của nhóm; `@t0`: ngưỡng 0 của mô hình.
- `chars_longer`: bản dài hơn là bản lỗi. `chars_shorter`: bản ngắn hơn là bản lỗi. Hai luật này không dùng mô hình.
- Không có gì được chọn trên các cặp này.

Nguồn điểm:

- `direct_s0`: `thu_nghiem/5m_qwen38_27b_khong_huan_luyen/results/e1_direct_s0/function_scores.jsonl`
- `cot_s0`: `thu_nghiem/5m_qwen38_27b_khong_huan_luyen/results/e1_cot_s0/function_scores.jsonl`

## 1. Kiểm dữ liệu

| Nhóm | n | Bản vá dài hơn | Bản vá ngắn hơn | Cùng số ký tự | Hai bản giống hệt | Giống hệt nếu bỏ khoảng trắng |
|---|---:|---:|---:|---:|---:|---:|
| `e7_post` | 145 | 123 | 17 | 5 | 0 | 0 |
| `e5_post` | 0 | 0 | 0 | 0 | 0 | 0 |
| `e7_pre` | 0 | 0 | 0 | 0 | 0 | 0 |
| `e5_pre` | 0 | 0 | 0 | 0 | 0 | 0 |
| `all_post_90` | 145 | 123 | 17 | 5 | 0 | 0 |
| `all_148` | 145 | 123 | 17 | 5 | 0 | 0 |

Cặp có hai bản giống hệt thì không mô hình chỉ-nhìn-mã nào tách được; chúng vẫn được tính trong mọi bảng dưới.

## 2. Từng nhóm

### `e7_post` (n = 145)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -2.1 [-4.8; +0.0] | – | 13.4 [+8.3; +18.6] | – | 3.5% | +1.000 |
| `chars_shorter` | +2.1 [+0.0; +4.8] | – | 86.5 [+81.4; +91.7] | – | 3.5% | -1.000 |
| `direct_s0` | +2.1 [-1.4; +5.5] | +4.8 [-0.7; +10.3] | 60.7 [+52.8; +68.3] | 66.2 | 2.8% | +0.262 |
| `cot_s0` | +2.1 [-4.8; +9.0] | +7.6 [-1.4; +15.9] | 49.3 [+41.0; +57.2] | 52.1 | 0.7% | +0.343 |

### `e5_post` (n = 0)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|

### `e7_pre` (n = 0)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|

### `e5_pre` (n = 0)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|

### `all_post_90` (n = 145)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -2.1 [-4.8; +0.0] | – | 13.4 [+8.3; +18.6] | – | 3.5% | +1.000 |
| `chars_shorter` | +2.1 [+0.0; +4.8] | – | 86.5 [+81.4; +91.7] | – | 3.5% | -1.000 |
| `direct_s0` | +2.1 [-1.4; +5.5] | +4.8 [+0.0; +9.7] | 60.7 [+53.1; +68.6] | 66.2 | 2.8% | +0.262 |
| `cot_s0` | +2.1 [-4.8; +9.0] | +7.6 [-0.7; +15.9] | 49.3 [+41.4; +57.6] | 52.1 | 0.7% | +0.343 |

### `all_148` (n = 145)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -2.1 [-4.8; +0.0] | – | 13.4 [+8.6; +19.0] | – | 3.5% | +1.000 |
| `chars_shorter` | +2.1 [+0.0; +4.8] | – | 86.5 [+81.0; +91.4] | – | 3.5% | -1.000 |
| `direct_s0` | +2.1 [-1.4; +6.2] | +4.8 [-0.7; +10.3] | 60.7 [+53.1; +68.3] | 66.2 | 2.8% | +0.262 |
| `cot_s0` | +2.1 [-4.8; +9.0] | +7.6 [-0.7; +15.9] | 49.3 [+41.0; +57.2] | 52.1 | 0.7% | +0.343 |

## 3. Mô hình trừ mốc độ dài, trên cùng cặp

Hiệu dương nghĩa là mô hình hơn luật độ dài. Khoảng tin cậy chứa 0 thì ghi "chưa phân biệt được".

| Nhóm | Mô hình | Trừ luật | Hiệu Net@med | Hiệu xếp hạng | Đọc (theo Net@med) |
|---|---|---|---:|---:|---|
| `e7_post` | `direct_s0` | `chars_longer` | +4.1 [+0.0; +8.3] | +47.2 [+39.0; +55.5] | chưa phân biệt được |
| `e7_post` | `direct_s0` | `chars_shorter` | +0.0 [-4.1; +4.1] | -25.9 [-35.9; -15.2] | chưa phân biệt được |
| `e7_post` | `cot_s0` | `chars_longer` | +4.1 [-2.8; +11.7] | +35.9 [+26.9; +45.2] | chưa phân biệt được |
| `e7_post` | `cot_s0` | `chars_shorter` | +0.0 [-7.6; +7.6] | -37.2 [-47.6; -26.6] | chưa phân biệt được |
| `all_post_90` | `direct_s0` | `chars_longer` | +4.1 [+0.0; +8.3] | +47.2 [+38.6; +56.2] | chưa phân biệt được |
| `all_post_90` | `direct_s0` | `chars_shorter` | +0.0 [-4.1; +4.1] | -25.9 [-36.2; -15.5] | chưa phân biệt được |
| `all_post_90` | `cot_s0` | `chars_longer` | +4.1 [-3.5; +12.4] | +35.9 [+26.9; +44.5] | chưa phân biệt được |
| `all_post_90` | `cot_s0` | `chars_shorter` | +0.0 [-6.9; +7.6] | -37.2 [-47.6; -26.9] | chưa phân biệt được |
| `all_148` | `direct_s0` | `chars_longer` | +4.1 [+0.0; +8.3] | +47.2 [+38.6; +55.5] | chưa phân biệt được |
| `all_148` | `direct_s0` | `chars_shorter` | +0.0 [-4.1; +4.1] | -25.9 [-36.5; -15.5] | chưa phân biệt được |
| `all_148` | `cot_s0` | `chars_longer` | +4.1 [-3.5; +11.7] | +35.9 [+26.9; +44.5] | chưa phân biệt được |
| `all_148` | `cot_s0` | `chars_shorter` | +0.0 [-6.9; +6.9] | -37.2 [-47.9; -26.2] | chưa phân biệt được |

## 4. Tách theo loại bản vá

Mỗi nhóm chia hai: cặp có bản vá dài hơn bản lỗi và cặp có bản vá ngắn hơn (đếm ký tự; cặp bằng nhau không vào nhóm nào). Net@med dùng trung vị của chính nhóm con. Một mô hình chỉ dựa vào "mã thêm vào" sẽ cao ở nửa đầu và dưới 50% ở nửa sau.

Cách đọc đặt trước (lộ trình, bước B1b): ở nhóm bản vá ngắn hơn, khoảng tin cậy của xếp hạng cặp chứa 50% thì ghi "chưa phân biệt được với đoán mò".

| Nhóm | Loại bản vá | n | Nhánh | Xếp hạng cặp | Net@t0 | Net@med | Đọc (xếp hạng so với 50%) |
|---|---|---:|---|---:|---:|---:|---|
| `e7_post` | bản vá dài hơn | 123 | `chars_longer` | 0.0 [+0.0; +0.0] | – | -2.4 [-5.7; +0.0] | – |
| `e7_post` | bản vá dài hơn | 123 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +2.4 [+0.0; +5.7] | – |
| `e7_post` | bản vá dài hơn | 123 | `direct_s0` | 57.7 [+49.2; +66.3] | +4.9 [-1.6; +10.6] | +2.4 [-1.6; +6.5] | chưa phân biệt được với đoán mò |
| `e7_post` | bản vá dài hơn | 123 | `cot_s0` | 45.9 [+37.4; +54.9] | +4.1 [-4.9; +13.0] | -2.4 [-9.8; +4.9] | chưa phân biệt được với đoán mò |
| `e7_post` | bản vá ngắn hơn | 17 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +17.6 [+0.0; +35.3] | – |
| `e7_post` | bản vá ngắn hơn | 17 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | -17.6 [-35.3; +0.0] | – |
| `e7_post` | bản vá ngắn hơn | 17 | `direct_s0` | 94.1 [+82.3; +100.0] | +5.9 [+0.0; +17.6] | +5.9 [+0.0; +17.6] | trên 50% |
| `e7_post` | bản vá ngắn hơn | 17 | `cot_s0` | 70.6 [+47.1; +88.2] | +29.4 [+11.8; +52.9] | +29.4 [+11.6; +52.9] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá dài hơn | 123 | `chars_longer` | 0.0 [+0.0; +0.0] | – | -2.4 [-5.7; +0.0] | – |
| `all_post_90` | bản vá dài hơn | 123 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +2.4 [+0.0; +5.7] | – |
| `all_post_90` | bản vá dài hơn | 123 | `direct_s0` | 57.7 [+49.2; +66.7] | +4.9 [-0.8; +10.6] | +2.4 [-1.6; +6.5] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá dài hơn | 123 | `cot_s0` | 45.9 [+37.4; +54.9] | +4.1 [-4.9; +13.0] | -2.4 [-9.8; +4.9] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá ngắn hơn | 17 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +17.6 [+0.0; +35.3] | – |
| `all_post_90` | bản vá ngắn hơn | 17 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | -17.6 [-35.3; +0.0] | – |
| `all_post_90` | bản vá ngắn hơn | 17 | `direct_s0` | 94.1 [+82.3; +100.0] | +5.9 [+0.0; +17.6] | +5.9 [+0.0; +17.6] | trên 50% |
| `all_post_90` | bản vá ngắn hơn | 17 | `cot_s0` | 70.6 [+47.1; +88.2] | +29.4 [+5.9; +52.9] | +29.4 [+11.8; +52.9] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá dài hơn | 123 | `chars_longer` | 0.0 [+0.0; +0.0] | – | -2.4 [-5.7; +0.0] | – |
| `all_148` | bản vá dài hơn | 123 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +2.4 [+0.0; +5.7] | – |
| `all_148` | bản vá dài hơn | 123 | `direct_s0` | 57.7 [+48.8; +66.3] | +4.9 [-0.8; +11.4] | +2.4 [-1.6; +6.5] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá dài hơn | 123 | `cot_s0` | 45.9 [+37.4; +54.5] | +4.1 [-4.9; +13.0] | -2.4 [-9.8; +4.9] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá ngắn hơn | 17 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +17.6 [+0.0; +35.3] | – |
| `all_148` | bản vá ngắn hơn | 17 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | -17.6 [-35.3; +0.0] | – |
| `all_148` | bản vá ngắn hơn | 17 | `direct_s0` | 94.1 [+82.3; +100.0] | +5.9 [+0.0; +17.6] | +5.9 [+0.0; +17.6] | trên 50% |
| `all_148` | bản vá ngắn hơn | 17 | `cot_s0` | 70.6 [+47.1; +88.2] | +29.4 [+11.8; +52.9] | +29.4 [+11.8; +52.9] | chưa phân biệt được với đoán mò |
