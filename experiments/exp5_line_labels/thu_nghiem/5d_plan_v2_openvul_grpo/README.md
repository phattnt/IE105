# 5d – Plan v2: kiểm toán kết quả cũ và thử pipeline prompt mới trên OpenVul-GRPO

> Trạng thái: **dừng sớm**. GĐ 0 và GĐ 1 sanity đã xong; GĐ 1A chạy dở (1/3 nhánh, 25/50 cặp); các bước sau chưa chạy và bị thay bằng Plan v3 (thí nghiệm [5e](../5e_qwen7b_tang1_probe/), [5f](../5f_qwen7b_tang2_lora/)) · Thời gian chạy: 20/11/2026 · Chi phí theo tài liệu cũ: 0,02 + 0,44 + 1,60 CU · Kết quả lưu ở: `results/`

## Câu hỏi nghiên cứu

1. Các kết quả LLM trước đó (5b, 5c) có lỗi đo lường nào không? Mô hình `Leopo1d/OpenVul-Qwen3-4B-GRPO` có bao nhiêu cặp test **không trùng** dữ liệu huấn luyện của nó?
2. Với một pipeline prompt mới (prompt gọn, hỏi nhiều lượt rồi bỏ phiếu, gợi ý dòng đã lọc chống dính chùm, thêm bước phản biện), LLM có phân biệt bản lỗi với bản vá tốt hơn không? Gợi ý dòng của ModernBERT có hơn gợi ý dòng ngẫu nhiên không?

Câu 1 đã có câu trả lời. **Câu 2 chưa có câu trả lời**: thí nghiệm dừng trước khi chạy tới các nhánh có gợi ý dòng.

Từ viết tắt dùng trong tài liệu này:

- **Cặp**: một hàm có lỗi và chính hàm đó sau khi vá. Bộ test PrimeVul có 564 cặp.
- **P-C / P-V / P-B / P-R**: bốn kết cục của một cặp. P-C = đúng cả hai (báo lỗi ở bản lỗi, cho qua bản vá). P-V = báo lỗi cả hai. P-B = cho qua cả hai. P-R = ngược (cho qua bản lỗi, báo lỗi bản vá).
- **Net** = P-C − P-R. Mô hình đoán bừa có Net ≈ 0.
- **rank_acc**: tỉ lệ cặp mà bản lỗi được điểm cao hơn bản vá; cặp hòa tính nửa điểm. **Hòa %**: tỉ lệ cặp hai bên bằng điểm.
- **flag_rate**: tỉ lệ hàm bị báo là có lỗi.
- **GRPO**: bản OpenVul được huấn luyện thêm bằng học tăng cường (RL), xuất phát từ bản **SFT** (học có giám sát) `OpenVul-Qwen3-4B-SFT-ep3`.
- **Self-consistency**: hỏi mô hình `n` lượt độc lập cho cùng một hàm (ở đây `n = 3`), điểm là tỉ lệ lượt báo lỗi.
- **NMS** (non-maximum suppression): khi chọn K dòng gợi ý, bỏ các dòng nằm trong bán kính `r` dòng quanh dòng đã chọn, để gợi ý trải ra nhiều vùng.
- **think_forced**: lượt mà phần suy nghĩ chạm trần token (`--think_budget`) và mô hình bị ép trả lời.
- **CLEAN**: cặp test không trùng dữ liệu huấn luyện của mô hình. **CU**: đơn vị tính tiền của Colab.

## Cách làm (tóm tắt)

