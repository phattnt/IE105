# Pipeline 5c – Chấm mô hình OpenVul-4B (SFT) trên 564 cặp PrimeVul

Kết quả và cách đọc số: xem [README.md](README.md). Lệnh Python chạy từ `experiments/exp5_line_labels/`; lệnh `colabctl.py` chạy trong `colab/`.

## Sơ đồ

```
5a: eval_pv1_best/test_scores.jsonl          Leopo1d/OpenVul-Qwen3-4B-SFT-ep3
(1126 hàm của 564 cặp + điểm từng dòng)      (vLLM trên Colab, preset vllm_openvul)
              |                                          |
              +-------------------+----------------------+
                                  v
              [1] llm_audit.py run   (3 nhánh: plain, audit, audit_hint; K=3 dòng gợi ý)
                                  |  -> results/openvul_test/<arm>.jsonl
                                  v
              [2] llm_audit.py score -> results/openvul_test/scores/<arm>/primevul_test_scores.jsonl
                                  |                      + scores/summary.json
          +-----------------------+------------------------+
          v                       v                        v
[3] pair_protocol.py     [4] compare_arms.py      [6] joint_rescore.py  <-- [5] leak_audit_openvul.json
 P-C/P-V/P-B/P-R, Net     hiệu giữa các nhánh      ALL / CLEAN / LEAKED       (dữ liệu SFT OpenVul
 @t0, @med, rank_acc      (bootstrap ghép cặp)     + lọc probability >= 85%    so với 564 cặp test)
 -> pair_protocol.json    -> compare_arms.json     -> openvul_rescore_summary.{json,md}
```

## Dữ liệu vào

| Thứ | Ở đâu | Ghi chú |
|---|---|---|
| Cặp test PrimeVul | `data/primevul/primevul_test_paired.jsonl` | 564 cặp; trên VM Colab là `/content/exp5/primevul` |
| Hàm + điểm dòng của mô hình `pv1` | [../5a_modernbert_dinh_vi_dong/results/eval_pv1_best/test_scores.jsonl](../5a_modernbert_dinh_vi_dong/results/eval_pv1_best/) | 1126 dòng; các trường `idx, target, pair_idx, chars, func, flaw_lines, logit, line_scores`. Preset đọc nó ở `/content/exp5/upload/test_scores.jsonl`. Preset không ghi tên file nguồn; theo tài liệu cũ gợi ý lấy từ `pv1` ([repo_1_exp_digest.md](../../../../docs/lich_su/repo_1_exp_digest.md), mục 1.H) |
| Mô hình | `Leopo1d/OpenVul-Qwen3-4B-SFT-ep3` (Hugging Face) | khai báo ở [../../colab/presets.py](../../colab/presets.py), biến `OPENVUL_MODEL` |
| Danh sách cặp CLEAN / LEAKED | [results/leak_audit_openvul.json](results/leak_audit_openvul.json) | có sẵn; script tạo ra nó không còn trong repo (xem bước 5) |

## Các bước

Bước 1–2 cần GPU và **chỉ chạy trên Colab** qua `colab/colabctl.py`, không chạy trên CPU máy local. Dùng một phiên riêng cho vLLM (ví dụ `-s exp5llm`) vì cài vLLM sẽ nâng phiên bản torch ([../../colab/README.md](../../colab/README.md)).

1. **Dựng máy chủ mô hình và sinh câu trả lời** – mỗi hàm được hỏi một lần cho mỗi nhánh.
   - Script: [../../llm_audit.py](../../llm_audit.py) `run`. Preset: `vllm_openvul` (máy chủ, bfloat16, `--max-model-len 16384`) rồi `openvul_smoke` (thử 10 cặp) rồi `openvul_test` (toàn bộ).
   - Lệnh mẫu (PowerShell, trong `colab/`):
     ```powershell
     python -u colabctl.py -s exp5llm new --gpu L4
     python -u colabctl.py -s exp5llm push ..\thu_nghiem\5a_modernbert_dinh_vi_dong\results\eval_pv1_best\test_scores.jsonl /content/exp5/upload/test_scores.jsonl
     python -u colabctl.py -s exp5llm start vllm_openvul
     python -u colabctl.py -s exp5llm start openvul_smoke      # thử 10 cặp, chờ xong và xem log trước
     python -u colabctl.py -s exp5llm start openvul_test
     python -u colabctl.py -s exp5llm mirror openvul_test --down
     ```
   - Lệnh mà preset `openvul_test` chạy trên VM: `python llm_audit.py run --scores .../upload/test_scores.jsonl --out .../openvul_test --arms audit_hint audit plain --k 3 --hint_style neutral --workers 24 --tokenizer Leopo1d/OpenVul-Qwen3-4B-SFT-ep3`. Ngân sách suy nghĩ để mặc định (`--think_budget 1536`, `--answer_tokens 768`).
   - Đầu ra: `results/openvul_test/{plain,audit,audit_hint}.jsonl` (câu trả lời thô, có toàn văn suy luận). `mirror` tự kéo thư mục `openvul_test` về `results/` theo [../../paths.py](../../paths.py). Loại GPU của lượt chạy gốc không được ghi lại; `L4` ở trên chỉ là giá trị mặc định của `new`.

