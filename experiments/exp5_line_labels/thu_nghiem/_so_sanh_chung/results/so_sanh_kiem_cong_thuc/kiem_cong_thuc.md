# Kiểm lại các công thức giải thích mức hàm bằng dữ liệu đã lưu

Sinh bởi `check_pair_math.py`. Không sửa tay; sửa script rồi chạy lại. Chỉ đọc file điểm đã lưu, 0 CU.
Ký hiệu: `d` = (trung bình điểm bản lỗi − bản vá) / độ lệch chuẩn gộp; `rho` = tương quan điểm hai bản của một cặp.
Khoảng tin cậy 95% lấy mẫu lại theo cặp. "Rời" = điểm có dưới 20 giá trị khác nhau (mô hình chuẩn không áp được).

## 1. Mô hình chuẩn hai biến so với số đo (564 cặp test PrimeVul)

Dự đoán: Net@med = 2·Φ(d/2) − 1; xếp hạng cặp = Φ(d/√(2(1−rho))); độ nhạy tính bằng tích phân chuẩn hai biến.

| Nhánh | d | rho | d_z | Net@med đo [CI] | dự đoán | Độ nhạy đo [CI] | dự đoán | arccos(rho)/π | Xếp hạng đo [CI] | dự đoán | Hoà % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `length_only` | +0.062 | 0.9922 | +0.49 | +1.4 [+0.2; +2.8] | +2.5 | 2.5 [1.4; 3.9] | 4.5 | 4.0 | 76.4 [72.9; 79.8] | 69.1 | 2.5 |
| `tfidf_word` | +0.140 | 0.9522 | +0.45 | +3.2 [+1.2; +5.3] | +5.6 | 6.0 [4.3; 8.0] | 10.8 | 9.9 | 73.7 [70.0; 77.1] | 67.5 | 4.1 |
| `mbert_pv1` | -0.019 | 0.9236 | -0.05 | -1.6 [-3.7; +0.4] | -0.7 | 5.9 [3.9; 7.8] | 12.5 | 12.5 | 47.6 [44.1; 51.6] | 48.1 | 11.2 |
| `q25_zero_shot` | +0.006 | 0.9567 | +0.02 | +1.4 [-0.7; +3.5] | +0.2 | 7.1 [5.1; 9.2] | 9.4 | 9.4 | 51.3 [47.3; 55.2] | 50.8 | 9.8 |
| `q25_probe_std` | +0.269 | 0.8691 | +0.53 | +10.6 [+7.8; +13.5] | +10.7 | 12.1 [9.2; 14.7] | 18.6 | 16.5 | 77.5 [74.5; 80.9] | 70.1 | 5.7 |
| `q25_probe_pair` | +0.156 | 0.9726 | +0.65 | +6.0 [+4.1; +8.2] | +6.2 | 6.0 [4.1; 8.2] | 9.1 | 7.5 | 83.0 [79.8; 86.0] | 74.8 | 5.7 |
| `q25_probe_lenorth` | +0.131 | 0.9740 | +0.57 | +6.7 [+4.8; +9.0] | +5.2 | 7.1 [5.1; 9.4] | 8.4 | 7.3 | 77.2 [73.8; 80.9] | 71.7 | 0.2 |
| `q25_probe_mixed` | +0.040 | 0.9770 | +0.18 | +1.8 [+0.0; +3.7] | +1.6 | 5.3 [3.5; 7.3] | 7.0 | 6.8 | 60.3 [56.5; 64.1] | 57.3 | 5.7 |
| `q25_mlp_lenorth` | +0.169 | 0.9346 | +0.47 | +5.0 [+3.0; +6.9] | +6.7 | 6.4 [4.4; 8.3] | 12.8 | 11.6 | 72.3 [68.7; 76.0] | 68.0 | 0.2 |
| `q35_plain` | +0.101 | 0.4880 | +0.10 | +6.4 [+2.1; +11.0] | +4.0 | 29.4 [25.5; 33.0] | 33.9 | 33.8 | 54.4 [50.7; 58.0] | 54.0 | 24.5 |
| `q35_audit` | +0.134 | 0.2351 | +0.11 | +11.0 [+6.6; +15.8] | +5.3 | 35.8 [31.7; 39.7] | 42.6 | 42.4 | 56.7 [53.4; 59.8] | 54.3 | 34.0 |
| `q35_audit_hint` (rời) | +0.136 | 0.3132 | +0.12 | +7.3 [+2.8; +11.5] | +5.4 | 30.0 [26.4; 33.7] | 40.1 | 39.9 | 54.7 [51.6; 57.7] | 54.6 | 39.9 |
| `q35_audit_rand` (rời) | +0.130 | 0.2246 | +0.10 | +4.4 [-0.4; +8.9] | +5.2 | 31.7 [27.8; 35.8] | 43.0 | 42.8 | 54.6 [51.4; 57.9] | 54.2 | 37.9 |
| `q35_ctx_none` | +0.175 | 0.3005 | +0.15 | +9.6 [+5.0; +14.4] | +7.0 | 35.1 [31.2; 39.2] | 40.6 | 40.3 | 56.1 [52.9; 59.6] | 55.9 | 34.9 |
| `q35_ctx_real` | +0.140 | 0.3559 | +0.12 | +9.8 [+5.0; +14.9] | +5.6 | 38.1 [33.9; 42.4] | 38.6 | 38.4 | 55.6 [52.3; 58.9] | 54.9 | 31.0 |
| `q35_ctx_fake` | +0.114 | 0.2495 | +0.09 | +5.3 [+0.5; +10.1] | +4.5 | 35.8 [31.9; 39.9] | 42.1 | 42.0 | 54.5 [51.2; 58.0] | 53.7 | 28.9 |
| `openvul_plain` (rời) | +0.200 | 0.3537 | +0.18 | +4.4 [-0.5; +9.2] | +8.0 | 34.2 [30.3; 37.9] | 39.0 | 38.5 | 55.7 [52.5; 58.6] | 57.0 | 34.8 |
| `openvul_audit` (rời) | +0.071 | 0.3009 | +0.06 | +0.7 [-3.5; +5.0] | +2.8 | 29.1 [25.4; 33.0] | 40.3 | 40.3 | 50.8 [47.3; 54.4] | 52.4 | 30.7 |
| `openvul_audit_hint` (rời) | +0.167 | 0.3418 | +0.15 | +5.5 [+0.9; +10.3] | +6.6 | 35.6 [31.9; 39.5] | 39.2 | 38.9 | 55.1 [51.8; 58.5] | 55.8 | 32.8 |
| `lora_5f` | +0.039 | 0.9857 | +0.23 | +1.1 [-0.4; +3.0] | +1.6 | 3.9 [2.3; 5.5] | 5.5 | 5.4 | 61.2 [57.5; 64.7] | 59.1 | 17.0 |
| `head_only_5f` | +0.029 | 0.9682 | +0.11 | +0.4 [-1.4; +2.3] | +1.1 | 4.6 [3.0; 6.4] | 8.1 | 8.0 | 57.3 [53.4; 60.9] | 54.5 | 11.7 |