1. **Phản biện plan cũ bằng số đã lưu (không tốn GPU).** Đọc lại điểm của 5b, 5c và chỉ ra 5 vấn đề: tăng ngân sách suy nghĩ làm mô hình báo lỗi nhiều hơn; gợi ý dòng trùng nhau giữa hai bên của cặp; gợi ý thô bị dính chùm; thiếu lực thống kê; hai lỗi đo trong `pair_protocol.py`. Chi tiết và số liệu: [PLAN_V2_AUDIT_AND_DESIGN.md, Mục 2](../../../../docs/lich_su/PLAN_V2_AUDIT_AND_DESIGN.md).
2. **GĐ 0 – kiểm toán trên Colab CPU** (`audit_gd0_cpu.py`): tìm cặp test trùng dữ liệu OpenVul, xem định dạng prompt gốc của bản GRPO, rút 50 cặp sạch để thử, chấm lại `pair_protocol.py` đã sửa. Script này cũng chấm lại mô hình dòng của 5a với NMS; phần đó lưu ở [5a](../5a_modernbert_dinh_vi_dong/results/nms_hunk_rescore/nms_hunk_rescore.md).
3. **Sửa mã `llm_audit.py`**: thêm NMS cho gợi ý, gợi ý trung lập đối xứng, bỏ phiếu `--n_samples`, lọc theo `--subset_json`, mẫu prompt ngoài (`--plain_template_file`), và nhánh "debate" hai pha: **Prosecutor** (bên buộc tội, nêu một cáo buộc) rồi **Defense** (bên bào chữa, trong hội thoại mới, tìm lý do bác bỏ).
4. **GĐ 1 sanity – 2 cặp (4 hàm) trên Colab L4**: thử nhánh `plain` (prompt gốc `HAS_VUL` / `NO_VUL`) và `debate_nms` trước khi chi GPU cho 50 cặp.
5. **GĐ 1A (Plan v2.1) – 50 cặp sạch**: bỏ nhánh debate, định chạy 3 nhánh `plain`, `plain_hint_nms`, `plain_rand`, mỗi hàm 3 lượt. Thực tế chỉ chạy được một phần nhánh `plain` rồi dừng.

**Mới là kế hoạch, chưa chạy:** `plain_hint_nms`, `plain_rand`, `debate_rand`, `debate_none`, GĐ 1B (bào chữa bằng mô hình khác) và Plan v2.2 (Hướng A, Hướng B).

## Kết quả chính

**GĐ 0 – kiểm toán (đã chạy đủ)**

| Hạng mục | Kết quả | Nguồn |
|---|---|---|
| Cặp test trùng dữ liệu OpenVul | 156 trùng tập SFT, 15 trùng tập RL, hợp lại 168 / 564 (29,79%) | [leak_audit_openvul_grpo.json](results/gd0_audit/leak_audit_openvul_grpo.json) |
| Cặp sạch còn lại | 396 | [leak_audit_openvul_grpo.json](results/gd0_audit/leak_audit_openvul_grpo.json) |
| Tập thử 50 cặp sạch (`seed` 42) | 32 cặp `changed` + 18 cặp `add_only`, rút từ 255 và 141 cặp sạch | [smoke50_clean_pairs.json](results/gd0_audit/smoke50_clean_pairs.json) |
| Định dạng prompt gốc của GRPO | Kết thúc bằng `HAS_VUL` hoặc `NO_VUL`, không phải JSON; mô hình gốc là `OpenVul-Qwen3-4B-SFT-ep3` | [openvul_grpo_prompt_info.json](results/gd0_audit/openvul_grpo_prompt_info.json), mẫu dùng lại: [openvul_grpo_plain_templates.json](../../inputs/openvul_grpo_plain_templates.json) |
| `pair_protocol.py` sau khi sửa (nhánh `audit_hint`, 396 cặp sạch) | rank_acc khử độ dài giữ hòa = 53,5; cách cũ phá hòa theo độ dài = 44,7 | [pair_protocol_check.json](results/gd0_audit/pair_protocol_check.json) |
| Tỉ lệ báo lỗi tại ngưỡng trung vị (396 cặp sạch) | `audit` 41,3; `audit_hint` 34,8; `audit_rand` 29,4; `plain` 27,4; `audit_hint_nt` 5,9 (không nhánh nào đúng 50%) | [pair_protocol_check.json](results/gd0_audit/pair_protocol_check.json) |
| NMS (`r = 3`) cho gợi ý dòng, 357 hàm `changed` | Trúng trong ±2 dòng ở Top-3: 53,5 → 56,3. Đối chứng `longest` qua cùng NMS cũng tăng 40,1 → 42,9 | [nms_hunk_rescore.md (5a)](../5a_modernbert_dinh_vi_dong/results/nms_hunk_rescore/nms_hunk_rescore.md) |

