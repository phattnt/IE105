# E4 (sửa thử rồi so) – lát `e7_post_ext145_no_ffmpeg`

File sinh tự động bởi `score_post148.py`. Không sửa tay; sửa script rồi chạy lại.

- Số cặp: 80. Bootstrap 2000 lần trên cặp, hạt giống 0. Khoảng tin cậy 95%.
- Net = %cặp đúng cả hai − %cặp ngược cả hai. `@med`: ngưỡng là trung vị điểm của nhóm; `@t0`: ngưỡng 0 của mô hình.
- `chars_longer`: bản dài hơn là bản lỗi. `chars_shorter`: bản ngắn hơn là bản lỗi. Hai luật này không dùng mô hình.
- Không có gì được chọn trên các cặp này.

Nguồn điểm:

- `e4_repair_compare`: `results/e4_repair_s0/scores.jsonl`
- `e1_cot_s0`: `5m results/e1_cot_s0/function_scores.jsonl`

## 1. Kiểm dữ liệu

| Nhóm | n | Bản vá dài hơn | Bản vá ngắn hơn | Cùng số ký tự | Hai bản giống hệt | Giống hệt nếu bỏ khoảng trắng |
|---|---:|---:|---:|---:|---:|---:|
| `e7_post` | 80 | 71 | 9 | 0 | 0 | 0 |
| `e5_post` | 0 | 0 | 0 | 0 | 0 | 0 |
| `e7_pre` | 0 | 0 | 0 | 0 | 0 | 0 |
| `e5_pre` | 0 | 0 | 0 | 0 | 0 | 0 |
| `all_post_90` | 80 | 71 | 9 | 0 | 0 | 0 |
| `all_148` | 80 | 71 | 9 | 0 | 0 | 0 |

Cặp có hai bản giống hệt thì không mô hình chỉ-nhìn-mã nào tách được; chúng vẫn được tính trong mọi bảng dưới.

## 2. Từng nhóm

### `e7_post` (n = 80)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -2.5 [-6.2; +0.0] | – | 11.2 [+5.0; +18.8] | – | 0.0% | +1.000 |
| `chars_shorter` | +2.5 [+0.0; +6.2] | – | 88.8 [+81.2; +95.0] | – | 0.0% | -1.000 |
| `e4_repair_compare` | +15.0 [+5.0; +26.2] | +15.0 [+5.0; +25.0] | 57.5 [+49.4; +65.6] | 55.0 | 47.5% | -0.080 |
| `e1_cot_s0` | +10.0 [+1.2; +20.0] | +15.0 [+5.0; +25.0] | 59.4 [+48.1; +70.0] | 64.4 | 1.2% | +0.329 |
| `e4_changed_only` | +15.0 [+5.0; +26.2] | +15.0 [+5.0; +25.0] | 57.5 [+52.5; +62.5] | 57.5 | 75.0% | -0.087 |

### `e5_post` (n = 0)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|

### `e7_pre` (n = 0)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|

### `e5_pre` (n = 0)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|

### `all_post_90` (n = 80)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -2.5 [-6.2; +0.0] | – | 11.2 [+5.0; +18.8] | – | 0.0% | +1.000 |
| `chars_shorter` | +2.5 [+0.0; +6.2] | – | 88.8 [+81.2; +95.0] | – | 0.0% | -1.000 |
| `e4_repair_compare` | +15.0 [+5.0; +25.0] | +15.0 [+5.0; +26.2] | 57.5 [+50.0; +65.0] | 55.0 | 47.5% | -0.080 |
| `e1_cot_s0` | +10.0 [+1.2; +20.0] | +15.0 [+6.2; +25.0] | 59.4 [+48.8; +70.6] | 64.4 | 1.2% | +0.329 |
| `e4_changed_only` | +15.0 [+5.0; +25.0] | +15.0 [+5.0; +26.2] | 57.5 [+52.5; +63.1] | 57.5 | 75.0% | -0.087 |

### `all_148` (n = 80)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -2.5 [-6.2; +0.0] | – | 11.2 [+5.0; +18.8] | – | 0.0% | +1.000 |
| `chars_shorter` | +2.5 [+0.0; +6.2] | – | 88.8 [+81.2; +95.0] | – | 0.0% | -1.000 |
| `e4_repair_compare` | +15.0 [+5.0; +25.0] | +15.0 [+3.8; +25.0] | 57.5 [+50.0; +65.6] | 55.0 | 47.5% | -0.080 |
| `e1_cot_s0` | +10.0 [+0.0; +20.0] | +15.0 [+5.0; +25.0] | 59.4 [+48.8; +70.0] | 64.4 | 1.2% | +0.329 |
| `e4_changed_only` | +15.0 [+5.0; +25.0] | +15.0 [+3.8; +25.0] | 57.5 [+51.9; +62.5] | 57.5 | 75.0% | -0.087 |

