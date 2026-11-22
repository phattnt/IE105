# 5c – Chấm mô hình OpenVul-4B (SFT) trên 564 cặp PrimeVul

> Trạng thái: đã chạy xong, không chạy tiếp (thiếu nhánh đối chứng `audit_rand`) · Thời gian chạy: khoảng 26/10/2026 (theo ngày ghi file trong `results/` và mốc trong báo cáo cũ; loại GPU và chi phí không được ghi lại) · Kết quả lưu ở: `results/`

## Câu hỏi nghiên cứu

1. Mô hình công khai `Leopo1d/OpenVul-Qwen3-4B-SFT-ep3` (Qwen3-4B đã fine-tune cho phát hiện lỗ hổng) đạt bao nhiêu trên 564 cặp test PrimeVul, khi chỉ được xem **một hàm** và chấm **theo nhãn**?
2. Thêm 3 dòng gợi ý từ mô hình dòng ModernBERT của [5a](../5a_modernbert_dinh_vi_dong/) có giúp mô hình này phán đúng hàm hơn không?
3. Bao nhiêu cặp test trùng với dữ liệu huấn luyện của OpenVul, và điểm có đổi khi bỏ các cặp đó không?

## Cách làm (tóm tắt)

- Mỗi cặp gồm một hàm có lỗ hổng và bản đã vá của nó. Mô hình xem từng hàm riêng lẻ, không thấy cặp, commit hay CVE ([../../llm_audit.py](../../llm_audit.py)).
- Ba nhánh (arm), cùng một mô hình:
  - `plain`: hỏi thẳng "hàm này có lỗ hổng không".
  - `audit`: bắt mô hình liệt kê các thao tác nguy hiểm (sink) và chốt chặn (guard), rồi mới kết luận.
  - `audit_hint`: như `audit`, thêm 3 dòng gợi ý (`--k 3 --hint_style neutral`) lấy từ điểm dòng của mô hình `pv1` ở 5a.
- Đối chứng có sẵn: mô hình dòng tự chấm cặp (`line_model`), trung bình ba nhánh (`llm_mean`), và mô hình "gắn cờ ngẫu nhiên cùng tỷ lệ" (`null_P-C`). **Không có** nhánh gợi ý dòng ngẫu nhiên `audit_rand` cho OpenVul.
- Chỉ số trên cặp: **P-C** = đúng cả cặp (báo lỗi bản lỗi, báo lành bản vá); **P-V** = báo lỗi cả hai; **P-B** = báo lành cả hai; **P-R** = đảo ngược. **Net** = P-C − P-R. **rank_acc** = tỷ lệ cặp mà bản lỗi được điểm cao hơn bản vá (hòa tính 0,5). **@t0** = ngưỡng mặc định (phán quyết của chính mô hình); **@med** = ngưỡng trung vị điểm. **flag_rate** = tỷ lệ hàm bị báo lỗi.
- Kiểm rò rỉ: so 564 cặp test với dữ liệu huấn luyện SFT của OpenVul, tách thành `CLEAN` (không trùng) và `LEAKED` (trùng), rồi chấm lại từng tập.

## Kết quả chính

**Bảng 1 – Toàn bộ 564 cặp.** Nguồn: [results/openvul_test/pair_protocol.json](results/openvul_test/pair_protocol.json).

**Mốc độ dài trên cùng 564 cặp:** đối chứng `length_only` của 5e (chỉ có đặc trưng độ dài) đạt Net@t0 +2,1, Net@med +1,4, xếp hạng cặp thô 76,4 và khử độ dài 53,2 ([t1_report.md](../5e_qwen7b_tang1_probe/results/gd3_1_probe_qwen25_7b/t1_report.md)). Nó không đi qua LLM nên là mốc tham chiếu, không phải đối chứng cùng xử lý. Tên chỉ số theo [docs/BO_DO.md](../../../../docs/BO_DO.md).

