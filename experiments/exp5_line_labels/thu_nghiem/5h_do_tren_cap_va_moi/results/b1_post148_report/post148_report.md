# B1: các mô hình trên cặp vá mới, cạnh mốc độ dài

File sinh tự động bởi `score_post148.py`. Không sửa tay; sửa script rồi chạy lại.

- Số cặp: 148. Bootstrap 2000 lần trên cặp, hạt giống 0. Khoảng tin cậy 95%.
- Net = %cặp đúng cả hai − %cặp ngược cả hai. `@med`: ngưỡng là trung vị điểm của nhóm; `@t0`: ngưỡng 0 của mô hình.
- `chars_longer`: bản dài hơn là bản lỗi. `chars_shorter`: bản ngắn hơn là bản lỗi. Hai luật này không dùng mô hình.
- Không có gì được chọn trên các cặp này.

Nguồn điểm:

- `modernbert_5a`: `experiments/exp5_line_labels/thu_nghiem/5h_do_tren_cap_va_moi/results/b1_modernbert_pv1/extra_pair_scores.jsonl`
- `probe_len_orth_5e`: `experiments/exp5_line_labels/thu_nghiem/5h_do_tren_cap_va_moi/results/b1_probe_qwen25_7b/scores/probe_len_orth/extra_pair_scores.jsonl`
- `lora_5f`: `experiments/exp5_line_labels/thu_nghiem/5f_qwen7b_tang2_lora/results/gd3_2_lora_siamese_bf16/scores/lora_nohint/extra_pair_scores.jsonl`
- `head_only_5f`: `experiments/exp5_line_labels/thu_nghiem/5f_qwen7b_tang2_lora/results/gd3_2_head_only_mha_bf16/scores/head_only/extra_pair_scores.jsonl`
- `ref_probe_std_5e`: `experiments/exp5_line_labels/thu_nghiem/5h_do_tren_cap_va_moi/results/b1_probe_qwen25_7b/scores/probe_std/extra_pair_scores.jsonl`

## 0. Có đúng là mô hình cũ không

So điểm PrimeVul của lượt mới với lượt đã lưu, theo từng hàm. Đạt khi mọi hàm đều có ở cả hai file và ít nhất 99% số hàm lệch không quá 0.1 logit (ngưỡng đặt trước khi chạy).

Ghép hàm theo `idx`. Khi hai file không chung `idx` nào (hai lượt đánh số hàm khác kiểu) thì ghép theo nhãn và nội dung hàm; cột "Ghép theo" ghi rõ cách đã dùng.

| Mô hình | Ghép theo | Số hàm (mới / cũ / chung) | Lệch lớn nhất | Lệch trung vị | Tỉ lệ trong ngưỡng | Kết luận |
|---|---|---:|---:|---:|---:|---|
| `modernbert_5a` | nội dung hàm | 1128 / 1128 / 1128 | 0.084 | 0.0058 | 100.0% | đúng mô hình cũ |
| `probe_len_orth_5e` | `idx` | 1128 / 1128 / 1128 | 0.0 | 0.0 | 100.0% | đúng mô hình cũ |
| `ref_probe_std_5e` | `idx` | 1128 / 1128 / 1128 | 0.0 | 0.0 | 100.0% | đúng mô hình cũ |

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
| `modernbert_5a` | -2.2 [-11.1; +4.4] | +0.0 [+0.0; +0.0] | 43.3 [+28.9; +57.8] | 50.0 | 2.2% | +0.378 |
| `probe_len_orth_5e` | +6.7 [+0.0; +15.6] | +6.7 [+0.0; +15.6] | 88.9 [+80.0; +97.8] | 91.1 | 0.0% | -0.323 |
| `lora_5f` | +2.2 [+0.0; +6.7] | +0.0 [+0.0; +0.0] | 61.1 [+47.8; +73.3] | 61.1 | 15.6% | +0.022 |
| `head_only_5f` | +6.7 [+0.0; +15.6] | +2.2 [+0.0; +6.7] | 65.6 [+50.0; +77.8] | 67.8 | 2.2% | +0.202 |
| `ref_probe_std_5e` | +20.0 [+8.9; +33.3] | +26.7 [+13.3; +40.0] | 85.6 [+74.4; +94.4] | 85.6 | 2.2% | -0.192 |

### `e5_post` (n = 45)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -2.2 [-6.7; +0.0] | – | 12.2 [+4.4; +22.2] | – | 2.2% | +1.000 |
| `chars_shorter` | +2.2 [+0.0; +6.7] | – | 87.8 [+77.8; +95.6] | – | 2.2% | -1.000 |
| `modernbert_5a` | -2.2 [-11.1; +4.4] | -2.2 [-6.7; +0.0] | 45.6 [+31.1; +60.0] | 50.0 | 2.2% | +0.318 |
| `probe_len_orth_5e` | +6.7 [+0.0; +15.6] | +4.4 [+0.0; +11.1] | 66.7 [+53.3; +80.0] | 57.8 | 0.0% | -0.574 |
| `lora_5f` | +0.0 [-6.7; +6.7] | +0.0 [+0.0; +0.0] | 52.2 [+37.8; +65.6] | 52.2 | 6.7% | -0.329 |
| `head_only_5f` | +0.0 [-6.7; +6.7] | +2.2 [+0.0; +6.7] | 46.7 [+32.2; +61.1] | 46.7 | 8.9% | -0.005 |
| `ref_probe_std_5e` | +15.6 [+6.7; +26.7] | +8.9 [+0.0; +20.0] | 68.9 [+55.6; +82.2] | 68.9 | 0.0% | -0.381 |

