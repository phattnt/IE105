# E4 (sửa thử rồi so) – lát `e7_post_main45`

File sinh tự động bởi `score_post148.py`. Không sửa tay; sửa script rồi chạy lại.

- Số cặp: 45. Bootstrap 2000 lần trên cặp, hạt giống 0. Khoảng tin cậy 95%.
- Net = %cặp đúng cả hai − %cặp ngược cả hai. `@med`: ngưỡng là trung vị điểm của nhóm; `@t0`: ngưỡng 0 của mô hình.
- `chars_longer`: bản dài hơn là bản lỗi. `chars_shorter`: bản ngắn hơn là bản lỗi. Hai luật này không dùng mô hình.
- Không có gì được chọn trên các cặp này.

Nguồn điểm:

- `e4_repair_compare`: `results/e4_repair_s0/scores.jsonl`
- `e1_cot_s0`: `5m results/e1_cot_s0/function_scores.jsonl`

## 1. Kiểm dữ liệu

| Nhóm | n | Bản vá dài hơn | Bản vá ngắn hơn | Cùng số ký tự | Hai bản giống hệt | Giống hệt nếu bỏ khoảng trắng |
|---|---:|---:|---:|---:|---:|---:|
| `e7_post` | 45 | 41 | 3 | 1 | 0 | 0 |
| `e5_post` | 0 | 0 | 0 | 0 | 0 | 0 |
| `e7_pre` | 0 | 0 | 0 | 0 | 0 | 0 |
| `e5_pre` | 0 | 0 | 0 | 0 | 0 | 0 |
| `all_post_90` | 45 | 41 | 3 | 1 | 0 | 0 |
| `all_148` | 45 | 41 | 3 | 1 | 0 | 0 |

Cặp có hai bản giống hệt thì không mô hình chỉ-nhìn-mã nào tách được; chúng vẫn được tính trong mọi bảng dưới.

## 2. Từng nhóm

### `e7_post` (n = 45)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -2.2 [-6.7; +0.0] | – | 7.8 [+1.1; +16.7] | – | 2.2% | +1.000 |
| `chars_shorter` | +2.2 [+0.0; +6.7] | – | 92.2 [+83.3; +98.9] | – | 2.2% | -1.000 |
| `e4_repair_compare` | +35.6 [+17.8; +51.1] | +33.3 [+17.8; +48.9] | 70.0 [+60.0; +80.0] | 72.2 | 37.8% | -0.123 |
| `e1_cot_s0` | +33.3 [+20.0; +46.7] | +28.9 [+13.3; +42.2] | 66.7 [+53.3; +80.0] | 68.9 | 0.0% | +0.162 |
| `e4_changed_only` | +35.6 [+17.8; +51.1] | +35.6 [+20.0; +51.1] | 67.8 [+60.0; +75.6] | 67.8 | 55.6% | -0.124 |

### `e5_post` (n = 0)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|

### `e7_pre` (n = 0)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|

### `e5_pre` (n = 0)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|

### `all_post_90` (n = 45)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -2.2 [-6.7; +0.0] | – | 7.8 [+1.1; +15.6] | – | 2.2% | +1.000 |
| `chars_shorter` | +2.2 [+0.0; +6.7] | – | 92.2 [+84.4; +98.9] | – | 2.2% | -1.000 |
| `e4_repair_compare` | +35.6 [+20.0; +51.1] | +33.3 [+17.8; +48.9] | 70.0 [+60.0; +80.0] | 72.2 | 37.8% | -0.123 |
| `e1_cot_s0` | +33.3 [+20.0; +46.7] | +28.9 [+13.3; +44.4] | 66.7 [+53.3; +80.0] | 68.9 | 0.0% | +0.162 |
| `e4_changed_only` | +35.6 [+20.0; +51.1] | +35.6 [+17.8; +53.3] | 67.8 [+58.9; +76.7] | 67.8 | 55.6% | -0.124 |

### `all_148` (n = 45)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -2.2 [-6.7; +0.0] | – | 7.8 [+1.1; +15.6] | – | 2.2% | +1.000 |
| `chars_shorter` | +2.2 [+0.0; +6.7] | – | 92.2 [+84.4; +98.9] | – | 2.2% | -1.000 |
| `e4_repair_compare` | +35.6 [+19.9; +51.1] | +33.3 [+15.6; +48.9] | 70.0 [+60.0; +80.0] | 72.2 | 37.8% | -0.123 |
| `e1_cot_s0` | +33.3 [+20.0; +48.9] | +28.9 [+13.3; +44.4] | 66.7 [+53.3; +80.0] | 68.9 | 0.0% | +0.162 |
| `e4_changed_only` | +35.6 [+19.9; +51.1] | +35.6 [+17.8; +51.2] | 67.8 [+58.9; +75.6] | 67.8 | 55.6% | -0.124 |

