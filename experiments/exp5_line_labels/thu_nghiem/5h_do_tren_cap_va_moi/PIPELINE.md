# Pipeline 5h – Đo các mô hình sẵn có trên cặp vá mới

Mọi lệnh chạy từ `experiments/exp5_line_labels/`. Suy luận mô hình chạy trên Colab qua `colab/colabctl.py`. Chấm điểm (`score_post148.py`) chạy trên máy cá nhân, 0 CU.

## Sơ đồ

```
inputs/post_cutoff_148_pairs.jsonl ──┬───────────────────────────────┬──────────────────────────────┐
                                     │                               │                              │
điểm lưu ModernBERT pv1 (5a)         │      PrimeVul train/valid/test│                              │
        │                            │              │                │                              │
        ▼                            ▼              ▼                ▼                              │
[1] score_extra_pairs_lines.py ──► 148 cặp     [2] probe_llm_t1.py --extra_pair_eval                │
    score_pairs_lines.py ────────► 564 cặp         trích đặc trưng Qwen-7B (PrimeVul, rồi 148 cặp)  │
        │  (Colab, b1_modernbert_pv1)              khớp lại đầu dò như 5e, chấm 148 cặp             │
        │                                           │  (Colab, b1_probe_qwen25_7b)                  │
        ▼                                           ▼                                               ▼
   extra_pair_scores.jsonl               scores/<phương pháp>/extra_pair_scores.jsonl      điểm sẵn có của 5f
        └───────────────────────────┬───────────────┴───────────────────────────────────────────────┘
                                    ▼
                  [3] score_post148.py (máy cá nhân)
                      + hai luật độ dài tính từ số ký tự
                      + kiểm "đúng mô hình cũ" (--repro)
                                    ▼
                  results/b1_post148_report/post148_report.{md,json}
```

## Dữ liệu vào

| Dữ liệu | Ở đâu trên máy cá nhân | Đẩy lên máy ảo thành |
|---|---|---|
| 148 cặp vá mới | `inputs/post_cutoff_148_pairs.jsonl` (không commit; sinh bởi `thu_nghiem/5g_cham_mu_llm_manh/build_changa_and_post148.py`) | `/content/exp5/upload/post_cutoff_148_pairs.jsonl` |
| Điểm lưu ModernBERT pv1 | `data/colab_ckpt/slide_ModernBERT-base_2048_s0_pv1/ckpt_best.pt` (299 MB, không commit) | `/content/exp5/upload/pv1_ckpt_best.pt` |
| Danh sách lấy mẫu toàn tập test | `inputs/fulltest_manifest.json` | `/content/exp5/upload/fulltest_manifest.json` |
| Điểm ModernBERT trên toàn tập test | `thu_nghiem/5a_modernbert_dinh_vi_dong/results/eval_pv1_best/test_scores.jsonl` | `/content/exp5/upload/test_scores.jsonl` |
| 40 cặp gán tay | `thu_nghiem/5e_qwen7b_tang1_probe/results/patch_taxonomy/manual_labels_test40.json` | `/content/exp5/upload/manual_labels_test40.json` |
| PrimeVul bản gốc | `data/primevul/` (không commit) | có sẵn sau `colabctl new`; preset tự kiểm |
| Điểm của 5f trên 148 cặp | `thu_nghiem/5f_qwen7b_tang2_lora/results/<run>/scores/<nhánh>/extra_pair_scores.jsonl` | không cần |

Ba file giữa chỉ để lượt đầu dò chạy **y như** lượt 5e (cùng mẫu toàn tập test, cùng bảng báo cáo). Không file nào chứa nhãn của 148 cặp.

**Điều kiện "chỉ mã nguồn":** file 148 cặp có cả hai bản và tên CVE, nhưng script chỉ đưa cho mô hình **thân của một hàm** mỗi lần. Các trường khác (CVE, dự án, ngày) chỉ được chép sang file điểm để chia nhóm lúc chấm.