| Nhánh | flag_rate @t0 | P-C / P-V / P-B / P-R @t0 | Net @t0 [CI 95%] | Net @med [CI 95%] | rank_acc [CI 95%] |
|---|---|---|---|---|---|
| `plain` | 66.05 | 19.50 / 51.24 / 19.15 / 10.11 | **+9.40** [5.14; 13.83] | +4.43 [−0.36; 8.87] | 55.67 [52.39; 58.95] |
| `audit` | 76.51 | 14.18 / 63.83 / 10.82 / 11.17 | +3.01 [−1.24; 7.27] | +0.71 [−3.55; 4.79] | 50.80 [47.43; 54.08] |
| `audit_hint` | 67.82 | 18.62 / 53.01 / 17.38 / 10.99 | +7.62 [3.19; 12.06] | +5.50 [0.53; 10.28] | 55.05 [51.95; 58.60] |

- Nếu gắn cờ ngẫu nhiên với cùng flag_rate thì P-C kỳ vọng là 22.43 / 17.97 / 21.82 (`null_P-C` của ba nhánh, cùng file). P-C thật của cả ba nhánh đều **thấp hơn** mức này; Net dương là nhờ P-R thấp.
- Ngưỡng trung vị là 1.25 và chỉ gắn cờ 28.99 / 27.66 / 29.52 % số hàm chứ không phải 50% (cùng file), vì điểm rời rạc. Cột @med vì thế không so ngang hàng được giữa các mô hình.

**Bảng 2 – Hiệu giữa các nhánh trên cùng 564 cặp** (bootstrap ghép cặp). Nguồn: [results/openvul_test/compare_arms.json](results/openvul_test/compare_arms.json).

| Phép so | ΔNet [CI 95%] | Δrank_acc [CI 95%] | Đọc |
|---|---|---|---|
| `audit` − `plain` | −6.38 [−12.23; −0.53] | −4.88 [−9.67; −0.44] | Prompt `audit` làm tệ đi, CI không chứa 0 |
| `audit_hint` − `audit` | +4.61 [−1.42; 10.64] | +4.26 [−0.27; 9.04] | Gợi ý kéo lại một phần, CI chứa 0 |
| `audit_hint` − `plain` | −1.77 [−8.16; 4.43] | −0.62 [−5.14; 4.34] | Không hơn hỏi thẳng |
| `plain` − `line_model` | +8.87 [4.61; 13.48] | +8.07 [3.28; 12.94] | Sau khi trừ ảnh hưởng độ dài, hiệu rank chỉ còn +1.86 [−3.28; 6.92] |

**Bảng 3 – Tách theo rò rỉ (Net @t0).** Nguồn: [results/openvul_rescore_summary.md](results/openvul_rescore_summary.md) (số đầy đủ ở [results/openvul_rescore_summary.json](results/openvul_rescore_summary.json)).

| Nhánh | ALL (564) | CLEAN (408) | LEAKED (156) |
|---|---|---|---|
| `plain` | +9.22 [5.0; 13.5] | **+9.31** [3.9; 14.5] | +8.97 [1.3; 17.3] |
| `audit` | +3.01 [−0.9; 7.3] | +0.49 [−4.4; 5.4] | +9.62 [1.3; 17.3] |
| `audit_hint` | +7.62 [3.0; 12.1] | +5.39 [0.0; 10.5] | +13.46 [6.4; 21.8] |

- Kiểm rò rỉ: 156/564 cặp (27.66%) trùng với dữ liệu SFT của OpenVul, còn 408 cặp `CLEAN` ([results/leak_audit_openvul.json](results/leak_audit_openvul.json)). Theo tài liệu cũ, tiêu chí là trùng commit ([FINAL_REPORT.md](../../../../docs/lich_su/FINAL_REPORT.md)).
- `plain` gần như không đổi giữa `CLEAN` và `LEAKED`. Hai nhánh `audit*` cao hơn rõ trên `LEAKED`.
- Bảng 3 dùng luật quyết định của `joint_rescore.py` (`vulnerable` = true **và** `probability` ≥ 50), hơi khác Bảng 1 (điểm > 0). Vì vậy `plain` ALL là +9.22 ở đây và +9.40 ở Bảng 1. Hai file không mâu thuẫn, chỉ khác luật.

