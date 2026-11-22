# Pipeline 5a – ModernBERT định vị dòng lỗi bằng nhãn từng dòng

Mọi lệnh chạy từ `experiments/exp5_line_labels/`. Huấn luyện và chấm bằng checkpoint chạy trên Colab qua `colab/colabctl.py`, không chạy trên CPU máy cá nhân. Máy cá nhân chỉ chạy các script chấm lại thuần CPU (bước 5 trở đi). Kết quả và ý nghĩa các con số: xem [README.md](README.md).

## Sơ đồ

```
SecVulEval ──► [1] prepare_secvuleval.py ─────► secvul_lines/          (nhãn dòng, chia theo project)
PrimeVul ────► [1] prepare_primevul_lines.py ─► primevul_lines_b80k/   (cặp + 80k hàm lành)
PrimeVul + SecVulEval ► [1] make_synthetic_guards.py ► synth_guards/   (cặp tự tạo "rút guard")
        │
        ▼
[2] train_lines.py --strategy controls ──► results/controls.json       (đối chứng, không train)
[3] train_lines.py --strategy slide  (Colab, preset)
        └─► results/<run>/{results.json, test_scores.jsonl, train.log}
               │
               ├─► [4] eval_primevul.py ──► <run>/primevul_results.json, primevul_test_scores.jsonl
               ├─► [4] eval_ckpt.py ──────► results/eval_pv1_best/      (chấm lại checkpoint tốt nhất)
               └─► [4] score_pairs_lines.py ► <run>/primevul_pair_lines.jsonl (điểm từng dòng, 1.128 hàm)
                      │
                      ▼   (CPU, máy cá nhân)
[5] bootstrap_ci.py · debias_length.py · pair_protocol.py · audit_gd0_cpu.py · analyze_transfer.py
[6] leak_audit.py · label_noise.py · guard_audit.py · counterfactual_score.py (GPU) · probe_guards.py (GPU)
```

## Dữ liệu vào

Mọi thư mục dữ liệu nằm trong `data/` (không commit); trên máy ảo là `/content/exp5/<tên>`.

| Dữ liệu | Thư mục | Ghi chú |
|---|---|---|
| PrimeVul bản gốc | `data/primevul/` | toàn tập test 25.911 hàm, 695 hàm lỗi ([debias.json](results/cmp_base2_vs_conv/debias.json)); 564 cặp test |
| SecVulEval có nhãn dòng | `data/secvul_lines/` | train 18.795 / valid 2.584 / test 2.606 hàm; lúc nạp dữ liệu, `train_lines.py` bỏ 679 hàm train trùng với test PrimeVul ([train.log của `s0_conv`](results/slide_ModernBERT-base_2048_s0_conv/train.log)) |
| PrimeVul có nhãn dòng (`pv1`) | `data/primevul_lines_b80k/` | train 87.247 / valid 4.124 / test 1.128 hàm ([train.log của `s0_pv1`](results/slide_ModernBERT-base_2048_s0_pv1/train.log)) |
| Cặp tự tạo "rút guard" | `data/synth_guards/` | sinh từ hàm lành; preset đặt `--max_train 40000` ([colab/presets.py](../../colab/presets.py)) |

Nhãn dòng: dòng của bản lỗi bị bản vá xóa hoặc sửa = 1. Hàm có bản vá chỉ thêm dòng bị loại khỏi train (ghi "add-only fixes dropped" trong `train.log`).

## Các bước

1. **Chuẩn bị dữ liệu.** Biến mỗi bộ dữ liệu thành file JSONL có nhãn từng dòng.
   - Script: `prepare_secvuleval.py`, `prepare_primevul_lines.py`, `make_synthetic_guards.py`
   - Preset Colab: `prep_secvul`, `prep_pv_b80k`, `prep_synth`. Các preset train tự gọi bước này nếu thiếu dữ liệu.
   - Đầu ra: `/content/exp5/{secvul_lines, primevul_lines_b80k, synth_guards}/{train,valid,test}.jsonl`
2. **Tính đối chứng không cần train.** Xếp dòng theo độ dài, theo mỏ neo, và ngẫu nhiên, trên đúng tập test.
   - Lệnh: `python train_lines.py --strategy controls --data ../../data/secvul_lines --out thu_nghiem/5a_modernbert_dinh_vi_dong/results`
   - Đầu ra: `results/controls.json`