## Các bước

0. **Chạy thử** (bắt buộc, vài phút sau khi tải xong mô hình 7B): preset `b1_smoke`.
   - ModernBERT trên 20 cặp; đầu dò trên 40 cặp mỗi tập, bỏ toàn tập test.
   - Kiểm: không lỗi bộ nhớ, có dòng `EXTRA_PAIRS_DONE` và `T1_PROBE_DONE`, file điểm đủ số dòng, đầu ra về `colab/work/smoke/smoke_b1/`.
   - Bộ nhớ đệm đặc trưng của lượt thử có đuôi `_smoke40`, lượt thật không đọc nhầm.
1. **ModernBERT.** Preset `b1_modernbert_pv1` (khoảng 10 phút trên L4):
   - `score_extra_pairs_lines.py` → `extra_pair_scores.jsonl` (148 dòng), `extra_pair_lines.jsonl` (điểm từng dòng, không chứa mã), `run_info.json`.
   - `score_pairs_lines.py` → `primevul_pair_lines.jsonl` trên 564 cặp test PrimeVul, để kiểm điểm lưu đúng là mô hình `eval_pv1_best`. File này có chứa mã nên không commit.
2. **Đầu dò.** Preset `b1_probe_qwen25_7b` (khoảng 1,5–2 giờ trên L4):
   - Cùng lệnh với preset `gd3_1_probe_qwen25_7b` của 5e, thêm `--extra_pair_eval` và một file đệm đặc trưng riêng.
   - Trích đặc trưng PrimeVul trước, 148 cặp sau (lượt riêng), rồi khớp lại mọi đầu dò trên train/valid PrimeVul.
   - Đầu ra: `t1_report.md` (có thêm mục 5 cho 148 cặp), `t1_results.json`, `scores/<phương pháp>/{primevul_test_scores,fulltest_scores,extra_pair_scores}.jsonl`.
3. **Chấm.** `score_post148.py` trên máy cá nhân: đọc file cặp và các file `extra_pair_scores.jsonl`, tính hai luật độ dài, in bảng từng nhóm, hiệu mô hình trừ luật độ dài trên cùng cặp, và mục 0 "có đúng là mô hình cũ không".
   - Script từ chối file điểm thiếu cặp hoặc có số ký tự khác file cặp (tức chấm trên đề khác).
   - Phép kiểm "đúng mô hình cũ" ghép hàm theo `idx`; khi hai file không chung `idx` nào và đều có mã của hàm thì ghép theo nhãn + nội dung hàm (cột "Ghép theo" trong báo cáo ghi cách đã dùng).
   - **Bước B1b** (thêm ngày 22/11/2026): mục 4 của báo cáo tách mỗi nhóm thành "bản vá dài hơn" và "bản vá ngắn hơn" (đếm ký tự; cặp bằng nhau bỏ ra), rồi tính lại xếp hạng cặp, Net@t0, Net@med với khoảng tin cậy. Net@med dùng trung vị của chính nhóm con. Mục 0 đến 3 của báo cáo không đổi một ký tự nào khi thêm mục 4.
4. **Kiểm công thức.** `check_pair_math.py` (máy cá nhân, khoảng 1 phút) tự đọc các file `extra_pair_scores.jsonl` của B1 và in d, tương quan, d_z từng nhóm vào mục 2 của `_so_sanh_chung/results/so_sanh_kiem_cong_thuc/kiem_cong_thuc.md`.

Đặc trưng đã trích của lượt đầu dò được kéo về `colab/work/tmp_emb/b1_qwen25_7b_feats.npz` (864 MB, 15.066 hàm × 4 tầng × 3.584 chiều, cả gộp trung bình lẫn token cuối) và `b1_qwen25_7b_feats_extra.npz` (296 hàm của 148 cặp). Không commit. Có hai file này thì khớp lại đầu dò không cần GPU.

