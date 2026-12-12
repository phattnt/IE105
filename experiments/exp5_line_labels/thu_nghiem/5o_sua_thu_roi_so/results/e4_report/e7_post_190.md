# E4 (sửa thử rồi so) – lát `e7_post_190`

File sinh tự động bởi `score_post148.py`. Không sửa tay; sửa script rồi chạy lại.

- Số cặp: 190. Bootstrap 2000 lần trên cặp, hạt giống 0. Khoảng tin cậy 95%.
- Net = %cặp đúng cả hai − %cặp ngược cả hai. `@med`: ngưỡng là trung vị điểm của nhóm; `@t0`: ngưỡng 0 của mô hình.
- `chars_longer`: bản dài hơn là bản lỗi. `chars_shorter`: bản ngắn hơn là bản lỗi. Hai luật này không dùng mô hình.
- Không có gì được chọn trên các cặp này.

Nguồn điểm:

- `e4_repair_compare`: `results/e4_repair_s0/scores.jsonl`
- `e1_cot_s0`: `5m results/e1_cot_s0/function_scores.jsonl`

## 1. Kiểm dữ liệu

| Nhóm | n | Bản vá dài hơn | Bản vá ngắn hơn | Cùng số ký tự | Hai bản giống hệt | Giống hệt nếu bỏ khoảng trắng |
|---|---:|---:|---:|---:|---:|---:|
| `e7_post` | 190 | 164 | 20 | 6 | 0 | 0 |
| `e5_post` | 0 | 0 | 0 | 0 | 0 | 0 |
| `e7_pre` | 0 | 0 | 0 | 0 | 0 | 0 |
| `e5_pre` | 0 | 0 | 0 | 0 | 0 | 0 |
| `all_post_90` | 190 | 164 | 20 | 6 | 0 | 0 |
| `all_148` | 190 | 164 | 20 | 6 | 0 | 0 |

Cặp có hai bản giống hệt thì không mô hình chỉ-nhìn-mã nào tách được; chúng vẫn được tính trong mọi bảng dưới.

## 2. Từng nhóm

### `e7_post` (n = 190)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -2.1 [-4.2; -0.5] | – | 12.1 [+7.9; +16.3] | – | 3.2% | +1.000 |
| `chars_shorter` | +2.1 [+0.5; +4.2] | – | 87.9 [+83.7; +92.1] | – | 3.2% | -1.000 |
| `e4_repair_compare` | +17.4 [+11.1; +24.2] | +16.8 [+10.5; +23.7] | 59.2 [+54.7; +64.0] | 59.7 | 54.2% | -0.029 |
| `e1_cot_s0` | +6.3 [+0.0; +12.1] | +12.6 [+5.3; +20.5] | 53.4 [+46.0; +60.3] | 54.5 | 0.5% | +0.288 |
| `e4_changed_only` | +17.4 [+11.1; +24.2] | +17.4 [+11.0; +24.2] | 58.7 [+55.5; +62.1] | 58.7 | 74.2% | -0.019 |

### `e5_post` (n = 0)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|

### `e7_pre` (n = 0)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|

### `e5_pre` (n = 0)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|

### `all_post_90` (n = 190)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -2.1 [-4.2; -0.5] | – | 12.1 [+7.9; +16.6] | – | 3.2% | +1.000 |
| `chars_shorter` | +2.1 [+0.5; +4.2] | – | 87.9 [+83.4; +92.1] | – | 3.2% | -1.000 |
| `e4_repair_compare` | +17.4 [+10.5; +24.2] | +16.8 [+10.0; +23.2] | 59.2 [+54.5; +63.7] | 59.7 | 54.2% | -0.029 |
| `e1_cot_s0` | +6.3 [+0.0; +12.6] | +12.6 [+4.7; +20.5] | 53.4 [+46.6; +60.3] | 54.5 | 0.5% | +0.288 |
| `e4_changed_only` | +17.4 [+10.5; +24.2] | +17.4 [+10.5; +24.2] | 58.7 [+55.3; +62.1] | 58.7 | 74.2% | -0.019 |

### `all_148` (n = 190)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -2.1 [-4.2; -0.5] | – | 12.1 [+7.6; +16.6] | – | 3.2% | +1.000 |
| `chars_shorter` | +2.1 [+0.5; +4.2] | – | 87.9 [+83.4; +92.4] | – | 3.2% | -1.000 |
| `e4_repair_compare` | +17.4 [+10.5; +24.2] | +16.8 [+10.0; +23.2] | 59.2 [+54.5; +63.7] | 59.7 | 54.2% | -0.029 |
| `e1_cot_s0` | +6.3 [+0.5; +12.1] | +12.6 [+5.3; +20.0] | 53.4 [+46.3; +60.5] | 54.5 | 0.5% | +0.288 |
| `e4_changed_only` | +17.4 [+10.5; +24.2] | +17.4 [+10.5; +24.2] | 58.7 [+55.3; +62.1] | 58.7 | 74.2% | -0.019 |