## 3. Mô hình trừ mốc độ dài, trên cùng cặp

Hiệu dương nghĩa là mô hình hơn luật độ dài. Khoảng tin cậy chứa 0 thì ghi "chưa phân biệt được".

| Nhóm | Mô hình | Trừ luật | Hiệu Net@med | Hiệu xếp hạng | Đọc (theo Net@med) |
|---|---|---|---:|---:|---|
| `e7_post` | `e4_repair_compare` | `chars_longer` | +37.8 [+20.0; +55.6] | +62.2 [+48.9; +74.4] | hơn |
| `e7_post` | `e4_repair_compare` | `chars_shorter` | +33.3 [+17.8; +48.9] | -22.2 [-34.4; -10.0] | hơn |
| `e7_post` | `e1_cot_s0` | `chars_longer` | +35.6 [+22.2; +48.9] | +58.9 [+43.3; +73.3] | hơn |
| `e7_post` | `e1_cot_s0` | `chars_shorter` | +31.1 [+17.7; +46.7] | -25.6 [-42.2; -10.0] | hơn |
| `e7_post` | `e4_changed_only` | `chars_longer` | +37.8 [+20.0; +55.6] | +60.0 [+47.8; +71.1] | hơn |
| `e7_post` | `e4_changed_only` | `chars_shorter` | +33.3 [+17.8; +48.9] | -24.4 [-34.4; -13.3] | hơn |
| `all_post_90` | `e4_repair_compare` | `chars_longer` | +37.8 [+20.0; +55.6] | +62.2 [+48.9; +74.4] | hơn |
| `all_post_90` | `e4_repair_compare` | `chars_shorter` | +33.3 [+17.8; +51.1] | -22.2 [-34.4; -10.0] | hơn |
| `all_post_90` | `e1_cot_s0` | `chars_longer` | +35.6 [+22.2; +48.9] | +58.9 [+43.3; +73.3] | hơn |
| `all_post_90` | `e1_cot_s0` | `chars_shorter` | +31.1 [+15.6; +46.7] | -25.6 [-42.2; -8.9] | hơn |
| `all_post_90` | `e4_changed_only` | `chars_longer` | +37.8 [+20.0; +55.6] | +60.0 [+48.9; +71.1] | hơn |
| `all_post_90` | `e4_changed_only` | `chars_shorter` | +33.3 [+17.8; +48.9] | -24.4 [-34.5; -13.3] | hơn |
| `all_148` | `e4_repair_compare` | `chars_longer` | +37.8 [+20.0; +55.6] | +62.2 [+47.8; +74.4] | hơn |
| `all_148` | `e4_repair_compare` | `chars_shorter` | +33.3 [+15.6; +48.9] | -22.2 [-33.4; -10.0] | hơn |
| `all_148` | `e1_cot_s0` | `chars_longer` | +35.6 [+22.2; +48.9] | +58.9 [+43.3; +74.4] | hơn |
| `all_148` | `e1_cot_s0` | `chars_shorter` | +31.1 [+17.8; +46.7] | -25.6 [-41.1; -10.0] | hơn |
| `all_148` | `e4_changed_only` | `chars_longer` | +37.8 [+20.0; +55.6] | +60.0 [+47.8; +71.1] | hơn |
| `all_148` | `e4_changed_only` | `chars_shorter` | +33.3 [+17.8; +48.9] | -24.4 [-35.6; -13.3] | hơn |

## 4. Tách theo loại bản vá

Mỗi nhóm chia hai: cặp có bản vá dài hơn bản lỗi và cặp có bản vá ngắn hơn (đếm ký tự; cặp bằng nhau không vào nhóm nào). Net@med dùng trung vị của chính nhóm con. Một mô hình chỉ dựa vào "mã thêm vào" sẽ cao ở nửa đầu và dưới 50% ở nửa sau.

Cách đọc đặt trước (lộ trình, bước B1b): ở nhóm bản vá ngắn hơn, khoảng tin cậy của xếp hạng cặp chứa 50% thì ghi "chưa phân biệt được với đoán mò".

