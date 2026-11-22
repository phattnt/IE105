# exp5 – Mã dùng chung và các thử nghiệm 5a–5g

Thư mục này chứa **mã dùng chung** (huấn luyện, chấm điểm, công cụ Colab) và thư mục `thu_nghiem/`, nơi mỗi thử nghiệm có tài liệu và kết quả riêng.

- Dự án là gì, đang ở đâu: [README gốc](../../README.md).
- Đi tiếp thế nào, cổng của từng bước: [docs/DINH_HUONG.md](../../docs/DINH_HUONG.md).
- Mỗi thử nghiệm đã cho kết quả gì: [docs/THU_NGHIEM.md](../../docs/THU_NGHIEM.md).
- Quy tắc làm việc: [AGENTS.md](../../AGENTS.md).

## Bố cục

```
exp5_line_labels/
  *.py                 mã dùng chung (bảng bên dưới)
  paths.py             bảng tra: tên run -> thư mục thử nghiệm
  test_*.py            bộ test (thư viện chuẩn)
  colab/               colabctl.py, presets.py, vm.py + hướng dẫn
  inputs/              dữ liệu đầu vào đã dựng (file .jsonl không commit)
  thu_nghiem/
    5a_modernbert_dinh_vi_dong/     README.md  PIPELINE.md  results/
    5b_llm_audit_qwen35_9b/         README.md  PIPELINE.md  results/
    5c_openvul_4b/                  README.md  PIPELINE.md  results/
    5d_plan_v2_openvul_grpo/        README.md  PIPELINE.md  results/
    5e_qwen7b_tang1_probe/          README.md  PIPELINE.md  results/
    5f_qwen7b_tang2_lora/           README.md  PIPELINE.md  results/
    5g_cham_mu_llm_manh/            README.md  PIPELINE.md  + script và kết quả của riêng nó
    _so_sanh_chung/results/         bảng so nhiều thử nghiệm (vd. fulltest_f1.md)
    _chua_phan_loai/results/        chỉ xuất hiện khi có run mang tên chưa khớp luật nào
```

## Kết quả nằm ở đâu: `paths.py`

Mọi script lấy đường dẫn kết quả qua `paths.py`, không viết cứng chuỗi `results/...`.

```python
import paths
paths.run_dir("eval_pv1_best")                       # .../thu_nghiem/5a_.../results/eval_pv1_best
paths.run_path("gd3_2_lora_siamese_bf16", "t2_report.md")
paths.experiment_of("llm_full_a100")                 # "5b_llm_audit_qwen35_9b"
```

Tên run được so với danh sách `RULES` trong [paths.py](paths.py); luật khớp đầu tiên quyết định thư mục.

| Tên run bắt đầu bằng | Vào thư mục |
|---|---|
| `fulltest_f1`, `so_sanh_` | `_so_sanh_chung` |
| `gd3_2_` | 5f |
| `gd3_0_`, `gd3_1_`, `patch_taxonomy` | 5e |
| `gd0_`, `gd1_` | 5d |
| `openvul_`, `leak_audit_openvul` | 5c |
| `llm_`, `b8k_`, `joint_rescore` | 5b |
| `slide_`, `eval_`, `pv1_`, `cmp_`, `smoke`, `nms_hunk_rescore`, `controls`, `leak_audit`, `pair_protocol`, ... | 5a |
| không khớp gì | `_chua_phan_loai` |

**Thêm thử nghiệm mới:** trước hết nó phải là một bước đã duyệt trong lộ trình của `docs/DINH_HUONG.md`. Sau đó tạo thư mục `thu_nghiem/5x_<tên>/` với `README.md` và `PIPELINE.md`, thêm một hằng và một luật vào `paths.py`, đặt tên run theo tiền tố của luật đó, rồi chạy bộ test. Run rơi vào `_chua_phan_loai` nghĩa là quên thêm luật; sửa luật và chuyển thư mục ngay.

## Mã dùng chung

