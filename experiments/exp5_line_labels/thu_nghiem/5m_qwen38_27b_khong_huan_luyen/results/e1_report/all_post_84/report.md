# E1 (Qwen3.8-27B INT4, không huấn luyện) – lát `all_post_84`

File sinh tự động bởi `score_post148.py`. Không sửa tay; sửa script rồi chạy lại.

- Số cặp: 84. Bootstrap 2000 lần trên cặp, hạt giống 0. Khoảng tin cậy 95%.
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
| `e7_post` | 39 | 35 | 3 | 1 | 0 | 0 |
| `e5_post` | 45 | 39 | 5 | 1 | 0 | 0 |
| `e7_pre` | 0 | 0 | 0 | 0 | 0 | 0 |
| `e5_pre` | 0 | 0 | 0 | 0 | 0 | 0 |
| `all_post_90` | 84 | 74 | 8 | 2 | 0 | 0 |
| `all_148` | 84 | 74 | 8 | 2 | 0 | 0 |

Cặp có hai bản giống hệt thì không mô hình chỉ-nhìn-mã nào tách được; chúng vẫn được tính trong mọi bảng dưới.

## 2. Từng nhóm

### `e7_post` (n = 39)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -2.6 [-7.7; +0.0] | – | 9.0 [+1.3; +17.9] | – | 2.6% | +1.000 |
| `chars_shorter` | +2.6 [+0.0; +7.7] | – | 91.0 [+82.0; +98.7] | – | 2.6% | -1.000 |
| `direct_s0` | +7.7 [+0.0; +15.4] | +5.1 [+0.0; +12.8] | 56.4 [+41.0; +71.8] | 59.0 | 0.0% | +0.193 |
| `cot_s0` | +33.3 [+17.9; +48.7] | +28.2 [+12.8; +43.6] | 64.1 [+48.7; +77.0] | 64.1 | 0.0% | +0.163 |
| `cot_s1` | +17.9 [+2.6; +33.4] | +20.5 [+2.6; +38.5] | 56.4 [+41.0; +71.8] | 56.4 | 0.0% | +0.301 |

### `e5_post` (n = 45)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -2.2 [-6.7; +0.0] | – | 12.2 [+3.3; +22.2] | – | 2.2% | +1.000 |
| `chars_shorter` | +2.2 [+0.0; +6.7] | – | 87.8 [+77.8; +96.7] | – | 2.2% | -1.000 |
| `direct_s0` | -2.2 [-6.7; +0.0] | +6.7 [+0.0; +13.3] | 65.6 [+52.2; +78.9] | 63.3 | 2.2% | +0.088 |
| `cot_s0` | +11.1 [+0.0; +22.2] | +4.4 [+0.0; +11.1] | 60.0 [+44.4; +73.3] | 62.2 | 0.0% | +0.273 |
| `cot_s1` | -6.7 [-17.8; +4.4] | +0.0 [-8.9; +8.9] | 57.8 [+43.3; +72.2] | 55.6 | 4.4% | +0.249 |

### `e7_pre` (n = 0)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|

### `e5_pre` (n = 0)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|

### `all_post_90` (n = 84)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | +0.0 [+0.0; +0.0] | – | 10.7 [+4.8; +17.9] | – | 2.4% | +1.000 |
| `chars_shorter` | +0.0 [+0.0; +0.0] | – | 89.3 [+82.1; +95.2] | – | 2.4% | -1.000 |
| `direct_s0` | +0.0 [-3.6; +3.6] | +6.0 [+1.2; +11.9] | 61.3 [+50.6; +72.0] | 61.3 | 1.2% | +0.196 |
| `cot_s0` | +7.1 [-1.2; +15.5] | +15.5 [+7.1; +25.0] | 61.9 [+52.4; +71.5] | 64.3 | 0.0% | +0.288 |
| `cot_s1` | +4.8 [-2.4; +13.1] | +9.5 [+0.0; +19.1] | 57.1 [+46.4; +67.3] | 56.0 | 2.4% | +0.335 |