### `e7_pre` (n = 13)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -7.7 [-23.1; +0.0] | – | 7.7 [+0.0; +23.1] | – | 0.0% | +1.000 |
| `chars_shorter` | +7.7 [+0.0; +23.1] | – | 92.3 [+76.9; +100.0] | – | 0.0% | -1.000 |
| `modernbert_5a` | -7.7 [-30.8; +15.4] | +0.0 [+0.0; +0.0] | 53.9 [+30.8; +76.9] | 53.9 | 0.0% | +0.053 |
| `probe_len_orth_5e` | +7.7 [+0.0; +23.1] | +7.7 [+0.0; +23.1] | 76.9 [+53.9; +100.0] | 76.9 | 0.0% | -0.277 |
| `lora_5f` | +7.7 [+0.0; +23.1] | +0.0 [+0.0; +0.0] | 65.4 [+38.5; +88.5] | 73.1 | 7.7% | +0.004 |
| `head_only_5f` | +7.7 [+0.0; +23.1] | +0.0 [+0.0; +0.0] | 73.1 [+49.9; +92.3] | 73.1 | 7.7% | +0.349 |
| `ref_probe_std_5e` | +7.7 [+0.0; +23.1] | +7.7 [+0.0; +23.1] | 76.9 [+53.9; +100.0] | 76.9 | 0.0% | +0.360 |

### `e5_pre` (n = 45)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -2.2 [-6.7; +0.0] | – | 15.6 [+6.7; +25.6] | – | 4.4% | +1.000 |
| `chars_shorter` | +2.2 [+0.0; +6.7] | – | 84.4 [+74.4; +93.3] | – | 4.4% | -1.000 |
| `modernbert_5a` | +2.2 [+0.0; +6.7] | +0.0 [+0.0; +0.0] | 60.0 [+45.6; +73.3] | 64.4 | 4.4% | +0.327 |
| `probe_len_orth_5e` | +2.2 [+0.0; +6.7] | +4.4 [+0.0; +11.1] | 68.9 [+55.6; +82.2] | 66.7 | 0.0% | -0.345 |
| `lora_5f` | +8.9 [+2.2; +17.8] | +0.0 [+0.0; +0.0] | 51.1 [+36.7; +64.4] | 44.4 | 13.3% | -0.256 |
| `head_only_5f` | +2.2 [-4.4; +11.1] | +0.0 [+0.0; +0.0] | 46.7 [+33.3; +60.0] | 42.2 | 13.3% | -0.087 |
| `ref_probe_std_5e` | +6.7 [-2.2; +15.6] | +8.9 [+2.2; +17.8] | 68.9 [+55.6; +82.2] | 64.4 | 0.0% | -0.134 |

### `all_post_90` (n = 90)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | +0.0 [+0.0; +0.0] | – | 10.0 [+4.4; +16.1] | – | 2.2% | +1.000 |
| `chars_shorter` | +0.0 [+0.0; +0.0] | – | 90.0 [+83.9; +95.6] | – | 2.2% | -1.000 |
| `modernbert_5a` | +0.0 [-5.6; +5.6] | -1.1 [-3.3; +0.0] | 44.4 [+34.4; +54.4] | 54.4 | 2.2% | +0.343 |
| `probe_len_orth_5e` | +13.3 [+6.7; +20.0] | +5.6 [+1.1; +11.1] | 77.8 [+68.9; +86.7] | 75.6 | 0.0% | -0.357 |
| `lora_5f` | +2.2 [+0.0; +5.6] | +0.0 [+0.0; +0.0] | 56.7 [+47.2; +66.1] | 56.7 | 11.1% | -0.046 |
| `head_only_5f` | +0.0 [-5.6; +5.6] | +2.2 [+0.0; +5.6] | 56.1 [+46.6; +66.1] | 58.3 | 5.6% | +0.182 |
| `ref_probe_std_5e` | +20.0 [+12.2; +27.8] | +17.8 [+10.0; +26.7] | 77.2 [+68.3; +85.6] | 77.2 | 1.1% | -0.280 |

### `all_148` (n = 148)

