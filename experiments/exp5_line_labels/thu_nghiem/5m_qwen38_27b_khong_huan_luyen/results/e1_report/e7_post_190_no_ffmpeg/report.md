# E1 (Qwen3.8-27B INT4, không huấn luyện) – lát `e7_post_190_no_ffmpeg`

File sinh tự động bởi `score_post148.py`. Không sửa tay; sửa script rồi chạy lại.

- Số cặp: 121. Bootstrap 2000 lần trên cặp, hạt giống 0. Khoảng tin cậy 95%.
- Net = %cặp đúng cả hai − %cặp ngược cả hai. `@med`: ngưỡng là trung vị điểm của nhóm; `@t0`: ngưỡng 0 của mô hình.
- `chars_longer`: bản dài hơn là bản lỗi. `chars_shorter`: bản ngắn hơn là bản lỗi. Hai luật này không dùng mô hình.
- Không có gì được chọn trên các cặp này.

Nguồn điểm:

- `direct_s0`: `thu_nghiem/5m_qwen38_27b_khong_huan_luyen/results/e1_direct_s0/function_scores.jsonl`
- `cot_s0`: `thu_nghiem/5m_qwen38_27b_khong_huan_luyen/results/e1_cot_s0/function_scores.jsonl`

## 1. Kiểm dữ liệu

| Nhóm | n | Bản vá dài hơn | Bản vá ngắn hơn | Cùng số ký tự | Hai bản giống hệt | Giống hệt nếu bỏ khoảng trắng |
|---|---:|---:|---:|---:|---:|---:|
| `e7_post` | 121 | 109 | 11 | 1 | 0 | 0 |
| `e5_post` | 0 | 0 | 0 | 0 | 0 | 0 |
| `e7_pre` | 0 | 0 | 0 | 0 | 0 | 0 |
| `e5_pre` | 0 | 0 | 0 | 0 | 0 | 0 |
| `all_post_90` | 121 | 109 | 11 | 1 | 0 | 0 |
| `all_148` | 121 | 109 | 11 | 1 | 0 | 0 |

Cặp có hai bản giống hệt thì không mô hình chỉ-nhìn-mã nào tách được; chúng vẫn được tính trong mọi bảng dưới.

## 2. Từng nhóm

### `e7_post` (n = 121)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -2.5 [-5.8; +0.0] | – | 9.5 [+4.5; +14.9] | – | 0.8% | +1.000 |
| `chars_shorter` | +2.5 [+0.0; +5.8] | – | 90.5 [+85.1; +95.5] | – | 0.8% | -1.000 |
| `direct_s0` | +2.5 [-0.8; +6.6] | +5.8 [+1.6; +10.7] | 66.5 [+58.2; +74.4] | 67.4 | 2.5% | +0.191 |
| `cot_s0` | +9.1 [+0.8; +17.4] | +19.0 [+11.6; +28.1] | 61.6 [+52.9; +70.2] | 65.7 | 0.8% | +0.258 |

### `e5_post` (n = 0)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|

### `e7_pre` (n = 0)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|

### `e5_pre` (n = 0)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|

### `all_post_90` (n = 121)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -2.5 [-5.8; +0.0] | – | 9.5 [+5.0; +14.9] | – | 0.8% | +1.000 |
| `chars_shorter` | +2.5 [+0.0; +5.8] | – | 90.5 [+85.1; +95.0] | – | 0.8% | -1.000 |
| `direct_s0` | +2.5 [-0.8; +6.6] | +5.8 [+1.6; +10.7] | 66.5 [+57.9; +74.8] | 67.4 | 2.5% | +0.191 |
| `cot_s0` | +9.1 [+0.8; +17.4] | +19.0 [+10.7; +28.1] | 61.6 [+52.9; +69.8] | 65.7 | 0.8% | +0.258 |

