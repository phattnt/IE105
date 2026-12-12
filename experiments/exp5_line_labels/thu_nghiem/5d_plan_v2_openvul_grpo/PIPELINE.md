# Pipeline 5d – Plan v2: kiểm toán và pipeline prompt mới trên OpenVul-GRPO

Mọi lệnh chạy từ `experiments/exp5_line_labels/`. Việc cần GPU chạy trên Colab qua `python colab/colabctl.py ...`, **không chạy trên CPU máy cá nhân**. Kết quả tự về `thu_nghiem/5d_plan_v2_openvul_grpo/results/<run>` vì [paths.py](../../paths.py) xếp mọi run tên `gd0_*`, `gd1_*` vào thư mục này.

## Sơ đồ

```
Điểm đã lưu của 5a / 5b / 5c
   ├─► [0] Phản biện plan cũ (đọc số, không GPU) ................ ĐÃ LÀM
   ├─► [1] GĐ 0: audit_gd0_cpu.py (Colab CPU) ................... ĐÃ CHẠY
   │       ├─► results/gd0_audit/leak_audit_openvul_grpo.json   (cặp sạch / cặp trùng)
   │       ├─► results/gd0_audit/openvul_grpo_prompt_info.json  (định dạng prompt gốc)
   │       ├─► results/gd0_audit/smoke50_clean_pairs.json       (50 cặp thử)
   │       ├─► results/gd0_audit/pair_protocol_check.json       (kiểm pair_protocol.py đã sửa)
   │       └─► ../5a_.../results/nms_hunk_rescore/              (chấm lại NMS, thuộc 5a)
   ├─► [2] Sửa llm_audit.py + test_llm_audit_v2.py .............. ĐÃ LÀM (8 test)
   ├─► [3] GĐ 1 sanity: 2 cặp, plain + debate_nms (L4) .......... ĐÃ CHẠY
   │       └─► results/gd1_sanity/        cổng: plain QUA, debate_nms TRƯỢT ──► dừng job
   │             ╳  50 cặp × 6 nhánh (plain*, debate_*) ......... KẾ HOẠCH, CHƯA CHẠY
   ├─► [4] GĐ 1A (Plan v2.1): 50 cặp, plain / plain_hint_nms / plain_rand, n=3 (L4)
   │       ├─► plain: 51 / 100 hàm ──► results/gd1_smoke50a_partial/ ... CHẠY DỞ, dừng tay
   │       ╳   plain_hint_nms, plain_rand ....................... CHƯA CHẠY
   │       ╳   pair_protocol.py, compare_arms.py, so n=1 với n=3  CHƯA CHẠY
   └─► [5] GĐ 1B / Plan v2.2 (Hướng A, Hướng B) ................. KẾ HOẠCH, CHƯA CHẠY

Sau [4] dự án không làm [5] mà chuyển sang Plan v3: thí nghiệm 5e (đầu dò) và 5f (LoRA).
```

## Dữ liệu vào

