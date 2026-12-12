# E1 (Qwen3.8-27B INT4, không huấn luyện) – lát `main148`

File sinh tự động bởi `score_post148.py`. Không sửa tay; sửa script rồi chạy lại.

- Số cặp: 148. Bootstrap 2000 lần trên cặp, hạt giống 0. Khoảng tin cậy 95%.
- Net = %cặp đúng cả hai − %cặp ngược cả hai. `@med`: ngưỡng là trung vị điểm của nhóm; `@t0`: ngưỡng 0 của mô hình.
- `chars_longer`: bản dài hơn là bản lỗi. `chars_shorter`: bản ngắn hơn là bản lỗi. Hai luật này không dùng mô hình.
- Không có gì được chọn trên các cặp này.

Nguồn điểm:

- `direct_s0`: `thu_nghiem/5m_qwen38_27b_khong_huan_luyen/results/e1_direct_s0/function_scores.jsonl`
- `cot_s0`: `thu_nghiem/5m_qwen38_27b_khong_huan_luyen/results/e1_cot_s0/function_scores.jsonl`
- `cot_s1`: `thu_nghiem/5m_qwen38_27b_khong_huan_luyen/results/e1_cot_s1/function_scores.jsonl`

## 1. Kiểm dữ liệu

| Nhóm | n | Bản vá dài hơn | Bản vá ngắn hơn | Cùng số ký tự | Hai bản giống hệt | Giống hệt nếu bỏ khoảng trắng |
|---|---:|---:|---:|---:|---:|---:|
| `e7_post` | 45 | 41 | 3 | 1 | 0 | 0 |
| `e5_post` | 45 | 39 | 5 | 1 | 0 | 0 |
| `e7_pre` | 13 | 12 | 1 | 0 | 0 | 0 |
| `e5_pre` | 45 | 37 | 6 | 2 | 0 | 0 |
| `all_post_90` | 90 | 80 | 8 | 2 | 0 | 0 |
| `all_148` | 148 | 129 | 15 | 4 | 0 | 0 |

Cặp có hai bản giống hệt thì không mô hình chỉ-nhìn-mã nào tách được; chúng vẫn được tính trong mọi bảng dưới.

## 2. Từng nhóm

### `e7_post` (n = 45)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -2.2 [-6.7; +0.0] | – | 7.8 [+1.1; +15.6] | – | 2.2% | +1.000 |
| `chars_shorter` | +2.2 [+0.0; +6.7] | – | 92.2 [+84.4; +98.9] | – | 2.2% | -1.000 |
| `direct_s0` | +6.7 [+0.0; +15.6] | +4.4 [+0.0; +11.1] | 60.0 [+46.6; +73.3] | 60.0 | 0.0% | +0.176 |
| `cot_s0` | +33.3 [+20.0; +46.7] | +28.9 [+13.3; +46.7] | 66.7 [+51.1; +80.0] | 68.9 | 0.0% | +0.162 |
| `cot_s1` | +15.6 [+0.0; +31.1] | +20.0 [+4.4; +35.6] | 60.0 [+44.4; +73.3] | 60.0 | 0.0% | +0.254 |

### `e5_post` (n = 45)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -2.2 [-6.7; +0.0] | – | 12.2 [+4.4; +22.2] | – | 2.2% | +1.000 |
| `chars_shorter` | +2.2 [+0.0; +6.7] | – | 87.8 [+77.8; +95.6] | – | 2.2% | -1.000 |
| `direct_s0` | -2.2 [-6.7; +0.0] | +6.7 [+0.0; +15.6] | 65.6 [+51.1; +78.9] | 63.3 | 2.2% | +0.088 |
| `cot_s0` | +11.1 [+0.0; +22.2] | +4.4 [+0.0; +11.1] | 60.0 [+44.4; +73.3] | 62.2 | 0.0% | +0.273 |
| `cot_s1` | -6.7 [-17.8; +4.4] | +0.0 [-8.9; +8.9] | 57.8 [+43.3; +71.1] | 55.6 | 4.4% | +0.249 |