## Cổng kiểm đã đặt trước

B1 là phép đo, **không có cổng qua**. Chỉ có luật dừng và hai phép kiểm kỹ thuật. Không sửa ngưỡng sau khi thấy số.

| Kiểm | Ngưỡng | Đọc ở đâu | Kết quả 22/11/2026 |
|---|---:|---|---|
| Luật dừng: Net@med của `modernbert_5a` hoặc `probe_len_orth_5e` trên `e7_post` | ≥ +25 thì dừng, xem lại bước C | mục 2 của `post148_report.md`, bảng `e7_post` | −2,2 và +6,7 → **không kích hoạt** |
| Đúng mô hình cũ (ModernBERT, đầu dò) | ≥ 99% số hàm PrimeVul lệch ≤ 0,1 logit, đủ mọi hàm | mục 0 của `post148_report.md` | 100,0% và 100,0% → **đạt** (ModernBERT ghép theo nội dung hàm, xem dưới) |
| Mô hình so với mốc độ dài | khoảng tin cậy của hiệu chứa 0 → "chưa phân biệt được" | mục 3 của `post148_report.md` | `e7_post`: cả hai nhánh đặt trước **chưa phân biệt được** |
| B1b: xếp hạng cặp ở nhóm bản vá ngắn hơn | khoảng tin cậy chứa 50% → "chưa phân biệt được với đoán mò" | mục 4 của `post148_report.md`, nhóm `all_148` (15 cặp) | cả năm mô hình **chưa phân biệt được với đoán mò** |

Nhánh chính của đầu dò (`probe_len_orth`) được chỉ định trước; các phương pháp khác chỉ để tham khảo. Quyết định theo từng kết cục nằm ở [README.md](README.md).

**Thay đổi sau khi thấy kết quả (ghi lại cho minh bạch):** lần chấm đầu, phép kiểm ModernBERT trượt vì hai file đánh số hàm khác kiểu (0 hàm chung `idx`). Khoá ghép được đổi sang nội dung hàm; ngưỡng 99% / 0,1 logit giữ nguyên. Phương pháp tham khảo `probe_std` được thêm vào bảng (tên `ref_probe_std_5e`) sau khi thấy nó cao trong `t1_report.md`, để có khoảng tin cậy; nó không được xét cho luật dừng.

## Chạy lại từ đầu

> `python` trong các lệnh dưới là bản Python 3.12 có đủ thư viện. Trong PowerShell gọi bằng đường dẫn đầy đủ; lệnh `python` trần trong shell là bản msys, thiếu thư viện ([AGENTS.md](../../../../AGENTS.md), mục 7).

```
python colab/colabctl.py -s exp5llm new --gpu L4
python colab/colabctl.py -s exp5llm push inputs/post_cutoff_148_pairs.jsonl /content/exp5/upload/post_cutoff_148_pairs.jsonl
python colab/colabctl.py -s exp5llm push ../../data/colab_ckpt/slide_ModernBERT-base_2048_s0_pv1/ckpt_best.pt /content/exp5/upload/pv1_ckpt_best.pt
python colab/colabctl.py -s exp5llm push inputs/fulltest_manifest.json /content/exp5/upload/fulltest_manifest.json
python colab/colabctl.py -s exp5llm push thu_nghiem/5a_modernbert_dinh_vi_dong/results/eval_pv1_best/test_scores.jsonl /content/exp5/upload/test_scores.jsonl
python colab/colabctl.py -s exp5llm push thu_nghiem/5e_qwen7b_tang1_probe/results/patch_taxonomy/manual_labels_test40.json /content/exp5/upload/manual_labels_test40.json

python colab/colabctl.py -s exp5llm start b1_smoke                 # chạy thử
python colab/colabctl.py -s exp5llm mirror b1_smoke
python colab/colabctl.py -s exp5llm start b1_modernbert_pv1        # xong mới chạy lượt sau, không chạy song song
python colab/colabctl.py -s exp5llm mirror b1_modernbert_pv1
python colab/colabctl.py -s exp5llm start b1_probe_qwen25_7b
python colab/colabctl.py -s exp5llm mirror b1_probe_qwen25_7b --down
```