| Nhóm | Loại bản vá | n | Nhánh | Xếp hạng cặp | Net@t0 | Net@med | Đọc (xếp hạng so với 50%) |
|---|---|---:|---|---:|---:|---:|---|
| `e7_post` | bản vá dài hơn | 41 | `chars_longer` | 0.0 [+0.0; +0.0] | – | -2.4 [-7.3; +0.0] | – |
| `e7_post` | bản vá dài hơn | 41 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +2.4 [+0.0; +7.3] | – |
| `e7_post` | bản vá dài hơn | 41 | `e4_repair_compare` | 70.7 [+61.0; +80.5] | +34.1 [+17.1; +51.2] | +36.6 [+19.5; +53.7] | trên 50% |
| `e7_post` | bản vá dài hơn | 41 | `e1_cot_s0` | 65.8 [+51.2; +80.5] | +29.3 [+12.2; +46.3] | +31.7 [+14.6; +46.3] | trên 50% |
| `e7_post` | bản vá dài hơn | 41 | `e4_changed_only` | 68.3 [+59.8; +76.8] | +36.6 [+19.5; +53.7] | +36.6 [+19.5; +53.7] | trên 50% |
| `e7_post` | bản vá ngắn hơn | 3 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +33.3 [+0.0; +100.0] | – |
| `e7_post` | bản vá ngắn hơn | 3 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | -33.3 [-100.0; +0.0] | – |
| `e7_post` | bản vá ngắn hơn | 3 | `e4_repair_compare` | 50.0 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | chưa phân biệt được với đoán mò |
| `e7_post` | bản vá ngắn hơn | 3 | `e1_cot_s0` | 66.7 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | chưa phân biệt được với đoán mò |
| `e7_post` | bản vá ngắn hơn | 3 | `e4_changed_only` | 66.7 [+50.0; +100.0] | +33.3 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá dài hơn | 41 | `chars_longer` | 0.0 [+0.0; +0.0] | – | -2.4 [-7.3; +0.0] | – |
| `all_post_90` | bản vá dài hơn | 41 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +2.4 [+0.0; +7.3] | – |
| `all_post_90` | bản vá dài hơn | 41 | `e4_repair_compare` | 70.7 [+61.0; +80.5] | +34.1 [+17.1; +51.2] | +36.6 [+19.5; +53.7] | trên 50% |
| `all_post_90` | bản vá dài hơn | 41 | `e1_cot_s0` | 65.8 [+51.2; +80.5] | +29.3 [+12.2; +46.3] | +31.7 [+17.1; +46.3] | trên 50% |
| `all_post_90` | bản vá dài hơn | 41 | `e4_changed_only` | 68.3 [+59.8; +78.0] | +36.6 [+19.5; +56.1] | +36.6 [+19.5; +53.7] | trên 50% |
| `all_post_90` | bản vá ngắn hơn | 3 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +33.3 [+0.0; +100.0] | – |
| `all_post_90` | bản vá ngắn hơn | 3 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | -33.3 [-100.0; +0.0] | – |
| `all_post_90` | bản vá ngắn hơn | 3 | `e4_repair_compare` | 50.0 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá ngắn hơn | 3 | `e1_cot_s0` | 66.7 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá ngắn hơn | 3 | `e4_changed_only` | 66.7 [+50.0; +100.0] | +33.3 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá dài hơn | 41 | `chars_longer` | 0.0 [+0.0; +0.0] | – | -2.4 [-7.3; +0.0] | – |
| `all_148` | bản vá dài hơn | 41 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +2.4 [+0.0; +7.3] | – |
| `all_148` | bản vá dài hơn | 41 | `e4_repair_compare` | 70.7 [+61.0; +80.5] | +34.1 [+17.1; +51.2] | +36.6 [+19.5; +53.7] | trên 50% |
| `all_148` | bản vá dài hơn | 41 | `e1_cot_s0` | 65.8 [+51.2; +80.5] | +29.3 [+12.2; +46.3] | +31.7 [+14.6; +46.3] | trên 50% |
| `all_148` | bản vá dài hơn | 41 | `e4_changed_only` | 68.3 [+59.8; +76.8] | +36.6 [+19.5; +53.7] | +36.6 [+19.5; +53.7] | trên 50% |
| `all_148` | bản vá ngắn hơn | 3 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +33.3 [+0.0; +100.0] | – |
| `all_148` | bản vá ngắn hơn | 3 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | -33.3 [-100.0; +0.0] | – |
| `all_148` | bản vá ngắn hơn | 3 | `e4_repair_compare` | 50.0 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá ngắn hơn | 3 | `e1_cot_s0` | 66.7 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá ngắn hơn | 3 | `e4_changed_only` | 66.7 [+50.0; +100.0] | +33.3 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | chưa phân biệt được với đoán mò |