2. **Đổi câu trả lời thành điểm** – để các script chấm cặp đọc được.
   - Script: `llm_audit.py score` (preset `openvul_test` chạy luôn sau bước 1).
   - Công thức: điểm = (+1 nếu `vulnerable`, −1 nếu không) + (`probability` − 50)/100. Dấu của điểm là phán quyết, nên ngưỡng 0 chính là "@t0". Hàm không có câu trả lời đọc được nhận điểm 0 (không bị gắn cờ).
   - Đầu ra: `results/openvul_test/scores/<arm>/primevul_test_scores.jsonl` và `results/openvul_test/scores/summary.json`.

3. **Chấm cặp theo giao thức chuẩn** – P-C / P-V / P-B / P-R, Net, rank_acc, ở hai ngưỡng.
   - Script: [../../pair_protocol.py](../../pair_protocol.py) (CPU, cần `numpy` và `scikit-learn`).
   - Lệnh mẫu:
     ```bash
     R=thu_nghiem/5c_openvul_4b/results
     python pair_protocol.py --primevul ../../data/primevul \
       --runs $R/openvul_test/scores/plain $R/openvul_test/scores/audit $R/openvul_test/scores/audit_hint \
       --clean_json $R/leak_audit_openvul.json --out $R/openvul_test/pair_protocol.json
     ```
   - Đầu ra: `results/openvul_test/pair_protocol.json`. Bản đang lưu được tạo **trước** khi có `--clean_json` và trước khi sửa cách tính `rank_acc_debiased`; chạy lại sẽ có thêm tập `clean` / `leaked`.

4. **So các nhánh với nhau** – hiệu Net và rank_acc trên cùng các cặp, kèm CI bootstrap ghép cặp.
   - Script: [../../compare_arms.py](../../compare_arms.py) (CPU; nó import `pair_protocol` nên cũng cần `numpy` và `scikit-learn`).
   - Lệnh mẫu:
     ```bash
     python compare_arms.py --primevul ../../data/primevul \
       --line thu_nghiem/5a_modernbert_dinh_vi_dong/results/eval_pv1_best \
       --llm $R/openvul_test --clean_json $R/leak_audit_openvul.json --out $R/openvul_test/compare_arms.json
     ```
   - Đầu ra: `results/openvul_test/compare_arms.json` (khóa `arms` và `contrasts`; có thêm `line_model` và `llm_mean`).

5. **Kiểm rò rỉ train/test** – tìm cặp test trùng với dữ liệu huấn luyện SFT của OpenVul.
   - Đầu ra có sẵn: `results/leak_audit_openvul.json` (`total_pairs`, `leaked_pairs_count`, `clean_pairs_count`, `leak_percentage`, `clean_pair_indices`, `leaked_pair_indices`; mỗi cặp ghi dạng `[idx hàm lỗi, idx hàm vá]`).
   - **Không có script trong repo để tạo lại file này.** [../../leak_audit.py](../../leak_audit.py) là script khác (kiểm rò rỉ SecVulEval / PrimeVul cho mô hình dòng ở 5a). Bản mở rộng cho OpenVul-GRPO là [../../audit_gd0_cpu.py](../../audit_gd0_cpu.py) (thuộc 5d); nó nhận file này làm đầu vào qua `--sft_leak`.

6. **Chấm lại theo tập con và thử lọc theo độ tự tin** – ALL / CLEAN / LEAKED / CHANGED / ADD_ONLY.
   - Script: [../../joint_rescore.py](../../joint_rescore.py) (CPU, cần `numpy`).
   - Lệnh mẫu:
     ```bash
     python joint_rescore.py --llm_dir $R/openvul_test --ctx_dir none --primevul_dir ../../data \
       --leak_audit $R/leak_audit_openvul.json \
       --out $R/openvul_rescore_summary.json --md_out $R/openvul_rescore_summary.md
     ```
   - `--ctx_dir none` để script không nạp hai nhánh `audit_ctx` / `audit_ctxfake` của Qwen3.5-9B (mặc định nó trỏ sang lượt `llm_ctx_test` của 5b; bản đang lưu có dính hai nhánh này).
   - Luật quyết định ở đây là `vulnerable` = true và `probability` ≥ 50, hơi khác bước 3. Bootstrap 1000 lần, seed cố định.
   - Đầu ra: `results/openvul_rescore_summary.{json,md}`.

## Kiểm chứng bắt buộc

