# Pipeline 5l – Độ phủ của công cụ tĩnh (E0)

> Trạng thái: **đã chạy xong (11/12/2026), luật dừng kích hoạt, đóng H9.** Định nghĩa, cổng và kết quả ở [README.md](README.md).

## Sơ đồ

```
inputs/post_cutoff_148_pairs.jsonl     5g/cache_files/*.post.c (90 file bản vá)     inputs/pv_test_pairs.jsonl
            │                                      │                                      │
            └───────────────┬──────────────────────┘                                      │
                            ▼                                                             ▼
[1] build_e0_inputs.py (máy cá nhân, stdlib)
    - 90 cặp sau mốc: file bản vá + file bản lỗi (thay func_f -> func_v), đuôi theo `path`
    - 564 cặp PrimeVul: mỗi hàm một file
    - manifest (dòng đầu hàm trong file, số dòng), kiểm khớp 90/90, bảng ngày commit
    -> results/e0_inputs/ (manifest, kiểm khớp)  +  data/e0_inputs.tar.gz (file mã, không commit)
                            │
                            ▼  push upload/e0_inputs.tar.gz
[2] run_e0_tools.py (máy CPU Colab, preset e0_tools)
    - apt cppcheck, pip semgrep, git semgrep-rules @ 8eb1ac1e
    - chạy hai công cụ, giữ cảnh báo trong thân hàm đích
    -> results/e0_tools/ (warnings.jsonl, tool_meta.json, lỗi phân tích)
                            │
                            ▼
[3] score_e0.py (máy cá nhân)
    - hunk trên bản lỗi (audit_d0_local._line_hunk_geometry), trúng W31 / Hunk±2
    - đối chứng 20 hạt giống, excess_coverage + CI, Net (compute_pair_eval), luật độ dài
    -> results/e0_report/ (e0_report.json, e0_report.md, kiểm cổng)
```

## Dữ liệu vào

| File | Nội dung | Trong git? |
|---|---|---|
| `inputs/post_cutoff_148_pairs.jsonl` | 148 cặp vá mới (`func_v`, `func_f`, `path`, `commit_date`) | không |
| `thu_nghiem/5g_cham_mu_llm_manh/cache_files/` | 90 file nguyên bản vá của các cặp sau mốc | có |
| `inputs/pv_test_pairs.jsonl` | 564 cặp test PrimeVul (1.128 hàm) | không |

## Các bước

1. `build_e0_inputs.py` trên máy cá nhân: 1.308 file (180 file nguyên + 1.128 hàm rời), kiểm khớp 90/90.
2. Máy CPU Colab `exp5cpu`: `push` gói `data/e0_inputs.tar.gz` (3,6 MB), `start e0_smoke` (lượt 1 hỏng vì máy không có `ensurepip`; đổi sang `pip install semgrep` vào Python hệ thống), `start e0_tools`, `mirror e0_tools --down` (kéo kết quả, tắt máy).
3. `score_e0.py` trên máy cá nhân.

## Cổng kiểm đã đặt trước

Xem [README.md](README.md), mục "Cổng qua, luật dừng và quyết định theo từng kết cục".

## Chạy lại

```powershell
$py = 'C:\Users\kakushi\AppData\Local\Programs\Python\Python312\python.exe'
& $py experiments/exp5_line_labels/build_e0_inputs.py          # 0 CU: file đầu vào + kiểm khớp
& $py experiments/exp5_line_labels/score_e0.py                 # 0 CU: chấm lại từ results/e0_tools/ đã lưu
```

Chạy lại hai công cụ (CPU Colab, khoảng 0,1 CU): trong `experiments/exp5_line_labels/colab`, `colabctl -s exp5cpu new --gpu none`, `push ..\..\..\data\e0_inputs.tar.gz /content/exp5/upload/e0_inputs.tar.gz`, `start e0_tools`, `mirror e0_tools --down`.

## File code liên quan

| File | Vai trò |
|---|---|
| [build_e0_inputs.py](../../build_e0_inputs.py) | bước 1 |
| [run_e0_tools.py](../../run_e0_tools.py) | bước 2 (trên máy ảo) |
| [score_e0.py](../../score_e0.py) | bước 3 |
| [audit_d0_local.py](../../audit_d0_local.py) | hàm tách hunk dùng lại |
| [probe_llm_t1.py](../../probe_llm_t1.py) | `compute_pair_eval` dùng lại |