## 3. Mô hình trừ mốc độ dài, trên cùng cặp

Hiệu dương nghĩa là mô hình hơn luật độ dài. Khoảng tin cậy chứa 0 thì ghi "chưa phân biệt được".

| Nhóm | Mô hình | Trừ luật | Hiệu Net@med | Hiệu xếp hạng | Đọc (theo Net@med) |
|---|---|---|---:|---:|---|
| `e7_post` | `e4_repair_compare` | `chars_longer` | +19.5 [+12.6; +26.3] | +47.1 [+40.0; +53.7] | hơn |
| `e7_post` | `e4_repair_compare` | `chars_shorter` | +15.3 [+8.4; +22.1] | -28.7 [-35.0; -22.4] | hơn |
| `e7_post` | `e1_cot_s0` | `chars_longer` | +8.4 [+2.1; +14.7] | +41.3 [+32.9; +49.5] | hơn |
| `e7_post` | `e1_cot_s0` | `chars_shorter` | +4.2 [-2.1; +10.5] | -34.5 [-43.2; -25.5] | chưa phân biệt được |
| `e7_post` | `e4_changed_only` | `chars_longer` | +19.5 [+12.6; +26.8] | +46.6 [+40.5; +52.1] | hơn |
| `e7_post` | `e4_changed_only` | `chars_shorter` | +15.3 [+8.4; +22.6] | -29.2 [-34.7; -23.4] | hơn |
| `all_post_90` | `e4_repair_compare` | `chars_longer` | +19.5 [+12.6; +26.8] | +47.1 [+40.5; +53.7] | hơn |
| `all_post_90` | `e4_repair_compare` | `chars_shorter` | +15.3 [+8.9; +22.1] | -28.7 [-34.7; -22.4] | hơn |
| `all_post_90` | `e1_cot_s0` | `chars_longer` | +8.4 [+2.1; +14.7] | +41.3 [+33.4; +49.5] | hơn |
| `all_post_90` | `e1_cot_s0` | `chars_shorter` | +4.2 [-2.1; +10.5] | -34.5 [-43.2; -25.8] | chưa phân biệt được |
| `all_post_90` | `e4_changed_only` | `chars_longer` | +19.5 [+12.6; +26.8] | +46.6 [+40.8; +52.1] | hơn |
| `all_post_90` | `e4_changed_only` | `chars_shorter` | +15.3 [+8.4; +22.1] | -29.2 [-34.7; -23.7] | hơn |
| `all_148` | `e4_repair_compare` | `chars_longer` | +19.5 [+12.6; +26.8] | +47.1 [+40.5; +53.4] | hơn |
| `all_148` | `e4_repair_compare` | `chars_shorter` | +15.3 [+8.4; +22.1] | -28.7 [-35.0; -22.6] | hơn |
| `all_148` | `e1_cot_s0` | `chars_longer` | +8.4 [+2.1; +15.3] | +41.3 [+33.4; +49.0] | hơn |
| `all_148` | `e1_cot_s0` | `chars_shorter` | +4.2 [-2.1; +10.5] | -34.5 [-43.2; -25.5] | chưa phân biệt được |
| `all_148` | `e4_changed_only` | `chars_longer` | +19.5 [+12.6; +26.3] | +46.6 [+40.8; +51.8] | hơn |
| `all_148` | `e4_changed_only` | `chars_shorter` | +15.3 [+8.4; +22.6] | -29.2 [-34.7; -23.7] | hơn |

## 4. Tách theo loại bản vá

Mỗi nhóm chia hai: cặp có bản vá dài hơn bản lỗi và cặp có bản vá ngắn hơn (đếm ký tự; cặp bằng nhau không vào nhóm nào). Net@med dùng trung vị của chính nhóm con. Một mô hình chỉ dựa vào "mã thêm vào" sẽ cao ở nửa đầu và dưới 50% ở nửa sau.

Cách đọc đặt trước (lộ trình, bước B1b): ở nhóm bản vá ngắn hơn, khoảng tin cậy của xếp hạng cặp chứa 50% thì ghi "chưa phân biệt được với đoán mò".

