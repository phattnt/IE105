# 5b – LLM mở Qwen3.5-9B phán quyết mức hàm (có và không có gợi ý dòng, ngữ cảnh)

> Trạng thái: đã chạy xong, kết luận âm tính ở mức hàm (gợi ý dòng không hơn dòng ngẫu nhiên; ngữ cảnh kho mã không đạt tiêu chí đăng ký trước) · Thời gian chạy: đợt 24–25/10/2026 trên Colab A100 ([README_exp5_2026-11-21.md][readme-old]), báo cáo gốc ghi ngày 26/10/2026 ([FINAL_REPORT.md][final]) · Kết quả lưu ở: `results/`

Quy ước: các số lấy từ file JSON được làm tròn 2 chữ số thập phân; số lấy từ file `.md` giữ nguyên như file ghi. Đơn vị là %.

## Câu hỏi nghiên cứu

1. Một LLM mở, không huấn luyện thêm, chỉ nhìn một hàm, có phân biệt được bản lỗi và bản đã vá của 564 cặp PrimeVul test không?
2. Đổi câu hỏi từ hỏi thẳng (`plain`) sang kiểm toán sink–guard (`audit`) có giúp không?
3. Đưa các dòng nghi ngờ nhất của mô hình dòng ModernBERT (thí nghiệm [5a](../5a_modernbert_dinh_vi_dong/)) vào prompt (`audit_hint`) có giúp hơn đưa các dòng ngẫu nhiên (`audit_rand`) không?
4. Thêm mã liên quan trong kho (`audit_ctx`) có giúp hơn ngữ cảnh giả (`audit_ctxfake`) và hơn không có ngữ cảnh không?
5. Phụ: cho suy nghĩ dài hơn (`think_budget` 8192) hoặc lọc theo xác suất sau khi chạy có cứu được kết quả không?

## Cách làm (tóm tắt)

- Model `Qwen/Qwen3.5-9B`, chạy bằng vLLM lượng tử hóa FP8 trên Colab ([presets.py](../../colab/presets.py), preset `vllm`). Không huấn luyện gì.
- Mỗi lần gọi, LLM chỉ thấy đúng một hàm, không thấy cặp, commit hay CVE ([llm_audit.py](../../llm_audit.py)).
- Dữ liệu: 564 cặp PrimeVul test; mỗi nhánh chấm 1126 hàm (`n` trong [summary.json][sum-full]).
- Các nhánh: `plain`, `audit`, `audit_hint`, `audit_rand`, `audit_hint_nt` (như `audit_hint` nhưng tắt suy nghĩ), `audit_ctx`, `audit_ctxfake`.
- Gợi ý ở lần chạy chính là 5 dòng: 1125 dòng dữ liệu có 5 gợi ý, 3 dòng có 4 (đếm trong [audit_hint.jsonl](results/llm_full_a100/audit_hint.jsonl); [repo_1_exp_digest.md][digest] ghi cùng số). Mặc định hiện tại của code là `--k 3`.
- Ngân sách: `--think_budget 1536`, `--answer_tokens 768` (mặc định của [llm_audit.py](../../llm_audit.py)).
- Điểm mỗi hàm = (+1 nếu LLM nói có lỗi, −1 nếu không) + (xác suất − 50)/100. Ngưỡng 0 chính là phán quyết của LLM.

Cách đọc chỉ số theo cặp (bản lỗi, bản đã vá):

| Viết tắt | Nghĩa |
|---|---|
| P-C | đúng cả cặp: báo lỗi bản lỗi, báo lành bản vá |
| P-V | báo lỗi cả hai |
| P-B | báo lành cả hai |
| P-R | đảo ngược: báo lành bản lỗi, báo lỗi bản vá |
| Net | P-C − P-R. Đoán bừa cho Net = 0 |
| @t0 | ngưỡng mặc định (phán quyết của chính LLM) |
| @med | ngưỡng trung vị của điểm (dự định báo lỗi khoảng 50%) |
| rank_acc | tỉ lệ cặp mà bản lỗi được điểm cao hơn bản vá (hòa tính nửa); 50 là ngẫu nhiên |
| think_forced | số câu trả lời bị ép kết thúc vì suy nghĩ chạm trần ngân sách |