Trên 16 nhánh điểm liên tục: dự đoán nằm trong khoảng tin cậy của số đo ở 14 nhánh (Net@med), 3 nhánh (độ nhạy), 10 nhánh (xếp hạng). Sai số tuyệt đối trung bình: 1.6 / 4.0 / 3.3 điểm.

`d_z` = trung bình (sv − sf) / độ lệch chuẩn của (sv − sf): cỡ hiệu ứng **trong cặp**. Liên hệ: d = d_z · √(2(1 − rho)).

## 2. Net@med đi theo d hay theo rho

Tương quan hạng giữa các nhánh liên tục: Net@med với d = +0.77; Net@med với rho = -0.60; độ nhạy với rho = -0.87; d với rho = -0.39; xếp hạng với d_z = +0.97. Tương quan riêng phần: Net@med với d khi giữ rho = +0.73; Net@med với rho khi giữ d = -0.52 (16 nhánh, chỉ để tham khảo).

d cần theo mô hình: Net@med +10 → d ≥ 0.251; Net@med +14 → d ≥ 0.353; Net@med +25 → d ≥ 0.637; Net@med +44.4 → d ≥ 1.178.

Trên cặp vá mới (điểm của mô hình cục bộ là điểm liên tục; của giám khảo LLM mạnh là xác suất p nó tự khai, Chặng A). Các dòng `*_5e` và `modernbert_5a` lấy từ lượt B1 (5h); `probe_std_5e`, `probe_pair_margin_5e`, `length_only_5e` là dòng tham khảo:

| Nhánh | Nhóm | n | d | rho | d_z | Xếp hạng | Net@med đo | Net@med dự đoán từ d | Net theo phán quyết |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `lora_5f` | e7_post | 45 | +0.055 | 0.989 | +0.37 | 61.1 | +2.2 | +2.2 | – |
| `lora_5f` | e5_post | 45 | +0.041 | 0.984 | +0.23 | 52.2 | +0.0 | +1.6 | – |
| `head_only_5f` | e7_post | 45 | +0.066 | 0.955 | +0.20 | 65.6 | +6.7 | +2.6 | – |
| `head_only_5f` | e5_post | 45 | -0.029 | 0.971 | -0.12 | 46.7 | +0.0 | -1.1 | – |
| `modernbert_5a` | e7_post | 45 | -0.049 | 0.934 | -0.13 | 43.3 | -2.2 | -1.9 | – |
| `modernbert_5a` | e5_post | 45 | -0.042 | 0.959 | -0.15 | 45.6 | -2.2 | -1.7 | – |
| `probe_len_orth_5e` | e7_post | 45 | +0.230 | 0.968 | +0.90 | 88.9 | +6.7 | +9.1 | – |
| `probe_len_orth_5e` | e5_post | 45 | +0.106 | 0.981 | +0.54 | 66.7 | +6.7 | +4.2 | – |
| `probe_std_5e` | e7_post | 45 | +0.372 | 0.912 | +0.89 | 85.6 | +20.0 | +14.7 | – |
| `probe_std_5e` | e5_post | 45 | +0.276 | 0.863 | +0.53 | 68.9 | +15.6 | +11.0 | – |
| `probe_pair_margin_5e` | e7_post | 45 | +0.245 | 0.963 | +0.89 | 85.6 | +11.1 | +9.8 | – |
| `probe_pair_margin_5e` | e5_post | 45 | +0.163 | 0.978 | +0.75 | 84.4 | +2.2 | +6.5 | – |
| `length_only_5e` | e7_post | 45 | +0.068 | 0.995 | +0.70 | 85.6 | +2.2 | +2.7 | – |
| `length_only_5e` | e5_post | 45 | +0.094 | 0.989 | +0.59 | 76.7 | +2.2 | +3.8 | – |
| `llm_manh:e7_post_code` | e7_post | 45 | +1.124 | 0.228 | +0.90 | 83.3 | +42.2 | +42.6 | +44.4 |
| `llm_manh:e5_post_code` | e5_post | 45 | +0.528 | 0.337 | +0.45 | 66.7 | +17.8 | +20.8 | +20.0 |

## 3. Cặp hoà điểm và việc cắt ở 2048 token

"Vá sau chỗ cắt" = dòng đầu tiên khác nhau nằm sau dòng cuối mà mô hình Qwen còn đọc được ở bản lỗi (theo `qwen_line_occlusion_scores.jsonl` của 5f): 33 / 564 cặp; bản lỗi bị cắt: 100 cặp. Với ModernBERT (cửa sổ khác) cột này chỉ để tham khảo.