## 3. Mô hình trừ mốc độ dài, trên cùng cặp

Hiệu dương nghĩa là mô hình hơn luật độ dài. Khoảng tin cậy chứa 0 thì ghi "chưa phân biệt được".

| Nhóm | Mô hình | Trừ luật | Hiệu Net@med | Hiệu xếp hạng | Đọc (theo Net@med) |
|---|---|---|---:|---:|---|
| `e7_post` | `e4_repair_compare` | `chars_longer` | +17.5 [+6.2; +28.8] | +46.2 [+36.2; +56.9] | hơn |
| `e7_post` | `e4_repair_compare` | `chars_shorter` | +12.5 [+1.2; +23.8] | -31.2 [-41.2; -20.6] | hơn |
| `e7_post` | `e1_cot_s0` | `chars_longer` | +12.5 [+2.5; +22.5] | +48.1 [+35.6; +60.0] | hơn |
| `e7_post` | `e1_cot_s0` | `chars_shorter` | +7.5 [-2.5; +17.5] | -29.4 [-42.5; -16.9] | chưa phân biệt được |
| `e7_post` | `e4_changed_only` | `chars_longer` | +17.5 [+6.2; +28.8] | +46.2 [+38.1; +53.8] | hơn |
| `e7_post` | `e4_changed_only` | `chars_shorter` | +12.5 [+1.2; +23.8] | -31.2 [-40.6; -21.9] | hơn |
| `all_post_90` | `e4_repair_compare` | `chars_longer` | +17.5 [+7.5; +28.8] | +46.2 [+35.6; +56.9] | hơn |
| `all_post_90` | `e4_repair_compare` | `chars_shorter` | +12.5 [+2.5; +23.8] | -31.2 [-41.2; -20.6] | hơn |
| `all_post_90` | `e1_cot_s0` | `chars_longer` | +12.5 [+2.5; +22.5] | +48.1 [+35.6; +60.0] | hơn |
| `all_post_90` | `e1_cot_s0` | `chars_shorter` | +7.5 [-3.8; +17.5] | -29.4 [-41.9; -16.2] | chưa phân biệt được |
| `all_post_90` | `e4_changed_only` | `chars_longer` | +17.5 [+6.2; +28.8] | +46.2 [+38.1; +53.8] | hơn |
| `all_post_90` | `e4_changed_only` | `chars_shorter` | +12.5 [+1.2; +23.8] | -31.2 [-39.4; -21.9] | hơn |
| `all_148` | `e4_repair_compare` | `chars_longer` | +17.5 [+6.2; +27.5] | +46.2 [+36.2; +56.2] | hơn |
| `all_148` | `e4_repair_compare` | `chars_shorter` | +12.5 [+1.2; +23.8] | -31.2 [-41.2; -21.2] | hơn |
| `all_148` | `e1_cot_s0` | `chars_longer` | +12.5 [+2.5; +22.5] | +48.1 [+35.6; +60.0] | hơn |
| `all_148` | `e1_cot_s0` | `chars_shorter` | +7.5 [-2.5; +17.5] | -29.4 [-41.9; -16.9] | chưa phân biệt được |
| `all_148` | `e4_changed_only` | `chars_longer` | +17.5 [+7.5; +28.8] | +46.2 [+38.1; +53.8] | hơn |
| `all_148` | `e4_changed_only` | `chars_shorter` | +12.5 [+1.2; +23.8] | -31.2 [-40.0; -21.2] | hơn |

## 4. Tách theo loại bản vá

Mỗi nhóm chia hai: cặp có bản vá dài hơn bản lỗi và cặp có bản vá ngắn hơn (đếm ký tự; cặp bằng nhau không vào nhóm nào). Net@med dùng trung vị của chính nhóm con. Một mô hình chỉ dựa vào "mã thêm vào" sẽ cao ở nửa đầu và dưới 50% ở nửa sau.

Cách đọc đặt trước (lộ trình, bước B1b): ở nhóm bản vá ngắn hơn, khoảng tin cậy của xếp hạng cặp chứa 50% thì ghi "chưa phân biệt được với đoán mò".