## Kết quả chính

### 1. Từng nhánh, lần chạy chính `llm_full_a100` (564 cặp)

Nguồn mọi ô: [pair_protocol.json][pp-full]. Khoảng trong ngoặc là CI bootstrap 95%.

**Mốc độ dài trên cùng 564 cặp:** đối chứng `length_only` của 5e (chỉ có đặc trưng độ dài) đạt Net@t0 +2,1, Net@med +1,4, xếp hạng cặp thô 76,4 và khử độ dài 53,2 ([t1_report.md](../5e_qwen7b_tang1_probe/results/gd3_1_probe_qwen25_7b/t1_report.md)). Nó không đi qua LLM nên là mốc tham chiếu, không phải đối chứng cùng xử lý. Tên chỉ số theo [docs/BO_DO.md](../../../../docs/BO_DO.md).

| Nhánh | Báo lỗi @t0 | P-C / P-V / P-B / P-R @t0 | Net @t0 | Net @med | rank_acc |
|---|---|---|---|---|---|
| `plain` | 73.49 | 12.94 / 62.77 / 15.78 / 8.51 | +4.43 [0.71; 8.16] | +6.38 [1.95; 10.82] | 54.43 [50.89; 58.16] |
| `audit` | 76.15 | 16.84 / 61.88 / 9.57 / 11.70 | +5.14 [0.89; 9.57] | +10.99 [6.38; 15.78] | 56.74 [53.46; 60.02] |
| `audit_hint` | 62.68 | 19.68 / 46.28 / 20.92 / 13.12 | +6.56 [1.95; 11.35] | +7.27 [3.01; 11.88] | 54.70 [51.42; 57.80] |
| `audit_rand` | 56.47 | 22.70 / 37.06 / 24.11 / 16.13 | +6.56 [1.24; 11.52] | +4.43 [−0.18; 8.87] | 54.61 [51.51; 57.71] |
| `audit_hint_nt` | 75.18 | 15.43 / 61.70 / 11.35 / 11.52 | +3.90 [−0.18; 7.98] | +1.95 [−0.18; 4.26] | 53.63 [50.89; 56.47] |

- P-C tăng ở hai nhánh có gợi ý chủ yếu vì tỉ lệ báo lỗi giảm về gần 50%. Mô hình "báo lỗi độc lập với cùng tỉ lệ" cũng cho P-C kỳ vọng tăng theo: 18.16 (`audit`), 23.39 (`audit_hint`), 24.58 (`audit_rand`) (trường `null_P-C` trong [pair_protocol.json][pp-full]).
- Suy nghĩ bị ép dừng (`think_forced`): `plain` 752, `audit` 1058, `audit_hint` 1108, `audit_rand` 1108 trên 1126 hàm ([summary.json][sum-full]); tức 66.8% / 94.0% / 98.4% / 98.4% theo tài liệu cũ ([FINAL_REPORT.md][final]).

### 2. Đối chứng gợi ý thật – gợi ý ngẫu nhiên (hiệu ghép cặp, @t0)

Nguồn mọi ô: [compare_arms.json][ca-full] (bootstrap ghép cặp trên cùng 564 cặp).

| Phép so | ΔNet [CI 95%] | Δrank_acc [CI 95%] |
|---|---|---|
| `audit_hint − audit_rand` | 0.00 [−6.74; 6.91] | +0.09 [−4.08; 4.43] |
| `audit_hint − audit` | +1.42 [−4.61; 7.27] | −2.04 [−6.83; 2.31] |
| `audit − plain` | +0.71 [−5.14; 6.56] | +2.30 [−2.13; 7.27] |
| `audit_hint − plain` | +2.13 [−3.55; 7.98] | +0.27 [−4.43; 5.14] |
| `audit_hint − audit_hint_nt` | +2.66 [−3.55; 9.04] | +1.06 [−3.11; 5.32] |