| Nhánh | Hoà / n | Hoà trong nhóm vá sau chỗ cắt | Hoà ở các cặp còn lại | trong đó bản lỗi bị cắt | Số giá trị điểm khác nhau / số hàm |
|---|---:|---:|---:|---:|---:|
| `length_only` | 14 / 564 | 1 / 33 | 13 / 531 | 3 | 1112 / 1128 |
| `tfidf_word` | 23 / 564 | 1 / 33 | 22 / 531 | 1 | 1100 / 1128 |
| `mbert_pv1` | 63 / 564 | 17 / 33 | 46 / 531 | 8 | 359 / 1128 |
| `q25_zero_shot` | 55 / 564 | 33 / 33 | 22 / 531 | 1 | 711 / 1128 |
| `q25_probe_std` | 32 / 564 | 32 / 33 | 0 / 531 | 0 | 1094 / 1128 |
| `q25_probe_pair` | 32 / 564 | 32 / 33 | 0 / 531 | 0 | 1094 / 1128 |
| `q25_probe_lenorth` | 1 / 564 | 1 / 33 | 0 / 531 | 0 | 1125 / 1128 |
| `q25_probe_mixed` | 32 / 564 | 32 / 33 | 0 / 531 | 0 | 1094 / 1128 |
| `q25_mlp_lenorth` | 1 / 564 | 1 / 33 | 0 / 531 | 0 | 1125 / 1128 |
| `q35_plain` | 138 / 564 | 8 / 33 | 130 / 531 | 20 | 26 / 1128 |
| `q35_audit` | 192 / 564 | 10 / 33 | 182 / 531 | 25 | 21 / 1128 |
| `q35_ctx_none` | 197 / 564 | 11 / 33 | 186 / 531 | 21 | 20 / 1128 |
| `q35_ctx_real` | 175 / 564 | 14 / 33 | 161 / 531 | 23 | 21 / 1128 |
| `q35_ctx_fake` | 163 / 564 | 10 / 33 | 153 / 531 | 21 | 21 / 1128 |
| `lora_5f` | 96 / 564 | 33 / 33 | 63 / 531 | 18 | 387 / 1128 |
| `head_only_5f` | 66 / 564 | 33 / 33 | 33 / 531 | 4 | 481 / 1128 |

## 4. "Pha loãng": chênh điểm trong cặp theo phần hàm bị sửa

Chỉ các cặp không thuộc nhóm vá sau chỗ cắt. Phần bị sửa = số dòng khác nhau / tổng số dòng hai bản. Chênh = |sv − sf| / độ lệch chuẩn gộp. Giả thuyết pha loãng dự đoán độ dốc log–log của (chênh²/2) theo phần bị sửa bằng 2.

| Nhánh | n | Spearman(chênh, phần bị sửa) [CI] | với số dòng sửa | với tổng số dòng | Độ dốc log–log [CI] |
|---|---:|---:|---:|---:|---:|
| `mbert_pv1` | 531 | +0.37 [+0.28; +0.45] | +0.25 | -0.20 | +0.42 [+0.17; +0.90] |
| `q25_probe_std` | 531 | +0.58 [+0.52; +0.63] | +0.29 | -0.45 | +1.49 [+1.27; +1.65] |
| `q25_probe_pair` | 531 | +0.61 [+0.56; +0.67] | +0.37 | -0.41 | +1.39 [+1.21; +1.50] |
| `q25_probe_lenorth` | 531 | +0.54 [+0.48; +0.60] | +0.38 | -0.32 | +1.28 [+1.10; +1.41] |
| `q25_mlp_lenorth` | 531 | +0.52 [+0.46; +0.58] | +0.29 | -0.35 | +1.40 [+1.19; +1.54] |
| `lora_5f` | 531 | +0.50 [+0.44; +0.57] | +0.30 | -0.32 | +1.28 [+1.04; +1.47] |
| `head_only_5f` | 531 | +0.43 [+0.36; +0.50] | +0.27 | -0.26 | +0.48 [+0.26; +0.92] |

Chênh trung vị theo năm nhóm phần bị sửa (từ ít tới nhiều):

| Nhánh | nhóm 1 | nhóm 2 | nhóm 3 | nhóm 4 | nhóm 5 |
|---|---:|---:|---:|---:|---:|
| `mbert_pv1` | 0.028 (sửa 0.7%) | 0.034 (sửa 2.3%) | 0.035 (sửa 4.0%) | 0.058 (sửa 8.1%) | 0.134 (sửa 19.0%) |
| `q25_probe_std` | 0.036 (sửa 0.7%) | 0.092 (sửa 2.3%) | 0.178 (sửa 4.0%) | 0.269 (sửa 8.1%) | 0.415 (sửa 19.0%) |
| `q25_probe_pair` | 0.027 (sửa 0.7%) | 0.067 (sửa 2.3%) | 0.121 (sửa 4.0%) | 0.170 (sửa 8.1%) | 0.333 (sửa 19.0%) |
| `q25_probe_lenorth` | 0.028 (sửa 0.7%) | 0.067 (sửa 2.3%) | 0.101 (sửa 4.0%) | 0.145 (sửa 8.1%) | 0.295 (sửa 19.0%) |
| `q25_mlp_lenorth` | 0.030 (sửa 0.7%) | 0.074 (sửa 2.3%) | 0.164 (sửa 4.0%) | 0.201 (sửa 8.1%) | 0.276 (sửa 19.0%) |
| `lora_5f` | 0.016 (sửa 0.7%) | 0.040 (sửa 2.3%) | 0.061 (sửa 4.0%) | 0.075 (sửa 8.1%) | 0.142 (sửa 19.0%) |
| `head_only_5f` | 0.026 (sửa 0.7%) | 0.028 (sửa 2.3%) | 0.042 (sửa 4.0%) | 0.085 (sửa 8.1%) | 0.141 (sửa 19.0%) |