### `all_148` (n = 121)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -2.5 [-5.8; +0.0] | – | 9.5 [+5.0; +14.9] | – | 0.8% | +1.000 |
| `chars_shorter` | +2.5 [+0.0; +5.8] | – | 90.5 [+85.1; +95.0] | – | 0.8% | -1.000 |
| `direct_s0` | +2.5 [-0.8; +6.6] | +5.8 [+1.6; +10.7] | 66.5 [+58.3; +74.4] | 67.4 | 2.5% | +0.191 |
| `cot_s0` | +9.1 [+0.8; +17.4] | +19.0 [+10.7; +28.1] | 61.6 [+52.5; +70.2] | 65.7 | 0.8% | +0.258 |

## 3. Mô hình trừ mốc độ dài, trên cùng cặp

Hiệu dương nghĩa là mô hình hơn luật độ dài. Khoảng tin cậy chứa 0 thì ghi "chưa phân biệt được".

| Nhóm | Mô hình | Trừ luật | Hiệu Net@med | Hiệu xếp hạng | Đọc (theo Net@med) |
|---|---|---|---:|---:|---|
| `e7_post` | `direct_s0` | `chars_longer` | +5.0 [+0.8; +9.1] | +57.0 [+47.9; +66.1] | hơn |
| `e7_post` | `direct_s0` | `chars_shorter` | +0.0 [-5.0; +4.1] | -24.0 [-34.7; -13.2] | chưa phân biệt được |
| `e7_post` | `cot_s0` | `chars_longer` | +11.6 [+3.3; +19.9] | +52.1 [+42.1; +62.0] | hơn |
| `e7_post` | `cot_s0` | `chars_shorter` | +6.6 [-1.6; +14.9] | -28.9 [-38.8; -19.0] | chưa phân biệt được |
| `all_post_90` | `direct_s0` | `chars_longer` | +5.0 [+0.8; +9.1] | +57.0 [+47.5; +65.7] | hơn |
| `all_post_90` | `direct_s0` | `chars_shorter` | +0.0 [-5.0; +5.0] | -24.0 [-34.3; -13.6] | chưa phân biệt được |
| `all_post_90` | `cot_s0` | `chars_longer` | +11.6 [+2.5; +19.8] | +52.1 [+41.7; +62.8] | hơn |
| `all_post_90` | `cot_s0` | `chars_shorter` | +6.6 [-1.6; +14.9] | -28.9 [-38.4; -19.0] | chưa phân biệt được |
| `all_148` | `direct_s0` | `chars_longer` | +5.0 [+0.8; +9.9] | +57.0 [+47.9; +66.1] | hơn |
| `all_148` | `direct_s0` | `chars_shorter` | +0.0 [-5.0; +5.0] | -24.0 [-34.3; -13.6] | chưa phân biệt được |
| `all_148` | `cot_s0` | `chars_longer` | +11.6 [+3.3; +20.7] | +52.1 [+41.7; +61.6] | hơn |
| `all_148` | `cot_s0` | `chars_shorter` | +6.6 [-2.5; +14.9] | -28.9 [-39.3; -19.0] | chưa phân biệt được |

## 4. Tách theo loại bản vá

Mỗi nhóm chia hai: cặp có bản vá dài hơn bản lỗi và cặp có bản vá ngắn hơn (đếm ký tự; cặp bằng nhau không vào nhóm nào). Net@med dùng trung vị của chính nhóm con. Một mô hình chỉ dựa vào "mã thêm vào" sẽ cao ở nửa đầu và dưới 50% ở nửa sau.

Cách đọc đặt trước (lộ trình, bước B1b): ở nhóm bản vá ngắn hơn, khoảng tin cậy của xếp hạng cặp chứa 50% thì ghi "chưa phân biệt được với đoán mò".