| Nhánh | Net@med | Net@t0 | Xếp hạng cặp | Xếp hạng khử độ dài | Cặp hoà điểm | Spearman với log(ký tự) |
|---|---:|---:|---:|---:|---:|---:|
| `chars_longer` | -3.4 [-6.8; -0.7] | – | 11.5 [+7.1; +16.2] | – | 2.7% | +1.000 |
| `chars_shorter` | +3.4 [+0.7; +6.8] | – | 88.5 [+83.8; +92.9] | – | 2.7% | -1.000 |
| `modernbert_5a` | -4.0 [-8.1; -0.7] | -0.7 [-2.0; +0.0] | 50.0 [+42.2; +58.5] | 59.5 | 2.7% | +0.381 |
| `probe_len_orth_5e` | +10.8 [+6.1; +16.2] | +5.4 [+2.0; +9.5] | 75.0 [+68.2; +82.4] | 74.3 | 0.0% | -0.312 |
| `lora_5f` | +1.4 [-2.0; +4.7] | +0.0 [+0.0; +0.0] | 55.7 [+48.6; +63.5] | 55.7 | 11.5% | -0.061 |
| `head_only_5f` | +1.4 [-1.4; +4.0] | +1.4 [+0.0; +3.4] | 54.7 [+47.3; +62.5] | 56.8 | 8.1% | +0.132 |
| `ref_probe_std_5e` | +12.2 [+6.8; +18.2] | +14.2 [+8.8; +20.3] | 74.7 [+67.6; +81.4] | 73.3 | 0.7% | -0.181 |

## 3. Mô hình trừ mốc độ dài, trên cùng cặp

Hiệu dương nghĩa là mô hình hơn luật độ dài. Khoảng tin cậy chứa 0 thì ghi "chưa phân biệt được".

