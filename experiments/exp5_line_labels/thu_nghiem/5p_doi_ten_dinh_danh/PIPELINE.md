# 5p – PIPELINE

Cách dựng, chạy và chấm bước E5. Câu hỏi, cách đọc và kết quả ở [README.md](README.md).

## Sơ đồ

```
data/e1_inputs/pairs_main148.jsonl + pairs_ext.jsonl   (190 cặp e7_post, có mã)
        │  build_e5_inputs.py  (rename_ids.py: a1_ten, a2_chu, a3_api; prompt của E3)
        ▼
data/e5_inputs/prompts.jsonl (có mã, không commit)  +  results/e5_inputs/{prompt_index.jsonl, audit.json}
        │  colabctl push → upload/e5_prompts.jsonl ; preset e5_smoke, e5_main (run_e3_pairs.py --branches direct)
        ▼
results/e5_direct_s0/{scores.jsonl, run_meta.json}
        │  score_e5.py  (+ mốc gốc 5n/results/e3_direct_s0, luật độ dài, luật phép kiểm)
        ▼
results/e5_report/{e5_report.json, e5_report.md}
```

## Dữ liệu vào

- 190 cặp `e7_post` đã dùng ở E1, E3, E4: `data/e1_inputs/pairs_main148.jsonl` (45 cặp) và `pairs_ext.jsonl` (145 cặp), dựng bởi `build_e1_inputs.py` (5m).
- Mốc gốc: `thu_nghiem/5n_so_cap_canh_nhau/results/e3_direct_s0/scores.jsonl`.

## Các bước

1. `python build_e5_inputs.py`: đổi tên ba mức, kiểm bộ đổi tên trên mọi cặp (dừng nếu có lỗi), viết đề.
2. Đẩy `data/e5_inputs/prompts.jsonl` lên máy ảo thành `upload/e5_prompts.jsonl`.
3. Preset `e5_smoke` (10 cặp, 60 đề) → kiểm cổng kỹ thuật → preset `e5_main`.
4. `mirror e5_main --down` kéo `e5_direct_s0` về và tắt máy.
5. `python score_e5.py` chấm và viết `e5_report`.

## Cổng kiểm đã đặt trước

Ở README, mục "Cổng qua, luật dừng và quyết định".

## Chạy lại

```
python build_e5_inputs.py
python -m unittest test_rename_ids
& 'C:\Users\kakushi\AppData\Local\Programs\Python\Python312\python.exe' -u colabctl.py -s exp5llm new --gpu L4
& 'C:\Users\kakushi\AppData\Local\Programs\Python\Python312\python.exe' -u colabctl.py -s exp5llm push ..\..\..\data\e5_inputs\prompts.jsonl /content/exp5/upload/e5_prompts.jsonl
& 'C:\Users\kakushi\AppData\Local\Programs\Python\Python312\python.exe' -u colabctl.py -s exp5llm start e5_smoke
& 'C:\Users\kakushi\AppData\Local\Programs\Python\Python312\python.exe' -u colabctl.py -s exp5llm mirror e5_smoke
& 'C:\Users\kakushi\AppData\Local\Programs\Python\Python312\python.exe' -u colabctl.py -s exp5llm start e5_main
& 'C:\Users\kakushi\AppData\Local\Programs\Python\Python312\python.exe' -u colabctl.py -s exp5llm mirror e5_main --down
python score_e5.py
```

## File code liên quan

- [rename_ids.py](../../rename_ids.py): tách token C/C++, đổi tên, danh sách giữ nguyên.
- [test_rename_ids.py](../../test_rename_ids.py): test của bộ đổi tên.
- [build_e5_inputs.py](../../build_e5_inputs.py): dựng đề và kiểm bộ đổi tên.
- [run_e3_pairs.py](../../run_e3_pairs.py): chạy trên máy ảo (của 5n, dùng lại).
- [score_e5.py](../../score_e5.py): chấm và đọc kết quả.
