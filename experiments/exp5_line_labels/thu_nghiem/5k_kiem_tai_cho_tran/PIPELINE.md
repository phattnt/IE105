# Pipeline 5k – Kiểm tra trần của hướng "phán tại chỗ" (D1)

> Trạng thái: **đã chạy xong — dừng sớm trên `valid` (`D1_VALID_STOP`, 25/11/2026)** (`test` không chấm, bỏ `s1`, đóng hẳn H7). Chi tiết kết quả và mẫu cú pháp ở [README.md](README.md).

## Sơ đồ thực thi

```
PrimeVul train / valid / test      148 cặp mới (inputs/)       hàm lành train (primevul_train)
  (4.354 / 562 / 564 cặp)          post_cutoff_148_pairs.jsonl     (cửa sổ nền nhãn 0)
           │                                     │                         │
           └─────────────────────────┬───────────┴─────────────────────────┘
                                     ▼
[1] Dựng dữ liệu cửa sổ & đối chứng CPU (0 CU, máy cá nhân: build_d1_windows.py)
    - Train: giữ 4.200 cặp, loại 154 cặp tầm thường; valid/test: giữ đủ 562/564 cặp
    - Gộp hunk cách nhau <= W//2 thành vùng; cắt cửa sổ W in {15, 21, 31}
    - Sinh mẫu phản thực đối xứng cả nhãn 0 & 1; cửa sổ nền neo cú pháp (98,5% cùng `project`)
    - Chấm sẵn đối chứng trên cùng cửa sổ & max theo vùng -> results/d1_cpu_baselines/
                                     │
                                     ▼
[2] Colab L4 thực tế (tổng 3,18 CU; còn 230,42 CU; d1_smoke + d1_s0)
    - Chấm eval_pv1_best trên 1.124 hàm valid -> results/d1_valid_5a_lines/
    - Hạt giống 1 (s0): train ModernBERT-base (bf16, 3 epoch, eval mỗi 0,5 epoch) cho W in {15, 21, 31}
    - Xét luật chọn W trên valid -> KHÔNG W nào vượt TF-IDF (+16,19 vs +17,44; +15,66 vs +16,01; +13,88 vs +15,66)
    - DỪNG SỚM D1_VALID_STOP -> không chấm test, không chạy s1, đóng H7
                                     │
                                     ▼
[3] Chẩn đoán CPU sau khi kéo kết quả về (0 CU: eval_d1_report.py --valid_diag)
    - Tính bootstrap CI 95% trên valid, tách nhóm PatchRemoves (n=67), và unguarded_max thật
      -> results/d1_s0_select/{selection_result.json, d1_report.md, valid_diagnostics.{json,md}}
```

## Dữ liệu vào

| Dữ liệu | Đường dẫn | Ghi chú |
|---|---|---|
| PrimeVul train / valid / test (cặp) | `data/primevul/primevul_{train,valid,test}_paired.jsonl` | không commit |
| PrimeVul train (hàm lành ngoài cặp) | `data/primevul/primevul_train.jsonl` | nguồn cửa sổ nền nhãn 0 |
| 148 cặp vá mới | `experiments/exp5_line_labels/inputs/post_cutoff_148_pairs.jsonl` | 296 hàm (D1 dừng trước khi chấm) |
| Điểm dòng `eval_pv1_best` (test, 148 cặp) | `thu_nghiem/5a_modernbert_dinh_vi_dong/results/eval_pv1_best/primevul_pair_lines.jsonl`, `5h/.../extra_pair_lines.jsonl` | dùng để dựng cửa sổ nền `K_bg = 3, 5` |
| Điểm dòng `eval_pv1_best` (`valid`, vừa chấm ở D1) | `data/d1_windows/primevul_valid_pair_lines.jsonl` (kéo về từ L4) | `1.124` hàm `valid`; phục vụ `"max nền"` & `unguarded_max` thật trên `valid` |
| Checkpoint `eval_pv1_best` | `data/colab_ckpt/slide_ModernBERT-base_2048_s0_pv1/ckpt_best.pt` | không commit |

## Cổng kiểm đặt trước và trạng thái

| Cổng | Ngưỡng | Kết cục thực tế |
|---|---|---|
| Chọn `W` trên `valid` (`s0`) | Hơn cả `TF-IDF` và độ dài cửa sổ về `Net@med` (`562` cặp) | **TRƯỢT trên cả 3 mức `W` → kích hoạt `D1_VALID_STOP`**, đóng H7 |
| Các cổng `test` (`Net@med ≥ +25`, `PatchRemoves ≥ 58%`, hơn đối chứng CI > 0, 3 mẫu giả giảm `≤ 50%`, `"max nền" ≥ +14`) và hạt giống `s1` | Chạy sau khi qua chọn `W` trên `valid` | **Không chấm `test`, bỏ `s1`** theo đúng luật dừng |

## File code liên quan

| File | Vai trò | Trạng thái |
|---|---|---|
| `paths.py` | Luật `d1_` → `5k_kiem_tai_cho_tran` | đã kiểm qua `test_paths.py` |
| `audit_d0_local.py` | Dùng lại hàm phân tích diff/hunk/vùng/Z3-sink | giữ nguyên |
| `build_d1_windows.py` | Dựng dữ liệu cửa sổ, mẫu phản thực/đối xứng, đối chứng CPU và hàm chấm luật guard trên cửa sổ | đã chạy (0 CU) |
| `eval_d1_report.py` | Luật chọn `W`, chấm 5 cổng, ghép 2 hạt giống, tạo báo cáo Markdown và `--valid_diag` | đã chạy (0 CU) |
| `score_pairs_lines.py` | Hỗ trợ `--split valid` và `--summary_out` để chấm `1.124` hàm `valid` | đã chạy (`d1_valid_5a`) |
| `train_d1_local.py` | Huấn luyện `ModernBERT-base` (`bf16`), bucket theo độ dài token, chấm `valid` + `"max nền"` | đã chạy (`d1_smoke`, `d1_s0`) |
| `colab/presets.py` | Các preset `d1_valid_5a`, `d1_smoke`, `d1_s0`, `d1_s1` | đã chạy `d1_smoke` + `d1_s0` |
| `test_d1_local.py` | 10 unit test CPU kiểm vùng, biến không liên quan, viết lại điều kiện, chọn `W`, cổng và token chunking | qua hết |

## Chạy lại phần CPU (0 CU)

```powershell
# 1. Dựng lại dữ liệu cửa sổ và đối chứng CPU (nếu cần tạo lại data/d1_windows/):
& 'C:\Users\kakushi\AppData\Local\Programs\Python\Python312\python.exe' experiments/exp5_line_labels/build_d1_windows.py

# 2. Tính lại bảng chẩn đoán trên valid (562 cặp) từ valid_scores.json và primevul_valid_pair_lines.jsonl đã lưu:
& 'C:\Users\kakushi\AppData\Local\Programs\Python\Python312\python.exe' experiments/exp5_line_labels/eval_d1_report.py --valid_diag

# 3. Chạy toàn bộ bộ test (không cần GPU):
& 'C:\Users\kakushi\AppData\Local\Programs\Python\Python312\python.exe' -m unittest discover -s experiments/exp5_line_labels -p "test_*.py"
```