| Nhóm | Loại bản vá | n | Nhánh | Xếp hạng cặp | Net@t0 | Net@med | Đọc (xếp hạng so với 50%) |
|---|---|---:|---|---:|---:|---:|---|
| `e7_post` | bản vá dài hơn | 164 | `chars_longer` | 0.0 [+0.0; +0.0] | – | -3.0 [-6.1; -0.6] | – |
| `e7_post` | bản vá dài hơn | 164 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +3.0 [+0.6; +6.1] | – |
| `e7_post` | bản vá dài hơn | 164 | `e4_repair_compare` | 60.1 [+55.2; +64.6] | +17.1 [+10.4; +24.4] | +17.7 [+10.4; +25.0] | trên 50% |
| `e7_post` | bản vá dài hơn | 164 | `e1_cot_s0` | 50.9 [+43.3; +59.1] | +10.4 [+2.4; +18.9] | +3.7 [-2.4; +9.8] | chưa phân biệt được với đoán mò |
| `e7_post` | bản vá dài hơn | 164 | `e4_changed_only` | 58.8 [+55.2; +62.5] | +17.7 [+10.4; +25.0] | +17.7 [+10.4; +25.0] | trên 50% |
| `e7_post` | bản vá ngắn hơn | 20 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +10.0 [+0.0; +25.0] | – |
| `e7_post` | bản vá ngắn hơn | 20 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | -10.0 [-25.0; +0.0] | – |
| `e7_post` | bản vá ngắn hơn | 20 | `e4_repair_compare` | 52.5 [+37.5; +67.5] | +20.0 [-5.0; +45.0] | +20.0 [-5.0; +45.0] | chưa phân biệt được với đoán mò |
| `e7_post` | bản vá ngắn hơn | 20 | `e1_cot_s0` | 70.0 [+50.0; +90.0] | +30.0 [+10.0; +50.0] | +30.0 [+10.0; +50.0] | chưa phân biệt được với đoán mò |
| `e7_post` | bản vá ngắn hơn | 20 | `e4_changed_only` | 60.0 [+47.5; +72.5] | +20.0 [-5.0; +45.0] | +20.0 [-5.0; +45.0] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá dài hơn | 164 | `chars_longer` | 0.0 [+0.0; +0.0] | – | -3.0 [-5.5; -0.6] | – |
| `all_post_90` | bản vá dài hơn | 164 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +3.0 [+0.6; +6.1] | – |
| `all_post_90` | bản vá dài hơn | 164 | `e4_repair_compare` | 60.1 [+54.9; +65.2] | +17.1 [+9.8; +24.4] | +17.7 [+10.4; +25.0] | trên 50% |
| `all_post_90` | bản vá dài hơn | 164 | `e1_cot_s0` | 50.9 [+43.3; +58.5] | +10.4 [+2.4; +18.9] | +3.7 [-2.4; +10.4] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá dài hơn | 164 | `e4_changed_only` | 58.8 [+55.2; +62.5] | +17.7 [+10.4; +25.0] | +17.7 [+10.4; +25.0] | trên 50% |
| `all_post_90` | bản vá ngắn hơn | 20 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +10.0 [+0.0; +25.0] | – |
| `all_post_90` | bản vá ngắn hơn | 20 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | -10.0 [-25.0; +0.0] | – |
| `all_post_90` | bản vá ngắn hơn | 20 | `e4_repair_compare` | 52.5 [+37.5; +67.5] | +20.0 [-5.0; +45.0] | +20.0 [-5.0; +45.0] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá ngắn hơn | 20 | `e1_cot_s0` | 70.0 [+50.0; +90.0] | +30.0 [+10.0; +50.0] | +30.0 [+10.0; +50.0] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá ngắn hơn | 20 | `e4_changed_only` | 60.0 [+47.5; +72.5] | +20.0 [-5.0; +45.0] | +20.0 [-5.0; +45.0] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá dài hơn | 164 | `chars_longer` | 0.0 [+0.0; +0.0] | – | -3.0 [-6.1; -0.6] | – |
| `all_148` | bản vá dài hơn | 164 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +3.0 [+0.6; +6.1] | – |
| `all_148` | bản vá dài hơn | 164 | `e4_repair_compare` | 60.1 [+55.2; +64.9] | +17.1 [+10.4; +23.8] | +17.7 [+11.0; +25.0] | trên 50% |
| `all_148` | bản vá dài hơn | 164 | `e1_cot_s0` | 50.9 [+43.6; +58.2] | +10.4 [+1.8; +18.9] | +3.7 [-3.0; +10.4] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá dài hơn | 164 | `e4_changed_only` | 58.8 [+55.2; +62.5] | +17.7 [+10.4; +25.0] | +17.7 [+11.0; +25.0] | trên 50% |
| `all_148` | bản vá ngắn hơn | 20 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +10.0 [+0.0; +25.0] | – |
| `all_148` | bản vá ngắn hơn | 20 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | -10.0 [-25.0; +0.0] | – |
| `all_148` | bản vá ngắn hơn | 20 | `e4_repair_compare` | 52.5 [+37.5; +70.0] | +20.0 [-5.0; +45.0] | +20.0 [-10.0; +45.0] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá ngắn hơn | 20 | `e1_cot_s0` | 70.0 [+50.0; +90.0] | +30.0 [+10.0; +50.0] | +30.0 [+10.0; +50.0] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá ngắn hơn | 20 | `e4_changed_only` | 60.0 [+47.5; +72.5] | +20.0 [-5.0; +45.0] | +20.0 [-10.0; +45.0] | chưa phân biệt được với đoán mò |
