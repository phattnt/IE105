# Phân tích toán để chọn hướng mức hàm (0 CU)

File sinh tự động bởi `phan_tich_huong_moi.py`. Không sửa tay. Chỉ là khảo sát, không có cổng.

Khung: Net@med ≈ 2·Φ(d/2) − 1 và d = d_z·√(2(1 − ρ)); cổng +14 ứng với d ≥ 0,353.

## A. Nhiễu của 27B có suy nghĩ và dự báo tự nhất quán (trung bình K lần trả lời)

| Nhóm | n cặp | tương quan hai hạt giống | phần nhiễu | Net dự báo K=1 / 4 / ∞ | TB hai hạt giống (đo) |
|---|---:|---:|---:|---|---:|
| `e7_post` | 45 | 0.794 | 0.217 | 20.8 / 22.6 / 23.4 | 20.0 |
| `all_post_90` | 90 | 0.817 | 0.187 | 12.8 / 13.8 / 14.2 | 6.7 |
| `all_148` | 148 | 0.8 | 0.202 | 9.4 / 10.2 / 10.5 | 1.4 |

Dự báo dùng chênh lệch trung bình đo trên chính các cặp này (đã gồm phần may của hạt giống 0), nên là cận trên.

## B. Gộp tuyến tính (Fisher LDA), kiểm chéo bỏ-một-cặp trên 148 cặp

| Bộ gộp | Nhóm | Net@med [CI] | d | d_z | ρ |
|---|---|---:|---:|---:|---:|
| `lda_all_models_loo` | `e7_post` | +37.8 [17.78, 53.33] | 0.816 | 0.608 | 0.099 |
| `lda_all_models_loo` | `all_post_90` | +20.0 [8.89, 33.33] | 0.545 | 0.456 | 0.298 |
| `lda_all_models_loo` | `all_148` | +9.5 [2.03, 19.59] | 0.369 | 0.346 | 0.436 |
| `lda_without_length_loo` | `e7_post` | +37.8 [17.78, 53.33] | 0.83 | 0.609 | 0.07 |
| `lda_without_length_loo` | `all_post_90` | +22.2 [11.08, 34.44] | 0.546 | 0.456 | 0.291 |
| `lda_without_length_loo` | `all_148` | +16.2 [5.41, 22.97] | 0.366 | 0.344 | 0.44 |

## C. Từng mô hình (d, d_z, ρ, Net@med)

| Mô hình | Nhóm | d | d_z | ρ | Net@med |
|---|---|---:|---:|---:|---:|
| `modernbert_5a` | `e7_post` | -0.048 | -0.132 | 0.934 | -2.2 |
| `modernbert_5a` | `all_148` | -0.035 | -0.135 | 0.965 | -4.1 |
| `probe_len_orth_5e` | `e7_post` | 0.227 | 0.894 | 0.968 | +6.7 |
| `probe_len_orth_5e` | `all_148` | 0.134 | 0.64 | 0.979 | +10.8 |
| `lora_5f` | `e7_post` | 0.054 | 0.363 | 0.989 | +2.2 |
| `lora_5f` | `all_148` | 0.043 | 0.268 | 0.987 | +1.4 |
| `head_only_5f` | `e7_post` | 0.066 | 0.202 | 0.955 | +6.7 |
| `head_only_5f` | `all_148` | 0.013 | 0.051 | 0.971 | +1.4 |
| `q27b_direct_s0` | `e7_post` | 0.087 | 0.283 | 0.958 | +6.7 |
| `q27b_direct_s0` | `all_148` | 0.042 | 0.157 | 0.965 | -4.1 |
| `q27b_cot_s0` | `e7_post` | 0.621 | 0.628 | 0.516 | +33.3 |
| `q27b_cot_s0` | `all_148` | 0.288 | 0.334 | 0.641 | +4.1 |
| `q27b_cot_s1` | `e7_post` | 0.435 | 0.475 | 0.585 | +15.6 |
| `q27b_cot_s1` | `all_148` | 0.185 | 0.216 | 0.644 | +1.4 |
| `log_chars` | `e7_post` | -0.065 | -0.763 | 0.996 | -2.2 |
| `log_chars` | `all_148` | -0.069 | -0.602 | 0.994 | -3.4 |

## D. Kiểm ngoài mẫu: khớp trên 148 cặp, chấm 145 cặp `ext`

| Bộ gộp | trọng số | Net@med ext [CI] | d | d_z | ρ |
|---|---|---:|---:|---:|---:|
| `e1_direct_s0+e1_cot_s0` | [-0.248, 0.431] | -2.1 [-9.66, 8.97] | 0.172 | 0.146 | 0.314 |
| `e1_direct_s0+e1_cot_s0+log_chars` | [-0.229, 0.445, -0.111] | +2.1 [-4.83, 13.1] | 0.203 | 0.176 | 0.343 |
| `e1_cot_s0+log_chars` | [0.296, -0.134] | +4.8 [-2.07, 13.79] | 0.217 | 0.237 | 0.587 |

`cot_s0` một mình trên ext: Net@med +2.1, d 0.176, d_z 0.196, ρ 0.6.

## E. Xếp hạng ưu tiên (gộp bản lỗi và bản vá, nền 50%)

| Bộ | Cách chấm | % bản lỗi trong top 5% / 10% / 20% | AUC |
|---|---|---|---:|
| `ext145` | `cot_s0` | 64.3 / 72.4 / 63.8 | 0.541 |
| `ext145` | `direct_s0` | 57.1 / 51.7 / 53.4 | 0.529 |
| `ext145` | `shorter_is_vuln` | 57.1 / 58.6 / 55.2 | 0.521 |
| `e7_post_190` | `cot_s0` | 68.4 / 71.1 / 68.4 | 0.564 |
| `e7_post_190` | `direct_s0` | 57.9 / 60.5 / 51.3 | 0.526 |
| `e7_post_190` | `shorter_is_vuln` | 57.9 / 52.6 / 56.6 | 0.52 |