- **Rò rỉ train/test:** luôn báo số trên `CLEAN` (408 cặp) cạnh số toàn tập. Nguồn: `results/leak_audit_openvul.json`.
- **Nhánh đối chứng:** gợi ý thật (`audit_hint`) phải được so với gợi ý ngẫu nhiên (`audit_rand`) dưới cùng prompt. Lượt này **chưa có** `audit_rand`; mọi kết luận về gợi ý dòng ở mức hàm đều phải ghi rõ điều đó. Muốn bổ sung: thêm `audit_rand` vào `--arms` của preset `openvul_test` (hoặc dùng cặp `plain_hint` / `plain_rand`).
- **Hai ngưỡng:** báo cả @t0 và @med, kèm flag_rate thật ở @med. Điểm rời rạc nên @med không cho flag_rate 50%.
- **Mức ngẫu nhiên và CI bootstrap:** so P-C với `null_P-C` trong `pair_protocol.json` (gắn cờ độc lập với cùng flag_rate); chỉ nói "hơn" khi CI của hiệu ghép cặp (bước 4) không chứa 0.
- **Độ dài:** xem thêm tập cặp có độ dài gần bằng nhau và `rank_acc` sau khi trừ độ dài; luật "hàm dài hơn là bản vá" là mốc so sánh trong `pair_protocol.json`.
- **Cắt suy nghĩ:** đọc `modes.think_forced` trong `scores/summary.json`; các nhánh có tỷ lệ này khác nhau thì hiệu giữa chúng bị nhiễu.
- **Không chọn ngưỡng sau khi xem test:** các hàng "Prob >= 85%" ở bước 6 là hậu kiểm, không dùng làm kết quả chính.

## Chạy lại từ đầu

> `python` trong các lệnh dưới là bản Python 3.12 có đủ thư viện. Trong PowerShell gọi bằng đường dẫn đầy đủ; lệnh `python` trần trong shell là bản msys, thiếu thư viện ([AGENTS.md](../../../../AGENTS.md), mục 7).

1. Kiểm tra `thu_nghiem/5a_modernbert_dinh_vi_dong/results/eval_pv1_best/test_scores.jsonl` còn đó (nếu không, dựng lại ở 5a).
2. Chạy bước 1–2 trên Colab bằng các lệnh `colabctl.py` ở trên. Theo dõi log trong một tab terminal; `mirror ... --down` sẽ kéo kết quả về và trả VM.
3. Chạy bước 3, 4, 6 trên máy có `numpy` / `scikit-learn`. Máy local hiện không có `numpy`; khi đó chạy trên một phiên Colab CPU (`colabctl.py new --gpu none`, rồi `colabctl.py run <tên> -- <lệnh>`). Bước 5 không chạy lại được; giữ nguyên `results/leak_audit_openvul.json`.
4. Lưu ý: chạy lại bước 1 sẽ **không** cho đúng các con số cũ, vì kết quả sinh của vLLM không lặp lại y hệt giữa các lần chạy (ghi trong docstring của `llm_audit.py`). Đừng ghi đè `results/openvul_test/`; đặt tên lượt mới bắt đầu bằng `openvul_` để `paths.py` xếp nó vào thư mục này.

## File code liên quan

| File | Vai trò |
|---|---|
| [../../llm_audit.py](../../llm_audit.py) | Sinh câu trả lời theo từng nhánh (`run`) và đổi thành điểm (`score`) |
| [../../colab/presets.py](../../colab/presets.py), [../../colab/colabctl.py](../../colab/colabctl.py) | Preset `vllm_openvul`, `openvul_smoke`, `openvul_test`; điều khiển phiên Colab (`new`, `push`, `start`, `mirror`, `run`, `down`) |
| [../../pair_protocol.py](../../pair_protocol.py) | Chỉ số cặp ở @t0 và @med, `null_P-C`, rank_acc, tập con theo độ dài |
| [../../compare_arms.py](../../compare_arms.py) | Hiệu giữa các nhánh, `line_model`, `llm_mean` |
| [../../joint_rescore.py](../../joint_rescore.py) | Chấm lại theo CLEAN / LEAKED / CHANGED / ADD_ONLY, lọc `probability` ≥ 85% |
| [../../leak_audit.py](../../leak_audit.py), [../../audit_gd0_cpu.py](../../audit_gd0_cpu.py) | Kiểm rò rỉ cho mô hình dòng (5a) và cho OpenVul-GRPO (5d); cả hai **không** tạo `leak_audit_openvul.json` |
| [../../build_llm_inputs.py](../../build_llm_inputs.py) | Dựng tập vào khác cho `llm_audit.py` (cặp valid, phần còn lại của test); lượt 5c không dùng |
| [../../paths.py](../../paths.py) | Ánh xạ tên lượt chạy `openvul_*` và `leak_audit_openvul*` về thư mục này |