- Mọi CI đều chứa 0. Lợi ích mức hàm của `audit_hint` **không còn** khi so với `audit_rand`.
- Theo tập con, ΔNet `audit_hint − audit_rand`: cặp có dòng lỗi (357) +3.08 [−5.32; 11.20]; cặp bản vá chỉ thêm dòng (207) −5.31 [−17.40; 6.28]; cặp cân độ dài (337) +0.30 [−8.01; 8.61] ([compare_arms.json][ca-full]).
- Ở @med, `audit_hint` +7.27 so với `audit_rand` +4.43 ([pair_protocol.json][pp-full]), nhưng hai CI chồng nhau và không có file nào tính CI ghép cặp cho hiệu này.

### 3. Mức dòng: LLM có chỉ đúng dòng lỗi không

Nguồn mọi ô: [summary.json][sum-full], tính trên 356 hàm lỗi có nhãn dòng. File không có CI cho các số này.

| Chỉ số | `audit` | `audit_rand` | `audit_hint` |
|---|---|---|---|
| Có ít nhất một sink trúng dòng lỗi thật (`any_sink_is_a_flaw_line`) | 32.3 | 29.5 | 41.0 |
| Có sink "thiếu guard" trúng dòng lỗi thật (`a_missing_sink_is_a_flaw_line`) | 22.5 | 15.4 | 24.7 |
| Có sink "thiếu guard" nằm trong dòng được gợi ý (`a_missing_sink_is_a_hint_line`) | — | 48.0 | 68.3 |

- Gợi ý thật hơn gợi ý ngẫu nhiên +11.5 và +9.3 điểm ở hai dòng đầu, theo tài liệu cũ ([FINAL_REPORT.md][final]).
- Dòng thứ ba đo việc LLM nghe theo gợi ý, không đo chất lượng gợi ý: dòng ngẫu nhiên cũng được chọn 48.0%.

### 4. Ngữ cảnh kho mã, lần chạy `llm_ctx_test` (564 cặp)

| Nhánh | Báo lỗi @t0 | Net @t0 | Net @med | rank_acc | Nguồn |
|---|---|---|---|---|---|
| `audit` (chạy lại) | 85.28 | +6.03 [2.48; 9.57] | +9.57 [4.96; 14.54] | 56.12 [52.83; 59.49] | [pair_protocol.json][pp-ctx] |
| `audit_ctx` | 80.23 | +5.50 [1.60; 9.05] | +9.75 [4.79; 14.54] | 55.59 [52.30; 58.95] | [pair_protocol.json][pp-ctx] |
| `audit_ctxfake` | 82.27 | +4.26 [0.00; 7.98] | +5.32 [0.18; 10.46] | 54.52 [50.98; 57.89] | [pair_protocol.json][pp-ctx] |

- Tiêu chí đăng ký trước, theo tài liệu cũ ([README_exp5_2026-11-21.md][readme-old]): Net (thật − giả) trên 337 cặp cân độ dài phải ≥ +5 và CI không chứa 0.
- Kết quả @t0: thật − giả = +2.08 [−2.93; 7.66]; thật − không ngữ cảnh = −0.30 [−6.37; 5.00] ([preregistered_diff.json][prereg]). **Không đạt.**
- @med trên cùng 337 cặp: thật − giả = +8.31 [0.00; 17.48]; thật − không = +3.56 [−5.30; 13.23]; giả − không = −4.75 [−12.42; 2.37] ([preregistered_diff.json][prereg]). Phần hơn ngữ cảnh giả chủ yếu do ngữ cảnh giả làm kết quả kém đi.
- Độ phủ ngữ cảnh: 531 / 564 cặp có ngữ cảnh, 478 có định nghĩa hàm được gọi, 340 có chỗ gọi ([ctx_test_summary.json][ctx-sum]).

### 5. Hai kiểm tra phụ

