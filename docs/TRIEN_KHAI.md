# Triển khai: chạy lại kết quả cuối từ đầu

File này trả lời: muốn huấn luyện lại và chạy lại **hai kết quả cuối** của đồ án thì cần dữ liệu gì, chạy script nào, theo thứ tự nào, ở máy nào. Các thử nghiệm khác chỉ còn giá trị lịch sử; cách chạy lại của chúng nằm trong `PIPELINE.md` của từng thư mục thử nghiệm.

| Kết quả cuối | Thử nghiệm | Có huấn luyện không | Số chính |
|---|---|---|---|
| Chỉ ra dòng lỗi | [5a](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/README.md), mốc `eval_pv1_best` | có: ModernBERT-base | Hunk±2 Top-3 56,3% trên 357 hàm PrimeVul có dòng bị sửa ([nms_hunk_rescore.md](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/results/nms_hunk_rescore/nms_hunk_rescore.md)); 52,1% trên 94 hàm có dòng bị sửa của 148 cặp vá mới ([d0_report.md](../experiments/exp5_line_labels/thu_nghiem/5j_phan_tai_cho/results/d0_audit/d0_report.md), mục 5) |
| Phán hàm bằng “sửa thử” | [5o](../experiments/exp5_line_labels/thu_nghiem/5o_sua_thu_roi_so/README.md) (dùng đề so sánh của [5n](../experiments/exp5_line_labels/thu_nghiem/5n_so_cap_canh_nhau/README.md)) | không: dùng nguyên `RedHatAI/Qwen3.8-27B-INT4` | Net@med +11,7 [+4,8; +18,6] trên 145 cặp vá mới ([e4_summary.json](../experiments/exp5_line_labels/thu_nghiem/5o_sua_thu_roi_so/results/e4_report/e4_summary.json)); dưới cổng +14 |

Quy ước trong file: `E` là `experiments/exp5_line_labels`, mọi lệnh chạy từ thư mục `E`. `VM` là `/content/exp5` trên máy ảo Colab. `colabctl` là `python colab/colabctl.py` (trong PowerShell gọi Python bằng đường dẫn đầy đủ, xem [AGENTS.md](../AGENTS.md) mục 7).

## 0. Tải tài nguyên đã phát hành