| Nhóm | Loại bản vá | n | Nhánh | Xếp hạng cặp | Net@t0 | Net@med | Đọc (xếp hạng so với 50%) |
|---|---|---:|---|---:|---:|---:|---|
| `e7_post` | bản vá dài hơn | 71 | `chars_longer` | 0.0 [+0.0; +0.0] | – | -4.2 [-9.9; +0.0] | – |
| `e7_post` | bản vá dài hơn | 71 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +4.2 [+0.0; +9.9] | – |
| `e7_post` | bản vá dài hơn | 71 | `e4_repair_compare` | 57.8 [+48.6; +66.2] | +12.7 [+1.4; +23.9] | +12.7 [+1.4; +23.9] | chưa phân biệt được với đoán mò |
| `e7_post` | bản vá dài hơn | 71 | `e1_cot_s0` | 58.5 [+47.2; +69.7] | +11.3 [+1.4; +21.1] | +4.2 [-4.2; +12.7] | chưa phân biệt được với đoán mò |
| `e7_post` | bản vá dài hơn | 71 | `e4_changed_only` | 56.3 [+50.7; +62.0] | +12.7 [+1.4; +23.9] | +12.7 [+1.4; +23.9] | trên 50% |
| `e7_post` | bản vá ngắn hơn | 9 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +33.3 [+0.0; +66.7] | – |
| `e7_post` | bản vá ngắn hơn | 9 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | -33.3 [-66.7; +0.0] | – |
| `e7_post` | bản vá ngắn hơn | 9 | `e4_repair_compare` | 55.6 [+33.3; +77.8] | +33.3 [+0.0; +66.7] | +33.3 [+0.0; +66.7] | chưa phân biệt được với đoán mò |
| `e7_post` | bản vá ngắn hơn | 9 | `e1_cot_s0` | 66.7 [+33.3; +100.0] | +44.4 [+11.1; +77.8] | +55.6 [+22.2; +88.9] | chưa phân biệt được với đoán mò |
| `e7_post` | bản vá ngắn hơn | 9 | `e4_changed_only` | 66.7 [+50.0; +83.3] | +33.3 [+0.0; +66.7] | +33.3 [+0.0; +66.7] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá dài hơn | 71 | `chars_longer` | 0.0 [+0.0; +0.0] | – | -4.2 [-9.9; +0.0] | – |
| `all_post_90` | bản vá dài hơn | 71 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +4.2 [+0.0; +9.9] | – |
| `all_post_90` | bản vá dài hơn | 71 | `e4_repair_compare` | 57.8 [+49.3; +66.2] | +12.7 [+2.8; +23.9] | +12.7 [+2.8; +23.9] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá dài hơn | 71 | `e1_cot_s0` | 58.5 [+46.5; +69.7] | +11.3 [+1.4; +21.1] | +4.2 [-4.2; +12.7] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá dài hơn | 71 | `e4_changed_only` | 56.3 [+51.4; +62.0] | +12.7 [+2.8; +23.9] | +12.7 [+2.8; +23.9] | trên 50% |
| `all_post_90` | bản vá ngắn hơn | 9 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +33.3 [+0.0; +66.7] | – |
| `all_post_90` | bản vá ngắn hơn | 9 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | -33.3 [-66.7; +0.0] | – |
| `all_post_90` | bản vá ngắn hơn | 9 | `e4_repair_compare` | 55.6 [+33.3; +77.8] | +33.3 [+11.1; +66.7] | +33.3 [+0.0; +66.7] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá ngắn hơn | 9 | `e1_cot_s0` | 66.7 [+33.3; +100.0] | +44.4 [+11.1; +77.8] | +55.6 [+22.2; +88.9] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá ngắn hơn | 9 | `e4_changed_only` | 66.7 [+55.6; +83.3] | +33.3 [+11.1; +66.7] | +33.3 [+0.0; +66.7] | trên 50% |
| `all_148` | bản vá dài hơn | 71 | `chars_longer` | 0.0 [+0.0; +0.0] | – | -4.2 [-9.9; +0.0] | – |
| `all_148` | bản vá dài hơn | 71 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +4.2 [+0.0; +9.9] | – |
| `all_148` | bản vá dài hơn | 71 | `e4_repair_compare` | 57.8 [+50.0; +65.5] | +12.7 [+2.8; +23.9] | +12.7 [+1.4; +23.9] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá dài hơn | 71 | `e1_cot_s0` | 58.5 [+46.5; +69.0] | +11.3 [+1.4; +21.1] | +4.2 [-5.6; +12.7] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá dài hơn | 71 | `e4_changed_only` | 56.3 [+51.4; +62.0] | +12.7 [+2.8; +23.9] | +12.7 [+1.4; +23.9] | trên 50% |
| `all_148` | bản vá ngắn hơn | 9 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +33.3 [+0.0; +66.7] | – |
| `all_148` | bản vá ngắn hơn | 9 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | -33.3 [-66.7; +0.0] | – |
| `all_148` | bản vá ngắn hơn | 9 | `e4_repair_compare` | 55.6 [+33.3; +77.8] | +33.3 [+0.0; +66.7] | +33.3 [+0.0; +66.7] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá ngắn hơn | 9 | `e1_cot_s0` | 66.7 [+33.3; +88.9] | +44.4 [+11.1; +77.8] | +55.6 [+22.2; +88.9] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá ngắn hơn | 9 | `e4_changed_only` | 66.7 [+50.0; +83.3] | +33.3 [+0.0; +66.7] | +33.3 [+0.0; +66.7] | chưa phân biệt được với đoán mò |