**Bảng 4 – Mức dòng: sink mô hình chỉ ra có trúng dòng lỗi thật không.** Nguồn: [results/openvul_test/scores/summary.json](results/openvul_test/scores/summary.json).

| Chỉ số (% hàm lỗi có dòng lỗi) | `audit` | `audit_hint` |
|---|---|---|
| Có ít nhất 1 sink là dòng lỗi thật (`any_sink_is_a_flaw_line`) | 21.1 | 28.0 |
| Sink "thiếu chốt chặn" trúng dòng lỗi thật (`a_missing_sink_is_a_flaw_line`) | 19.1 | 23.4 |
| Sink "thiếu chốt chặn" nằm trong dòng được gợi ý (`a_missing_sink_is_a_hint_line`) | 0.0 | 72.9 |
| Số lượt bị cắt suy nghĩ (`think_forced`) trên 1126 hàm | 835 | 696 |

`plain` có 450/1126 lượt `think_forced` (cùng file). Theo tài liệu cũ, ba tỷ lệ là 40.0% / 74.2% / 61.8% ([FINAL_REPORT.md](../../../../docs/lich_su/FINAL_REPORT.md)).

**So với bài báo OpenVul.** Bảng tóm tắt tài liệu [lit_1_primevul_pairs.md](../../../../docs/tai_lieu/lit_1_primevul_pairs.md) (mục 1.6) ghi cho benchmark của nhóm tác giả: Qwen3-4B-SFT đạt P-Pass@1 14,95 / P-V 2,39 / P-B 79,70 / P-R 2,97 (Net +12,0); bản SFT + GRPO đạt 21,08 / 4,94 / 68,91 / 5,08 (Net +16,0). Net là do người viết bản tóm tắt tự trừ. Số của chúng tôi (`plain`: P-C 19.50, P-V 51.24, Net +9.40) **không so trực tiếp được**, vì theo bản tóm tắt đó:

- Benchmark khác: dựng từ PrimeVul + SecVulEval, chia theo ngày commit, test 985 cặp. Chúng tôi dùng 564 cặp test của PrimeVul.
- Đầu vào khác: hàm **kèm ngữ cảnh** (globals, types, macros, callees). Chúng tôi chỉ đưa một hàm.
- Cách chấm khác: P-Pass@1 đòi phía lỗi phải nêu đúng nguyên nhân theo một LLM chấm (GPT-OSS-120B). Chúng tôi chỉ chấm theo nhãn có/không.
- Checkpoint khác với bản chủ lực: chúng tôi chạy bản SFT-ep3, không phải bản GRPO ([PLAN_V2_AUDIT_AND_DESIGN.md](../../../../docs/lich_su/PLAN_V2_AUDIT_AND_DESIGN.md), mục 2.1). Bản GRPO được thử ở [5d](../5d_plan_v2_openvul_grpo/). Chưa xác nhận được hàng "Qwen3-4B-SFT" trong bài báo có đúng là checkpoint SFT-ep3 này không.

Khác biệt dễ thấy nhất là P-V: 51.24 của chúng tôi so với 2,39 trong bài báo. Chưa có thí nghiệm nào ở đây tách riêng nguyên nhân (thiếu ngữ cảnh, khác cách chấm hay khác tập test).

## Kết luận