**GĐ 1 sanity – 4 hàm, 1 lượt mỗi hàm** (nguồn: [gd1_sanity/scores/summary.json](results/gd1_sanity/scores/summary.json); `think_budget` lấy từ preset `gd1_smoke50` trong [presets.py](../../colab/presets.py))

| Nhánh | `think_budget` | Trả lời được | think_forced | flag_rate | Token sinh trung bình | Cổng |
|---|---:|---:|---:|---:|---:|---|
| `plain` (prompt gốc) | 3072 | 100,0% | 0 / 4 | 75,0% | 2703 | Qua |
| `debate_nms` (JSON, 2 pha) | 2048 mỗi pha | 100,0% | 3 / 4 | 100,0% | 3686 | **Trượt** |

Ở `debate_nms`, bên buộc tội báo lỗi 4/4 hàm (`prosecutor_flag_rate` 100,0) và bên bào chữa không bác bỏ lần nào (`defense_rejected_rate` 0,0). Ở hàm đã vá `161819`, bên bào chữa còn nâng xác suất từ 50 lên 75 ([debate_nms.jsonl](results/gd1_sanity/debate_nms.jsonl)). Nhánh `plain` cho qua đúng hàm này ([plain.jsonl](results/gd1_sanity/plain.jsonl)).

**GĐ 1A – nhánh `plain`, 3 lượt mỗi hàm, dừng ở 51 / 100 hàm** (nguồn: [partial_eval_vs_sft.json](results/gd1_smoke50a_partial/partial_eval_vs_sft.json))

| Chỉ số | Giá trị |
|---|---|
| Số hàm / số lượt / số cặp đủ hai bên | 51 / 153 / 25 |
| Lượt `think_forced` | 54 / 153 = 35,29% (cổng đặt trước trong [presets.py](../../colab/presets.py): không quá 25%) |
| flag_rate | 86,27% (bản vá: 21 bị báo lỗi, 4 cho qua; bản lỗi: 23 bị báo lỗi, 3 sót) |
| Số hàm theo số phiếu báo lỗi 3/3, 2/3, 1/3, 0/3 | 37, 7, 4, 3 |
| Token mỗi lượt (trung bình / trung vị / lớn nhất) | 3508,4 / 3805 / 5323 |

So sánh trên **cùng 25 cặp sạch** (nguồn: [partial_eval_vs_sft.json](results/gd1_smoke50a_partial/partial_eval_vs_sft.json)). Số của OpenVul-SFT và Qwen3.5-9B lấy từ các lần chạy cũ của 5c và 5b.

| Mô hình / nhánh | flag_rate | P-C | P-V | P-B | P-R | Net | rank_acc | Hòa % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| OpenVul-GRPO `plain` (n=3) | 86,0 | 8,0 | 80,0 | 8,0 | 4,0 | +4,0 | 48,0 | 72,0 |
| OpenVul-GRPO `plain` (n=1) | 84,0 | 8,0 | 76,0 | 8,0 | 8,0 | 0,0 | 50,0 | 84,0 |
| OpenVul-SFT `plain` | 72,0 | 20,0 | 60,0 | 16,0 | 4,0 | +16,0 | 66,0 | 36,0 |
| Qwen3.5-9B `plain` | 72,0 | 4,0 | 68,0 | 24,0 | 4,0 | 0,0 | 58,0 | 20,0 |
| Qwen3.5-9B `audit_ctx` | 76,0 | 16,0 | 64,0 | 12,0 | 8,0 | +8,0 | 58,0 | 36,0 |

Trên đủ 50 cặp của tập thử, mốc sẵn có tốt nhất là OpenVul-SFT `plain`: Net +24,0, rank_acc 68,0, P-V 54,0 ([partial_eval_vs_sft.json](results/gd1_smoke50a_partial/partial_eval_vs_sft.json), khóa `smoke50_full_baselines`).

## Kết luận