| Kiểm tra | Kết quả | Nguồn |
|---|---|---|
| `audit` với `think_budget` 8192, 550 cặp | Báo lỗi 89.55; P-C 8.18 / P-V 83.09 / P-B 4.00 / P-R 4.73; Net +3.45 [0.55; 6.55] | [compare_arms.json][ca-b8k] |
| `audit` ngân sách 1536 trên cùng 550 cặp | Net +5.09 [0.73; 9.45] | [compare_arms.json][ca-b8k] |
| Hiệu `audit_8k − audit` | ΔNet −1.64 [−6.55; 3.27] | [compare_arms.json][ca-b8k] |
| Token sinh trung bình mỗi hàm | 7231 (8k) so với 2566 (1536) | [b8k summary][sum-b8k], [summary.json][sum-full] |
| Hậu lọc: `audit_hint`, xác suất ≥ 85% và sink nằm trong gợi ý | Net +8.51% [4.3; 12.8] | [joint_rescore_summary.md][jr-md] |
| Hậu lọc: `audit` không gợi ý, xác suất ≥ 85% | Net +7.62% [3.2; 11.9] | [joint_rescore_summary.md][jr-md] |
| `audit_rand` (chỉ có bản không lọc) | Net +6.56% [1.4; 11.5] | [joint_rescore_summary.md][jr-md] |

## Kết luận

- **Được (mức dòng):** gợi ý của ModernBERT kéo LLM tới dòng lỗi thật nhiều hơn dòng ngẫu nhiên: 41.0 so với 29.5 ([summary.json][sum-full]). Chưa có CI cho hiệu này.
- **Không được (mức hàm):** `audit_hint` và `audit_rand` cùng Net +6.56 ở @t0; hiệu ghép cặp 0.00 [−6.74; 6.91] ([compare_arms.json][ca-full]). Lợi ích của gợi ý dòng không sống sót qua đối chứng ngẫu nhiên.
- **Không nhánh nào hơn `plain` có ý nghĩa thống kê:** `audit − plain` +0.71 [−5.14; 6.56], `audit_hint − plain` +2.13 [−3.55; 7.98] ([compare_arms.json][ca-full]). Khác biệt giữa các nhánh đi cùng thay đổi tỉ lệ báo lỗi, không đi cùng nội dung gợi ý.
- **Ngữ cảnh kho mã không đạt** tiêu chí đăng ký trước: +2.08 [−2.93; 7.66] ([preregistered_diff.json][prereg]); ngữ cảnh thật không hơn không có ngữ cảnh.
- **Suy nghĩ dài hơn không giúp:** báo lỗi tăng lên 89.55, Net không tăng ([compare_arms.json][ca-b8k]).
- **Con số +8.51% là hậu kiểm:** bộ lọc được chọn sau khi xem tập test (theo [FINAL_REPORT.md][final]); `audit` không gợi ý với cùng ngưỡng xác suất đã đạt +7.62%, và `audit_rand` chưa được chấm với bộ lọc này ([joint_rescore_summary.md][jr-md]).

## Hạn chế và điều chưa kiểm