- **Được:** `plain` của OpenVul-SFT cho Net @t0 +9.40 trên 564 cặp và giữ nguyên trên 408 cặp `CLEAN` (+9.31). Theo tài liệu cũ, đây là Net @t0 cao nhất của một nhánh đơn có đủ số test trong repo vào lúc tài liệu đó được viết ([repo_1_exp_digest.md](../../../../docs/lich_su/repo_1_exp_digest.md), mục 1.H).
- **Không được:** prompt `audit` làm giảm điểm có ý nghĩa thống kê so với `plain` (Bảng 2). Thêm gợi ý dòng chỉ kéo về gần `plain`, không vượt.
- **Chưa kết luận được:** "gợi ý dòng giúp phán đúng hàm". Hiệu `audit_hint` − `audit` có CI chứa 0, không có `audit_rand`, và đi kèm thay đổi về `think_forced` (835 → 696) và flag_rate (76.51 → 67.82).
- **Mức dòng:** gợi ý làm sink trúng dòng lỗi thật nhiều hơn (21.1 → 28.0). Con số 72.9 chỉ đo mức mô hình bám theo gợi ý, không đo chất lượng gợi ý ([FINAL_REPORT.md](../../../../docs/lich_su/FINAL_REPORT.md), mục 1.1).
- **Rò rỉ:** 27.66% cặp test trùng dữ liệu SFT. Số chính nên báo trên `CLEAN`. Với `plain`, rò rỉ không làm đổi kết quả.
- **Lọc hậu kiểm không giúp:** yêu cầu `probability` ≥ 85% hạ P-V của `audit_hint` từ 53.0 xuống 8.3 nhưng Net cũng giảm từ +7.62 xuống +3.90 [−0.2; 8.5] ([results/openvul_rescore_summary.md](results/openvul_rescore_summary.md)).

## Hạn chế và điều chưa kiểm

- **Thiếu `audit_rand`** cho OpenVul, nên không tách được tác dụng của nội dung gợi ý khỏi tác dụng của việc đổi prompt. Các nhánh `plain_hint` / `plain_rand` đã có trong code nhưng chưa chạy với mô hình này (theo tài liệu cũ: Hướng A/B của Plan v2.2 "hoãn, chưa có kết quả", [PLAN_V2_AUDIT_AND_DESIGN.md](../../../../docs/lich_su/PLAN_V2_AUDIT_AND_DESIGN.md)).
- **Mỗi hàm chỉ 1 lượt sinh**, và chạy lại không cho kết quả giống hệt (ghi trong docstring của [../../llm_audit.py](../../llm_audit.py)). Số cặp hòa điểm cao: 34.75 / 30.67 / 32.80 % ở ba nhánh ([results/openvul_test/compare_arms.json](results/openvul_test/compare_arms.json)).
- **`LEAKED` cao hơn không chứng minh mô hình "thuộc bài".** Theo tài liệu cũ, Qwen3.5-9B (không học dữ liệu OpenVul) cũng cao hơn trên `LEAKED` (+8.3 so với +2.9), nên tập này có thể đơn giản là dễ hơn ([PLAN_V2_AUDIT_AND_DESIGN.md](../../../../docs/lich_su/PLAN_V2_AUDIT_AND_DESIGN.md), mục 2.4).
- **Nguồn lệch nhau:** cùng mục 2.4 đó ghi `plain` trên `CLEAN` là +9.6, còn file kết quả ghi +9.31. Chúng tôi dùng số trong file.
- **Script tạo `leak_audit_openvul.json` không còn trong repo.** Code hiện có chỉ **đọc** file này (`joint_rescore.py`, `audit_gd0_cpu.py`), không có script nào ghi ra nó. Không dựng lại được bước này từ code hiện có. Kiểm rò rỉ rộng hơn (SFT ∪ RL: 168 cặp trùng, 396 cặp sạch) nằm ở [5d](../5d_plan_v2_openvul_grpo/results/gd0_audit/leak_audit_openvul_grpo.json).
- **`pair_protocol.json` là bản cũ:** không có tập `clean`/`leaked`, và `rank_acc_debiased` trong đó (53.01 / 44.95 / 44.68) phá hòa theo độ dài. Bản giữ hòa = 0,5 là 56.03 / 50.80 / 54.88 trong [results/openvul_test/compare_arms.json](results/openvul_test/compare_arms.json).
- **Hai hàng `audit_ctx` / `audit_ctxfake` trong `openvul_rescore_summary` không phải của OpenVul.** `joint_rescore.py` mặc định nạp hai nhánh này từ lượt `llm_ctx_test` của Qwen3.5-9B; giá trị trùng khít với [joint_rescore_summary.json của 5b](../5b_llm_audit_qwen35_9b/results/joint_rescore_summary.json). Đừng đọc chúng như kết quả OpenVul.
- **Tập "độ dài gần bằng nhau" lệch định nghĩa:** 337 cặp trong `pair_protocol.json`, 328 cặp trong `openvul_rescore_summary.json`.
- 49 hàm bị cắt bớt vì quá dài; 4 hàm (`audit`) và 1 hàm (`audit_hint`) không có câu trả lời đọc được ([results/openvul_test/scores/summary.json](results/openvul_test/scores/summary.json)).

