# Pipeline 5n – Trần so sánh cặp (E3)

> Trạng thái: **xong (12/12/2026), qua cổng.** Thiết kế, cổng và kết quả ở [README.md](README.md).

## Sơ đồ

```
data/e1_inputs/pairs_main148.jsonl (e7_post, e5_post)  +  data/e1_inputs/pairs_ext.jsonl (145 e7_post)
                    │
                    ▼
[1] build_e3_inputs.py (máy cá nhân): 235 cặp, gán thứ tự A/B; đề có mã -> data/e3_inputs/, chỉ id + mã băm -> results/e3_inputs/
                    │  push upload/e3_prompts.jsonl
                    ▼
[2] run_e3_pairs.py (Colab L4, vLLM offline): direct (hai thứ tự), cot (một thứ tự cân bằng) -> results/e3_direct_s0/, e3_cot_s0/
                    │
                    ▼
[3] score_e3.py (máy cá nhân): điểm cặp, độ chính xác, tách loại bản vá, luật độ dài, kiểm cổng -> results/e3_report/
```

## Dữ liệu vào

Các bộ cặp của [5m](../5m_qwen38_27b_khong_huan_luyen/README.md) (`data/e1_inputs/`, không commit).

## Các bước

1. `build_e3_inputs.py` (máy cá nhân): 660 đề.
2. Colab L4 `exp5llm`: `push data/e3_inputs/prompts.jsonl /content/exp5/upload/e3_prompts.jsonl`, `start e3_smoke`, chạy lại riêng `cot` sau khi thêm câu dẫn trả lời, `start e3_main`, `mirror e3_main --down`.
3. `score_e3.py` (máy cá nhân).

## Cổng kiểm đã đặt trước

Xem [README.md](README.md).

## Chạy lại

```powershell
$py = 'C:\Users\kakushi\AppData\Local\Programs\Python\Python312\python.exe'
& $py experiments/exp5_line_labels/score_e3.py      # 0 CU: chấm lại từ results/e3_*_s0/scores.jsonl
```

## File code liên quan

| File | Vai trò |
|---|---|
| [build_e3_inputs.py](../../build_e3_inputs.py) | bước 1 |
| [run_e3_pairs.py](../../run_e3_pairs.py) | bước 2 (trên máy ảo) |
| [score_e3.py](../../score_e3.py) | bước 3 |
| [run_e1_qwen.py](../../run_e1_qwen.py) | cấu hình vLLM và cách đọc xác suất dùng lại |