### `e7_pre` (n = 13)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -7.7 [-23.1; +0.0] | – | 7.7 [+0.0; +23.1] | – | 0.0% | +1.000 |
| `chars_shorter` | +7.7 [+0.0; +23.1] | – | 92.3 [+76.9; +100.0] | – | 0.0% | -1.000 |
| `direct_s0` | -7.7 [-23.1; +0.0] | +0.0 [+0.0; +0.0] | 38.5 [+15.4; +61.5] | 38.5 | 0.0% | +0.294 |
| `cot_s0` | +7.7 [-15.4; +30.8] | -7.7 [-23.1; +0.0] | 53.9 [+30.8; +76.9] | 53.9 | 0.0% | +0.281 |
| `cot_s1` | +7.7 [-15.4; +30.8] | +7.7 [-15.4; +30.8] | 53.9 [+30.8; +76.9] | 53.9 | 0.0% | +0.254 |

### `e5_pre` (n = 45)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -2.2 [-6.7; +0.0] | – | 15.6 [+6.7; +25.6] | – | 4.4% | +1.000 |
| `chars_shorter` | +2.2 [+0.0; +6.7] | – | 84.4 [+74.4; +93.3] | – | 4.4% | -1.000 |
| `direct_s0` | +6.7 [-4.4; +17.8] | +0.0 [+0.0; +0.0] | 55.6 [+40.0; +68.9] | 62.2 | 0.0% | +0.173 |
| `cot_s0` | +6.7 [-8.9; +24.4] | +6.7 [-4.4; +17.8] | 50.0 [+35.6; +64.4] | 47.8 | 2.2% | +0.157 |
| `cot_s1` | +11.1 [-2.2; +24.4] | +2.2 [-6.7; +11.1] | 57.8 [+43.3; +72.2] | 57.8 | 4.4% | +0.134 |

### `all_post_90` (n = 90)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | +0.0 [+0.0; +0.0] | – | 10.0 [+4.4; +16.1] | – | 2.2% | +1.000 |
| `chars_shorter` | +0.0 [+0.0; +0.0] | – | 90.0 [+83.9; +95.6] | – | 2.2% | -1.000 |
| `direct_s0` | -2.2 [-6.7; +2.2] | +5.6 [+1.1; +11.1] | 62.8 [+52.8; +72.2] | 62.8 | 1.1% | +0.192 |
| `cot_s0` | +8.9 [+2.2; +16.7] | +16.7 [+7.8; +25.6] | 63.3 [+53.3; +73.3] | 65.6 | 0.0% | +0.278 |
| `cot_s1` | +6.7 [-1.1; +14.4] | +10.0 [+1.1; +18.9] | 58.9 [+49.4; +69.4] | 56.7 | 2.2% | +0.318 |

### `all_148` (n = 148)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -3.4 [-6.8; -0.7] | – | 11.5 [+7.1; +16.2] | – | 2.7% | +1.000 |
| `chars_shorter` | +3.4 [+0.7; +6.8] | – | 88.5 [+83.8; +92.9] | – | 2.7% | -1.000 |
| `direct_s0` | -4.0 [-7.4; -1.4] | +3.4 [+0.7; +6.8] | 58.5 [+50.3; +66.2] | 60.5 | 0.7% | +0.274 |
| `cot_s0` | +4.0 [-1.4; +10.1] | +11.5 [+5.4; +18.2] | 58.5 [+50.0; +66.9] | 59.8 | 0.7% | +0.310 |
| `cot_s1` | +1.4 [-4.0; +6.8] | +7.4 [+0.7; +14.2] | 58.1 [+50.0; +65.9] | 57.4 | 2.7% | +0.343 |

## 3. Mô hình trừ mốc độ dài, trên cùng cặp

Hiệu dương nghĩa là mô hình hơn luật độ dài. Khoảng tin cậy chứa 0 thì ghi "chưa phân biệt được".