## Các lần chạy

| Thư mục / file | Là gì | File nên mở trước |
|---|---|---|
| [results/openvul_test/](results/openvul_test/) | Lượt chạy chính: 3 nhánh × 1126 hàm (564 cặp) | [pair_protocol.json](results/openvul_test/pair_protocol.json) |
| `results/openvul_test/{plain,audit,audit_hint}.jsonl` | Câu trả lời thô, có toàn văn suy luận (9–11 MB mỗi file) | không cần mở trừ khi soi từng hàm |
| `results/openvul_test/scores/<arm>/primevul_test_scores.jsonl` | Điểm từng hàm (`idx`, `target`, `logit`) | — |
| [results/openvul_test/scores/summary.json](results/openvul_test/scores/summary.json) | Tỷ lệ trả lời, `think_forced`, thống kê sink | chính nó |
| [results/openvul_test/compare_arms.json](results/openvul_test/compare_arms.json) | Hiệu giữa các nhánh, `line_model`, `llm_mean` | khóa `contrasts` |
| [results/openvul_test_summary.json](results/openvul_test_summary.json) | Bản sao của `scores/summary.json` (cùng nội dung) | — |
| [results/leak_audit_openvul.json](results/leak_audit_openvul.json) | Kiểm rò rỉ: danh sách cặp `CLEAN` / `LEAKED` | 4 khóa đầu |
| [results/openvul_rescore_summary.md](results/openvul_rescore_summary.md) (+ `.json`) | Chấm lại theo ALL / CLEAN / LEAKED / CHANGED / ADD_ONLY và lọc `probability` ≥ 85% | bản `.md` |

Cách chạy lại từng bước: xem [PIPELINE.md](PIPELINE.md).

## Đọc thêm

- [docs/lich_su/FINAL_REPORT.md](../../../../docs/lich_su/FINAL_REPORT.md) – báo cáo gốc 26/10/2026, Bảng 2.2 và mục 1.3 (đường dẫn trong đó là layout cũ).
- [docs/lich_su/PLAN_V2_AUDIT_AND_DESIGN.md](../../../../docs/lich_su/PLAN_V2_AUDIT_AND_DESIGN.md) – phản biện kết quả này (mục 2.1–2.4) và kế hoạch OpenVul-GRPO.
- [docs/lich_su/repo_1_exp_digest.md](../../../../docs/lich_su/repo_1_exp_digest.md) (mục 1.H) và [docs/lich_su/repo_2_score_inventory.md](../../../../docs/lich_su/repo_2_score_inventory.md) (mục 3.3) – kiểm kê số liệu và file điểm.
- [docs/lich_su/TONG_KET_24-25_10.md](../../../../docs/lich_su/TONG_KET_24-25_10.md) – lý do chấm OpenVul và yêu cầu kiểm rò rỉ trước khi chấm.
- [docs/tai_lieu/lit_1_primevul_pairs.md](../../../../docs/tai_lieu/lit_1_primevul_pairs.md) (mục 1.6) – số của bài báo OpenVul / VULPO.
- Thí nghiệm liên quan: [5a](../5a_modernbert_dinh_vi_dong/) (mô hình dòng cấp gợi ý), [5b](../5b_llm_audit_qwen35_9b/) (cùng giao thức với Qwen3.5-9B, có `audit_rand`), [5d](../5d_plan_v2_openvul_grpo/) (OpenVul-GRPO).