Hiệu có dấu (sv − sf) / độ lệch chuẩn gộp, trung bình theo nhóm, và xếp hạng cặp trong nhóm:

| Nhánh | nhóm 1 | nhóm 2 | nhóm 3 | nhóm 4 | nhóm 5 |
|---|---:|---:|---:|---:|---:|
| `mbert_pv1` | +0.019 (hạng 44) | +0.022 (hạng 52) | -0.014 (hạng 47) | +0.004 (hạng 50) | -0.126 (hạng 45) |
| `q25_probe_std` | +0.046 (hạng 74) | +0.144 (hạng 81) | +0.279 (hạng 81) | +0.361 (hạng 77) | +0.597 (hạng 83) |
| `q25_probe_pair` | +0.034 (hạng 79) | +0.080 (hạng 86) | +0.143 (hạng 91) | +0.186 (hạng 78) | +0.385 (hạng 92) |
| `q25_probe_lenorth` | +0.030 (hạng 76) | +0.076 (hạng 78) | +0.129 (hạng 84) | +0.178 (hạng 84) | +0.279 (hạng 82) |
| `q25_mlp_lenorth` | +0.035 (hạng 74) | +0.101 (hạng 76) | +0.206 (hạng 75) | +0.256 (hạng 78) | +0.299 (hạng 74) |
| `lora_5f` | +0.005 (hạng 61) | +0.030 (hạng 62) | +0.044 (hạng 63) | +0.050 (hạng 61) | +0.076 (hạng 62) |
| `head_only_5f` | +0.020 (hạng 57) | +0.053 (hạng 61) | +0.045 (hạng 62) | +0.060 (hạng 62) | -0.026 (hạng 47) |

## 5. ModernBERT (5a): gộp max và bản vá thêm dòng

Điểm hàm đúng bằng max điểm dòng ở 100.0% trong 1126 hàm. Spearman(điểm hàm, log số dòng) = +0.33. Độ lệch chuẩn: điểm dòng 1.379, điểm hàm 0.906. 9.2% số dòng không có điểm (giá trị đánh dấu −1e9: dòng trống hoặc ngoài cửa sổ) và bị bỏ khỏi các cột về dòng.

| Nhóm cặp | n | Xếp hạng cặp [CI] | Dòng cao nhất của bản vá là dòng thêm | Dòng không đổi: đổi điểm trung bình | max trên dòng không đổi không thấp hơn max bản lỗi | Dòng cao nhất của bản lỗi (nếu còn): đổi điểm [CI] | bị hạ điểm |
|---|---:|---:|---:|---:|---:|---:|---:|
| mọi cặp | 564 | 47.6 [44.1; 51.6] | 20.2% | 0.077 | 49.6% | -0.025 [-0.040; -0.012] (n=487) | 45.6% |
| bản vá chỉ thêm dòng | 183 | 45.6 [38.5; 52.5] | 8.2% | 0.077 | 54.6% | -0.022 [-0.041; -0.004] (n=183) | 48.1% |
| bản vá có xoá hoặc sửa dòng | 381 | 48.6 [44.0; 53.3] | 26.0% | 0.077 | 47.2% | -0.027 [-0.050; -0.007] (n=304) | 44.1% |

## 6. Đẳng thức nối VD-S với Net

