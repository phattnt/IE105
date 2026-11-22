# Pipeline 5b – LLM mở Qwen3.5-9B phán quyết mức hàm

Mọi lệnh dưới đây chạy từ thư mục `experiments/exp5_line_labels/`. Bước dùng GPU (vLLM và `llm_audit.py run`) chỉ chạy trên Colab qua `python colab/colabctl.py ...`, không chạy trên CPU máy cá nhân. Bước chấm điểm theo cặp chạy CPU tại máy, từ các file điểm đã lưu.

## Sơ đồ

```
data/primevul/primevul_test_paired.jsonl  (564 cặp PrimeVul test)
   │
   ├─ [5a] eval_ckpt.py ──► ../5a_modernbert_dinh_vi_dong/results/eval_pv1_best/test_scores.jsonl
   │                         (1128 dòng: func + line_scores để lấy dòng gợi ý)
   └─ build_context.py ───► inputs/ctx_test_pairs.jsonl  (thêm context, context_fake)
                │
                ▼  colabctl push  (đưa file vào /content/exp5/upload/ trên VM)
   Colab A100: preset `vllm`  (Qwen/Qwen3.5-9B, FP8, cổng 8000)
                │
                ▼  preset `llm_audit` hoặc `llm_ctx_test`
   llm_audit.py run   ──► <run>/<arm>.jsonl  (+ <arm>.errors.jsonl)
   llm_audit.py score ──► <run>/scores/<arm>/primevul_test_scores.jsonl, scores/summary.json
                │
                ▼  mirror / pull về  thu_nghiem/5b_llm_audit_qwen35_9b/results/<run>/
   pair_protocol.py ──► pair_protocol.json      (từng nhánh: @t0, @med, rank_acc, CI)
   compare_arms.py  ──► compare_arms.json       (hiệu giữa nhánh, bootstrap ghép cặp)
   joint_rescore.py ──► results/joint_rescore_summary.{json,md}  (hậu lọc, tập con)
```

## Dữ liệu vào

| File | Dùng cho | Sinh bởi |
|---|---|---|
| `../5a_modernbert_dinh_vi_dong/results/eval_pv1_best/test_scores.jsonl` | `--scores` của lần chạy chính và `b8k_testpairs`. Có `func` và `line_scores` (nhánh gợi ý cần `line_scores`) | [eval_ckpt.py](../../eval_ckpt.py) trong thí nghiệm 5a |
| `inputs/ctx_test_pairs.jsonl` | `--scores` của `llm_ctx_test`. Có thêm `context`, `context_fake` | [build_context.py](../../build_context.py) |
| `inputs/ctx_test_summary.json` | Thống kê độ phủ ngữ cảnh | [build_context.py](../../build_context.py) |
| `inputs/pv_test_pairs.jsonl` | Cùng 1128 hàm nhưng `line_scores` rỗng; chỉ dùng được cho nhánh không gợi ý | không tìm thấy script sinh file này trong repo |
| `inputs/valid_pairs.jsonl`, `inputs/fulltest_rest.jsonl`, `inputs/fulltest_manifest.json` | Cặp valid và hàm ngoài cặp; chưa được LLM chấm trong thí nghiệm này | [build_llm_inputs.py](../../build_llm_inputs.py) |
| `../5c_openvul_4b/results/leak_audit_openvul.json` | Chia CLEAN / LEAKED cho `joint_rescore.py` | thí nghiệm 5c |

Lưu ý: `inputs/*.jsonl` bị `.gitignore`, chỉ có trên máy. File ở lần chạy gốc có 1128 dòng (kiểm bằng đếm dòng); file điểm sau khi chấm có 1126 hàm vì hai `idx` lặp lại (theo [repo_1_exp_digest.md](../../../../docs/lich_su/repo_1_exp_digest.md)).

## Các bước

1. **Dựng ngữ cảnh (CPU, chỉ cần cho nhánh `audit_ctx*`).** Lấy mã liên quan ở commit cha của bản vá qua GitHub API; hai bản của một cặp nhận cùng một ngữ cảnh.
   ```bash
   python build_context.py --primevul ../../data/primevul --cache ../../data/ctx --splits valid test --out inputs
   ```
   Đầu ra: `inputs/ctx_<split>_pairs.jsonl`, `inputs/ctx_<split>_summary.json`.