- **Suy nghĩ bị cắt gần hết.** 1108 / 1126 câu trả lời của `audit_hint` và `audit_rand` là `think_forced` ([summary.json][sum-full]); ba nhánh ngữ cảnh là 1007 / 1031 / 1040 trên 1126 ([ctx summary][sum-ctx]). Ngân sách lớn hơn chỉ thử cho `audit` (`b8k_testpairs`), chưa thử cho nhánh gợi ý và ngữ cảnh (theo [repo_1_exp_digest.md][digest]).
- **Chạy lại cho số khác.** Cùng nhánh `audit`, cùng ngân sách: báo lỗi 76.15 và Net @t0 +5.14 ở [llm_full_a100][pp-full], so với 85.28 và +6.03 ở [llm_ctx_test][pp-ctx]. Chênh này lớn hơn nhiều hiệu giữa các nhánh. Hai lần chạy cũng không cùng bản code: chế độ `think_reanswer` chỉ có ở lần sau ([ctx summary][sum-ctx]), và docstring [llm_audit.py](../../llm_audit.py) ghi seed không làm kết quả lặp lại y hệt.
- **Ngưỡng trung vị không cho đúng 50%.** Điểm chỉ nhận ít giá trị nên bị hòa nhiều; tỉ lệ báo lỗi thực ở @med là 42.91 (`audit`), 35.37 (`audit_hint`), 31.12 (`audit_rand`), 28.90 (`plain`), 5.94 (`audit_hint_nt`) ([pair_protocol.json][pp-full]). So Net @med giữa các nhánh vì thế không cùng điểm vận hành.
- **Chỉ một model, một lần chạy mỗi nhánh, một giá trị số dòng gợi ý.** Chưa thử gợi ý "oracle" (dòng lỗi thật), theo [repo_1_exp_digest.md][digest].
- **Chỉ có điểm trên hàm trong cặp.** Theo tài liệu cũ ([repo_2_score_inventory.md][inv]), `inputs/fulltest_rest.jsonl` chưa được LLM chấm (trừ 3 dòng thử trong [smoke8k_rest.jsonl](results/llm_smoke8k/smoke8k_rest.jsonl)), nên chưa tính được F1 hay tỉ lệ báo động giả trên toàn tập test.
- **`b8k_testpairs` thiếu cặp:** 550 / 564 cặp ([compare_arms.json][ca-b8k]); 8 hàm lỗi truyền tải chưa có câu trả lời ([b8k summary][sum-b8k]).
- **Tập CLEAN / LEAKED** (408 / 156 cặp) trong [joint_rescore_summary.md][jr-md] chia theo rò rỉ của OpenVul ([leak_audit_openvul.json][leak]), không phải rò rỉ của Qwen3.5-9B. Với `plain`: CLEAN +2.70% [−1.5; 7.1], LEAKED +9.62% [2.6; 16.7] ([joint_rescore_summary.md][jr-md]).
- **Nguồn lệch nhau:**
  - `joint_rescore.py` dùng luật quyết định riêng nên Net @t0 hơi khác `pair_protocol.py`: `audit_hint` +6.38% ([jr][jr-md]) so với +6.56 ([pp][pp-full]); `audit_ctx` +4.43% ([jr][jr-md]) so với +5.50 ([pp][pp-ctx]).
  - Bảng 2.1 của [FINAL_REPORT.md][final] không khớp JSON ở vài hàng: ghi `audit_rand` P-C/P-V/P-B/P-R là 19.0 / 41.0 / 27.7 / 12.4 và `audit_hint_nt` Net @t0 +2.13%, trong khi [pair_protocol.json][pp-full] cho 22.70 / 37.06 / 24.11 / 16.13 và +3.90. README này dùng số của JSON.
  - CI của cùng một nhánh lệch nhẹ giữa [pair_protocol.json][pp-full] và [compare_arms.json][ca-full] (hai lần bootstrap khác nhau).
- **Chưa kiểm được:** không tìm thấy script sinh `preregistered_diff.json` và `by_type.json`; kết quả lượt kiểm tra `llm_ctx_valid` không còn trên máy (theo [repo_2_score_inventory.md][inv]); không file nào lưu prompt gốc, nên câu chữ giới thiệu dòng gợi ý ở lần chạy chính (`--hint_style`) chỉ suy đoán được từ câu trả lời thô.

## Các lần chạy

