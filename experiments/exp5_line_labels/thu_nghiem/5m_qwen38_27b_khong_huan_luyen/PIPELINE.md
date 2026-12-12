# Pipeline 5m – Qwen3.8-27B không huấn luyện thêm trên cặp vá mới (E1)

> Trạng thái: **đang lập (11/12/2026)**. Thiết kế và cổng ở [README.md](README.md).

## Sơ đồ

```
inputs/post_cutoff_148_pairs.jsonl     inputs/post_cutoff_more_pairs.jsonl (e7_post mới)
            │                                      │
            └───────────────┬──────────────────────┘
                            ▼
[1] build_e1_inputs.py (máy cá nhân): kiểm bộ ext, xáo 586 hàm -> results/e1_inputs/
                            │  push upload/e1_functions.jsonl
                            ▼
[2] run_e1_qwen.py (Colab L4, vLLM offline)
    e1_smoke: 20 hàm, hai nhánh, chỉ số kỹ thuật
    e1_main:  nhánh A (direct) rồi nhánh B (cot, hạt giống 0) trên 586 hàm
    -> results/e1_direct_s0/, results/e1_cot_s0/ (điểm từng hàm, bản ghi suy nghĩ của nhánh B)
                            │
                            ▼
[3] score_e1.py (máy cá nhân): điểm cặp -> score_post148.py cho từng bộ và lát cắt -> results/e1_report/
```

## Dữ liệu vào

| File | Nội dung | Trong git? |
|---|---|---|
| `inputs/post_cutoff_148_pairs.jsonl` | 148 cặp vá mới | không |
| `inputs/post_cutoff_more_pairs.jsonl` | đợt thu A2 (dùng 145 cặp `e7_post` sau kiểm) | không |

## Các bước

Chưa chạy.

## Cổng kiểm đã đặt trước

Xem [README.md](README.md), mục "Cổng qua, luật dừng và quyết định theo từng kết cục".

## Chạy lại

Chưa có.

## File code liên quan

| File | Vai trò |
|---|---|
| [build_e1_inputs.py](../../build_e1_inputs.py) | bước 1 |
| [run_e1_qwen.py](../../run_e1_qwen.py) | bước 2 (trên máy ảo) |
| [score_e1.py](../../score_e1.py) | bước 3 |
| [score_post148.py](../../score_post148.py) | bảng chấm dùng chung với 5h |
