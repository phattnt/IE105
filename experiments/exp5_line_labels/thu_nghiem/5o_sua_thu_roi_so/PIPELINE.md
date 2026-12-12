# Pipeline 5o – Sửa thử rồi so (E4)

> Trạng thái: **xong (12/12/2026), vùng giữa.** Thiết kế, cổng và kết quả ở [README.md](README.md).

## Sơ đồ

```
data/e1_inputs/functions.jsonl (hàm của 190 cặp e7_post)
                    │
                    ▼
[1] build_e4_inputs.py (máy cá nhân): 380 hàm -> data/e4_inputs/functions.jsonl; id + mã băm -> results/e4_inputs/
                    │  push upload/e4_functions.jsonl
                    ▼
[2] run_e4_repair.py (Colab L4): bước 1 sửa thử, bước 2 so (đề của E3, hai thứ tự) -> results/e4_repair_s0/
                    │
                    ▼
[3] score_e4.py (máy cá nhân): điểm cặp, Net@med, so với luật độ dài và E1 cot, tỉ lệ sửa nhầm -> results/e4_report/
```

## Dữ liệu vào

Các hàm của [5m](../5m_qwen38_27b_khong_huan_luyen/README.md) (`data/e1_inputs/`, không commit).

## Các bước

1. `build_e4_inputs.py` (máy cá nhân): 380 hàm.
2. Colab L4 `exp5llm`: `push data/e4_inputs/functions.jsonl /content/exp5/upload/e4_functions.jsonl`, `start e4_pilot`, `mirror e4_pilot`, rồi `down --yes` (dừng ở cổng chi phí).
3. `score_e4.py --out .../results/e4_pilot_report` (máy cá nhân, khảo sát 45 cặp).
4. Lượt đủ: máy L4 mới, `push` lại `e4_functions.jsonl` và kết quả thí điểm (`e4_scores.jsonl`, `e4_repairs.jsonl`), `start e4_main` (tự bỏ qua 90 hàm đã có), `mirror e4_main --down`.
5. `score_e4.py` (máy cá nhân) -> `results/e4_report/`.

## Cổng kiểm đã đặt trước

Xem [README.md](README.md).

## Chạy lại

```powershell
$py = 'C:\Users\kakushi\AppData\Local\Programs\Python\Python312\python.exe'
& $py experiments/exp5_line_labels/score_e4.py --out experiments/exp5_line_labels/thu_nghiem/5o_sua_thu_roi_so/results/e4_pilot_report
```

Chạy nốt 290 hàm: `start e4_main` trên máy L4 mới sau khi đẩy lại `e4_functions.jsonl` và `results/e4_repair_s0/scores.jsonl`, `repairs.jsonl` vào `/content/exp5/e4_repair_s0/` (script tự bỏ qua hàm đã chấm).

## File code liên quan

| File | Vai trò |
|---|---|
| [build_e4_inputs.py](../../build_e4_inputs.py) | bước 1 |
| [run_e4_repair.py](../../run_e4_repair.py) | bước 2 (trên máy ảo) |
| [score_e4.py](../../score_e4.py) | bước 3 |