Checkpoint mô hình định vị dòng và bộ cặp tự thu thập không nằm trong git; chúng được phát hành ở [GitHub Release `v1.0-nop-bai`](https://github.com/phattnt/IE105/releases/tag/v1.0-nop-bai) cùng báo cáo và slide. Từ gốc repo:

```powershell
python experiments/exp5_line_labels/tai_tai_nguyen.py
```

Script ([tai_tai_nguyen.py](../experiments/exp5_line_labels/tai_tai_nguyen.py), chỉ dùng thư viện chuẩn) tải checkpoint về `data/colab_ckpt/slide_ModernBERT-base_2048_s0_pv1/ckpt_best.pt`, tải gói dữ liệu rồi giải nén 148 cặp về `E/inputs/post_cutoff_148_pairs.jsonl` và 145 cặp bổ sung về `data/e1_inputs/pairs_ext.jsonl`, kiểm sha256 từng tệp và không ghi đè tệp đã có (trừ khi thêm `--ghi-de`). Có checkpoint thì dùng được mô hình định vị dòng ngay, không cần huấn luyện lại; PrimeVul vẫn tải từ Drive như mục 2.

## 1. Chuẩn bị

**Máy cá nhân** (dựng đầu vào, chấm điểm, bộ test; không cần GPU):

- Python 3.12 và `pip install -r experiments/exp5_line_labels/requirements.txt` ([requirements.txt](../experiments/exp5_line_labels/requirements.txt): numpy, scipy, scikit-learn).
- `colab` CLI 0.7.5 và đăng nhập Colab Pro: [colab/README.md](../experiments/exp5_line_labels/colab/README.md).
- Chỉ khi thu thêm cặp vá mới: `gh` đã đăng nhập.

**Máy ảo Colab:**

- `colabctl -s <phiên> new --gpu L4` rồi mọi preset tự chạy `colab/vm.py setup`: clone repo, cài `transformers>=4.48`, `gdown`, `scikit-learn`, `matplotlib`, `datasets`, và tải PrimeVul từ Google Drive (mã thư mục ở `PV_FOLDER` trong [vm.py](../experiments/exp5_line_labels/colab/vm.py)). Danh sách gói giống [requirements-gpu.txt](../experiments/exp5_line_labels/requirements-gpu.txt), cho ai không dùng `colabctl`.
- `colabctl sync` chỉ gửi các file `E/*.py` ở cấp trên cùng. File dữ liệu và checkpoint phải gửi bằng `colabctl push`.
- Mô hình 27B chạy trên L4 qua vLLM (`vllm>=0.28`; lượt 5o dùng 0.35.0 theo [run_meta.json](../experiments/exp5_line_labels/thu_nghiem/5o_sua_thu_roi_so/results/e4_repair_s0/run_meta.json)). Dùng phiên máy ảo riêng vì vLLM nâng torch.

## 2. Dữ liệu

Không file nào dưới đây nằm trong git. Bộ cặp tự thu thập và checkpoint mô hình định vị dòng tải bằng `tai_tai_nguyen.py` từ [GitHub Release](https://github.com/phattnt/IE105/releases/tag/v1.0-nop-bai) (mục 0).

| Dữ liệu | Nằm ở | Cỡ | Lấy thế nào |
|---|---|---|---|
| PrimeVul (bản có cặp `*_paired` và bản đủ) | `data/primevul/` | test 25.911 hàm, 564 cặp test | `vm.py setup` tự tải từ [thư mục Drive của bản phát hành gốc](https://drive.google.com/drive/folders/19iLaNDS0z99N8kB_jBRTmDLehwZBolMY) (6 tệp `primevul_{train,valid,test}{,_paired}.jsonl`) |
| Nhãn dòng `pv1` (PrimeVul + 80.000 hàm lành) | máy ảo: `VM/primevul_lines_b80k`; máy này: `data/primevul_lines/` | train 88.708 / valid 4.124 / test 1.128 hàm (mỗi dòng JSONL một hàm) | preset `prep_pv_b80k` (`prepare_primevul_lines.py --extra_benign 80000 --extra_benign_valid 3000 --seed 0`) |
| 148 cặp tự thu thập | `E/inputs/post_cutoff_148_pairs.jsonl` | 148 cặp | `tai_tai_nguyen.py` (mục 0); dựng lại bằng `thu_nghiem/5g_cham_mu_llm_manh/build_changa_and_post148.py` |
| 145 cặp `e7_post` bổ sung | `data/e1_inputs/pairs_ext.jsonl` | 145 cặp | `tai_tai_nguyen.py` (mục 0); dựng lại bằng `build_e1_inputs.py` từ `E/inputs/post_cutoff_more_pairs.jsonl` (thu bằng `collect_more_post_pairs.py`) |
| Danh sách hàm cho 27B | `data/e1_inputs/functions.jsonl`, `data/e4_inputs/functions.jsonl` | 586 và 380 hàm | `build_e1_inputs.py`, `build_e4_inputs.py` |
| Gói dữ liệu nộp (148 + 145 cặp, kiểm trùng) | `data/nop_bai/IE105_du_lieu_cap_va_moi.zip` | | tải từ [Release](https://github.com/phattnt/IE105/releases/tag/v1.0-nop-bai); dựng lại bằng `python docs/nop_bai/dong_goi.py` |
| SecVulEval (không cần cho hai kết quả cuối) | `data/secvul_lines/` | | `prepare_secvuleval.py` tải từ [Hugging Face `arag0rn/SecVulEval`](https://huggingface.co/datasets/arag0rn/SecVulEval) |
| Checkpoint LineVul gốc (chỉ cho exp1) | – | `12heads_linevul_model.bin` | [tệp Drive theo README của LineVul](https://drive.google.com/file/d/1oodyQqRb9jEcvLMVVKILmu8qHyNwd-zH) (`experiments/exp1_linevul_on_primevul/setup_vm.py`) |

**Lượt thu cặp thêm chưa xong** (`inputs/post_cutoff_more_pairs_summary.json` ghi `"complete": false`). Chạy lại bộ thu có thể ra thêm cặp. Muốn khớp số đã báo thì dùng đúng file cặp đã lưu (hoặc gói dữ liệu nộp), không thu lại.

## 3. Chỉ ra dòng lỗi (5a): huấn luyện và chấm

| Bước | Lệnh | Ra | Máy |
|---|---|---|---|
| 1. Mở máy, dựng nhãn dòng | `colabctl -s exp5 new --gpu L4`, rồi `colabctl -s exp5 start prep_pv_b80k` (preset `pv1` cũng tự làm bước này nếu thiếu) | `VM/primevul_lines_b80k/{train,valid,test}.jsonl` | Colab |
| 2. Chạy thử | `colabctl -s exp5 start smoke` (40 hàm, 1 epoch) | `colab/work/smoke/` | Colab GPU |
| 3. Huấn luyện | `colabctl -s exp5 start pv1`, theo dõi bằng `colabctl -s exp5 mirror pv1 --down` | `thu_nghiem/5a_.../results/slide_ModernBERT-base_2048_s0_pv1/`; checkpoint về `data/colab_ckpt/<run>/` | Colab GPU |
| 4. Chấm lại checkpoint tốt nhất | chép `VM/slide_ModernBERT-base_2048_s0_pv1/ckpt_best.pt` (ra ở bước 3) sang `VM/eval_pv1_best/ckpt_best.pt`, rồi `python eval_ckpt.py --ckpt VM/eval_pv1_best/ckpt_best.pt --data VM/primevul_lines_b80k --out VM/eval_pv1_best --model answerdotai/ModernBERT-base --max_len 2048 --strategy slide --bf16 --eval_tokens 16384 --primevul VM/primevul` (lấy từ `results/eval_pv1_best/eval.log`, chưa có preset) | `results/eval_pv1_best/` | Colab GPU |
| 5. Điểm dòng trên 148 cặp | gửi cặp và checkpoint lên (lệnh `push` ở [5h PIPELINE](../experiments/exp5_line_labels/thu_nghiem/5h_do_tren_cap_va_moi/PIPELINE.md), mục “Chạy lại từ đầu”), rồi `start b1_modernbert_pv1` | `thu_nghiem/5h_.../results/b1_modernbert_pv1/` | Colab GPU, khoảng 10 phút |
| 6. Hunk±2 sau NMS trên 564 và 148 cặp | `python -u audit_d0_local.py` | `thu_nghiem/5j_phan_tai_cho/results/d0_audit/` | máy cá nhân, khoảng 15 phút |
| 7. Mức hàm của mô hình dòng trên 148 cặp (đối chứng) | `python score_post148.py --scores modernbert_5a=<.../b1_modernbert_pv1/extra_pair_scores.jsonl> ...` | `thu_nghiem/5h_.../results/b1_post148_report/` | máy cá nhân |

Lệnh `pv1` mở rộng thành `train_lines.py --strategy slide --model answerdotai/ModernBERT-base --max_len 2048 --train_tokens 8192 --bf16 --lam_line 0 --lam_fn 0 --select top5_top10 --epochs 10 --patience 3 --seed 0` rồi `eval_primevul.py` (xem preset `pv1` trong [presets.py](../experiments/exp5_line_labels/colab/presets.py)). Bước chọn vùng NMS là `clean_diff_labels.diverse_topk_order(radius=3)`.

**Checkpoint dùng cho mọi số trong báo cáo:** `data/colab_ckpt/slide_ModernBERT-base_2048_s0_pv1/ckpt_best.pt` (khoảng 300 MB, sha256 `9f66f3e4…f934`), tải bằng `tai_tai_nguyen.py` từ [GitHub Release](https://github.com/phattnt/IE105/releases/tag/v1.0-nop-bai). 5h đã kiểm nó cho đúng điểm của `eval_pv1_best` trên 1128/1128 hàm ([5h README](../experiments/exp5_line_labels/thu_nghiem/5h_do_tren_cap_va_moi/README.md)).

## 4. Phán hàm bằng “sửa thử” (5o) và bộ so sánh (5n)

Không huấn luyện. Mô hình `RedHatAI/Qwen3.8-27B-INT4` chạy offline qua vLLM (`max_model_len 16384`, bộ nhớ đệm KV fp8 2 GB).

| Bước | Lệnh | Ra | Máy |
|---|---|---|---|
| 1. Danh sách hàm và cặp | `python build_e1_inputs.py` | `data/e1_inputs/`; `thu_nghiem/5m_.../results/e1_inputs/ext_check.json` | máy cá nhân |
| 2. Hàm cho bước sửa | `python build_e4_inputs.py` | `data/e4_inputs/functions.jsonl` (380 hàm) | máy cá nhân |
| 3. Mở máy, gửi đầu vào | `colabctl -s exp5llm new --gpu L4`; `colabctl -s exp5llm push ../../data/e4_inputs/functions.jsonl /content/exp5/upload/e4_functions.jsonl` | | Colab L4 |
| 4. Thí điểm rồi lượt đủ | `start e4_pilot`, `mirror e4_pilot --down`; sau đó **trên cùng máy** `start e4_main` | `thu_nghiem/5o_.../results/e4_repair_s0/` | Colab L4, khoảng 1,56 CU/100 hàm |
| 5. Chấm | `python score_e4.py` | `thu_nghiem/5o_.../results/e4_report/` | máy cá nhân |
| (trần) So hai bản | `python build_e3_inputs.py`; gửi `data/e3_inputs/prompts.jsonl` lên `upload/e3_prompts.jsonl`; `start e3_main`; `python score_e3.py` | `thu_nghiem/5n_.../results/` | Colab L4, 4,97 CU |

`score_e4.py` cần thêm điểm của cách hỏi có suy nghĩ ở 5m (`thu_nghiem/5m_.../results/e1_cot_s0/function_scores.jsonl`, sinh bởi preset `e1_main` và `e1_rep`) để so trên cùng cặp.

**Dùng cho hàm mới (không chấm điểm):** mỗi hàm là một dòng JSON với các trường `fid`, `set`, `pair_id`, `version`, `lang` (`c` hoặc `cpp`), `func` (thân hàm), `chars`, `pilot` (`false`). Chạy `python run_e4_repair.py --functions <file> --out <thư mục>` trên máy có GPU. Trong `scores.jsonl`, `changed = true` nghĩa là mô hình đã sửa hàm, tức nghi có lỗ hổng; bản sửa nằm trong `repairs.jsonl`. Theo 5o, cờ này cho đúng Net@med như điểm đầy đủ, nên có thể bỏ bước so để tiết kiệm (chưa chạy thử cách rút gọn này).

## 5. Mã nào dùng cho gì

Nhóm (a1), (a2), (b) cần cho hai kết quả cuối. Nhóm (c) chỉ để chạy lại thử nghiệm đã đóng. Nhóm (d) là bộ test.

| Nhóm | File (trong `E/`) |
|---|---|
| (a1) Mô hình dòng | `prepare_primevul_lines.py`, `clean_diff_labels.py` (nhãn, NMS), `train_lines.py`, `eval_primevul.py`, `eval_ckpt.py`, `score_pairs_lines.py`, `score_extra_pairs_lines.py`, `audit_d0_local.py`; được import: `label_noise.py`, `plot_curve.py`, `counterfactual_score.py`, `probe_guards.py`, `probe_llm_t1.py`, `patch_taxonomy.py` |
| (a2) Mức hàm 27B | `collect_more_post_pairs.py`, `build_e0_inputs.py` (được import), `build_e1_inputs.py`, `run_e1_qwen.py`, `score_e1.py`, `build_e3_inputs.py`, `run_e3_pairs.py`, `score_e3.py`, `build_e4_inputs.py`, `run_e4_repair.py`, `score_e4.py` |
| (b) Đo và thống kê dùng chung | `paths.py`, `score_post148.py`, `pair_protocol.py`, `bootstrap_ci.py`, `debias_length.py`, `leak_audit.py`, `fulltest_f1.py`, `check_pair_math.py`, `phan_tich_huong_moi.py`, `audit_gd0_cpu.py` |
| (c) Chỉ cho thử nghiệm đã đóng | 5a (biến thể): `make_synthetic_guards.py`, `aggregate_scores.py`, `ensemble_scores.py`, `analyze_transfer.py`, `compare_clean.py`, `anvil_compare.py`, `guard_audit.py`, `train_lines_xla.py`, `prepare_secvuleval.py`; 5b–5d: `llm_audit.py`, `build_llm_inputs.py`, `build_context.py`, `joint_rescore.py`, `compare_arms.py`, `fulltest_metrics.py`; 5e: `audit_gd3_cpu.py`; 5f: `train_lora_t2.py`, `eval_qwen_line_occlusion.py`; 5k: `build_d1_windows.py`, `train_d1_local.py`, `eval_d1_report.py`; 5l: `run_e0_tools.py`, `score_e0.py` |
| (d) Bộ test | `test_*.py` |
| Đang làm | 5p (đổi tên định danh, phiên khác đang chạy ngày 12/12/2026): các script mới ghi trong `PIPELINE.md` của 5p; chưa xếp nhóm |

Những file phải đi cùng nhau: `train_lines.py` kéo theo `clean_diff_labels.py` → `label_noise.py` → `paths.py`; `score_extra_pairs_lines.py` kéo theo `counterfactual_score.py`, `probe_guards.py`, `probe_llm_t1.py`; `score_e4.py` kéo theo `score_post148.py`, `audit_d0_local.py`, `build_e1_inputs.py`. `run_e3_pairs.py` và `run_e4_repair.py` không import file nào của dự án; `run_e4_repair.py` giữ bản sao đề so sánh, phải giống hệt `build_e3_inputs.PROMPT`.

## 6. Chỗ dễ vấp

| Chỗ | Hậu quả | Cách tránh |
|---|---|---|
| `e4_main` chạy trên máy mới | lệnh chép kết quả thí điểm từ `upload/` thất bại, preset dừng | chạy `e4_pilot` trước trên cùng máy, hoặc gửi `e4_scores.jsonl` và `e4_repairs.jsonl` cũ lên `upload/` |
| Dựng lại bảng NMS của 5a bằng `audit_gd0_cpu.py` như ghi ở 5a PIPELINE | script đòi thêm `--sft_leak` (file của 5c, không có script sinh trong repo) | dùng `audit_d0_local.py` cho số Hunk±2 sau NMS, hoặc gọi riêng hàm `rescore_lines()` |
| Các file `thu_nghiem/*/results/*/primevul_pair_lines.jsonl` | bị `.gitignore` bỏ qua, nên bản clone mới không chạy được `audit_d0_local.py` và `score_post148.py --repro` | chạy lại bước 5 của mục 3 để sinh lại, hoặc chép từ máy cá nhân |
| Tên thư mục nhãn dòng | máy này lưu ở `data/primevul_lines/`, preset gọi `primevul_lines_b80k` | đổi tên khi gửi lên, hoặc dựng lại bằng `prep_pv_b80k` |
| “Chỉ thư viện chuẩn” | script chấm điểm thực tế cần numpy (và scipy qua `probe_llm_t1.py`) | cài `requirements.txt` |
| `thu_nghiem/5m_.../PIPELINE.md` | còn ghi “chưa chạy” dù 5m đã xong | đọc README của 5m |
| Kết quả có chứa mã nguồn | `results/e4_repair_s0/repairs.jsonl` (mã do mô hình viết) chưa bị `.gitignore` chặn | quyết trước khi commit có giữ file này không ([AGENTS.md](../AGENTS.md) mục 3, quy tắc 6) |

## 7. Đề xuất để triển khai gọn hơn (chưa làm)

- Dời các script nhóm (c) vào một thư mục lưu trữ để thư mục `E/` chỉ còn mã của kết quả cuối; phải sửa kèm `colabctl sync`, import trong test và lệnh trong các `PIPELINE.md` cũ.
- Thêm preset cho bước chấm lại `eval_pv1_best`, tách `rescore_lines()` khỏi `audit_gd0_cpu.py`, cho `e4_main` chạy được trên máy mới.
- Ghi phiên bản torch và transformers ở lượt huấn luyện sau; ghim bản (revision) của mô hình 27B.