| Nhóm | Mô hình | Trừ luật | Hiệu Net@med | Hiệu xếp hạng | Đọc (theo Net@med) |
|---|---|---|---:|---:|---|
| `e7_post` | `modernbert_5a` | `chars_longer` | +0.0 [-8.9; +8.9] | +35.6 [+18.9; +51.1] | chưa phân biệt được |
| `e7_post` | `modernbert_5a` | `chars_shorter` | -4.4 [-13.3; +4.4] | -48.9 [-65.6; -32.2] | chưa phân biệt được |
| `e7_post` | `probe_len_orth_5e` | `chars_longer` | +8.9 [+2.2; +17.8] | +81.1 [+67.8; +93.3] | hơn |
| `e7_post` | `probe_len_orth_5e` | `chars_shorter` | +4.4 [-4.4; +13.3] | -3.3 [-13.4; +6.7] | chưa phân biệt được |
| `e7_post` | `lora_5f` | `chars_longer` | +4.4 [+0.0; +11.1] | +53.3 [+38.9; +67.8] | chưa phân biệt được |
| `e7_post` | `lora_5f` | `chars_shorter` | +0.0 [-6.7; +6.7] | -31.1 [-45.6; -14.4] | chưa phân biệt được |
| `e7_post` | `head_only_5f` | `chars_longer` | +8.9 [+2.2; +17.8] | +57.8 [+42.2; +73.3] | hơn |
| `e7_post` | `head_only_5f` | `chars_shorter` | +4.4 [-4.4; +13.3] | -26.7 [-43.3; -10.0] | chưa phân biệt được |
| `e7_post` | `ref_probe_std_5e` | `chars_longer` | +22.2 [+11.1; +35.6] | +77.8 [+62.2; +91.1] | hơn |
| `e7_post` | `ref_probe_std_5e` | `chars_shorter` | +17.8 [+6.7; +31.1] | -6.7 [-16.7; +2.2] | hơn |
| `e5_post` | `modernbert_5a` | `chars_longer` | +0.0 [-8.9; +8.9] | +33.3 [+15.6; +50.0] | chưa phân biệt được |
| `e5_post` | `modernbert_5a` | `chars_shorter` | -4.4 [-13.3; +4.4] | -42.2 [-58.9; -25.6] | chưa phân biệt được |
| `e5_post` | `probe_len_orth_5e` | `chars_longer` | +8.9 [+2.2; +17.8] | +54.4 [+34.4; +73.3] | hơn |
| `e5_post` | `probe_len_orth_5e` | `chars_shorter` | +4.4 [-4.4; +13.3] | -21.1 [-33.3; -10.0] | chưa phân biệt được |
| `e5_post` | `lora_5f` | `chars_longer` | +2.2 [-4.4; +11.1] | +40.0 [+21.1; +57.8] | chưa phân biệt được |
| `e5_post` | `lora_5f` | `chars_shorter` | -2.2 [-11.1; +4.4] | -35.6 [-50.0; -22.2] | chưa phân biệt được |
| `e5_post` | `head_only_5f` | `chars_longer` | +2.2 [-4.4; +8.9] | +34.4 [+17.8; +50.0] | chưa phân biệt được |
| `e5_post` | `head_only_5f` | `chars_shorter` | -2.2 [-8.9; +4.4] | -41.1 [-58.9; -22.2] | chưa phân biệt được |
| `e5_post` | `ref_probe_std_5e` | `chars_longer` | +17.8 [+6.7; +28.9] | +56.7 [+36.7; +75.6] | hơn |
| `e5_post` | `ref_probe_std_5e` | `chars_shorter` | +13.3 [+2.2; +24.4] | -18.9 [-32.2; -6.7] | hơn |
| `e7_pre` | `modernbert_5a` | `chars_longer` | +0.0 [-30.8; +46.1] | +46.1 [+23.1; +69.2] | chưa phân biệt được |
| `e7_pre` | `modernbert_5a` | `chars_shorter` | -15.4 [-38.5; +0.0] | -38.5 [-69.2; +0.0] | chưa phân biệt được |
| `e7_pre` | `probe_len_orth_5e` | `chars_longer` | +15.4 [+0.0; +38.5] | +69.2 [+30.8; +100.0] | chưa phân biệt được |
| `e7_pre` | `probe_len_orth_5e` | `chars_shorter` | +0.0 [-23.1; +23.1] | -15.4 [-38.5; +0.0] | chưa phân biệt được |
| `e7_pre` | `lora_5f` | `chars_longer` | +15.4 [+0.0; +38.5] | +57.7 [+26.9; +84.6] | chưa phân biệt được |
| `e7_pre` | `lora_5f` | `chars_shorter` | +0.0 [-23.1; +23.1] | -26.9 [-53.9; +0.0] | chưa phân biệt được |
| `e7_pre` | `head_only_5f` | `chars_longer` | +15.4 [+0.0; +38.5] | +65.4 [+42.3; +88.5] | chưa phân biệt được |
| `e7_pre` | `head_only_5f` | `chars_shorter` | +0.0 [-23.1; +23.1] | -19.2 [-46.1; +7.7] | chưa phân biệt được |
| `e7_pre` | `ref_probe_std_5e` | `chars_longer` | +15.4 [+0.0; +38.5] | +69.2 [+30.8; +100.0] | chưa phân biệt được |
| `e7_pre` | `ref_probe_std_5e` | `chars_shorter` | +0.0 [-23.1; +23.1] | -15.4 [-38.5; +0.0] | chưa phân biệt được |
| `e5_pre` | `modernbert_5a` | `chars_longer` | +4.4 [+0.0; +11.1] | +44.4 [+26.7; +62.2] | chưa phân biệt được |
| `e5_pre` | `modernbert_5a` | `chars_shorter` | +0.0 [-6.7; +6.7] | -24.4 [-40.0; -8.9] | chưa phân biệt được |
| `e5_pre` | `probe_len_orth_5e` | `chars_longer` | +4.4 [+0.0; +11.1] | +53.3 [+33.3; +70.0] | chưa phân biệt được |
| `e5_pre` | `probe_len_orth_5e` | `chars_shorter` | +0.0 [-6.7; +6.7] | -15.6 [-30.0; -1.1] | chưa phân biệt được |
| `e5_pre` | `lora_5f` | `chars_longer` | +11.1 [+2.2; +20.1] | +35.6 [+17.8; +53.3] | hơn |
| `e5_pre` | `lora_5f` | `chars_shorter` | +6.7 [-2.2; +15.6] | -33.3 [-48.9; -17.8] | chưa phân biệt được |
| `e5_pre` | `head_only_5f` | `chars_longer` | +4.4 [-4.4; +13.3] | +31.1 [+11.1; +47.8] | chưa phân biệt được |
| `e5_pre` | `head_only_5f` | `chars_shorter` | +0.0 [-8.9; +8.9] | -37.8 [-53.3; -22.2] | chưa phân biệt được |
| `e5_pre` | `ref_probe_std_5e` | `chars_longer` | +8.9 [-2.2; +22.2] | +53.3 [+32.2; +73.3] | chưa phân biệt được |
| `e5_pre` | `ref_probe_std_5e` | `chars_shorter` | +4.4 [-4.4; +13.3] | -15.6 [-28.9; -2.2] | chưa phân biệt được |
| `all_post_90` | `modernbert_5a` | `chars_longer` | +0.0 [-5.6; +5.6] | +34.4 [+22.8; +46.7] | chưa phân biệt được |
| `all_post_90` | `modernbert_5a` | `chars_shorter` | +0.0 [-6.7; +6.7] | -45.6 [-57.2; -33.9] | chưa phân biệt được |
| `all_post_90` | `probe_len_orth_5e` | `chars_longer` | +13.3 [+6.7; +20.0] | +67.8 [+55.0; +80.6] | hơn |
| `all_post_90` | `probe_len_orth_5e` | `chars_shorter` | +13.3 [+6.7; +20.0] | -12.2 [-20.6; -4.4] | hơn |
| `all_post_90` | `lora_5f` | `chars_longer` | +2.2 [+0.0; +5.6] | +46.7 [+35.0; +58.9] | chưa phân biệt được |
| `all_post_90` | `lora_5f` | `chars_shorter` | +2.2 [+0.0; +5.6] | -33.3 [-43.9; -22.2] | chưa phân biệt được |
| `all_post_90` | `head_only_5f` | `chars_longer` | +0.0 [-5.6; +5.6] | +46.1 [+34.4; +57.8] | chưa phân biệt được |
| `all_post_90` | `head_only_5f` | `chars_shorter` | +0.0 [-5.6; +5.6] | -33.9 [-45.6; -21.7] | chưa phân biệt được |
| `all_post_90` | `ref_probe_std_5e` | `chars_longer` | +20.0 [+12.2; +28.9] | +67.2 [+54.4; +78.9] | hơn |
| `all_post_90` | `ref_probe_std_5e` | `chars_shorter` | +20.0 [+12.2; +28.9] | -12.8 [-21.7; -4.4] | hơn |
| `all_148` | `modernbert_5a` | `chars_longer` | -0.7 [-5.4; +4.0] | +38.5 [+29.4; +48.0] | chưa phân biệt được |
| `all_148` | `modernbert_5a` | `chars_shorter` | -7.4 [-12.2; -3.4] | -38.5 [-47.6; -29.4] | kém |
| `all_148` | `probe_len_orth_5e` | `chars_longer` | +14.2 [+8.8; +20.3] | +63.5 [+53.0; +73.7] | hơn |
| `all_148` | `probe_len_orth_5e` | `chars_shorter` | +7.4 [+2.0; +12.8] | -13.5 [-20.6; -6.4] | hơn |
| `all_148` | `lora_5f` | `chars_longer` | +4.7 [+0.7; +9.5] | +44.3 [+34.1; +53.7] | hơn |
| `all_148` | `lora_5f` | `chars_shorter` | -2.0 [-6.8; +2.0] | -32.8 [-41.6; -24.3] | chưa phân biệt được |
| `all_148` | `head_only_5f` | `chars_longer` | +4.7 [+1.4; +8.8] | +43.2 [+34.1; +52.4] | hơn |
| `all_148` | `head_only_5f` | `chars_shorter` | -2.0 [-6.1; +2.0] | -33.8 [-43.2; -24.7] | chưa phân biệt được |
| `all_148` | `ref_probe_std_5e` | `chars_longer` | +15.5 [+10.1; +22.3] | +63.2 [+53.0; +72.6] | hơn |
| `all_148` | `ref_probe_std_5e` | `chars_shorter` | +8.8 [+2.7; +15.5] | -13.8 [-20.9; -7.1] | hơn |