recall × 695 = 564 × Net + (số bản vá bị báo) + 131 × recall hàm lẻ. Trên 27 dòng của `e3_vds_coupling.out.txt`: sai lệch lớn nhất 0.10 điểm recall (file gốc làm tròn 0.1). Chặn trên dùng ngân sách báo động giả: vượt quá 0.5 điểm ở 0 dòng (recall − chặn lớn nhất +0.30; số báo động giả vượt ngân sách nhiều nhất +0.2 hàm, do điểm trùng ngưỡng).

Sàn của VD-S khi Net = 0 và bắt hết hàm lỗi lẻ: FPR 0.5% → FNR ≥ 63.0%; FPR 1.0% → FNR ≥ 44.9%; FPR 5.0% → FNR ≥ 0.0%.

## 7. Chặn Net ≤ TV ≤ √(2·I)

20000 cặp phân phối ngẫu nhiên: 0 lần vi phạm; TV / √(2·I) lớn nhất 1.000. Chặn đúng, nhưng I không đo được trên dữ liệu; chỉ có chiều ngược: một bộ chấm đạt Net thì I ≥ Net²/2. Net +14 → I ≥ 0.0098 nat; Net +26.7 → I ≥ 0.0356 nat; Net +44.4 → I ≥ 0.0986 nat.

## 8. Mô hình tích luỹ báo nhầm 1 − (1 − q)^K trên LLM nhỏ

K = số lời gọi hàm nhạy cảm + số biểu thức chỉ số mảng trong hàm (biểu thức của e4). Báo = điểm > 0. Ba mô hình: không sàn (K = 0 thì không báo), có sàn q0, và tỉ lệ hằng. Hợp lý log càng gần 0 càng khớp.

| Nhánh | Bản | n | Tỉ lệ báo | Spearman(báo, K) [CI] | Spearman(báo, ký tự) | q không sàn | LL không sàn | q0, q có sàn | LL có sàn | LL hằng |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `q35_plain` | bản vá | 564 | 71.3% | +0.24 [+0.16; +0.32] | +0.14 | 0.200 | -1618.7 | 0.66, 0.0200 | -329.8 | -338.2 |
| `q35_plain` | bản lỗi | 564 | 75.7% | +0.25 [+0.17; +0.33] | +0.10 | 0.251 | -1728.3 | 0.70, 0.0282 | -303.4 | -312.7 |
| `q35_audit` | bản vá | 564 | 73.6% | +0.08 [-0.01; +0.17] | +0.01 | 0.141 | -2036.9 | 0.72, 0.0040 | -324.8 | -325.6 |
| `q35_audit` | bản lỗi | 564 | 78.7% | +0.06 [-0.03; +0.14] | -0.11 | 0.158 | -2157.5 | 0.78, 0.0040 | -291.1 | -291.9 |
| `q35_ctx_none` | bản vá | 564 | 82.3% | +0.05 [-0.03; +0.14] | -0.03 | 0.224 | -2207.6 | 0.82, 0.0016 | -263.4 | -263.5 |
| `q35_ctx_none` | bản lỗi | 564 | 88.3% | +0.06 [-0.02; +0.14] | +0.00 | 0.316 | -2370.2 | 0.88, 0.0089 | -202.3 | -203.6 |
| `openvul_plain` | bản vá | 564 | 61.3% | +0.15 [+0.07; +0.23] | -0.01 | 0.112 | -1565.1 | 0.60, 0.0014 | -376.2 | -376.3 |
| `openvul_plain` | bản lỗi | 564 | 70.7% | +0.16 [+0.08; +0.24] | +0.02 | 0.158 | -1820.9 | 0.68, 0.0126 | -335.8 | -340.9 |
| `openvul_audit` | bản vá | 564 | 75.0% | +0.07 [-0.01; +0.15] | -0.01 | 0.178 | -2021.0 | 0.74, 0.0071 | -314.6 | -317.2 |
| `openvul_audit` | bản lỗi | 564 | 78.0% | +0.06 [-0.02; +0.13] | -0.09 | 0.200 | -2184.5 | 0.78, 0.0025 | -296.7 | -297.1 |

Tỉ lệ báo trên bản vá theo năm nhóm K (đo / dự đoán không sàn / dự đoán có sàn):