### `all_148` (n = 84)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | +0.0 [+0.0; +0.0] | – | 10.7 [+4.8; +17.3] | – | 2.4% | +1.000 |
| `chars_shorter` | +0.0 [+0.0; +0.0] | – | 89.3 [+82.7; +95.2] | – | 2.4% | -1.000 |
| `direct_s0` | +0.0 [-3.6; +3.6] | +6.0 [+1.2; +11.9] | 61.3 [+51.2; +71.4] | 61.3 | 1.2% | +0.196 |
| `cot_s0` | +7.1 [-1.2; +16.7] | +15.5 [+7.1; +25.0] | 61.9 [+52.4; +71.4] | 64.3 | 0.0% | +0.288 |
| `cot_s1` | +4.8 [-3.6; +13.1] | +9.5 [+0.0; +19.1] | 57.1 [+47.0; +67.3] | 56.0 | 2.4% | +0.335 |

## 3. Mô hình trừ mốc độ dài, trên cùng cặp

Hiệu dương nghĩa là mô hình hơn luật độ dài. Khoảng tin cậy chứa 0 thì ghi "chưa phân biệt được".

| Nhóm | Mô hình | Trừ luật | Hiệu Net@med | Hiệu xếp hạng | Đọc (theo Net@med) |
|---|---|---|---:|---:|---|
| `e7_post` | `direct_s0` | `chars_longer` | +10.3 [+2.6; +20.5] | +47.4 [+30.8; +64.1] | hơn |
| `e7_post` | `direct_s0` | `chars_shorter` | +5.1 [-5.1; +15.4] | -34.6 [-53.9; -15.4] | chưa phân biệt được |
| `e7_post` | `cot_s0` | `chars_longer` | +35.9 [+20.5; +51.3] | +55.1 [+38.5; +71.8] | hơn |
| `e7_post` | `cot_s0` | `chars_shorter` | +30.8 [+15.4; +46.1] | -26.9 [-43.6; -10.3] | hơn |
| `e7_post` | `cot_s1` | `chars_longer` | +20.5 [+2.6; +38.5] | +47.4 [+30.8; +64.1] | hơn |
| `e7_post` | `cot_s1` | `chars_shorter` | +15.4 [-2.6; +33.3] | -34.6 [-53.9; -14.1] | chưa phân biệt được |
| `e5_post` | `direct_s0` | `chars_longer` | +0.0 [-6.7; +6.7] | +53.3 [+37.8; +68.9] | chưa phân biệt được |
| `e5_post` | `direct_s0` | `chars_shorter` | -4.4 [-11.1; +0.0] | -22.2 [-40.0; -4.4] | chưa phân biệt được |
| `e5_post` | `cot_s0` | `chars_longer` | +13.3 [+2.2; +26.7] | +47.8 [+31.1; +64.4] | hơn |
| `e5_post` | `cot_s0` | `chars_shorter` | +8.9 [-2.2; +22.2] | -27.8 [-45.6; -8.9] | chưa phân biệt được |
| `e5_post` | `cot_s1` | `chars_longer` | -4.4 [-15.6; +6.7] | +45.6 [+26.7; +63.3] | chưa phân biệt được |
| `e5_post` | `cot_s1` | `chars_shorter` | -8.9 [-22.2; +2.2] | -30.0 [-45.6; -15.6] | chưa phân biệt được |
| `all_post_90` | `direct_s0` | `chars_longer` | +0.0 [-3.6; +3.6] | +50.6 [+39.9; +61.3] | chưa phân biệt được |
| `all_post_90` | `direct_s0` | `chars_shorter` | +0.0 [-3.6; +3.6] | -28.0 [-41.1; -14.9] | chưa phân biệt được |
| `all_post_90` | `cot_s0` | `chars_longer` | +7.1 [-1.2; +15.5] | +51.2 [+39.3; +62.5] | chưa phân biệt được |
| `all_post_90` | `cot_s0` | `chars_shorter` | +7.1 [-1.2; +15.5] | -27.4 [-39.3; -14.9] | chưa phân biệt được |
| `all_post_90` | `cot_s1` | `chars_longer` | +4.8 [-2.4; +13.1] | +46.4 [+34.5; +58.3] | chưa phân biệt được |
| `all_post_90` | `cot_s1` | `chars_shorter` | +4.8 [-3.6; +11.9] | -32.1 [-44.6; -20.8] | chưa phân biệt được |
| `all_148` | `direct_s0` | `chars_longer` | +0.0 [-3.6; +3.6] | +50.6 [+39.3; +61.9] | chưa phân biệt được |
| `all_148` | `direct_s0` | `chars_shorter` | +0.0 [-3.6; +3.6] | -28.0 [-40.5; -15.5] | chưa phân biệt được |
| `all_148` | `cot_s0` | `chars_longer` | +7.1 [-1.2; +15.5] | +51.2 [+39.3; +62.5] | chưa phân biệt được |
| `all_148` | `cot_s0` | `chars_shorter` | +7.1 [-1.2; +15.5] | -27.4 [-39.3; -14.9] | chưa phân biệt được |
| `all_148` | `cot_s1` | `chars_longer` | +4.8 [-3.6; +13.1] | +46.4 [+33.9; +58.3] | chưa phân biệt được |
| `all_148` | `cot_s1` | `chars_shorter` | +4.8 [-3.6; +13.1] | -32.1 [-43.5; -20.2] | chưa phân biệt được |