| Nhóm | Mô hình | Trừ luật | Hiệu Net@med | Hiệu xếp hạng | Đọc (theo Net@med) |
|---|---|---|---:|---:|---|
| `e7_post` | `direct_s0` | `chars_longer` | +8.9 [+2.2; +17.8] | +52.2 [+36.7; +66.7] | hơn |
| `e7_post` | `direct_s0` | `chars_shorter` | +4.4 [-4.4; +13.3] | -32.2 [-48.9; -15.6] | chưa phân biệt được |
| `e7_post` | `cot_s0` | `chars_longer` | +35.6 [+22.2; +51.1] | +58.9 [+43.3; +73.3] | hơn |
| `e7_post` | `cot_s0` | `chars_shorter` | +31.1 [+17.8; +46.7] | -25.6 [-42.2; -10.0] | hơn |
| `e7_post` | `cot_s1` | `chars_longer` | +17.8 [+2.2; +33.3] | +52.2 [+37.8; +67.8] | hơn |
| `e7_post` | `cot_s1` | `chars_shorter` | +13.3 [-2.2; +28.9] | -32.2 [-48.9; -14.4] | chưa phân biệt được |
| `e5_post` | `direct_s0` | `chars_longer` | +0.0 [-6.7; +6.7] | +53.3 [+37.8; +67.8] | chưa phân biệt được |
| `e5_post` | `direct_s0` | `chars_shorter` | -4.4 [-11.1; +0.0] | -22.2 [-40.0; -5.6] | chưa phân biệt được |
| `e5_post` | `cot_s0` | `chars_longer` | +13.3 [+2.2; +24.4] | +47.8 [+31.1; +64.4] | hơn |
| `e5_post` | `cot_s0` | `chars_shorter` | +8.9 [-2.2; +20.0] | -27.8 [-46.7; -10.0] | chưa phân biệt được |
| `e5_post` | `cot_s1` | `chars_longer` | -4.4 [-17.8; +6.7] | +45.6 [+27.8; +63.3] | chưa phân biệt được |
| `e5_post` | `cot_s1` | `chars_shorter` | -8.9 [-22.2; +2.2] | -30.0 [-45.6; -14.4] | chưa phân biệt được |
| `e7_pre` | `direct_s0` | `chars_longer` | +0.0 [-23.1; +23.1] | +30.8 [+7.7; +53.9] | chưa phân biệt được |
| `e7_pre` | `direct_s0` | `chars_shorter` | -15.4 [-38.5; +0.0] | -53.9 [-84.6; -15.4] | chưa phân biệt được |
| `e7_pre` | `cot_s0` | `chars_longer` | +15.4 [-15.4; +46.1] | +46.1 [+23.1; +69.2] | chưa phân biệt được |
| `e7_pre` | `cot_s0` | `chars_shorter` | +0.0 [-30.8; +30.8] | -38.5 [-69.2; +0.0] | chưa phân biệt được |
| `e7_pre` | `cot_s1` | `chars_longer` | +15.4 [-15.4; +46.1] | +46.1 [+23.1; +76.9] | chưa phân biệt được |
| `e7_pre` | `cot_s1` | `chars_shorter` | +0.0 [-30.8; +30.8] | -38.5 [-69.2; -7.7] | chưa phân biệt được |
| `e5_pre` | `direct_s0` | `chars_longer` | +8.9 [-2.2; +22.2] | +40.0 [+21.1; +58.9] | chưa phân biệt được |
| `e5_pre` | `direct_s0` | `chars_shorter` | +4.4 [-6.7; +17.8] | -28.9 [-45.6; -11.1] | chưa phân biệt được |
| `e5_pre` | `cot_s0` | `chars_longer` | +8.9 [-6.7; +24.4] | +34.4 [+17.8; +50.0] | chưa phân biệt được |
| `e5_pre` | `cot_s0` | `chars_shorter` | +4.4 [-15.6; +22.2] | -34.4 [-52.2; -15.6] | chưa phân biệt được |
| `e5_pre` | `cot_s1` | `chars_longer` | +13.3 [+0.0; +26.7] | +42.2 [+25.6; +58.9] | chưa phân biệt được |
| `e5_pre` | `cot_s1` | `chars_shorter` | +8.9 [-4.4; +22.2] | -26.7 [-44.4; -7.8] | chưa phân biệt được |
| `all_post_90` | `direct_s0` | `chars_longer` | -2.2 [-6.7; +2.2] | +52.8 [+41.7; +63.9] | chưa phân biệt được |
| `all_post_90` | `direct_s0` | `chars_shorter` | -2.2 [-6.7; +2.2] | -27.2 [-38.9; -14.4] | chưa phân biệt được |
| `all_post_90` | `cot_s0` | `chars_longer` | +8.9 [+2.2; +15.6] | +53.3 [+42.2; +65.0] | hơn |
| `all_post_90` | `cot_s0` | `chars_shorter` | +8.9 [+2.2; +16.7] | -26.7 [-38.3; -15.0] | hơn |
| `all_post_90` | `cot_s1` | `chars_longer` | +6.7 [-1.1; +14.4] | +48.9 [+37.2; +61.1] | chưa phân biệt được |
| `all_post_90` | `cot_s1` | `chars_shorter` | +6.7 [-1.1; +14.4] | -31.1 [-42.2; -19.4] | chưa phân biệt được |
| `all_148` | `direct_s0` | `chars_longer` | -0.7 [-4.7; +3.4] | +47.0 [+37.8; +55.7] | chưa phân biệt được |
| `all_148` | `direct_s0` | `chars_shorter` | -7.4 [-11.5; -3.4] | -30.1 [-39.5; -20.6] | kém |
| `all_148` | `cot_s0` | `chars_longer` | +7.4 [+1.4; +13.5] | +47.0 [+38.2; +56.1] | hơn |
| `all_148` | `cot_s0` | `chars_shorter` | +0.7 [-5.4; +6.8] | -30.1 [-39.2; -20.6] | chưa phân biệt được |
| `all_148` | `cot_s1` | `chars_longer` | +4.7 [-1.4; +11.5] | +46.6 [+37.2; +55.4] | chưa phân biệt được |
| `all_148` | `cot_s1` | `chars_shorter` | -2.0 [-8.1; +4.0] | -30.4 [-40.2; -20.9] | chưa phân biệt được |

