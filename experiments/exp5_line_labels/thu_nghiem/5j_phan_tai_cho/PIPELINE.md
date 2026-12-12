# Pipeline 5j – Đo độ phủ cho hướng "phán tại chỗ" (D0)

Mọi lệnh chạy từ gốc repo hoặc `experiments/exp5_line_labels/` trên máy cá nhân (CPU, thuần thư viện chuẩn Python 3.12, **0 CU**).

## Sơ đồ

```
PrimeVul train / valid / test        148 cặp mới (inputs/)       điểm dòng ModernBERT sẵn có
  (4.354 / 562 / 564 cặp)            post_cutoff_148_pairs.jsonl   eval_pv1_best, pv1_anch, b1_modernbert_pv1
           │                                     │                                  │
           └─────────────────────────┬───────────┴──────────────────────────────────┘
                                     ▼
                          [1] audit_d0_local.py (CPU, 0 CU)
                              - Phân loại bản vá, hunk, khoảng cách guard -> use
                              - Cửa sổ W dòng vs Lát cắt ngược; chọn trên train + valid
                              - Đo độ phủ Z3 nội hàm
                              - Đo nguồn neo + NMS r=3 trên test & 148 cặp (tách changed / add_only)
                                     │
                                     ▼
               thu_nghiem/5j_phan_tai_cho/results/d0_audit/
                 ├── d0_run.log           (nhật ký chạy đầy đủ, kiểm khớp cặp)
                 ├── d0_summary.json      (toàn bộ số liệu thô theo split)
                 ├── d0_report.md         (bảng tổng hợp tiếng Việt)
                 ├── d0_winfrac.md / .json (bảng phần thân hàm mà cửa sổ W dòng phủ)
                 ├── d0_examples.md       (ví dụ ngẫu nhiên seed 0 kèm lát cắt để soát tay)
                 ├── d0_pairs_test.jsonl  (chi tiết từng cặp test)
                 └── d0_pairs_post148.jsonl (chi tiết từng cặp mới)
```

## Dữ liệu vào

| Dữ liệu | Đường dẫn | Ghi chú |
|---|---|---|
| PrimeVul train / valid / test (cặp) | `data/primevul/primevul_{train,valid,test}_paired.jsonl` | không commit; 4.354 / 562 / 564 cặp |
| 148 cặp vá mới | `experiments/exp5_line_labels/inputs/post_cutoff_148_pairs.jsonl` | 4 nhóm `e5_pre`, `e5_post`, `e7_pre`, `e7_post` |
| Điểm dòng `eval_pv1_best` (test) | `thu_nghiem/5a_modernbert_dinh_vi_dong/results/eval_pv1_best/primevul_pair_lines.jsonl` | 1.128 hàm |
| Điểm dòng `pv1_anch` (test) | `thu_nghiem/5a_modernbert_dinh_vi_dong/results/slide_ModernBERT-base_2048_s0_pv1_anch/primevul_pair_lines.jsonl` | 1.128 hàm (`v0`/`f0`/...) |
| Điểm dòng ModernBERT (148 cặp mới) | `thu_nghiem/5h_do_tren_cap_va_moi/results/b1_modernbert_pv1/extra_pair_lines.jsonl` | 296 hàm (`<pair_id>:v`, `:f`) |

## Các bước

1. **Kiểm thử đơn vị:** chạy `test_audit_d0_local.py` và toàn bộ `test_*.py` trong `experiments/exp5_line_labels/`.
2. **Chạy D0:** chạy `audit_d0_local.py`, ghi đầu ra vào `paths.run_dir("d0_audit")` (`results/d0_audit/`).
3. **Kiểm chứng thủ công:** đọc `d0_run.log`, `d0_report.md` và rà soát các mẫu trong `d0_examples.md`.

## Kiểm chứng

- Đã chạy ngày `25/11/2026` trên CPU máy cá nhân (`925,1` giây, `0 CU`), nhật ký tại [d0_run.log](results/d0_audit/d0_run.log).
- Khớp 100% cặp theo nội dung và thứ tự cặp: `564/564` cặp test với `eval_pv1_best` và `pv1_anch`; `148/148` cặp mới với `b1_modernbert_pv1`.
- Tập `valid` (`inputs/valid_pairs.jsonl`) có `0/1.124` dòng mang `line_scores`, nên mọi lựa chọn ở D0 (`window_31`, định nghĩa cặp cục bộ) chỉ dùng `train` và `valid`, không chọn tham số hay nguồn neo trên `test`.
- Bảng `eval_pv1_best_nms_r3` trên `357` cặp `changed` cho Hunk±2 Top-1/3/5/10 = `31,7 / 56,3 / 68,3 / 82,1` ([d0_report.md](results/d0_audit/d0_report.md)), khớp với số của [5a](../5a_modernbert_dinh_vi_dong/README.md).
- Bộ test `test_audit_d0_local.py` và `test_paths.py` qua 100%, không có gì trong `_chua_phan_loai`.

## Cách chạy lại

```powershell
$py = 'C:\Users\kakushi\AppData\Local\Programs\Python\Python312\python.exe'
& $py -m unittest discover -s experiments/exp5_line_labels -p "test_*.py"
& $py -u experiments/exp5_line_labels/audit_d0_local.py
& $py -u experiments/exp5_line_labels/audit_d0_local.py --winfrac_only   # chỉ tính lại d0_winfrac.{json,md}
```

## File code liên quan

| File | Vai trò |
|---|---|
| `audit_d0_local.py` | Script đo D0 thuần stdlib |
| `test_audit_d0_local.py` | Kiểm thử đơn vị cho `audit_d0_local.py` |
| `paths.py` | Luật `d0_` → `5j_phan_tai_cho` |
| `patch_taxonomy.py`, `guard_audit.py`, `clean_diff_labels.py`, `eval_primevul.py` | Các hàm tiện ích dùng lại |