2. **Mở VM và server vLLM (Colab).** Dùng session riêng vì cài vLLM nâng phiên bản torch trên VM.
   ```bash
   python colab/colabctl.py -s exp5llm new --gpu A100
   python colab/colabctl.py -s exp5llm start vllm
   ```
   Preset `vllm` chạy `Qwen/Qwen3.5-9B`, `--quantization fp8`, `--max-model-len 20480`, `--max-num-seqs 32` ([presets.py](../../colab/presets.py)).

3. **Đẩy file đầu vào lên VM.**
   ```bash
   python colab/colabctl.py -s exp5llm push thu_nghiem/5a_modernbert_dinh_vi_dong/results/eval_pv1_best/test_scores.jsonl /content/exp5/upload/test_scores.jsonl
   python colab/colabctl.py -s exp5llm push inputs/ctx_test_pairs.jsonl /content/exp5/upload/ctx_test_pairs.jsonl
   ```

4. **Chạy thử trước (Colab).** Kiểm tra server, prompt và tỉ lệ trả lời trên 20 cặp trước khi tốn GPU cho cả tập.
   ```bash
   python colab/colabctl.py -s exp5llm start llm_audit -- --scores /content/exp5/upload/test_scores.jsonl --out /content/exp5/llm_smoke_a100 --arms audit_hint audit_hint_nt --limit 20 --k 5 --hint_style asymmetric --workers 32
   ```
   Đầu ra gốc: `results/llm_smoke_a100/` (lệnh gốc trong [llm_smoke.log](results/llm_smoke_a100/llm_smoke.log)).

5. **Lần chạy chính, 5 nhánh (Colab).** Mỗi nhánh ghi một file `<arm>.jsonl`; chạy lại thì tiếp tục từ chỗ dở.
   ```bash
   python colab/colabctl.py -s exp5llm start llm_audit -- --scores /content/exp5/upload/test_scores.jsonl --out /content/exp5/llm_full_a100 --arms audit_hint audit_rand plain audit_hint_nt audit --k 5 --hint_style asymmetric --workers 32
   python colab/colabctl.py -s exp5llm run llm_score -- python llm_audit.py score --scores /content/exp5/upload/test_scores.jsonl --out /content/exp5/llm_full_a100
   ```
   Đầu ra gốc: `results/llm_full_a100/`. Lệnh gốc trong [llm_full.log](results/llm_full_a100/llm_full.log) dùng `--workers 64` và không ghi `--k`, `--hint_style` (xem mục "Chạy lại từ đầu").

6. **Nhánh ngữ cảnh (Colab).** Preset `llm_ctx_test` chờ server, chạy `--arms audit audit_ctx audit_ctxfake --workers 24 --max_model_len 20480`, rồi chấm điểm luôn.
   ```bash
   python colab/colabctl.py -s exp5llm start llm_ctx_test
   python colab/colabctl.py -s exp5llm mirror llm_ctx_test
   ```
   `mirror` kéo thư mục về `thu_nghiem/5b_llm_audit_qwen35_9b/results/llm_ctx_test/` (ánh xạ trong [paths.py](../../paths.py)). Preset `llm_ctx_valid` là lượt kiểm tra 60 cặp valid, nên chạy trước.

7. **Thử ngân sách suy nghĩ 8192 (Colab, tùy chọn).** Như bước 5 nhưng chỉ nhánh `audit`:
   ```bash
   python colab/colabctl.py -s exp5llm start llm_audit -- --scores /content/exp5/upload/test_scores.jsonl --out /content/exp5/b8k_testpairs --arms audit --think_budget 8192 --workers 32
   ```
   Đầu ra gốc: `results/b8k_testpairs/` (lệnh gốc trong [llm_b8k.log](results/b8k_testpairs/llm_b8k.log)).