- **Được:** phần kiểm toán. Biết chính xác 396 cặp sạch cho OpenVul-GRPO, biết định dạng prompt gốc của nó, và sửa được hai lỗi đo trong `pair_protocol.py`. Mã `llm_audit.py` mới có 8 unit test ([test_llm_audit_v2.py](../../test_llm_audit_v2.py)).
- **Không được (debate cùng mô hình):** `debate_nms` trượt cổng sanity. 3/4 hàm chạm trần suy nghĩ, bên bào chữa không bác bỏ lần nào. Nhánh này bị bỏ sau 4 hàm.
- **Không được (GRPO chỉ nhìn một hàm):** nhánh `plain` báo lỗi 86,27% số hàm, 72,0% cặp hòa, 35,29% lượt chạm trần suy nghĩ. Bỏ phiếu 3 lượt không cứu được: 37/51 hàm nhận đủ 3/3 phiếu báo lỗi.
- **Chưa trả lời:** gợi ý dòng ModernBERT + NMS có giúp LLM hơn gợi ý ngẫu nhiên không. Hai nhánh `plain_hint_nms` và `plain_rand` chưa chạy lượt nào.
- **Vì sao dừng:** ba tín hiệu trên (báo lỗi tràn lan, hòa nhiều, chạm trần suy nghĩ) cho thấy chạy nốt 50 cặp × 3 nhánh sẽ không cho so sánh dùng được. Tài liệu cũ giải thích: bản GRPO được huấn luyện với prompt có thêm phần ngữ cảnh ngoài hàm, còn ở đây chỉ đưa một hàm; và nhãn nhị phân `HAS_VUL` / `NO_VUL` không có xác suất để xếp hạng ([Mục 5.2](../../../../docs/lich_su/PLAN_V2_AUDIT_AND_DESIGN.md)).
- **Vì sao bị thay:** sau GĐ 1A dự án chuyển thẳng sang Plan v3: không hỏi đáp mô hình có sẵn nữa mà tự huấn luyện trên `Qwen2.5-Coder-7B` (đầu dò ở 5e, LoRA ở 5f). Hai hướng còn lại của Plan v2.2 không có quyết định đóng; trạng thái đúng là "hoãn, chưa có kết quả" (theo tài liệu cũ, [Mục 5.4](../../../../docs/lich_su/PLAN_V2_AUDIT_AND_DESIGN.md) và [PLAN_V3_BREAKTHROUGH.md, Mục 0–1](../../../../docs/lich_su/PLAN_V3_BREAKTHROUGH.md)).

## Hạn chế và điều chưa kiểm