## 4. Tách theo loại bản vá

Mỗi nhóm chia hai: cặp có bản vá dài hơn bản lỗi và cặp có bản vá ngắn hơn (đếm ký tự; cặp bằng nhau không vào nhóm nào). Net@med dùng trung vị của chính nhóm con. Một mô hình chỉ dựa vào "mã thêm vào" sẽ cao ở nửa đầu và dưới 50% ở nửa sau.

Cách đọc đặt trước (lộ trình, bước B1b): ở nhóm bản vá ngắn hơn, khoảng tin cậy của xếp hạng cặp chứa 50% thì ghi "chưa phân biệt được với đoán mò".

| Nhóm | Loại bản vá | n | Nhánh | Xếp hạng cặp | Net@t0 | Net@med | Đọc (xếp hạng so với 50%) |
|---|---|---:|---|---:|---:|---:|---|
| `e7_post` | bản vá dài hơn | 41 | `chars_longer` | 0.0 [+0.0; +0.0] | – | -2.4 [-7.3; +0.0] | – |
| `e7_post` | bản vá dài hơn | 41 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +2.4 [+0.0; +7.3] | – |
| `e7_post` | bản vá dài hơn | 41 | `direct_s0` | 58.5 [+43.8; +73.2] | +4.9 [+0.0; +12.2] | +7.3 [+0.0; +17.1] | chưa phân biệt được với đoán mò |
| `e7_post` | bản vá dài hơn | 41 | `cot_s0` | 65.8 [+51.2; +80.5] | +29.3 [+12.2; +46.3] | +31.7 [+14.6; +46.3] | trên 50% |
| `e7_post` | bản vá dài hơn | 41 | `cot_s1` | 58.5 [+43.9; +73.2] | +17.1 [+0.0; +34.1] | +12.2 [-4.9; +29.3] | chưa phân biệt được với đoán mò |
| `e7_post` | bản vá ngắn hơn | 3 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +33.3 [+0.0; +100.0] | – |
| `e7_post` | bản vá ngắn hơn | 3 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | -33.3 [-100.0; +0.0] | – |
| `e7_post` | bản vá ngắn hơn | 3 | `direct_s0` | 100.0 [+100.0; +100.0] | +0.0 [+0.0; +0.0] | +33.3 [+0.0; +100.0] | trên 50% |
| `e7_post` | bản vá ngắn hơn | 3 | `cot_s0` | 66.7 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | chưa phân biệt được với đoán mò |
| `e7_post` | bản vá ngắn hơn | 3 | `cot_s1` | 66.7 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | chưa phân biệt được với đoán mò |
| `e5_post` | bản vá dài hơn | 39 | `chars_longer` | 0.0 [+0.0; +0.0] | – | -2.6 [-7.7; +0.0] | – |
| `e5_post` | bản vá dài hơn | 39 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +2.6 [+0.0; +7.7] | – |
| `e5_post` | bản vá dài hơn | 39 | `direct_s0` | 62.8 [+46.1; +78.2] | +7.7 [+0.0; +17.9] | +2.6 [-5.1; +12.8] | chưa phân biệt được với đoán mò |
| `e5_post` | bản vá dài hơn | 39 | `cot_s0` | 59.0 [+43.6; +74.4] | +5.1 [+0.0; +12.8] | +7.7 [-2.6; +20.5] | chưa phân biệt được với đoán mò |
| `e5_post` | bản vá dài hơn | 39 | `cot_s1` | 61.5 [+44.9; +76.9] | +2.6 [-5.1; +10.3] | +0.0 [-12.8; +12.8] | chưa phân biệt được với đoán mò |
| `e5_post` | bản vá ngắn hơn | 5 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +20.0 [+0.0; +60.0] | – |
| `e5_post` | bản vá ngắn hơn | 5 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | -20.0 [-60.0; +0.0] | – |
| `e5_post` | bản vá ngắn hơn | 5 | `direct_s0` | 80.0 [+40.0; +100.0] | +0.0 [+0.0; +0.0] | +20.0 [+0.0; +60.0] | chưa phân biệt được với đoán mò |
| `e5_post` | bản vá ngắn hơn | 5 | `cot_s0` | 80.0 [+40.0; +100.0] | +0.0 [+0.0; +0.0] | +20.0 [+0.0; +60.0] | chưa phân biệt được với đoán mò |
| `e5_post` | bản vá ngắn hơn | 5 | `cot_s1` | 40.0 [+0.0; +80.0] | -20.0 [-60.0; +0.0] | -20.0 [-60.0; +0.0] | chưa phân biệt được với đoán mò |
| `e7_pre` | bản vá dài hơn | 12 | `chars_longer` | 0.0 [+0.0; +0.0] | – | +0.0 [+0.0; +0.0] | – |
| `e7_pre` | bản vá dài hơn | 12 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +0.0 [+0.0; +0.0] | – |
| `e7_pre` | bản vá dài hơn | 12 | `direct_s0` | 33.3 [+8.3; +58.3] | +0.0 [+0.0; +0.0] | +0.0 [+0.0; +0.0] | chưa phân biệt được với đoán mò |
| `e7_pre` | bản vá dài hơn | 12 | `cot_s0` | 50.0 [+25.0; +75.0] | -8.3 [-25.0; +0.0] | +0.0 [-25.0; +25.0] | chưa phân biệt được với đoán mò |
| `e7_pre` | bản vá dài hơn | 12 | `cot_s1` | 50.0 [+25.0; +75.0] | +0.0 [-25.0; +25.0] | +0.0 [-25.0; +25.0] | chưa phân biệt được với đoán mò |
| `e7_pre` | bản vá ngắn hơn | 1 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +100.0 [+100.0; +100.0] | – |
| `e7_pre` | bản vá ngắn hơn | 1 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | -100.0 [-100.0; -100.0] | – |
| `e7_pre` | bản vá ngắn hơn | 1 | `direct_s0` | 100.0 [+100.0; +100.0] | +0.0 [+0.0; +0.0] | +100.0 [+100.0; +100.0] | trên 50% |
| `e7_pre` | bản vá ngắn hơn | 1 | `cot_s0` | 100.0 [+100.0; +100.0] | +0.0 [+0.0; +0.0] | +100.0 [+100.0; +100.0] | trên 50% |
| `e7_pre` | bản vá ngắn hơn | 1 | `cot_s1` | 100.0 [+100.0; +100.0] | +100.0 [+100.0; +100.0] | +100.0 [+100.0; +100.0] | trên 50% |
| `e5_pre` | bản vá dài hơn | 37 | `chars_longer` | 0.0 [+0.0; +0.0] | – | -2.7 [-8.1; +0.0] | – |
| `e5_pre` | bản vá dài hơn | 37 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +2.7 [+0.0; +8.1] | – |
| `e5_pre` | bản vá dài hơn | 37 | `direct_s0` | 59.5 [+43.2; +75.7] | +0.0 [+0.0; +0.0] | +13.5 [+0.0; +27.0] | chưa phân biệt được với đoán mò |
| `e5_pre` | bản vá dài hơn | 37 | `cot_s0` | 47.3 [+31.1; +63.5] | +10.8 [+0.0; +24.3] | +0.0 [-18.9; +18.9] | chưa phân biệt được với đoán mò |
| `e5_pre` | bản vá dài hơn | 37 | `cot_s1` | 54.0 [+39.2; +68.9] | +2.7 [-8.1; +13.6] | +13.5 [+0.0; +29.7] | chưa phân biệt được với đoán mò |
| `e5_pre` | bản vá ngắn hơn | 6 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +0.0 [+0.0; +0.0] | – |
| `e5_pre` | bản vá ngắn hơn | 6 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | +0.0 [+0.0; +0.0] | – |
| `e5_pre` | bản vá ngắn hơn | 6 | `direct_s0` | 50.0 [+16.7; +83.3] | +0.0 [+0.0; +0.0] | +0.0 [+0.0; +0.0] | chưa phân biệt được với đoán mò |
| `e5_pre` | bản vá ngắn hơn | 6 | `cot_s0` | 50.0 [+16.7; +83.3] | -16.7 [-50.0; +0.0] | +33.3 [+0.0; +66.7] | chưa phân biệt được với đoán mò |
| `e5_pre` | bản vá ngắn hơn | 6 | `cot_s1` | 66.7 [+33.3; +100.0] | +0.0 [+0.0; +0.0] | +0.0 [-50.0; +50.0] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá dài hơn | 80 | `chars_longer` | 0.0 [+0.0; +0.0] | – | +0.0 [+0.0; +0.0] | – |
| `all_post_90` | bản vá dài hơn | 80 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +0.0 [+0.0; +0.0] | – |
| `all_post_90` | bản vá dài hơn | 80 | `direct_s0` | 60.6 [+49.4; +70.6] | +6.2 [+1.2; +12.5] | -2.5 [-8.8; +3.8] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá dài hơn | 80 | `cot_s0` | 62.5 [+51.2; +72.5] | +17.5 [+8.8; +27.5] | +7.5 [+0.0; +15.0] | trên 50% |
| `all_post_90` | bản vá dài hơn | 80 | `cot_s1` | 60.0 [+49.4; +70.0] | +10.0 [+0.0; +20.0] | +5.0 [-2.5; +12.5] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá ngắn hơn | 8 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +0.0 [+0.0; +0.0] | – |
| `all_post_90` | bản vá ngắn hơn | 8 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | +0.0 [+0.0; +0.0] | – |
| `all_post_90` | bản vá ngắn hơn | 8 | `direct_s0` | 87.5 [+62.5; +100.0] | +0.0 [+0.0; +0.0] | +0.0 [+0.0; +0.0] | trên 50% |
| `all_post_90` | bản vá ngắn hơn | 8 | `cot_s0` | 75.0 [+50.0; +100.0] | +12.5 [+0.0; +37.5] | +25.0 [+0.0; +62.5] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá ngắn hơn | 8 | `cot_s1` | 50.0 [+12.5; +87.5] | +0.0 [-37.5; +37.5] | +0.0 [-37.5; +37.5] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá dài hơn | 129 | `chars_longer` | 0.0 [+0.0; +0.0] | – | -2.3 [-5.4; +0.0] | – |
| `all_148` | bản vá dài hơn | 129 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +2.3 [+0.0; +5.4] | – |
| `all_148` | bản vá dài hơn | 129 | `direct_s0` | 57.8 [+48.5; +66.7] | +3.9 [+0.8; +7.8] | -3.9 [-8.5; +0.0] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá dài hơn | 129 | `cot_s0` | 57.0 [+48.8; +65.9] | +13.2 [+6.2; +20.2] | +5.4 [-0.8; +11.6] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá dài hơn | 129 | `cot_s1` | 57.4 [+48.8; +65.5] | +7.0 [+0.0; +13.9] | +2.3 [-3.1; +8.5] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá ngắn hơn | 15 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +6.7 [+0.0; +20.0] | – |
| `all_148` | bản vá ngắn hơn | 15 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | -6.7 [-20.0; +0.0] | – |
| `all_148` | bản vá ngắn hơn | 15 | `direct_s0` | 73.3 [+53.3; +93.3] | +0.0 [+0.0; +0.0] | +6.7 [+0.0; +20.0] | trên 50% |
| `all_148` | bản vá ngắn hơn | 15 | `cot_s0` | 66.7 [+40.0; +86.7] | +0.0 [-20.0; +20.0] | +20.0 [+0.0; +40.0] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá ngắn hơn | 15 | `cot_s1` | 60.0 [+33.3; +86.7] | +6.7 [-13.3; +26.7] | -6.7 [-26.7; +13.3] | chưa phân biệt được với đoán mò |