Chấm trên máy cá nhân (một lệnh, viết xuống dòng cho dễ đọc):

```
python score_post148.py
  --scores modernbert_5a=thu_nghiem/5h_do_tren_cap_va_moi/results/b1_modernbert_pv1/extra_pair_scores.jsonl
           probe_len_orth_5e=thu_nghiem/5h_do_tren_cap_va_moi/results/b1_probe_qwen25_7b/scores/probe_len_orth/extra_pair_scores.jsonl
           lora_5f=thu_nghiem/5f_qwen7b_tang2_lora/results/gd3_2_lora_siamese_bf16/scores/lora_nohint/extra_pair_scores.jsonl
           head_only_5f=thu_nghiem/5f_qwen7b_tang2_lora/results/gd3_2_head_only_mha_bf16/scores/head_only/extra_pair_scores.jsonl
           ref_probe_std_5e=thu_nghiem/5h_do_tren_cap_va_moi/results/b1_probe_qwen25_7b/scores/probe_std/extra_pair_scores.jsonl
  --repro  modernbert_5a=thu_nghiem/5h_do_tren_cap_va_moi/results/b1_modernbert_pv1/primevul_pair_lines.jsonl,thu_nghiem/5a_modernbert_dinh_vi_dong/results/eval_pv1_best/primevul_pair_lines.jsonl
           probe_len_orth_5e=thu_nghiem/5h_do_tren_cap_va_moi/results/b1_probe_qwen25_7b/scores/probe_len_orth/primevul_test_scores.jsonl,thu_nghiem/5e_qwen7b_tang1_probe/results/gd3_1_probe_qwen25_7b/scores/probe_len_orth/primevul_test_scores.jsonl
           ref_probe_std_5e=thu_nghiem/5h_do_tren_cap_va_moi/results/b1_probe_qwen25_7b/scores/probe_std/primevul_test_scores.jsonl,thu_nghiem/5e_qwen7b_tang1_probe/results/gd3_1_probe_qwen25_7b/scores/probe_std/primevul_test_scores.jsonl

python check_pair_math.py
```

Bảng hiện có được sinh bằng đúng lệnh này ngày 22/11/2026.

Gõ lệnh dài vào một tab terminal đang mở để nhìn được log; không gộp lệnh `kill` với lệnh khác. Xong việc thì máy ảo phải được tắt và ghi một dòng vào [docs/SO_CU.md](../../../../docs/SO_CU.md). Quy tắc đầy đủ ở [AGENTS.md](../../../../AGENTS.md).

## File code liên quan

| File | Vai trò |
|---|---|
| `score_extra_pairs_lines.py` | chấm một file cặp bằng điểm lưu của `train_lines.py` (ModernBERT), chỉ suy luận |
| `score_pairs_lines.py` | chấm 564 cặp test PrimeVul, dùng để kiểm điểm lưu |
| `probe_llm_t1.py` | đầu dò của 5e; cờ mới `--extra_pair_eval` (chỉ chấm, không khớp) và `--smoke_pairs` |
| `score_post148.py` | bảng tổng trên 148 cặp: luật độ dài, từng mô hình, hiệu trên cùng cặp, kiểm "đúng mô hình cũ", tách theo loại bản vá (B1b) |
| `check_pair_math.py` | d, tương quan, d_z của từng mô hình trên `e7_post` và `e5_post` (bảng kiểm công thức dùng chung) |
| `test_plan_v3_t1.py`, `test_post148.py`, `test_check_pair_math.py` | kiểm thử đơn vị cho các hàm trên |
| `colab/presets.py` | các preset `b1_*` |
| `paths.py` | luật `b1_` → thư mục này |