- **Mẫu rất nhỏ.** Nhánh debate bị loại sau 2 cặp (4 hàm). GĐ 1A dừng ở 25 cặp. Theo tài liệu cũ (Mục 5.4), hiệu Net +4,0 so với +16,0 trên 25 cặp không tách được về thống kê. Không nên trích Net hay rank_acc của GĐ 1A như một kết quả so sánh mô hình.
- **`debate_nms` chưa được thử công bằng.** Nó chạy với 2048 token suy nghĩ mỗi pha, còn `plain` chạy 3072, trên một mô hình cần trung bình 3508,4 token mỗi lượt. Kết luận đúng là "không chạy được ở 2048 token mỗi pha trên OpenVul-GRPO", chưa phải "kiến trúc hai pha vô ích".
- **Cổng GĐ 1A không do preset tự chấm.** Lần chạy bị dừng tay ở 51 hàm, nên bước `GD1A_GATE_CHECK`, `pair_protocol.py`, `compare_arms.py` và phần so sánh n=1 với n=3 trong preset đều chưa chạy. Bảng so sánh 25 cặp nằm trong `partial_eval_vs_sft.json`; trong repo không có script nào sinh ra file này, nên chưa tái lập được.
- **Nhãn mô hình của `pair_protocol_check.json` bị lệch giữa các nguồn.** Tài liệu cũ gọi số 53,5 / 55,1 là của "OpenVul-SFT `audit_hint`". Nhưng file có 5 nhánh (`audit`, `audit_hint`, `audit_hint_nt`, `audit_rand`, `plain`) và số của chúng trùng với lần chạy Qwen3.5-9B [llm_full_a100](../5b_llm_audit_qwen35_9b/results/llm_full_a100/pair_protocol.json) (ví dụ rank_acc toàn bộ của `audit` đều là 56,74), không trùng với [openvul_test](../5c_openvul_4b/results/openvul_test/pair_protocol.json). [repo_2_score_inventory.md](../../../../docs/lich_su/repo_2_score_inventory.md) cũng ghi đây là 5 nhánh `llm_full_a100`.
- **Hai file ghi token theo hai đơn vị.** [gd1_smoke50a_partial/scores/summary.json](results/gd1_smoke50a_partial/scores/summary.json) ghi trung bình 10525 token **mỗi hàm** (cộng 3 lượt); `partial_eval_vs_sft.json` ghi 3508,4 token **mỗi lượt**.
- **Chỉ có trong tài liệu cũ, không có file kết quả:** chi phí CU, ngưỡng cổng GĐ 0 (ít nhất 280 cặp sạch), tốc độ ở lượt sanity, dòng log `SANITY_GATE_FAIL`, và lệnh gốc đã chạy GĐ 0 (không có preset `gd0_*`).
- vLLM không cho kết quả giống hệt khi chạy lại, kể cả cùng seed (ghi trong docstring của [llm_audit.py](../../llm_audit.py)).
- **Không có mốc độ dài cho các bảng 25 cặp và 396 cặp.** Chưa có file nào tính luật độ dài trên đúng các tập con này. Mốc trên cả 564 cặp (`length_only` của 5e: Net@med +1,4) nằm ở [t1_report.md](../5e_qwen7b_tang1_probe/results/gd3_1_probe_qwen25_7b/t1_report.md).

## Các lần chạy

| Thư mục trong `results/` | Là gì | File nên mở trước |
|---|---|---|
| `gd0_audit/` | GĐ 0, Colab CPU: rò rỉ dữ liệu OpenVul-GRPO, định dạng prompt, 50 cặp thử, kiểm `pair_protocol.py` | `leak_audit_openvul_grpo.json` |
| `gd1_sanity/` | GĐ 1 sanity, L4: 2 cặp, nhánh `plain` và `debate_nms` | `scores/summary.json` |
| `gd1_smoke50a_partial/` | GĐ 1A chạy dở, L4: nhánh `plain`, 51 hàm × 3 lượt, kèm log client, log vLLM, log mirror | `partial_eval_vs_sft.json` |

Kết quả chấm lại NMS của cùng lượt GĐ 0 nằm ở [5a: results/nms_hunk_rescore/](../5a_modernbert_dinh_vi_dong/results/nms_hunk_rescore/).

## Đọc thêm

- Kế hoạch, phản biện plan cũ, nhật ký quyết định: [docs/lich_su/PLAN_V2_AUDIT_AND_DESIGN.md](../../../../docs/lich_su/PLAN_V2_AUDIT_AND_DESIGN.md) (đường dẫn `results/...` trong đó là bố cục cũ).
- Kế hoạch thay thế: [docs/lich_su/PLAN_V3_BREAKTHROUGH.md](../../../../docs/lich_su/PLAN_V3_BREAKTHROUGH.md), thí nghiệm [5e](../5e_qwen7b_tang1_probe/) và [5f](../5f_qwen7b_tang2_lora/).
- Các lần chạy làm mốc so sánh: [5b – Qwen3.5-9B](../5b_llm_audit_qwen35_9b/), [5c – OpenVul-4B SFT](../5c_openvul_4b/).
- Bảng tóm tắt tiến độ Plan v2 → v3: [docs/lich_su/README_goc_2026-11-21.md](../../../../docs/lich_su/README_goc_2026-11-21.md) (Mục 2.3).
- Cơ sở tài liệu cho bước phản biện (verification): [docs/tai_lieu/khao_sat_tai_lieu.md](../../../../docs/tai_lieu/khao_sat_tai_lieu.md).
- Các bước chạy và cổng kiểm: [PIPELINE.md](PIPELINE.md).