8. **Kéo kết quả về (với preset `llm_audit`, không tự kéo).** Kéo từng file bằng `pull`, ví dụ:
   ```bash
   python colab/colabctl.py -s exp5llm pull /content/exp5/llm_full_a100/audit_hint.jsonl thu_nghiem/5b_llm_audit_qwen35_9b/results/llm_full_a100/audit_hint.jsonl
   ```
   Kéo xong mới dừng server (`kill vllm --yes`) và trả VM (`down --yes`), mỗi lệnh gọi riêng.

9. **Chấm theo cặp cho từng nhánh (CPU).**
   ```bash
   python pair_protocol.py --primevul ../../data/primevul --runs thu_nghiem/5b_llm_audit_qwen35_9b/results/llm_full_a100/scores/plain thu_nghiem/5b_llm_audit_qwen35_9b/results/llm_full_a100/scores/audit thu_nghiem/5b_llm_audit_qwen35_9b/results/llm_full_a100/scores/audit_hint thu_nghiem/5b_llm_audit_qwen35_9b/results/llm_full_a100/scores/audit_rand thu_nghiem/5b_llm_audit_qwen35_9b/results/llm_full_a100/scores/audit_hint_nt --out thu_nghiem/5b_llm_audit_qwen35_9b/results/llm_full_a100/pair_protocol.json
   ```
   Với ngữ cảnh: đổi `--runs` thành ba thư mục `results/llm_ctx_test/scores/{audit,audit_ctx,audit_ctxfake}` và `--out` thành `results/llm_ctx_test/pair_protocol.json`.

10. **So các nhánh với nhau (CPU).** Hiệu ghép cặp với CI bootstrap, gồm `audit_hint − audit_rand`.
    ```bash
    python compare_arms.py --primevul ../../data/primevul --line thu_nghiem/5a_modernbert_dinh_vi_dong/results/eval_pv1_best --llm thu_nghiem/5b_llm_audit_qwen35_9b/results/llm_full_a100 --out thu_nghiem/5b_llm_audit_qwen35_9b/results/llm_full_a100/compare_arms.json
    ```
    Với `b8k_testpairs`: thêm `--extra audit_8k=thu_nghiem/5b_llm_audit_qwen35_9b/results/b8k_testpairs/scores/audit/primevul_test_scores.jsonl --contrast audit_8k:audit` và đổi `--out` (lệnh suy ra từ phần trợ giúp tham số, chưa chạy lại).

11. **Chấm lại có hậu lọc (CPU, chỉ để tham khảo).** Lọc xác suất ≥ 85% và "sink nằm trong gợi ý", chia CLEAN / LEAKED / CHANGED / ADD_ONLY. Đường dẫn mặc định lấy từ `paths.py`; chạy từ gốc repo để `--primevul_dir data` đúng.
    ```bash
    python experiments/exp5_line_labels/joint_rescore.py
    ```
    Đầu ra: `results/joint_rescore_summary.json` và `.md`.

## Kiểm chứng bắt buộc

- **Nhánh đối chứng ngẫu nhiên.** Luôn chạy `audit_rand` cùng lượt với `audit_hint`, cùng số dòng gợi ý. Chỉ kết luận về gợi ý từ hiệu `audit_hint − audit_rand` trong `compare_arms.json`, không từ `audit_hint − audit`.
- **Ngữ cảnh giả.** Luôn chạy `audit_ctxfake` (cùng file, cùng độ dài, hàm không được gọi) cùng `audit_ctx`, và so cả với `audit` không ngữ cảnh chạy trong cùng lượt.
- **Hai ngưỡng cố định.** Báo cáo cả @t0 (phán quyết của LLM) và @med (ngưỡng trung vị), cùng `rank_acc` không phụ thuộc ngưỡng. Ghi kèm tỉ lệ báo lỗi thực ở @med vì điểm bị hòa nhiều.
- **CI bootstrap.** Mỗi Net và mỗi hiệu phải kèm CI 95% (lấy mẫu lại theo cặp). CI chứa 0 thì không gọi là cải thiện.
- **Tiêu chí chốt trước khi xem test.** Với ngữ cảnh: thật − giả trên 337 cặp cân độ dài ≥ +5 và CI không chứa 0 (theo [README_exp5_2026-11-21.md](../../../../docs/lich_su/README_exp5_2026-11-21.md)). Bộ lọc chọn sau khi xem test (như `joint_rescore.py`) phải ghi rõ là hậu kiểm.
- **Tập con.** Xem thêm cặp cân độ dài, cặp có dòng lỗi, cặp bản vá chỉ thêm dòng; và so `P-C` với `null_P-C` để tách hiệu ứng của tỉ lệ báo lỗi.
- **Sức khỏe của lượt chạy** trong `scores/summary.json`: `answer_rate`, `modes` (đếm `think_forced`), `transport_errors.still_unanswered`, `cut_functions`.
- **Kiểm thử code:** `python test_llm_audit_v2.py` (chỉ dùng thư viện chuẩn).