| Nhánh | nhóm 1 | nhóm 2 | nhóm 3 | nhóm 4 | nhóm 5 |
|---|---:|---:|---:|---:|---:|
| `q35_plain` | K≈0: 62 / 0 / 66 | K≈0: 54 / 10 / 66 | K≈3: 78 / 43 / 68 | K≈6: 81 / 76 / 70 | K≈26: 81 / 99 / 82 |
| `q35_audit` | K≈0: 70 / 0 / 72 | K≈0: 68 / 7 / 72 | K≈3: 75 / 32 / 72 | K≈6: 79 / 63 / 73 | K≈26: 77 / 96 / 76 |
| `q35_ctx_none` | K≈0: 79 / 0 / 82 | K≈0: 79 / 11 / 82 | K≈3: 84 / 47 / 82 | K≈6: 87 / 80 / 82 | K≈26: 82 / 99 / 83 |
| `openvul_plain` | K≈0: 53 / 0 / 60 | K≈0: 52 / 6 / 60 | K≈3: 67 / 26 / 60 | K≈6: 70 / 55 / 60 | K≈26: 66 / 93 / 63 |
| `openvul_audit` | K≈0: 72 / 0 / 74 | K≈0: 70 / 9 / 74 | K≈3: 80 / 39 / 74 | K≈6: 73 / 72 / 75 | K≈26: 79 / 98 / 80 |

## 9. Điểm có bị kéo về 0 không

| Nhánh | Trung bình bản lỗi | Trung bình bản vá | Độ lệch chuẩn gộp | Trung vị | % điểm > 0 | % điểm trong ±0,25 độ lệch chuẩn quanh 0 |
|---|---:|---:|---:|---:|---:|---:|
| `lora_5f` | -1.877 | -1.915 | 0.987 | -1.965 | 3.0 | 3.1 |
| `head_only_5f` | -1.619 | -1.651 | 1.106 | -1.480 | 2.2 | 6.6 |
| `q25_probe_lenorth` | -0.371 | -1.303 | 7.134 | -1.009 | 44.7 | 19.5 |
| `mbert_pv1` | -1.865 | -1.848 | 0.907 | -1.867 | 2.6 | 1.5 |

## 10. Cỡ mẫu

Số cặp cần để một hiệu thật +10 điểm Net có lực 80% ở mức 5% hai phía: n = (2,80 × độ lệch chuẩn từng cặp / 0,10)².

| Đại lượng | n hiện có | Độ lệch chuẩn từng cặp | Sai số chuẩn ở n đó (điểm) | n cần |
|---|---:|---:|---:|---:|
| Net của một nhánh: e7_post_code | 45 | 0.579 | 8.6 | 264 |
| Net của một nhánh: e5_post_code | 45 | 0.499 | 7.4 | 196 |
| hiệu hai nhánh trên cùng cặp: e7_post_ctx - e7_post_code | 45 | 0.605 | 9.0 | 287 |
| hiệu hai nhánh trên cùng cặp: e7_post_ctx - e7_post_fakectx | 45 | 0.640 | 9.5 | 322 |
| hiệu hai nhánh trên cùng cặp: e5_post_ctx - e5_post_code | 45 | 0.680 | 10.1 | 363 |

## Nguồn

- `inputs/pv_test_pairs.jsonl` (564 cặp test PrimeVul, có mã)
- `primevul_test_scores.jsonl` của từng nhánh (danh sách ở `thu_nghiem/5g_cham_mu_llm_manh/e1_cross_arm.py`, thêm hai nhánh 5f)
- `thu_nghiem/5f_qwen7b_tang2_lora/results/gd3_2_lora_siamese_bf16/qwen_line_occlusion_scores.jsonl` (dòng nào còn trong cửa sổ 2048 token)
- `thu_nghiem/5a_modernbert_dinh_vi_dong/results/eval_pv1_best/primevul_pair_lines.jsonl` (điểm từng dòng)
- `thu_nghiem/5g_cham_mu_llm_manh/e3_vds_coupling.out.txt`, `changa_out/`, `changa_keys/` (chỉ dùng để chấm)
- `extra_pair_scores.jsonl` của hai lượt 5f và của hai lượt B1 trong 5h (148 cặp vá mới)
- B = 1000 (mục 4 và 8: 500), hạt giống 0