## 4. Tách theo loại bản vá

Mỗi nhóm chia hai: cặp có bản vá dài hơn bản lỗi và cặp có bản vá ngắn hơn (đếm ký tự; cặp bằng nhau không vào nhóm nào). Net@med dùng trung vị của chính nhóm con. Một mô hình chỉ dựa vào "mã thêm vào" sẽ cao ở nửa đầu và dưới 50% ở nửa sau.

Cách đọc đặt trước (lộ trình, bước B1b): ở nhóm bản vá ngắn hơn, khoảng tin cậy của xếp hạng cặp chứa 50% thì ghi "chưa phân biệt được với đoán mò".

| Nhóm | Loại bản vá | n | Nhánh | Xếp hạng cặp | Net@t0 | Net@med | Đọc (xếp hạng so với 50%) |
|---|---|---:|---|---:|---:|---:|---|
| `e7_post` | bản vá dài hơn | 41 | `chars_longer` | 0.0 [+0.0; +0.0] | – | -2.4 [-7.3; +0.0] | – |
| `e7_post` | bản vá dài hơn | 41 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +2.4 [+0.0; +7.3] | – |
| `e7_post` | bản vá dài hơn | 41 | `modernbert_5a` | 42.7 [+28.1; +56.1] | +0.0 [+0.0; +0.0] | -2.4 [-7.3; +0.0] | chưa phân biệt được với đoán mò |
| `e7_post` | bản vá dài hơn | 41 | `probe_len_orth_5e` | 90.2 [+80.5; +97.6] | +7.3 [+0.0; +17.1] | +7.3 [+0.0; +17.1] | trên 50% |
| `e7_post` | bản vá dài hơn | 41 | `lora_5f` | 61.0 [+47.6; +74.4] | +0.0 [+0.0; +0.0] | +2.4 [+0.0; +7.3] | chưa phân biệt được với đoán mò |
| `e7_post` | bản vá dài hơn | 41 | `head_only_5f` | 64.6 [+50.0; +78.1] | +2.4 [+0.0; +7.3] | +7.3 [+0.0; +17.1] | chưa phân biệt được với đoán mò |
| `e7_post` | bản vá dài hơn | 41 | `ref_probe_std_5e` | 89.0 [+79.3; +97.6] | +29.3 [+17.1; +43.9] | +26.8 [+14.6; +41.5] | trên 50% |
| `e7_post` | bản vá ngắn hơn | 3 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +33.3 [+0.0; +100.0] | – |
| `e7_post` | bản vá ngắn hơn | 3 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | -33.3 [-100.0; +0.0] | – |
| `e7_post` | bản vá ngắn hơn | 3 | `modernbert_5a` | 33.3 [+0.0; +100.0] | +0.0 [+0.0; +0.0] | -33.3 [-100.0; +0.0] | chưa phân biệt được với đoán mò |
| `e7_post` | bản vá ngắn hơn | 3 | `probe_len_orth_5e` | 66.7 [+0.0; +100.0] | +0.0 [+0.0; +0.0] | +33.3 [+0.0; +100.0] | chưa phân biệt được với đoán mò |
| `e7_post` | bản vá ngắn hơn | 3 | `lora_5f` | 83.3 [+50.0; +100.0] | +0.0 [+0.0; +0.0] | +33.3 [+0.0; +100.0] | chưa phân biệt được với đoán mò |
| `e7_post` | bản vá ngắn hơn | 3 | `head_only_5f` | 66.7 [+0.0; +100.0] | +0.0 [+0.0; +0.0] | +33.3 [+0.0; +100.0] | chưa phân biệt được với đoán mò |
| `e7_post` | bản vá ngắn hơn | 3 | `ref_probe_std_5e` | 33.3 [+0.0; +100.0] | +0.0 [+0.0; +0.0] | -33.3 [-100.0; +0.0] | chưa phân biệt được với đoán mò |
| `e5_post` | bản vá dài hơn | 39 | `chars_longer` | 0.0 [+0.0; +0.0] | – | -2.6 [-7.7; +0.0] | – |
| `e5_post` | bản vá dài hơn | 39 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +2.6 [+0.0; +7.7] | – |
| `e5_post` | bản vá dài hơn | 39 | `modernbert_5a` | 47.4 [+32.0; +64.1] | -2.6 [-7.7; +0.0] | -7.7 [-17.9; +0.0] | chưa phân biệt được với đoán mò |
| `e5_post` | bản vá dài hơn | 39 | `probe_len_orth_5e` | 76.9 [+61.5; +89.7] | +5.1 [+0.0; +12.8] | +2.6 [-5.1; +10.3] | trên 50% |
| `e5_post` | bản vá dài hơn | 39 | `lora_5f` | 57.7 [+42.3; +71.8] | +0.0 [+0.0; +0.0] | +0.0 [-7.7; +7.7] | chưa phân biệt được với đoán mò |
| `e5_post` | bản vá dài hơn | 39 | `head_only_5f` | 44.9 [+29.5; +60.3] | +2.6 [+0.0; +7.7] | -2.6 [-7.7; +0.0] | chưa phân biệt được với đoán mò |
| `e5_post` | bản vá dài hơn | 39 | `ref_probe_std_5e` | 76.9 [+64.1; +89.7] | +12.8 [+2.6; +25.6] | +17.9 [+7.7; +30.8] | trên 50% |
| `e5_post` | bản vá ngắn hơn | 5 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +20.0 [+0.0; +60.0] | – |
| `e5_post` | bản vá ngắn hơn | 5 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | -20.0 [-60.0; +0.0] | – |
| `e5_post` | bản vá ngắn hơn | 5 | `modernbert_5a` | 40.0 [+0.0; +80.0] | +0.0 [+0.0; +0.0] | -20.0 [-60.0; +0.0] | chưa phân biệt được với đoán mò |
| `e5_post` | bản vá ngắn hơn | 5 | `probe_len_orth_5e` | 0.0 [+0.0; +0.0] | +0.0 [+0.0; +0.0] | -20.0 [-60.0; +0.0] | dưới 50% |
| `e5_post` | bản vá ngắn hơn | 5 | `lora_5f` | 20.0 [+0.0; +60.0] | +0.0 [+0.0; +0.0] | -20.0 [-60.0; +0.0] | chưa phân biệt được với đoán mò |
| `e5_post` | bản vá ngắn hơn | 5 | `head_only_5f` | 60.0 [+20.0; +100.0] | +0.0 [+0.0; +0.0] | +20.0 [+0.0; +60.0] | chưa phân biệt được với đoán mò |
| `e5_post` | bản vá ngắn hơn | 5 | `ref_probe_std_5e` | 20.0 [+0.0; +60.0] | +0.0 [+0.0; +0.0] | -20.0 [-60.0; +0.0] | chưa phân biệt được với đoán mò |
| `e7_pre` | bản vá dài hơn | 12 | `chars_longer` | 0.0 [+0.0; +0.0] | – | +0.0 [+0.0; +0.0] | – |
| `e7_pre` | bản vá dài hơn | 12 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +0.0 [+0.0; +0.0] | – |
| `e7_pre` | bản vá dài hơn | 12 | `modernbert_5a` | 50.0 [+25.0; +75.0] | +0.0 [+0.0; +0.0] | +0.0 [-25.0; +25.0] | chưa phân biệt được với đoán mò |
| `e7_pre` | bản vá dài hơn | 12 | `probe_len_orth_5e` | 83.3 [+58.3; +100.0] | +8.3 [+0.0; +25.0] | +16.7 [+0.0; +41.7] | trên 50% |
| `e7_pre` | bản vá dài hơn | 12 | `lora_5f` | 66.7 [+41.7; +91.7] | +0.0 [+0.0; +0.0] | +0.0 [+0.0; +0.0] | chưa phân biệt được với đoán mò |
| `e7_pre` | bản vá dài hơn | 12 | `head_only_5f` | 70.8 [+45.8; +95.8] | +0.0 [+0.0; +0.0] | +0.0 [+0.0; +0.0] | chưa phân biệt được với đoán mò |
| `e7_pre` | bản vá dài hơn | 12 | `ref_probe_std_5e` | 83.3 [+58.3; +100.0] | +8.3 [+0.0; +25.0] | +16.7 [+0.0; +41.7] | trên 50% |
| `e7_pre` | bản vá ngắn hơn | 1 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +100.0 [+100.0; +100.0] | – |
| `e7_pre` | bản vá ngắn hơn | 1 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | -100.0 [-100.0; -100.0] | – |
| `e7_pre` | bản vá ngắn hơn | 1 | `modernbert_5a` | 100.0 [+100.0; +100.0] | +0.0 [+0.0; +0.0] | +100.0 [+100.0; +100.0] | trên 50% |
| `e7_pre` | bản vá ngắn hơn | 1 | `probe_len_orth_5e` | 0.0 [+0.0; +0.0] | +0.0 [+0.0; +0.0] | -100.0 [-100.0; -100.0] | dưới 50% |
| `e7_pre` | bản vá ngắn hơn | 1 | `lora_5f` | 50.0 [+50.0; +50.0] | +0.0 [+0.0; +0.0] | +0.0 [+0.0; +0.0] | chưa phân biệt được với đoán mò |
| `e7_pre` | bản vá ngắn hơn | 1 | `head_only_5f` | 100.0 [+100.0; +100.0] | +0.0 [+0.0; +0.0] | +100.0 [+100.0; +100.0] | trên 50% |
| `e7_pre` | bản vá ngắn hơn | 1 | `ref_probe_std_5e` | 0.0 [+0.0; +0.0] | +0.0 [+0.0; +0.0] | -100.0 [-100.0; -100.0] | dưới 50% |
| `e5_pre` | bản vá dài hơn | 37 | `chars_longer` | 0.0 [+0.0; +0.0] | – | -2.7 [-8.1; +0.0] | – |
| `e5_pre` | bản vá dài hơn | 37 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +2.7 [+0.0; +8.1] | – |
| `e5_pre` | bản vá dài hơn | 37 | `modernbert_5a` | 62.2 [+46.0; +78.4] | +0.0 [+0.0; +0.0] | +2.7 [-5.4; +10.8] | chưa phân biệt được với đoán mò |
| `e5_pre` | bản vá dài hơn | 37 | `probe_len_orth_5e` | 75.7 [+62.2; +89.2] | +5.4 [+0.0; +13.5] | +8.1 [+0.0; +18.9] | trên 50% |
| `e5_pre` | bản vá dài hơn | 37 | `lora_5f` | 55.4 [+40.5; +70.3] | +0.0 [+0.0; +0.0] | +8.1 [+0.0; +18.9] | chưa phân biệt được với đoán mò |
| `e5_pre` | bản vá dài hơn | 37 | `head_only_5f` | 50.0 [+35.1; +64.9] | +0.0 [+0.0; +0.0] | +5.4 [+0.0; +13.5] | chưa phân biệt được với đoán mò |
| `e5_pre` | bản vá dài hơn | 37 | `ref_probe_std_5e` | 78.4 [+64.9; +91.9] | +8.1 [+0.0; +16.3] | +2.7 [-5.4; +13.5] | trên 50% |
| `e5_pre` | bản vá ngắn hơn | 6 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +0.0 [+0.0; +0.0] | – |
| `e5_pre` | bản vá ngắn hơn | 6 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | +0.0 [+0.0; +0.0] | – |
| `e5_pre` | bản vá ngắn hơn | 6 | `modernbert_5a` | 50.0 [+16.7; +83.3] | +0.0 [+0.0; +0.0] | +0.0 [-50.0; +50.0] | chưa phân biệt được với đoán mò |
| `e5_pre` | bản vá ngắn hơn | 6 | `probe_len_orth_5e` | 50.0 [+16.7; +83.3] | +0.0 [+0.0; +0.0] | +0.0 [+0.0; +0.0] | chưa phân biệt được với đoán mò |
| `e5_pre` | bản vá ngắn hơn | 6 | `lora_5f` | 33.3 [+0.0; +66.7] | +0.0 [+0.0; +0.0] | +0.0 [-50.0; +50.0] | chưa phân biệt được với đoán mò |
| `e5_pre` | bản vá ngắn hơn | 6 | `head_only_5f` | 33.3 [+0.0; +66.7] | +0.0 [+0.0; +0.0] | +0.0 [+0.0; +0.0] | chưa phân biệt được với đoán mò |
| `e5_pre` | bản vá ngắn hơn | 6 | `ref_probe_std_5e` | 33.3 [+0.0; +66.7] | +16.7 [+0.0; +50.0] | +0.0 [+0.0; +0.0] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá dài hơn | 80 | `chars_longer` | 0.0 [+0.0; +0.0] | – | +0.0 [+0.0; +0.0] | – |
| `all_post_90` | bản vá dài hơn | 80 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +0.0 [+0.0; +0.0] | – |
| `all_post_90` | bản vá dài hơn | 80 | `modernbert_5a` | 45.0 [+33.8; +55.0] | -1.2 [-3.8; +0.0] | +0.0 [-6.2; +6.2] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá dài hơn | 80 | `probe_len_orth_5e` | 83.8 [+75.0; +91.2] | +6.2 [+1.2; +12.5] | +15.0 [+7.5; +22.5] | trên 50% |
| `all_post_90` | bản vá dài hơn | 80 | `lora_5f` | 59.4 [+48.8; +69.4] | +0.0 [+0.0; +0.0] | +2.5 [+0.0; +6.2] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá dài hơn | 80 | `head_only_5f` | 55.0 [+44.4; +65.0] | +2.5 [+0.0; +6.2] | +2.5 [-2.5; +7.5] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá dài hơn | 80 | `ref_probe_std_5e` | 83.1 [+74.4; +90.6] | +21.2 [+12.5; +30.0] | +22.5 [+12.5; +32.5] | trên 50% |
| `all_post_90` | bản vá ngắn hơn | 8 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +0.0 [+0.0; +0.0] | – |
| `all_post_90` | bản vá ngắn hơn | 8 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | +0.0 [+0.0; +0.0] | – |
| `all_post_90` | bản vá ngắn hơn | 8 | `modernbert_5a` | 37.5 [+12.5; +75.0] | +0.0 [+0.0; +0.0] | +0.0 [+0.0; +0.0] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá ngắn hơn | 8 | `probe_len_orth_5e` | 25.0 [+0.0; +50.3] | +0.0 [+0.0; +0.0] | +0.0 [+0.0; +0.0] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá ngắn hơn | 8 | `lora_5f` | 43.8 [+12.5; +75.0] | +0.0 [+0.0; +0.0] | +0.0 [+0.0; +0.0] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá ngắn hơn | 8 | `head_only_5f` | 62.5 [+25.0; +87.5] | +0.0 [+0.0; +0.0] | +0.0 [+0.0; +0.0] | chưa phân biệt được với đoán mò |
| `all_post_90` | bản vá ngắn hơn | 8 | `ref_probe_std_5e` | 25.0 [+0.0; +62.5] | +0.0 [+0.0; +0.0] | -25.0 [-62.5; +0.0] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá dài hơn | 129 | `chars_longer` | 0.0 [+0.0; +0.0] | – | -2.3 [-5.4; +0.0] | – |
| `all_148` | bản vá dài hơn | 129 | `chars_shorter` | 100.0 [+100.0; +100.0] | – | +2.3 [+0.0; +5.4] | – |
| `all_148` | bản vá dài hơn | 129 | `modernbert_5a` | 50.4 [+41.9; +59.3] | -0.8 [-2.3; +0.0] | -2.3 [-6.2; +0.8] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá dài hơn | 129 | `probe_len_orth_5e` | 81.4 [+74.4; +87.6] | +6.2 [+2.3; +10.8] | +11.6 [+6.2; +17.8] | trên 50% |
| `all_148` | bản vá dài hơn | 129 | `lora_5f` | 58.9 [+50.4; +67.0] | +0.0 [+0.0; +0.0] | +2.3 [-0.8; +6.2] | trên 50% |
| `all_148` | bản vá dài hơn | 129 | `head_only_5f` | 55.0 [+46.9; +63.6] | +1.6 [+0.0; +3.9] | +0.8 [-2.3; +4.7] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá dài hơn | 129 | `ref_probe_std_5e` | 81.8 [+75.2; +88.4] | +16.3 [+10.1; +22.5] | +14.7 [+8.5; +20.9] | trên 50% |
| `all_148` | bản vá ngắn hơn | 15 | `chars_longer` | 100.0 [+100.0; +100.0] | – | +6.7 [+0.0; +20.0] | – |
| `all_148` | bản vá ngắn hơn | 15 | `chars_shorter` | 0.0 [+0.0; +0.0] | – | -6.7 [-20.0; +0.0] | – |
| `all_148` | bản vá ngắn hơn | 15 | `modernbert_5a` | 46.7 [+20.0; +73.3] | +0.0 [+0.0; +0.0] | -6.7 [-20.0; +0.0] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá ngắn hơn | 15 | `probe_len_orth_5e` | 33.3 [+13.3; +60.0] | +0.0 [+0.0; +0.0] | +6.7 [+0.0; +20.0] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá ngắn hơn | 15 | `lora_5f` | 40.0 [+20.0; +63.3] | +0.0 [+0.0; +0.0] | +6.7 [-13.3; +26.7] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá ngắn hơn | 15 | `head_only_5f` | 53.3 [+26.7; +80.0] | +0.0 [+0.0; +0.0] | +6.7 [+0.0; +20.0] | chưa phân biệt được với đoán mò |
| `all_148` | bản vá ngắn hơn | 15 | `ref_probe_std_5e` | 26.7 [+6.7; +53.3] | +6.7 [+0.0; +20.0] | -6.7 [-26.7; +13.3] | chưa phân biệt được với đoán mò |