| Thư mục trong `results/` | Là gì | File nên mở trước |
|---|---|---|
| `llm_full_a100/` | Lần chạy chính: 5 nhánh `plain`, `audit`, `audit_hint`, `audit_rand`, `audit_hint_nt` | [pair_protocol.json][pp-full], rồi [compare_arms.json][ca-full], [scores/summary.json][sum-full] |
| `llm_ctx_test/` | Ngữ cảnh kho mã: `audit`, `audit_ctx`, `audit_ctxfake` | [preregistered_diff.json][prereg], rồi [pair_protocol.json][pp-ctx], [by_type.json](results/llm_ctx_test/by_type.json) |
| `b8k_testpairs/` | `audit` với `--think_budget 8192` | [compare_arms.json][ca-b8k] (nhánh `audit_8k`), [scores/summary.json][sum-b8k] |
| `llm_smoke_a100/` | Chạy thử 20 cặp, `audit_hint` và `audit_hint_nt` | [scores/summary.json](results/llm_smoke_a100/scores/summary.json) |
| `llm_smoke/` | Lần thử đầu tiên, 6 dòng, lược đồ cũ, không có file điểm | [audit_hint.jsonl](results/llm_smoke/audit_hint.jsonl) |
| `llm_smoke8k/` | Thử ngân sách 8k: 8 dòng trong cặp và 3 hàm lỗi ngoài cặp | [smoke8k.jsonl](results/llm_smoke8k/smoke8k.jsonl) |
| `joint_rescore_summary.{json,md}` | Chấm lại có hậu lọc xác suất và sink-trong-gợi-ý, chia theo tập con | [joint_rescore_summary.md][jr-md] |

Trong mỗi run: `<arm>.jsonl` là câu trả lời thô của LLM, `scores/<arm>/primevul_test_scores.jsonl` là điểm từng hàm.

## Đọc thêm

- Cách chạy lại từng bước: [PIPELINE.md](PIPELINE.md).
- Báo cáo gốc 26/10/2026: [docs/lich_su/FINAL_REPORT.md][final] (đường dẫn trong đó là bố cục cũ `results/<run>`).
- Thí nghiệm ngữ cảnh, mục "Ngữ cảnh liên hàm cho LLM": [docs/lich_su/README_exp5_2026-11-21.md][readme-old].
- Bảng số đối chiếu và danh sách chỗ lệch giữa tài liệu và JSON: [docs/lich_su/repo_1_exp_digest.md][digest]; kiểm kê file điểm: [docs/lich_su/repo_2_score_inventory.md][inv].
- Bối cảnh đợt 24–25/10: [docs/lich_su/TONG_KET_24-25_10.md](../../../../docs/lich_su/TONG_KET_24-25_10.md), [docs/lich_su/HANDOFF.md](../../../../docs/lich_su/HANDOFF.md).
- Tài liệu nền: [lit_1_primevul_pairs.md](../../../../docs/tai_lieu/lit_1_primevul_pairs.md) (chỉ số theo cặp), [lit_4_hybrid_context.md](../../../../docs/tai_lieu/lit_4_hybrid_context.md) (ngữ cảnh), [khao_sat_tai_lieu.md](../../../../docs/tai_lieu/khao_sat_tai_lieu.md).
- Thí nghiệm liên quan: [5a](../5a_modernbert_dinh_vi_dong/) (mô hình dòng cấp gợi ý), [5c](../5c_openvul_4b/) (cùng giao thức với OpenVul-4B).

[pp-full]: results/llm_full_a100/pair_protocol.json
[ca-full]: results/llm_full_a100/compare_arms.json
[sum-full]: results/llm_full_a100/scores/summary.json
[pp-ctx]: results/llm_ctx_test/pair_protocol.json
[sum-ctx]: results/llm_ctx_test/scores/summary.json
[prereg]: results/llm_ctx_test/preregistered_diff.json
[ca-b8k]: results/b8k_testpairs/compare_arms.json
[sum-b8k]: results/b8k_testpairs/scores/summary.json
[jr-md]: results/joint_rescore_summary.md
[ctx-sum]: ../../inputs/ctx_test_summary.json
[leak]: ../5c_openvul_4b/results/leak_audit_openvul.json
[final]: ../../../../docs/lich_su/FINAL_REPORT.md
[readme-old]: ../../../../docs/lich_su/README_exp5_2026-11-21.md
[digest]: ../../../../docs/lich_su/repo_1_exp_digest.md
[inv]: ../../../../docs/lich_su/repo_2_score_inventory.md