## 4. Tách theo loại bản vá

Mỗi nhóm chia hai: cặp có bản vá dài hơn bản lỗi và cặp có bản vá ngắn hơn (đếm ký tự; cặp bằng nhau không vào nhóm nào). Net@med dùng trung vị của chính nhóm con. Một mô hình chỉ dựa vào "mã thêm vào" sẽ cao ở nửa đầu và dưới 50% ở nửa sau.

Cách đọc đặt trước (lộ trình, bước B1b): ở nhóm bản vá ngắn hơn, khoảng tin cậy của xếp hạng cặp chứa 50% thì ghi "chưa phân biệt được với đoán mò".

| Nhóm | Loại bản vá | n | Nhánh | Xếp hạng cặp | Net@t0 | Net@med | Đọc (xếp hạng so với 50%) |
|---|---|---:|---|---:|---:|---:|---|
| `e7_post` | bản vá dài hơn | 35 | `chars_longer` | 0.0 [+0.0; +0.0] | – | -2.9 [-8.6; +0.0] | – |
| `e7_post` | bản vá dài hơn | 35 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +2.9 [+0.0; +8.6] | – |
| `e7_post` | bản vá dài hơn | 35 | `direct_s0` | 54.3 [+37.1; +71.4] | +5.7 [+0.0; +14.3] | +8.6 [+0.0; +20.0] | chưa phân biệt được với đoán mò |
| `e7_post` | bản vá dài hơn | 35 | `cot_s0` | 62.9 [+45.7; +77.1] | +28.6 [+8.6; +48.6] | +31.4 [+14.3; +48.6] | chưa phân biệt được với đoán mò |
| `e7_post` | bản vá dài hơn | 35 | `cot_s1` | 54.3 [+37.1; +71.4] | +17.1 [-2.9; +34.3] | +14.3 [-2.9; +31.4] | chưa phân biệt được với đoán mò |
| `e7_post` | bản vá ngắn hơn | 3 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +33.3 [+0.0; +100.0] | – |
| `e7_post` | bản vá ngắn hơn | 3 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | -33.3 [-100.0; +0.0] | – |
| `e7_post` | bản vá ngắn hơn | 3 | `direct_s0` | 100.0 [+100.0; +100.0] | +0.0 [+0.0; +0.0] | +33.3 [+0.0; +100.0] | trên 50% |
| `e7_post` | bản vá ngắn hơn | 3 | `cot_s0` | 66.7 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | chưa phân biệt được với đoán mò |
| `e7_post` | bản vá ngắn hơn | 3 | `cot_s1` | 66.7 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | chưa phân biệt được với đoán mò |
| `e5_post` | bản vá dài hơn | 39 | `chars_longer` | 0.0 [+0.0; +0.0] | – | -2.6 [-7.7; +0.0] | – |
| `e5_post` | bản vá dài hơn | 39 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +2.6 [+0.0; +7.7] | – |
| `e5_post` | bản vá dài hơn | 39 | `direct_s0` | 62.8 [+47.4; +76.9] | +7.7 [+0.0; +17.9] | +2.6 [-5.1; +12.8] | chưa phân biệt được với đoán mò |
| `e5_post` | bản vá dài hơn | 39 | `cot_s0` | 59.0 [+43.6; +74.4] | +5.1 [+0.0; +12.8] | +7.7 [-2.6; +20.5] | chưa phân biệt được với đoán mò |
| `e5_post` | bản vá dài hơn | 39 | `cot_s1` | 61.5 [+46.1; +75.6] | +2.6 [-5.1; +12.8] | +0.0 [-12.8; +12.8] | chưa phân biệt được với đoán mò |
| `e5_post` | bản vá ngắn hơn | 5 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +20.0 [+0.0; +60.0] | – |
| `e5_post` | bản vá ngắn hơn | 5 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | -20.0 [-60.0; +0.0] | – |
| `e5_post` | bản vá ngắn hơn | 5 | `direct_s0` | 80.0 [+40.0; +100.0] | +0.0 [+0.0; +0.0] | +20.0 [+0.0; +60.0] | chưa phân biệt được với đoán mò |
| `e5_post` | bản vá ngắn hơn | 5 | `cot_s0` | 80.0 [+40.0; +100.0] | +0.0 [+0.0; +0.0] | +20.0 [+0.0; +60.0] | chưa phân biệt được với đoán mò |
| `e5_post` | bản vá ngắn hơn | 5 | `cot_s1` | 40.0 [+0.0; +80.0] | -20.0 [-60.0; +0.0] | -20.0 [-60.0; +0.0] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá dài hơn | 74 | `chars_longer` | 0.0 [+0.0; +0.0] | – | +0.0 [+0.0; +0.0] | – |
| `all_post_90` | bản vá dài hơn | 74 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +0.0 [+0.0; +0.0] | – |
| `all_post_90` | bản vá dài hơn | 74 | `direct_s0` | 58.8 [+47.3; +69.6] | +6.8 [+1.4; +12.2] | -2.7 [-8.1; +2.7] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá dài hơn | 74 | `cot_s0` | 60.8 [+50.0; +71.6] | +16.2 [+6.8; +27.0] | +5.4 [-2.7; +14.9] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá dài hơn | 74 | `cot_s1` | 58.1 [+47.3; +69.6] | +9.5 [+0.0; +20.3] | +5.4 [-2.7; +13.5] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá ngắn hơn | 8 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +0.0 [+0.0; +0.0] | – |
| `all_post_90` | bản vá ngắn hơn | 8 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | +0.0 [+0.0; +0.0] | – |
| `all_post_90` | bản vá ngắn hơn | 8 | `direct_s0` | 87.5 [+62.5; +100.0] | +0.0 [+0.0; +0.0] | +0.0 [+0.0; +0.0] | trên 50% |
| `all_post_90` | bản vá ngắn hơn | 8 | `cot_s0` | 75.0 [+37.5; +100.0] | +12.5 [+0.0; +37.5] | +25.0 [+0.0; +62.5] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá ngắn hơn | 8 | `cot_s1` | 50.0 [+12.5; +87.5] | +0.0 [-37.5; +37.5] | +0.0 [-37.5; +37.5] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá dài hơn | 74 | `chars_longer` | 0.0 [+0.0; +0.0] | – | +0.0 [+0.0; +0.0] | – |
| `all_148` | bản vá dài hơn | 74 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +0.0 [+0.0; +0.0] | – |
| `all_148` | bản vá dài hơn | 74 | `direct_s0` | 58.8 [+47.3; +69.6] | +6.8 [+1.4; +13.5] | -2.7 [-8.1; +2.7] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá dài hơn | 74 | `cot_s0` | 60.8 [+50.0; +71.6] | +16.2 [+6.8; +27.0] | +5.4 [-4.0; +14.9] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá dài hơn | 74 | `cot_s1` | 58.1 [+47.3; +68.2] | +9.5 [+0.0; +18.9] | +5.4 [-2.7; +13.5] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá ngắn hơn | 8 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +0.0 [+0.0; +0.0] | – |
| `all_148` | bản vá ngắn hơn | 8 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | +0.0 [+0.0; +0.0] | – |
| `all_148` | bản vá ngắn hơn | 8 | `direct_s0` | 87.5 [+62.5; +100.0] | +0.0 [+0.0; +0.0] | +0.0 [+0.0; +0.0] | trên 50% |
| `all_148` | bản vá ngắn hơn | 8 | `cot_s0` | 75.0 [+37.5; +100.0] | +12.5 [+0.0; +37.5] | +25.0 [+0.0; +62.5] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá ngắn hơn | 8 | `cot_s1` | 50.0 [+12.5; +87.5] | +0.0 [-37.5; +37.5] | +0.0 [-37.5; +37.5] | chưa phân biệt được với đoán mò |