| Dữ liệu | Ở đâu trên máy | Tên trên VM | Dùng ở bước |
|---|---|---|---|
| PrimeVul test theo cặp (564 cặp) | do `colabctl setup` tải về VM | `/content/exp5/primevul` | 1, 3, 4 |
| Danh sách cặp trùng tập SFT của OpenVul | [../5c_openvul_4b/results/leak_audit_openvul.json](../5c_openvul_4b/results/leak_audit_openvul.json) | tham số `--sft_leak` | 1 |
| Điểm từng dòng của ModernBERT (`eval_pv1_best`) | [../5a_modernbert_dinh_vi_dong/results/eval_pv1_best/test_scores.jsonl](../5a_modernbert_dinh_vi_dong/results/eval_pv1_best/) | `upload/test_scores.jsonl` | 1, 3, 4 |
| Điểm LLM cũ để kiểm `pair_protocol.py` | `../5b_.../results/llm_full_a100/scores/`, `../5c_.../results/openvul_test/scores/` | tham số `--llm_scores` | 1 |
| 50 cặp sạch để thử | [results/gd0_audit/smoke50_clean_pairs.json](results/gd0_audit/smoke50_clean_pairs.json) | `upload/smoke50_clean_pairs.json` | 4 |
| Danh sách cặp sạch của GRPO | [results/gd0_audit/leak_audit_openvul_grpo.json](results/gd0_audit/leak_audit_openvul_grpo.json) | `upload/leak_audit_openvul_grpo.json` | 4 |
| Mẫu prompt gốc `HAS_VUL` / `NO_VUL` | [../../inputs/openvul_grpo_plain_templates.json](../../inputs/openvul_grpo_plain_templates.json) | `upload/openvul_grpo_plain_templates.json` | 3, 4 |
| Mô hình | `Leopo1d/OpenVul-Qwen3-4B-GRPO` (tải từ Hugging Face trên VM) | preset `vllm_openvul_grpo` | 3, 4 |

## Các bước

**1. GĐ 0 – kiểm toán trên Colab CPU (đã chạy).** Mục đích: biết cặp test nào trùng dữ liệu OpenVul, prompt gốc của GRPO ra sao, và rút 50 cặp sạch. Script: [audit_gd0_cpu.py](../../audit_gd0_cpu.py). Không có preset `gd0_*`; lệnh gốc không được lưu. Lệnh mẫu dựng lại từ tham số của script:

```
python colab/colabctl.py -s exp5cpu new --gpu none
python colab/colabctl.py -s exp5cpu run gd0_audit -- python -u audit_gd0_cpu.py \
    --primevul /content/exp5/primevul --sft_leak <leak_audit_openvul.json> \
    --eval_pv1 /content/exp5/upload/test_scores.jsonl \
    --secvul_runs <thư mục các run SecVulEval> --llm_scores <thư mục chứa openvul_test/ và llm_full_a100/> \
    --out /content/exp5/gd0_audit
python colab/colabctl.py -s exp5cpu logs gd0_audit -f
```

Đầu ra: `results/gd0_audit/` (4 file JSON) và `nms_hunk_rescore.{json,md}` (đã chuyển sang [5a](../5a_modernbert_dinh_vi_dong/results/nms_hunk_rescore/)). Job in `GD0_AUDIT_DONE` khi xong.

**2. Sửa mã và chạy unit test (đã làm).** Mục đích: chắc rằng nhánh có gợi ý và nhánh đối chứng dùng cùng câu chữ, NMS trải gợi ý đúng, bỏ phiếu và hai pha debate ghép đúng. File test chỉ dùng thư viện chuẩn, không gọi mô hình:

```
python -m unittest test_llm_audit_v2 -v
```

**3. GĐ 1 sanity – 2 cặp trên L4 (đã chạy).** Mục đích: thử `plain` và `debate_nms` trên 4 hàm trước khi chi GPU cho 50 cặp. Preset: `vllm_openvul_grpo` (máy chủ vLLM) rồi `gd1_smoke50`. Phần sanity là các bước đầu của `gd1_smoke50`; cổng trượt thì job dừng ở đó.

```
python colab/colabctl.py -s exp5llm new --gpu L4
python colab/colabctl.py -s exp5llm push <file> /content/exp5/upload/<tên trên VM>     # từng file ở bảng "Dữ liệu vào"
python colab/colabctl.py -s exp5llm start vllm_openvul_grpo
python colab/colabctl.py -s exp5llm start gd1_smoke50
python colab/colabctl.py -s exp5llm mirror gd1_smoke50 --down
```

Cấu hình trong preset: `plain` với `--think_budget 3072`, `debate_nms` với `--think_budget 2048`; cả hai `--limit 2 --k 3 --nms_radius 3 --n_samples 1 --workers 8`. Đầu ra: `results/gd1_sanity/` (`plain.jsonl`, `debate_nms.jsonl`, `scores/summary.json`). Preset này nay ghi chú là "Deprecated".

