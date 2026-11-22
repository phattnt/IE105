# Pipeline 5f – Tinh chỉnh LoRA theo cặp trên Qwen2.5-Coder-7B

Mọi lệnh chạy từ `experiments/exp5_line_labels/`. Huấn luyện và chấm đều chạy trên Colab qua `colab/colabctl.py`; không thử trên CPU máy cá nhân.

## Sơ đồ

```
PrimeVul train/valid/test          inputs/post_cutoff_148_pairs.jsonl     điểm dòng ModernBERT (5a)
        │                                        │                                 │
        ▼                                        │                                 │
[0] chạy thử tốc độ / VRAM  (..._speed, ..._sanity)                                │
        │  qua cổng kỹ thuật                     │                                 │
        ▼                                        ▼                                 │
[1] train_lora_t2.py ───────────────► chấm 564 cặp + toàn tập test + 148 cặp       │
        │   (LoRA tầng 12..27 + đầu phân loại, mất mát theo cặp)                   │
        │        └─► scores/<nhánh>/*.jsonl, t2_results.json, t2_report.md         │
        ▼                                                                          │
[2] pair_protocol.py ───────────────► pair_protocol_t2.json                        │
        ▼                                                                          ▼
[3] eval_qwen_line_occlusion.py ────► qwen_line_occlusion.{md,json}  (so với ModernBERT, dòng dài nhất, ngẫu nhiên)
        ▼
[4] fulltest_f1.py (máy cá nhân, 0 CU) ► ../_so_sanh_chung/results/fulltest_f1.md
```

## Dữ liệu vào

| Dữ liệu | Ở đâu | Ghi chú |
|---|---|---|
| PrimeVul bản gốc | `data/primevul/` (không commit) | cặp sạch tính lại trong script: 4.347 train, 562 valid, 564 test |
| Danh sách lấy mẫu toàn tập test | `inputs/fulltest_manifest.json` | hàm lành lấy mẫu có trọng số 12,327 |
| 148 cặp sau mốc kiến thức | `inputs/post_cutoff_148_pairs.jsonl` | sinh bởi `thu_nghiem/5g_cham_mu_llm_manh/build_changa_and_post148.py`; phải `push` lên máy ảo trước |
| Điểm dòng của ModernBERT | `thu_nghiem/5a_modernbert_dinh_vi_dong/results/eval_pv1_best/test_scores.jsonl` | đẩy lên máy ảo thành `/content/exp5/upload/test_scores.jsonl` |

## Các bước

0. **Chạy thử trước khi chạy thật** (bắt buộc, vài phút): kiểm không OOM, tốc độ đủ, mất mát không NaN.
   - Preset: `gd3_2_lora_sanity`, `gd3_2_mha_bf16_speed`, `gd3_2_siamese_bf16_speed`
1. **Huấn luyện + chấm.** `train_lora_t2.py` huấn luyện 2 vòng, chọn điểm lưu tốt nhất theo valid, rồi chấm ba tập.
   - Preset lượt chính: `gd3_2_lora_siamese_bf16` · Đối chứng: `gd3_2_head_only_mha_bf16` (thêm cờ `--head_only`)
   - Cờ chính: `--backbone_dtype bf16 --lora_from_layer 12 --head_arch siamese_res_mha --lora_dropout 0.0 --extra_pair_eval <148 cặp>`
   - Đầu ra trên máy ảo: `/content/exp5/<run>/`; `mirror` kéo về `thu_nghiem/5f_qwen7b_tang2_lora/results/<run>/`
2. **Chấm theo cặp.** `pair_protocol.py --runs <run>/scores/<nhánh>` ghi `pair_protocol_t2.json` (nằm sẵn trong preset).
3. **Định vị dòng.** `eval_qwen_line_occlusion.py --ckpt <ckpt_best>` che từng dòng và đọc trọng số chú ý, so với ModernBERT và hai đối chứng (nằm sẵn trong preset lượt chính).
4. **F1 toàn tập test.** `python fulltest_f1.py` đọc điểm đã kéo về, ghi `thu_nghiem/_so_sanh_chung/results/fulltest_f1.md`.

## Cổng kiểm đã đặt trước

| Cổng | Ngưỡng | Đọc ở đâu |
|---|---:|---|
| Net@med trên 564 cặp | ≥ +14 | bảng 2 của `t2_report.md` |
| PatchRemoves | ≥ 58% | bảng 2 |
| Dự án chưa thấy | ≥ 65% | bảng 2, cột "Seen / Unseen" |
| ROC khử độ dài, toàn tập test | ≥ 0,65 | bảng 3 |
| Spearman với độ dài (trị tuyệt đối) | < 0,25 | bảng 3 |

Kết luận của script nằm ở dòng "Pre-Registered Gate Verdict" đầu báo cáo. **Không sửa ngưỡng sau khi thấy kết quả.** Nếu trượt, ghi nhận là trượt.

Kiểm chứng đi kèm: nhánh `head_only` (phần nào là do LoRA), `LoRA sum|B|` (bằng 0 nghĩa là LoRA chưa học gì), 148 cặp sau mốc (có khái quát ra ngoài PrimeVul không), hai đối chứng dòng `longest_nms_r3` và `random_nms_r3`.

## Chạy lại từ đầu

> `python` trong các lệnh dưới là bản Python 3.12 có đủ thư viện. Trong PowerShell gọi bằng đường dẫn đầy đủ; lệnh `python` trần trong shell là bản msys, thiếu thư viện ([AGENTS.md](../../../../AGENTS.md), mục 7).

```
python colab/colabctl.py -s exp5llm new --gpu A100
python colab/colabctl.py -s exp5llm sync
python colab/colabctl.py -s exp5llm push inputs/post_cutoff_148_pairs.jsonl /content/exp5/upload/post_cutoff_148_pairs.jsonl
python colab/colabctl.py -s exp5llm start gd3_2_siamese_bf16_speed      # chạy thử
python colab/colabctl.py -s exp5llm start gd3_2_lora_siamese_bf16       # lượt chính, khoảng 2 giờ huấn luyện trên A100
python colab/colabctl.py -s exp5llm mirror gd3_2_lora_siamese_bf16 --down
python fulltest_f1.py
```

Gõ lệnh dài vào một tab terminal đang mở để nhìn được log; không gộp lệnh `kill` với lệnh khác. Quy tắc đầy đủ ở [AGENTS.md](../../../../AGENTS.md).

## File code liên quan

| File | Vai trò |
|---|---|
| `train_lora_t2.py` | huấn luyện LoRA / head_only, chấm ba tập, viết `t2_report.md` |
| `eval_qwen_line_occlusion.py` | định vị dòng bằng che dòng và trọng số chú ý, trộn với ModernBERT |
| `pair_protocol.py` | chấm theo cặp |
| `fulltest_f1.py` | F1 toàn tập test từ điểm đã lưu |
| `test_plan_v3_t2.py` | kiểm thử đơn vị cho Tầng 2 |
| `colab/presets.py` | các preset `gd3_2_*` |
