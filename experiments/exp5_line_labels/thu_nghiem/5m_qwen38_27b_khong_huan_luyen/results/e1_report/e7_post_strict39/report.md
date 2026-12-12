# E1 (Qwen3.8-27B INT4, không huấn luyện) – lát `e7_post_strict39`

File sinh tự động bởi `score_post148.py`. Không sửa tay; sửa script rồi chạy lại.

- Số cặp: 39. Bootstrap 2000 lần trên cặp, hạt giống 0. Khoảng tin cậy 95%.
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
| `e5_post` | 0 | 0 | 0 | 0 | 0 | 0 |
| `e7_pre` | 0 | 0 | 0 | 0 | 0 | 0 |
| `e5_pre` | 0 | 0 | 0 | 0 | 0 | 0 |
| `all_post_90` | 39 | 35 | 3 | 1 | 0 | 0 |
| `all_148` | 39 | 35 | 3 | 1 | 0 | 0 |

Cặp có hai bản giống hệt thì không mô hình chỉ-nhìn-mã nào tách được; chúng vẫn được tính trong mọi bảng dưới.

## 2. Từng nhóm

### `e7_post` (n = 39)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -2.6 [-7.7; +0.0] | – | 9.0 [+1.3; +17.9] | – | 2.6% | +1.000 |
| `chars_shorter` | +2.6 [+0.0; +7.7] | – | 91.0 [+82.0; +98.7] | – | 2.6% | -1.000 |
| `direct_s0` | +7.7 [+0.0; +15.4] | +5.1 [+0.0; +12.8] | 56.4 [+41.0; +71.8] | 59.0 | 0.0% | +0.193 |
| `cot_s0` | +33.3 [+17.9; +48.7] | +28.2 [+10.3; +46.1] | 64.1 [+48.7; +79.5] | 64.1 | 0.0% | +0.163 |
| `cot_s1` | +17.9 [+0.0; +35.9] | +20.5 [+2.6; +38.5] | 56.4 [+41.0; +71.8] | 56.4 | 0.0% | +0.301 |

### `e5_post` (n = 0)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|

### `e7_pre` (n = 0)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|

### `e5_pre` (n = 0)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|

### `all_post_90` (n = 39)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -2.6 [-7.7; +0.0] | – | 9.0 [+2.6; +19.2] | – | 2.6% | +1.000 |
| `chars_shorter` | +2.6 [+0.0; +7.7] | – | 91.0 [+80.8; +97.4] | – | 2.6% | -1.000 |
| `direct_s0` | +7.7 [+0.0; +15.4] | +5.1 [+0.0; +12.8] | 56.4 [+41.0; +71.8] | 59.0 | 0.0% | +0.193 |
| `cot_s0` | +33.3 [+17.9; +48.7] | +28.2 [+10.3; +46.1] | 64.1 [+48.7; +79.5] | 64.1 | 0.0% | +0.163 |
| `cot_s1` | +17.9 [+2.6; +35.9] | +20.5 [+2.6; +38.5] | 56.4 [+41.0; +71.8] | 56.4 | 0.0% | +0.301 |

### `all_148` (n = 39)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -2.6 [-7.7; +0.0] | – | 9.0 [+1.3; +19.2] | – | 2.6% | +1.000 |
| `chars_shorter` | +2.6 [+0.0; +7.7] | – | 91.0 [+80.8; +98.7] | – | 2.6% | -1.000 |
| `direct_s0` | +7.7 [+0.0; +17.9] | +5.1 [+0.0; +12.8] | 56.4 [+41.0; +71.8] | 59.0 | 0.0% | +0.193 |
| `cot_s0` | +33.3 [+17.9; +48.7] | +28.2 [+10.3; +46.1] | 64.1 [+48.7; +79.5] | 64.1 | 0.0% | +0.163 |
| `cot_s1` | +17.9 [+0.0; +33.3] | +20.5 [+2.6; +38.5] | 56.4 [+41.0; +71.8] | 56.4 | 0.0% | +0.301 |

## 3. Mô hình trừ mốc độ dài, trên cùng cặp

Hiệu dương nghĩa là mô hình hơn luật độ dài. Khoảng tin cậy chứa 0 thì ghi "chưa phân biệt được".