**4. GĐ 1A – 50 cặp sạch, 3 nhánh `plain*` (chạy dở).** Mục đích: so `plain`, `plain_hint_nms` (gợi ý ModernBERT + NMS) và `plain_rand` (gợi ý ngẫu nhiên) ở prompt gốc của GRPO. Preset: `gd1_smoke50a`.

```
python colab/colabctl.py -s exp5llm start vllm_openvul_grpo
python colab/colabctl.py -s exp5llm start gd1_smoke50a
python colab/colabctl.py -s exp5llm mirror gd1_smoke50a --down
```

Cấu hình: `--subset_json smoke50_clean_pairs.json --k 3 --nms_radius 3 --n_samples 3 --think_budget 3072 --answer_tokens 768 --workers 24`. Thứ tự trong preset: chạy `plain` → chấm → cổng `GD1A_GATE_CHECK` → chạy hai nhánh gợi ý → `pair_protocol.py` → `compare_arms.py` → so n=1 với n=3 (`ablation_n1_vs_n3.json`). Thực tế job bị dừng tay khi `plain` mới xong 51 hàm. Đầu ra chuẩn của preset là `results/gd1_smoke50a/`; bản dở được lưu tay thành `results/gd1_smoke50a_partial/`, kèm `partial_eval_vs_sft.json` (không có script sinh file này trong repo).

**5. GĐ 1B / Plan v2.2 (chưa chạy, chưa có preset).** Hướng A: dùng `Qwen3.5-9B` làm bên bào chữa cho các hàm mà OpenVul-SFT đã báo lỗi, dùng lại [kết quả 5c](../5c_openvul_4b/results/openvul_test/). Hướng B: chạy 3 nhánh `plain*` trên `OpenVul-SFT-ep3` thay cho GRPO. Mô tả: [PLAN_V2_AUDIT_AND_DESIGN.md, Mục 5.3](../../../../docs/lich_su/PLAN_V2_AUDIT_AND_DESIGN.md).

## Cổng kiểm (gate) đã đặt trước

| Giai đoạn | Điều kiện qua | Ngưỡng ghi ở đâu | Kết quả thực tế |
|---|---|---|---|
| GĐ 0 | Còn ít nhất 280 cặp sạch cho GRPO | chỉ có trong tài liệu cũ ([Mục 4.1.A](../../../../docs/lich_su/PLAN_V2_AUDIT_AND_DESIGN.md)) | 396 cặp sạch → **qua** ([leak_audit_openvul_grpo.json](results/gd0_audit/leak_audit_openvul_grpo.json)) |
| GĐ 1 sanity | Mỗi nhánh: `answer_rate` không dưới 90% **và** `think_forced` không quá 25% | `GD1_SANITY_CHECK` trong [presets.py](../../colab/presets.py) | `plain`: 100,0%, 0/4 → **qua**. `debate_nms`: 100,0%, 3/4 → **trượt**, job dừng trước phần 50 cặp ([summary.json](results/gd1_sanity/scores/summary.json)) |
| GĐ 1A, sau nhánh `plain` | `answer_rate` không dưới 90% **và** `think_forced` không quá 25%, rồi mới chạy hai nhánh gợi ý | `GD1A_GATE_CHECK` trong [presets.py](../../colab/presets.py) | Cổng chưa tự chạy (job dừng tay). Số dở: 100,0% và 35,29% → **không đạt** ([partial_eval_vs_sft.json](results/gd1_smoke50a_partial/partial_eval_vs_sft.json)) |
| GĐ 1B | Chỉ chạy nếu GĐ 1A xong mà P-V vẫn cao; không có ngưỡng số | tài liệu cũ, Mục 3.4 | Chưa tới |

