# F1 trên toàn bộ tập test PrimeVul (25.911 hàm, 695 hàm lỗi)

Tự sinh bởi `fulltest_f1.py` từ các file điểm đã lưu; không sửa tay. Cột "F1 tốt nhất" chọn ngưỡng ngay trên tập test nên chỉ là trần lạc quan, không phải kết quả.

| Mô hình | Số dòng điểm | F1 @ logit>0 | F1 @ 0,5% FPR | F1 tốt nhất (chọn ngưỡng trên test) |
|---|---:|---:|---:|---:|
| 5f LoRA `siamese_res_mha` (gd3_2_lora_siamese_bf16) | 3257 | 5.5 (P 28.0 / R 3.0) | 8.0 (P 21.4 / R 4.9) | 14.8 (P 10.0 / R 28.6) |
| 5f head_only `mha_mlp` (gd3_2_head_only_mha_bf16) | 3257 | 3.7 (P 12.0 / R 2.2) | 4.1 (P 12.0 / R 2.4) | 18.3 (P 15.7 / R 22.0) |
| 5e `mlp_len_orth` | 3257 | 11.2 (P 6.2 / R 53.1) | 3.9 (P 12.0 / R 2.3) | 12.4 (P 7.6 / R 33.7) |
| 5e `probe_len_orth` | 3257 | 4.2 (P 2.2 / R 44.6) | 2.7 (P 8.5 / R 1.6) | 5.2 (P 2.7 / R 100.0) |
| 5e `probe_mixed_benign` | 3257 | 14.0 (P 9.3 / R 28.6) | 4.1 (P 11.9 / R 2.4) | 15.5 (P 9.6 / R 41.3) |
| 5a ModernBERT `eval_pv1_best` (điểm hàm = max điểm dòng) | 25911 | 4.0 (P 16.3 / R 2.3) | 4.8 (P 13.7 / R 2.9) | 14.2 (P 9.5 / R 28.6) |
| Đối chứng: chỉ độ dài (`log(chars)`, dài hơn = lỗi) | 25911 | — | 9.5 (P 24.6 / R 5.9) | 21.0 (P 17.1 / R 27.1) |
| Đối chứng: báo lỗi tất cả | 25911 | — | — | 5.2 (P 2.7 / R 100.0) |