## Chạy lại từ đầu

> `python` trong các lệnh dưới là bản Python 3.12 có đủ thư viện. Trong PowerShell gọi bằng đường dẫn đầy đủ; lệnh `python` trần trong shell là bản msys, thiếu thư viện ([AGENTS.md](../../../../AGENTS.md), mục 7).

1. Cần có mô hình dòng của 5a đã chấm (`eval_pv1_best/test_scores.jsonl`) và `data/primevul/`.
2. Làm lần lượt các bước 1 → 11. Bước 2–8 trên Colab, bước 1 và 9–11 trên máy.
3. Để giống lần chạy gốc, phải ghi rõ `--k 5`: mặc định hiện tại là `--k 3`, còn file thô gốc có 5 dòng gợi ý mỗi hàm.
4. `--hint_style asymmetric` là suy đoán: câu trả lời thô của lần gốc nhắc tới dòng "flagged" và không có chữ "static analysis" của kiểu `neutral`. Không file nào lưu prompt gốc, nên chưa kiểm chắc được.
5. `--workers` nên ≤ `--max-num-seqs` của server (theo trợ giúp tham số). Lần gốc dùng 64; preset `vllm` đọc biến môi trường `LLM_MAX_SEQS` trên VM (mặc định 32).
6. Kết quả sẽ không trùng từng số: docstring `llm_audit.py` ghi seed theo hàm không làm lần chạy lại giống hệt. Hai lần chạy nhánh `audit` đã lưu lệch nhau về tỉ lệ báo lỗi (xem README, mục Hạn chế).
7. Theo dõi lượt chạy bằng `logs <job> -f` trong một tab terminal đang mở; không viết script theo dõi riêng.

## File code liên quan

| File | Vai trò |
|---|---|
| [llm_audit.py](../../llm_audit.py) | `run`: gọi LLM cho từng hàm, từng nhánh. `score`: đổi câu trả lời thành điểm và `summary.json` |
| [build_context.py](../../build_context.py) | Dựng ngữ cảnh thật và ngữ cảnh giả cho từng cặp |
| [build_llm_inputs.py](../../build_llm_inputs.py) | Dựng file cặp valid và mẫu hàm ngoài cặp cho đánh giá toàn tập test |
| [pair_protocol.py](../../pair_protocol.py) | P-C / P-V / P-B / P-R, Net, `rank_acc`, CI, tập con theo độ dài |
| [compare_arms.py](../../compare_arms.py) | Hiệu ghép cặp giữa các nhánh, có CI; thêm nhánh ngoài bằng `--extra`, `--contrast` |
| [joint_rescore.py](../../joint_rescore.py) | Hậu lọc theo xác suất và sink-trong-gợi-ý; bảng CLEAN / LEAKED |
| [fulltest_metrics.py](../../fulltest_metrics.py) | Chỉ số trên toàn tập test từ mẫu phân tầng; chưa dùng được ở 5b vì thiếu điểm hàm ngoài cặp |
| [test_llm_audit_v2.py](../../test_llm_audit_v2.py) | Kiểm thử đơn vị cho `llm_audit.py` |
| [paths.py](../../paths.py) | Ánh xạ tên run (`llm_*`, `b8k_*`, `joint_rescore*`) vào thư mục 5b |
| [colab/presets.py](../../colab/presets.py) | Preset `vllm`, `llm_audit`, `llm_ctx_valid`, `llm_ctx_test` |
| [colab/colabctl.py](../../colab/colabctl.py) | Điều khiển Colab: `new`, `start`, `run`, `push`, `pull`, `mirror`, `logs`, `kill`, `down` |