3. **Huấn luyện.** Một preset = một run; preset chạy `train_lines.py` rồi `eval_primevul.py`.
   - Lệnh: `python colab/colabctl.py start <preset>` rồi `python colab/colabctl.py mirror <preset> --down`
   - Preset → thư mục run: `base_s0` / `base_s1` → `..._s0_base2` / `..._s1_base2`; `lw_s0` → `..._s0_lw`; `pv1` → `..._s0_pv1`; `smoke` → `smoke/` (chạy thử vài phút, làm trước mỗi run thật).
   - Các run seed 0 của đợt 22–23/10 (`s0`, `s0_conv`, `contrast*`, `unixcoder`, `synth1`, `s13*`) không có preset riêng. Công thức của chúng nằm trong trường `args` của `results/<run>/results.json`. Preset `conv_s1`, `s13_s1`, `contrast03_s1` lặp lại đúng công thức đó với seed khác.
   - Đầu ra: `mirror` kéo về `thu_nghiem/5a_modernbert_dinh_vi_dong/results/<run>/` (do `paths.py` quyết định). Checkpoint về `data/colab_ckpt/<run>/` (không commit).
4. **Chấm trên PrimeVul.** Đo định vị dòng trên 357 hàm lỗi có nhãn dòng, xếp cặp trên 564 cặp, và ROC / AUPRC trên toàn tập test.
   - `eval_primevul.py --run <run> --primevul <primevul>`: đã nằm trong preset train.
   - `eval_ckpt.py`: chấm lại một checkpoint, đã dùng để tạo `results/eval_pv1_best/`. Lệnh gốc ghi trong [eval.log](results/eval_pv1_best/eval.log).
   - `score_pairs_lines.py --ckpt ... --primevul ... --out <run>/primevul_pair_lines.jsonl`: ghi điểm từng dòng cho cả hai bản của mỗi cặp. File này là nguồn gợi ý dòng cho 5b / 5c.
   - Hai script sau không có preset; chạy trên máy ảo bằng `python colab/colabctl.py run <tên việc> -- python eval_ckpt.py ...`.
5. **Chấm lại trên CPU.** Đọc các file điểm đã lưu, không cần GPU.
   - So hai run: `python bootstrap_ci.py --data ../../data/secvul_lines --runs <run A> <run B> --out thu_nghiem/5a_modernbert_dinh_vi_dong/results/cmp_<tên>/bootstrap.json`
   - Khử độ dài: `python debias_length.py --data ../../data/secvul_lines --primevul ../../data/primevul --runs <run...> --out .../cmp_<tên>/debias.json`
   - Giao thức cặp: `python pair_protocol.py --primevul ../../data/primevul --runs thu_nghiem/5a_modernbert_dinh_vi_dong/results/eval_pv1_best --out thu_nghiem/5a_modernbert_dinh_vi_dong/results/eval_pv1_best/pair_protocol.json`
   - NMS + Hunk±2: `audit_gd0_cpu.py` (tham số `--primevul --eval_pv1 --secvul_runs --out`) ghi `results/nms_hunk_rescore/nms_hunk_rescore.{json,md}`.
   - Chuyển miền: từ gốc repo, `python experiments/exp5_line_labels/analyze_transfer.py` ghi `results/transfer_analysis.json` và [TRANSFER_ANALYSIS.md](TRANSFER_ANALYSIS.md).
6. **Kiểm chứng.** Xem bảng ở mục sau.

Trong `<run>` luôn viết đường dẫn đầy đủ theo bố cục mới, ví dụ `thu_nghiem/5a_modernbert_dinh_vi_dong/results/slide_ModernBERT-base_2048_s0_conv`.

## Kiểm chứng bắt buộc

| Kiểm chứng | Script | Đọc số nào | Dùng để |
|---|---|---|---|
| Dòng ngẫu nhiên / dòng dài nhất | `train_lines.py --strategy controls`; `audit_gd0_cpu.py` | `random`, `length` trong [controls.json](results/controls.json); dòng `longest*`, `random*` trong [nms_hunk_rescore.md](results/nms_hunk_rescore/nms_hunk_rescore.md) | mốc mà Top-K của mô hình phải vượt |
| Đối chứng cùng NMS | `audit_gd0_cpu.py` | bảng "Model minus matched control" | NMS tự làm tăng Hunk±2, nên chỉ so `nms_r3` với `*_nms_r3` |
| Chỉ độ dài, mức hàm | `debias_length.py` | `length_only` (ROC, AUPRC) trong [debias.json](results/cmp_base2_vs_conv/debias.json) | ROC của mô hình phải cao hơn số này mới có nghĩa |
| Khử độ dài | `debias_length.py`, `pair_protocol.py` | ROC và xếp cặp sau khi trừ độ dài; tập con 337 cặp lệch độ dài dưới 5% | tách tín hiệu thật khỏi lối tắt độ dài |
| Giao thức cặp | `pair_protocol.py` | P-C, P-R, net kèm khoảng tin cậy; `null P-C` | net có khoảng tin cậy chứa 0 = chưa phân biệt được |
| Bootstrap theo project | `bootstrap_ci.py` | hiệu hai run kèm khoảng tin cậy 95% (2.000 lần lấy mẫu) | không kết luận từ chênh lệch nằm trong nhiễu |
| Rò rỉ theo commit | `leak_audit.py` | số commit chung; số "all" so với "clean" trong [leak_audit.json](results/leak_audit.json) | kiểm kết quả không nhờ commit đã thấy lúc train |
| Nhãn dòng rác | `label_noise.py` | tỉ lệ dòng nhãn 1 vô nghĩa trong [label_noise_stats.md](results/label_noise_stats.md) | biết trần của Top-K Exact |
| Luật guard | `guard_audit.py` rồi `pair_protocol.py` | dòng `guard_density`, `neg_guard_count` (đối chứng không dùng mô hình) trong [pair_protocol.md](results/guard_audit_pv1/pair_protocol.md) | luật dựa trên mô hình phải hơn luật không dùng mô hình |
| Chấm phản thực (GPU) | `counterfactual_score.py` | ROC sau trừ độ dài trong [counterfactual_synth1.json](results/counterfactual_synth1.json) | thử cách chấm hàm bằng "chèn guard" |