| Nhóm | File | Dùng ở |
|---|---|---|
| Dựng dữ liệu | `prepare_secvuleval.py`, `prepare_primevul_lines.py`, `clean_diff_labels.py`, `label_noise.py`, `make_synthetic_guards.py` | 5a |
| | `build_llm_inputs.py`, `build_context.py` | 5b, 5c |
| | `audit_gd0_cpu.py`, `audit_gd3_cpu.py`, `patch_taxonomy.py`, `leak_audit.py` | 5a, 5d, 5e |
| Huấn luyện | `train_lines.py`, `train_lines_xla.py` (ModernBERT theo dòng) | 5a |
| | `probe_llm_t1.py` (đầu dò trên mô hình đóng băng) | 5e |
| | `train_lora_t2.py` (LoRA theo cặp) | 5f |
| Suy luận LLM | `llm_audit.py` | 5b, 5c, 5d |
| Chấm mô hình dòng | `eval_ckpt.py`, `eval_primevul.py`, `score_pairs_lines.py`, `eval_qwen_line_occlusion.py` | 5a, 5f |
| Chấm theo cặp | `pair_protocol.py`, `compare_arms.py`, `joint_rescore.py` | 5a–5f |
| Chấm toàn tập test | `fulltest_metrics.py`, `fulltest_f1.py` | 5e, 5f, so sánh chung |
| Chống lối tắt, khoảng tin cậy | `debias_length.py`, `bootstrap_ci.py` | mọi thử nghiệm |
| Phân tích phụ của 5a | `aggregate_scores.py`, `ensemble_scores.py`, `counterfactual_score.py`, `probe_guards.py`, `guard_audit.py`, `analyze_transfer.py`, `compare_clean.py`, `anvil_compare.py`, `plot_curve.py` | 5a |

Dòng đầu mỗi file có mô tả ngắn và ví dụ lệnh. Script chấm điểm chạy được trên máy cá nhân (không cần GPU); script huấn luyện và suy luận chạy trên Colab.

Thử nghiệm 5g có script riêng (`e1_*.py` … `e7_*.py`, `build_changa_and_post148.py`) nằm ngay trong thư mục của nó vì chỉ nó dùng.

## Dữ liệu vào (`inputs/`)

| File | Là gì | Sinh bởi |
|---|---|---|
| `pv_test_pairs.jsonl` | 564 cặp test PrimeVul, đề cho LLM | xem 5b/PIPELINE |
| `ctx_test_pairs.jsonl`, `ctx_valid_pairs.jsonl` | cặp kèm ngữ cảnh kho mã | `build_context.py` |
| `fulltest_manifest.json`, `fulltest_rest.jsonl` | mẫu có trọng số của toàn tập test | xem 5e/PIPELINE |
| `post_cutoff_148_pairs.jsonl` | 148 cặp sau mốc kiến thức | `thu_nghiem/5g_cham_mu_llm_manh/build_changa_and_post148.py` |
| `openvul_grpo_plain_templates.json` | mẫu prompt gốc của OpenVul | 5d |

File `.jsonl` không nằm trong git. Dữ liệu gốc (PrimeVul, SecVulEval) nằm ở `data/` tại gốc repo, cũng không commit.

## Chạy trên Colab

Công cụ duy nhất là `colab/colabctl.py`; hướng dẫn đầy đủ ở [colab/README.md](colab/README.md), quy tắc an toàn ở [AGENTS.md](../../AGENTS.md) mục 7.

```powershell
$py = 'C:\Users\kakushi\AppData\Local\Programs\Python\Python312\python.exe'
& $py -u colab\colabctl.py -s exp5llm new --gpu A100
& $py -u colab\colabctl.py -s exp5llm start <preset>
& $py -u colab\colabctl.py -s exp5llm mirror <preset> --down
```

`mirror` kéo log và kết quả về đúng thư mục thử nghiệm (tra qua `paths.py`); kết quả chạy thử (`smoke`) về `colab/work/smoke/`. Việc mới thì thêm preset vào `colab/presets.py`.

## Bộ test

```
python -m unittest discover -s experiments/exp5_line_labels -p "test_*.py"
```

Chạy từ gốc repo. Hiện có 54 test; 2 test cần `torch` tự bỏ qua trên máy không có. `test_paths.py` kiểm luật của `paths.py` và bố cục repo: mỗi run nằm đúng thư mục thử nghiệm, `_chua_phan_loai` rỗng, mỗi thử nghiệm đủ `README.md` + `PIPELINE.md`, liên kết trong tài liệu chính không hỏng.