| Nhóm | Mô hình | Trừ luật | Hiệu Net@med | Hiệu xếp hạng | Đọc (theo Net@med) |
|---|---|---|---:|---:|---|
| `e7_post` | `direct_s0` | `chars_longer` | +10.3 [+2.6; +20.5] | +47.4 [+30.8; +64.1] | hơn |
| `e7_post` | `direct_s0` | `chars_shorter` | +5.1 [-5.1; +15.4] | -34.6 [-53.9; -15.4] | chưa phân biệt được |
| `e7_post` | `cot_s0` | `chars_longer` | +35.9 [+20.5; +51.3] | +55.1 [+38.4; +71.8] | hơn |
| `e7_post` | `cot_s0` | `chars_shorter` | +30.8 [+15.4; +46.1] | -26.9 [-44.9; -9.0] | hơn |
| `e7_post` | `cot_s1` | `chars_longer` | +20.5 [+2.6; +38.5] | +47.4 [+29.5; +64.1] | hơn |
| `e7_post` | `cot_s1` | `chars_shorter` | +15.4 [-2.6; +33.3] | -34.6 [-53.9; -16.7] | chưa phân biệt được |
| `all_post_90` | `direct_s0` | `chars_longer` | +10.3 [+2.6; +20.5] | +47.4 [+30.8; +64.1] | hơn |
| `all_post_90` | `direct_s0` | `chars_shorter` | +5.1 [-5.1; +15.4] | -34.6 [-53.9; -15.4] | chưa phân biệt được |
| `all_post_90` | `cot_s0` | `chars_longer` | +35.9 [+20.5; +51.3] | +55.1 [+38.5; +70.5] | hơn |
| `all_post_90` | `cot_s0` | `chars_shorter` | +30.8 [+15.4; +46.1] | -26.9 [-44.9; -9.0] | hơn |
| `all_post_90` | `cot_s1` | `chars_longer` | +20.5 [+2.6; +38.5] | +47.4 [+30.8; +64.1] | hơn |
| `all_post_90` | `cot_s1` | `chars_shorter` | +15.4 [-2.6; +33.3] | -34.6 [-51.3; -16.7] | chưa phân biệt được |
| `all_148` | `direct_s0` | `chars_longer` | +10.3 [+2.6; +20.5] | +47.4 [+30.8; +62.8] | hơn |
| `all_148` | `direct_s0` | `chars_shorter` | +5.1 [-5.1; +15.4] | -34.6 [-53.9; -15.4] | chưa phân biệt được |
| `all_148` | `cot_s0` | `chars_longer` | +35.9 [+20.5; +51.3] | +55.1 [+37.1; +71.8] | hơn |
| `all_148` | `cot_s0` | `chars_shorter` | +30.8 [+15.4; +46.1] | -26.9 [-44.9; -9.0] | hơn |
| `all_148` | `cot_s1` | `chars_longer` | +20.5 [+2.6; +38.5] | +47.4 [+29.5; +64.1] | hơn |
| `all_148` | `cot_s1` | `chars_shorter` | +15.4 [-2.6; +35.9] | -34.6 [-51.3; -15.4] | chưa phân biệt được |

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
| `all_post_90` | bản vá dài hơn | 35 | `chars_longer` | 0.0 [+0.0; +0.0] | – | -2.9 [-8.6; +0.0] | – |
| `all_post_90` | bản vá dài hơn | 35 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +2.9 [+0.0; +8.6] | – |
| `all_post_90` | bản vá dài hơn | 35 | `direct_s0` | 54.3 [+37.1; +71.4] | +5.7 [+0.0; +14.3] | +8.6 [+0.0; +17.1] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá dài hơn | 35 | `cot_s0` | 62.9 [+48.6; +80.0] | +28.6 [+11.4; +45.7] | +31.4 [+14.3; +51.4] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá dài hơn | 35 | `cot_s1` | 54.3 [+37.1; +71.4] | +17.1 [-2.9; +34.3] | +14.3 [-2.9; +31.4] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá ngắn hơn | 3 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +33.3 [+0.0; +100.0] | – |
| `all_post_90` | bản vá ngắn hơn | 3 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | -33.3 [-100.0; +0.0] | – |
| `all_post_90` | bản vá ngắn hơn | 3 | `direct_s0` | 100.0 [+100.0; +100.0] | +0.0 [+0.0; +0.0] | +33.3 [+0.0; +100.0] | trên 50% |
| `all_post_90` | bản vá ngắn hơn | 3 | `cot_s0` | 66.7 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá ngắn hơn | 3 | `cot_s1` | 66.7 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá dài hơn | 35 | `chars_longer` | 0.0 [+0.0; +0.0] | – | -2.9 [-8.6; +0.0] | – |
| `all_148` | bản vá dài hơn | 35 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +2.9 [+0.0; +8.6] | – |
| `all_148` | bản vá dài hơn | 35 | `direct_s0` | 54.3 [+37.1; +68.6] | +5.7 [+0.0; +14.3] | +8.6 [+0.0; +20.0] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá dài hơn | 35 | `cot_s0` | 62.9 [+45.7; +77.1] | +28.6 [+8.6; +45.7] | +31.4 [+14.3; +48.6] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá dài hơn | 35 | `cot_s1` | 54.3 [+37.1; +71.4] | +17.1 [+0.0; +34.4] | +14.3 [-2.9; +31.4] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá ngắn hơn | 3 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +33.3 [+0.0; +100.0] | – |
| `all_148` | bản vá ngắn hơn | 3 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | -33.3 [-100.0; +0.0] | – |
| `all_148` | bản vá ngắn hơn | 3 | `direct_s0` | 100.0 [+100.0; +100.0] | +0.0 [+0.0; +0.0] | +33.3 [+0.0; +100.0] | trên 50% |
| `all_148` | bản vá ngắn hơn | 3 | `cot_s0` | 66.7 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá ngắn hơn | 3 | `cot_s1` | 66.7 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | +33.3 [+0.0; +100.0] | chưa phân biệt được với đoán mò |