Lệnh mẫu:

```
python leak_audit.py --secvul ../../data/secvul_lines --primevul ../../data/primevul --runs <run...> --out thu_nghiem/5a_modernbert_dinh_vi_dong/results/leak_audit.json
python label_noise.py --data ../../data/secvul_lines --out thu_nghiem/5a_modernbert_dinh_vi_dong/results
python guard_audit.py --scores thu_nghiem/5a_modernbert_dinh_vi_dong/results/eval_pv1_best/test_scores.jsonl --out thu_nghiem/5a_modernbert_dinh_vi_dong/results/guard_audit_pv1 --k 5
```

Không chọn ngưỡng hay epoch trên test: `train_lines.py` chọn checkpoint trên valid (tham số `--select`), và mọi bảng phải có dòng đối chứng độ dài (quy tắc ở [AGENTS.md](../../../../AGENTS.md), mục 5).

## Chạy lại từ đầu

Ví dụ dựng lại mốc `pv1`. Tiêu CU nên hỏi người phụ trách trước.

```
python colab/colabctl.py new --gpu L4            # mở máy ảo, đẩy mã, tải PrimeVul
python colab/colabctl.py start smoke             # chạy thử vài phút
python colab/colabctl.py mirror smoke
python colab/colabctl.py start pv1               # chuẩn bị dữ liệu + train + eval_primevul
python colab/colabctl.py mirror pv1 --down       # theo dõi, kéo kết quả, tắt máy
```

Sau đó chạy các lệnh CPU ở bước 5 và mục kiểm chứng trên máy cá nhân, rồi ghi một dòng vào `docs/SO_CU.md`. Dựng lại nhánh SecVulEval thì thay `pv1` bằng `base_s0`, `base_s1`, `lw_s0`.

Lưu ý:

- Trong PowerShell, gọi Python bằng đường dẫn đầy đủ (lệnh `python` trần là bản msys, thiếu thư viện); xem [colab/README.md](../../colab/README.md).
- `train_lines.py` tự chạy tiếp từ `ckpt_last.pt` nếu run bị ngắt.
- Thư mục `review/` chứa script phân tích một lần với đường dẫn tuyệt đối của máy cũ. Không chạy nguyên trạng.

## File code liên quan

Các file nằm ở `experiments/exp5_line_labels/` (từ thư mục này là `../../`).

| File | Vai trò |
|---|---|
| `prepare_secvuleval.py` | SecVulEval → nhãn dòng, chia theo project, đánh dấu hàm trùng test PrimeVul |
| `prepare_primevul_lines.py` | cặp PrimeVul → nhãn dòng, thêm hàm lành (`--extra_benign 80000`) |
| `make_synthetic_guards.py` | tạo cặp "rút guard" từ hàm lành |
| `train_lines.py` | huấn luyện (`slide`, `head`), bỏ hàm train trùng test PrimeVul, tính đối chứng (`controls`) |
| `eval_primevul.py`, `eval_ckpt.py` | chấm một run / một checkpoint trên PrimeVul |
| `score_pairs_lines.py` | ghi điểm từng dòng cho 1.128 hàm trong cặp |
| `clean_diff_labels.py` | nhãn diff sạch và hàm NMS `diverse_topk_order` |
| `audit_gd0_cpu.py` | chấm lại NMS + Hunk±2 và các đối chứng cùng NMS |
| `bootstrap_ci.py`, `debias_length.py`, `pair_protocol.py` | khoảng tin cậy, khử độ dài, giao thức cặp |
| `leak_audit.py`, `label_noise.py`, `guard_audit.py` | rò rỉ commit, nhãn rác, luật guard |
| `counterfactual_score.py`, `probe_guards.py` | chấm phản thực và phép thử chèn / xóa guard (cần GPU) |
| `analyze_transfer.py` | sinh `TRANSFER_ANALYSIS.md` |
| `anvil_compare.py` | so với ANVIL trên cùng tập hàm (chưa có kết quả lưu) |
| `colab/presets.py`, `colab/colabctl.py` | định nghĩa preset và công cụ điều khiển Colab |
| `paths.py` | bảng tra tên run → thư mục thử nghiệm |