Lưu ý: quyết định dừng tay GĐ 1A còn dựa trên `flag_rate` 86,27% và 72,0% cặp hòa. Hai tín hiệu này **không** phải cổng đặt trước; chúng được nêu trong nhật ký quyết định của tài liệu cũ (Mục 5.1).

## Chạy lại từ đầu

> `python` trong các lệnh dưới là bản Python 3.12 có đủ thư viện. Trong PowerShell gọi bằng đường dẫn đầy đủ; lệnh `python` trần trong shell là bản msys, thiếu thư viện ([AGENTS.md](../../../../AGENTS.md), mục 7).

1. Tạo phiên CPU, chạy bước 1, kéo 4 file JSON về `results/gd0_audit/` (dùng `colabctl pull`), rồi `down --yes`.
2. Chạy `python -m unittest test_llm_audit_v2 -v` sau mỗi lần sửa `llm_audit.py`.
3. Tạo phiên GPU, `push` các file ở bảng "Dữ liệu vào", khởi động `vllm_openvul_grpo`, rồi `start gd1_smoke50a` (bỏ qua `gd1_smoke50` nếu không cần thử lại debate).
4. Theo dõi bằng `mirror gd1_smoke50a --down`; khi xong, kết quả nằm ở `results/gd1_smoke50a/` và VM được trả.
5. Kiểm lại bằng `python colab/colabctl.py status` rằng không còn phiên nào chạy.

Cần biết trước: theo tài liệu cũ, chạy đủ GĐ 1A (50 cặp × 3 nhánh × 3 lượt) trên L4 ước khoảng 3 giờ, khoảng 5,5–6 CU. Với `think_budget` 3072, cổng `think_forced` nhiều khả năng lại trượt; muốn chạy trọn phải nâng ngân sách suy nghĩ hoặc đổi sang `OpenVul-SFT-ep3` (Hướng B). Chú thích của preset `gd1_smoke50a` ghi "A100", nhưng lần chạy đã lưu dùng L4 (theo tài liệu cũ, A100 và G4 trả lỗi `503`). vLLM không cho kết quả giống hệt giữa các lần chạy, kể cả cùng seed.

## File code liên quan

| File | Vai trò |
|---|---|
| [audit_gd0_cpu.py](../../audit_gd0_cpu.py) | GĐ 0: kiểm rò rỉ OpenVul-GRPO, đọc prompt gốc, rút 50 cặp, chấm lại NMS, gọi `pair_protocol.py` |
| [llm_audit.py](../../llm_audit.py) | Gọi vLLM cho từng hàm theo nhánh (`plain*`, `audit*`, `debate_*`); lệnh `run` và `score` |
| [test_llm_audit_v2.py](../../test_llm_audit_v2.py) | 8 unit test cho phần nâng cấp Plan v2 của `llm_audit.py` |
| [pair_protocol.py](../../pair_protocol.py) | Chấm theo cặp: P-C / P-V / P-B / P-R, Net, rank_acc; `--clean_json` tách cặp sạch |
| [compare_arms.py](../../compare_arms.py) | So các nhánh với nhau trên cùng cặp, có `--clean_json` |
| [clean_diff_labels.py](../../clean_diff_labels.py) | Hàm `diverse_topk_order` (NMS) dùng khi chọn dòng gợi ý |
| [build_llm_inputs.py](../../build_llm_inputs.py) | Tạo các file trong `inputs/` cho các lần chạy LLM khác; **không** tạo file mẫu prompt của 5d |
| [colab/presets.py](../../colab/presets.py) | Preset `vllm_openvul_grpo`, `gd1_smoke50`, `gd1_smoke50a` và hai đoạn kiểm cổng |
| [colab/colabctl.py](../../colab/colabctl.py) | Tạo phiên, đẩy file, chạy preset, theo dõi và kéo kết quả về |
| [paths.py](../../paths.py) | Ánh xạ tên run `gd0_*`, `gd1_*` về thư mục thí nghiệm này |
