# Pipeline 5i – Khử phần "đây là hàm nào" khỏi điểm của đầu dò

Mọi lệnh chạy từ `experiments/exp5_line_labels/`. Việc khớp chạy trên máy CPU của Colab qua `colab/colabctl.py`. Chấm trên 148 cặp (`score_post148.py`, `check_pair_math.py`) chạy trên máy cá nhân, 0 CU.

## Sơ đồ

```
đặc trưng đã lưu của B1 (không rút lại)          PrimeVul train/valid/test      inputs/post_cutoff_148_pairs.jsonl
  b1_qwen25_7b_feats.npz        (15.066 hàm)              │                              │
  b1_qwen25_7b_feats_extra.npz  (296 hàm)                 │                              │
        └──────────────────────────┬──────────────────────┴──────────────────────────────┘
                                   ▼
        [1] probe_llm_t1.py --fisher --no_lr_sweep --cache_readonly      (Colab CPU, h5_fisher_qwen25_7b)
            với mỗi kiểu gộp × tầng × λ:  w = (Σ + λI)⁻¹ μ   khớp trên train
            chọn một cấu hình mỗi nhánh bằng d trên valid
            chấm test PrimeVul (một lần) và 148 cặp
                                   ▼
        results/h5_fisher_qwen25_7b/t1_report.md, t1_results.json, scores/<nhánh>/*.jsonl
                                   ▼
        [2] score_post148.py --out results/h5_post148_report            (máy cá nhân)
            hai nhánh Fisher cạnh probe_len_orth, probe_std (B1) và hai luật độ dài
```

## Dữ liệu vào

| Dữ liệu | Ở đâu trên máy cá nhân | Đẩy lên máy ảo thành |
|---|---|---|
| Đặc trưng PrimeVul của B1 | `colab/work/tmp_emb/b1_qwen25_7b_feats.npz` (864 MB, không commit) | `/content/exp5/tmp_emb/b1_qwen25_7b_feats.npz` |
| Đặc trưng 148 cặp của B1 | `colab/work/tmp_emb/b1_qwen25_7b_feats_extra.npz` (17 MB, không commit) | `/content/exp5/tmp_emb/b1_qwen25_7b_feats_extra.npz` |
| 148 cặp vá mới | `inputs/post_cutoff_148_pairs.jsonl` | `/content/exp5/upload/post_cutoff_148_pairs.jsonl` |
| Danh sách lấy mẫu toàn tập test | `inputs/fulltest_manifest.json` | `/content/exp5/upload/fulltest_manifest.json` |
| Điểm ModernBERT trên toàn tập test | `thu_nghiem/5a_modernbert_dinh_vi_dong/results/eval_pv1_best/test_scores.jsonl` | `/content/exp5/upload/test_scores.jsonl` |
| 40 cặp gán tay | `thu_nghiem/5e_qwen7b_tang1_probe/results/patch_taxonomy/manual_labels_test40.json` | `/content/exp5/upload/manual_labels_test40.json` |
| PrimeVul bản gốc | `data/primevul/` (không commit) | có sẵn sau `colabctl new`; preset tự kiểm |

Hai file đặc trưng sinh ra ở bước B1 ([5h/PIPELINE.md](../5h_do_tren_cap_va_moi/PIPELINE.md)). Mất thì phải chạy lại preset `b1_probe_qwen25_7b` trên GPU (khoảng 3,3 CU). Không file nào chứa nhãn của 148 cặp.

## Các bước

1. **Khớp và chấm** (`probe_llm_t1.py`, preset `h5_fisher_qwen25_7b`). Ba cờ mới:
   - `--fisher`: thêm hai nhánh `fisher_std` và `fisher_len_orth`.
   - `--no_lr_sweep`: bỏ năm đầu dò hồi quy logistic và MLP của 5e (đã có số từ B1 trên cùng đặc trưng).
   - `--cache_readonly`: bắt buộc file đặc trưng phải có sẵn; thiếu thì dừng ngay chứ không tải mô hình 7B về máy CPU.

   Các tham số còn lại giống hệt lượt B1 (cùng `--seed 42`, `--extra_benign 2000`, cùng manifest), để cách chia dữ liệu trùng nhau.
2. **Đặt cạnh mốc độ dài trên 148 cặp** (`score_post148.py`, máy cá nhân): Net@med, Net@t0, xếp hạng, khoảng tin cậy, hiệu với luật độ dài, và bảng tách theo loại bản vá.
3. **`d`, tương quan, `d_z` trên cặp vá mới** (`check_pair_math.py`, máy cá nhân), sau khi thêm hai nhánh vào `NEW_PAIR_SCORES`.

## Cổng kiểm đã đặt trước

| Cổng | Ngưỡng | Kết quả |
|---|---|---|
| `fisher_len_orth`, Net@med trên 564 cặp test | ≥ +14 để qua; < +10 thì dừng | chưa chạy |
| `fisher_len_orth`, xếp hạng nhóm PatchRemoves (65 cặp) | ≥ 58% để qua; thấp hơn thì dừng | chưa chạy |
| File đặc trưng đúng là của B1 | `probe_llm_t1.py` nạp từ cache (dòng log `Loading cached features`), không rút lại | chưa chạy |

## Chạy lại từ đầu

```powershell
$py = 'C:\Users\kakushi\AppData\Local\Programs\Python\Python312\python.exe'
cd experiments\exp5_line_labels\colab
& $py -u colabctl.py -s exp5cpu new --gpu none
& $py -u colabctl.py -s exp5cpu push work\tmp_emb\b1_qwen25_7b_feats.npz /content/exp5/tmp_emb/b1_qwen25_7b_feats.npz
& $py -u colabctl.py -s exp5cpu push work\tmp_emb\b1_qwen25_7b_feats_extra.npz /content/exp5/tmp_emb/b1_qwen25_7b_feats_extra.npz
& $py -u colabctl.py -s exp5cpu push ..\inputs\post_cutoff_148_pairs.jsonl /content/exp5/upload/post_cutoff_148_pairs.jsonl
& $py -u colabctl.py -s exp5cpu push ..\inputs\fulltest_manifest.json /content/exp5/upload/fulltest_manifest.json
& $py -u colabctl.py -s exp5cpu push ..\thu_nghiem\5a_modernbert_dinh_vi_dong\results\eval_pv1_best\test_scores.jsonl /content/exp5/upload/test_scores.jsonl
& $py -u colabctl.py -s exp5cpu push ..\thu_nghiem\5e_qwen7b_tang1_probe\results\patch_taxonomy\manual_labels_test40.json /content/exp5/upload/manual_labels_test40.json
& $py -u colabctl.py -s exp5cpu start h5_smoke
& $py -u colabctl.py -s exp5cpu mirror h5_smoke
& $py -u colabctl.py -s exp5cpu start h5_fisher_qwen25_7b
& $py -u colabctl.py -s exp5cpu mirror h5_fisher_qwen25_7b --down
```

Lệnh chấm trên máy cá nhân được ghi vào đây sau khi chạy.

## File code liên quan

| File | Vai trò |
|---|---|
| `probe_llm_t1.py` | `fisher_directions`, `pair_effect`, hai nhánh Fisher trong `_fit_and_eval_probes` |
| `colab/presets.py` | preset `h5_smoke`, `h5_fisher_qwen25_7b` |
| `score_post148.py` | bảng trên 148 cặp |
| `check_pair_math.py` | `d`, tương quan, `d_z` trên cặp vá mới |
| `test_fisher_h5.py` | test của các hàm trên |
| `paths.py` | luật `h5_` → thư mục này |