| Nhóm | Loại bản vá | n | Nhánh | Xếp hạng cặp | Net@t0 | Net@med | Đọc (xếp hạng so với 50%) |
|---|---|---:|---|---:|---:|---:|---|
| `e7_post` | bản vá dài hơn | 109 | `chars_longer` | 0.0 [+0.0; +0.0] | – | -4.6 [-9.2; -0.9] | – |
| `e7_post` | bản vá dài hơn | 109 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +4.6 [+0.9; +9.2] | – |
| `e7_post` | bản vá dài hơn | 109 | `direct_s0` | 64.7 [+56.0; +72.9] | +6.4 [+0.9; +11.9] | +0.9 [-3.7; +5.5] | trên 50% |
| `e7_post` | bản vá dài hơn | 109 | `cot_s0` | 61.0 [+52.3; +70.2] | +17.4 [+8.3; +26.6] | +6.4 [-1.8; +14.7] | trên 50% |
| `e7_post` | bản vá ngắn hơn | 11 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +27.3 [+0.0; +54.5] | – |
| `e7_post` | bản vá ngắn hơn | 11 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | -27.3 [-54.5; +0.0] | – |
| `e7_post` | bản vá ngắn hơn | 11 | `direct_s0` | 90.9 [+72.7; +100.0] | +0.0 [+0.0; +0.0] | +27.3 [+9.1; +54.5] | trên 50% |
| `e7_post` | bản vá ngắn hơn | 11 | `cot_s0` | 63.6 [+36.4; +90.9] | +36.4 [+9.1; +63.6] | +45.5 [+18.2; +72.7] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá dài hơn | 109 | `chars_longer` | 0.0 [+0.0; +0.0] | – | -4.6 [-9.2; -0.9] | – |
| `all_post_90` | bản vá dài hơn | 109 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +4.6 [+0.9; +9.2] | – |
| `all_post_90` | bản vá dài hơn | 109 | `direct_s0` | 64.7 [+56.0; +73.8] | +6.4 [+1.8; +11.9] | +0.9 [-3.7; +5.5] | trên 50% |
| `all_post_90` | bản vá dài hơn | 109 | `cot_s0` | 61.0 [+51.8; +70.6] | +17.4 [+8.3; +26.6] | +6.4 [-1.8; +14.7] | trên 50% |
| `all_post_90` | bản vá ngắn hơn | 11 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +27.3 [+0.0; +54.5] | – |
| `all_post_90` | bản vá ngắn hơn | 11 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | -27.3 [-54.5; +0.0] | – |
| `all_post_90` | bản vá ngắn hơn | 11 | `direct_s0` | 90.9 [+72.7; +100.0] | +0.0 [+0.0; +0.0] | +27.3 [+0.0; +54.5] | trên 50% |
| `all_post_90` | bản vá ngắn hơn | 11 | `cot_s0` | 63.6 [+36.4; +90.9] | +36.4 [+9.1; +63.6] | +45.5 [+18.2; +72.7] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá dài hơn | 109 | `chars_longer` | 0.0 [+0.0; +0.0] | – | -4.6 [-9.2; -0.9] | – |
| `all_148` | bản vá dài hơn | 109 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +4.6 [+0.9; +9.2] | – |
| `all_148` | bản vá dài hơn | 109 | `direct_s0` | 64.7 [+56.0; +73.8] | +6.4 [+1.8; +11.9] | +0.9 [-3.7; +5.5] | trên 50% |
| `all_148` | bản vá dài hơn | 109 | `cot_s0` | 61.0 [+51.8; +70.6] | +17.4 [+9.2; +26.6] | +6.4 [-1.8; +14.7] | trên 50% |
| `all_148` | bản vá ngắn hơn | 11 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +27.3 [+0.0; +54.5] | – |
| `all_148` | bản vá ngắn hơn | 11 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | -27.3 [-54.5; +0.0] | – |
| `all_148` | bản vá ngắn hơn | 11 | `direct_s0` | 90.9 [+72.7; +100.0] | +0.0 [+0.0; +0.0] | +27.3 [+0.0; +54.5] | trên 50% |
| `all_148` | bản vá ngắn hơn | 11 | `cot_s0` | 63.6 [+36.4; +90.9] | +36.4 [+9.1; +63.6] | +45.5 [+18.2; +72.7] | chưa phân biệt được với đoán mò |
