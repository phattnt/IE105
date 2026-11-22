# Nhật ký nghiên cứu: phương án đột phá ở mức hàm (bắt đầu 21/11/2026)

Câu hỏi đặt ra: có phương án nào khả thi để **đột phá phát hiện lỗ hổng ở mức hàm** trên PrimeVul hay không. Được phép trả lời "không" nếu thật sự bế tắc, nhưng khi đó phải chỉ ra bế tắc nằm ở đâu, có bằng chứng.

Quy ước của nhật ký này:

- Mỗi mục ghi: đã làm gì, vì sao, kết quả, file sinh ra.
- Số liệu lấy từ repo thì ghi đường dẫn file; số liệu lấy từ bài báo thì ghi nguồn trong các file `lit_*.md` cùng thư mục.
- Phán đoán của người viết (Claude) được ghi rõ là phán đoán, tách khỏi số đo.
- Giờ ghi theo giờ máy (SEAST).
- (Thêm 22/11/2026 khi sắp xếp lại repo) Các mục bên dưới giữ nguyên văn lúc viết. Thư mục `research_2026-11/` nhắc trong đó nay là chính thư mục này; các file `lit_*.md` nay ở `docs/tai_lieu/`; Notion đã bỏ.

Ticket Notion: **không tạo được** (workspace báo hết block miễn phí, lần thử 21/11 19:55). Nhật ký này thay cho ticket.

---

## 21/11 19:51 — Điểm xuất phát

Trạng thái repo: nhánh `exp5-plan-v3-review-fixes`, 9 file đã sửa, chưa commit. Trong đó có phần sửa `train_lora_t2.py` thêm `--backbone_dtype bf16` và `--lora_from_layer` (viết lúc 19:30, **chưa test, chưa chạy**, mặc định vẫn là NF4 như cũ).

Ngân sách Colab: `60.47 CU`, sàn `25–30 CU`.

Những gì đã biết trước khi bắt đầu (từ [`PLAN_V3_BREAKTHROUGH.md`](../../../../docs/lich_su/PLAN_V3_BREAKTHROUGH.md)):

| Đại lượng | Tốt nhất hiện có | Ghi chú |
|---|---:|---|
| Xếp hạng trong cặp, sau khử độ dài | `78.8%` (`probe_len_orth`) | TF-IDF theo từ đã đạt `69.8%` |
| `Net@med` trên 564 cặp | `+6.7%` đến `+10.6%` | cổng Tầng 2 đòi `≥ +14%` |
| Debiased ROC trên full test | `0.589` (`probe_mixed_benign`) | cổng đòi `≥ 0.65`; `probe_len_orth` cho `0.4548` |
| `PatchRemoves` (65 cặp) | `50.8%` đến `69.2%` | zero-shot không train: `60.0%` |

Đánh giá sơ bộ gửi người dùng lúc 19:45: phương án LoRA theo cặp khó đạt cổng, vì tín hiệu trong cặp phần lớn có thể là dấu vết bản vá. Đây là **phán đoán**, đợt nghiên cứu này dùng để kiểm chứng hoặc bác bỏ nó.

## 21/11 19:58 — Kế hoạch đợt nghiên cứu

1. Khảo sát tài liệu 2024–2026, bốn nhánh chạy song song (mỗi nhánh một file `lit_*.md`):
   - `lit_1_primevul_pairs.md`: mọi kết quả theo cặp đã công bố trên PrimeVul.
   - `lit_2_ill_posed.md`: bài toán mức hàm có đặt đúng không, trần lý thuyết là bao nhiêu.
   - `lit_3_training_recipes.md`: công thức huấn luyện mô hình nhỏ nào thật sự có tác dụng.
   - `lit_4_hybrid_context.md`: hướng lai phân tích tĩnh, ngữ cảnh, tác tử.
2. Tổng hợp thử nghiệm đã có trong repo, hai nhánh (`repo_1_exp_digest.md`, `repo_2_score_inventory.md`).
3. Phân tích 0 CU trên các file điểm đã lưu.
4. Xác định điểm bế tắc, lập giả thuyết, chọn thử nghiệm quyết định.
5. Chạy thử nghiệm (máy hoặc Colab), ghi kết quả.
6. Viết kết luận.

## 21/11 19:59 — Giao sáu nhánh chạy nền

Sáu tác tử con (subagent) được giao, mỗi nhánh tự ghi một file trong thư mục này. Báo cáo của chúng **không phải bằng chứng**: số nào dùng trong kết luận đều được đối chiếu lại với nguồn.

| Nhánh | File | Việc |
|---|---|---|
| L1 | `lit_1_primevul_pairs.md` | Mọi kết quả theo cặp trên PrimeVul, 2024 đến 11/2026 |
| L2 | `lit_2_ill_posed.md` | Phát hiện ở mức một hàm có đặt đúng không, trần ở đâu |
| L3 | `lit_3_training_recipes.md` | Công thức huấn luyện cho mô hình ≤ 10B |
| L4 | `lit_4_hybrid_context.md` | Ngữ cảnh, RAG, phân tích tĩnh + LLM, đa tác tử |
| R1 | `repo_1_exp_digest.md` | Tổng hợp exp1–4, exp6 và các báo cáo exp5 |
| R2 | `repo_2_score_inventory.md` | Kiểm kê file điểm, văn bản hàm, nhãn tay, ngữ cảnh |

## 21/11 20:04 — E1: phân tích chéo các file điểm đã lưu (0 CU)

**Làm gì.** Viết [`e1_cross_arm.py`](e1_cross_arm.py) (chỉ thư viện chuẩn), đọc điểm của 19 nhánh đã lưu trên đúng 564 cặp test, kết quả ở [`e1_cross_arm.out.txt`](e1_cross_arm.out.txt).

**Vì sao.** Trước khi tốn CU, cần biết tín hiệu hiện có thuộc loại nào: có tập cặp "dễ" mà mọi mô hình cùng đúng hay không, và `Net` thấp là do mô hình không đổi phán quyết hay đổi sai chiều.

**Cách đọc.** Với một ngưỡng tuyệt đối, tách `Net = độ nhạy × (2 × đúng chiều − 1)`, trong đó độ nhạy `= P-C + P-R` (tỷ lệ cặp mà phán quyết khác nhau giữa bản lỗi và bản vá), đúng chiều `= P-C / (P-C + P-R)`.

**Kết quả chính** (ngưỡng trung vị, 564 cặp):

| Nhánh | Rank khử độ dài | Độ nhạy | Đúng chiều | `Net@med` |
|---|---:|---:|---:|---:|
| `tfidf_word` | 69.7 | 6.0 | 76.5 | +3.2 |
| `probe_std` (Qwen2.5-7B) | 77.7 | 12.1 | 94.1 | +10.6 |
| `probe_len_orth` | 78.8 | 7.1 | 97.5 | +6.7 |
| `probe_pair_margin` | 78.3 | 6.0 | 100.0 | +6.0 |
| Qwen3.5-9B `plain` | 59.0 | 29.4 | 60.8 | +6.4 |
| Qwen3.5-9B `audit` | 47.0 | 35.8 | 65.3 | +11.0 |
| Qwen3.5-9B `audit` + ngữ cảnh thật | 49.4 | 38.1 | 62.8 | +9.8 |
| OpenVul-SFT `plain` | 53.0 | 34.2 | 56.5 | +4.4 |

Bốn điều rút ra:

1. **Hai kiểu thất bại khác hẳn nhau.** Probe trên trạng thái ẩn gần như luôn đúng chiều (91–100%) nhưng chỉ đổi phán quyết ở 6–12% số cặp. LLM sinh văn bản đổi phán quyết ở 18–39% số cặp nhưng đúng chiều chỉ 56–66%.
2. **Mô hình dịch chuyển khớp số đo.** `Net@med ≈ 2Φ(d/2) − 1` với `d = mean(sv − sf) / sd`: `probe_std` có `d = 0.269`, dự đoán `+10.7`, đo `+10.6`; `probe_len_orth` `d = 0.131`, dự đoán `+5.2`, đo `+6.7`. Tương quan `corr(sv, sf)` của các probe là `0.87–0.97`: điểm số gần như chỉ mô tả "hàm nào", không mô tả "bản nào". Muốn `Net +14%` cần `d ≈ 0.35`; `+30%` cần `d ≈ 0.77`.
3. **Không có tập cặp "dễ" chung.** Hệ số phi giữa các họ mô hình về việc "đúng trên cặp nào" nằm trong `−0.06` đến `+0.14` (chỉ các probe dùng chung đặc trưng mới lên `0.2–0.3`). Tầng `local_ab` của taxonomy (58 cặp) không cho `Net` cao hơn `out_ab` một cách nhất quán.
4. **Phán quyết của LLM 9B phần lớn là nhiễu lấy mẫu.** Cùng một prompt `audit`, hai lần chạy khác nhau (`llm_full_a100` và `llm_ctx_test`): phán quyết ở mức hàm trùng `79.6%` trong khi trùng ngẫu nhiên đã là `68.5%` (kappa ≈ `0.35`). Trong 95 cặp `P-C` của lần một, chỉ 25 cặp vẫn `P-C` ở lần hai. Suy ra phần lớn `P-C` của LLM sinh văn bản là do hai lần gọi độc lập lệch nhau, không phải do nhìn ra bản vá; chỉ `Net` mới đáng tin, `P-C` đứng riêng thì không.

**Trần khi được chọn nhánh theo từng cặp** (không thể làm thật, chỉ để biết trần): 6 nhánh LLM có ít nhất một nhánh `P-C` ở `50.2%` số cặp; `30.0%` số cặp không nhánh LLM nào đổi phán quyết.

**Bổ sung 20:06, đo độ ồn.** Nhánh `audit` của Qwen3.5-9B được chạy hai lần độc lập với cùng prompt. Bảng kết cục cặp (hàng: lần 1, cột: lần 2, thứ tự `C V B R`): `C [25, 56, 9, 5]`, `V [22, 314, 4, 9]`, `B [15, 15, 14, 10]`, `R [7, 44, 4, 11]`.

**Phán đoán (chưa phải kết luận).** Tín hiệu hiện có không phải là "hiểu lỗ hổng ở một số cặp dễ". Nó hoặc là dấu vết bản vá rất nhỏ so với khác biệt giữa các hàm (probe), hoặc là nhiễu (LLM sinh văn bản). Chưa phân biệt được nguyên nhân là **thiếu thông tin trong hàm** hay **mô hình nhỏ chưa đủ năng lực**. Thử nghiệm E2 dưới đây nhằm tách hai nguyên nhân đó.

## 21/11 20:08 — E2: thiết kế phép thử "giám khảo mạnh, mù cặp" (ghi TRƯỚC khi có kết quả)

**Câu hỏi.** `Net` thấp là do **hàm không chứa đủ thông tin** (không mô hình nào làm được) hay do **mô hình 4–9B chưa đủ năng lực** (mô hình mạnh hơn làm được)? Hai nguyên nhân dẫn tới hai phương án khác hẳn nhau, nên phải tách trước khi chọn hướng.

**Cách làm.** Dùng mô hình mạnh nhất đang có (Claude Fable 5.2, qua tác tử con có ngữ cảnh mới) làm giám khảo chấm **từng hàm riêng lẻ**. Không tốn CU.

- Mẫu: 120 cặp đầu tiên theo đúng phép xáo `random.Random(1)` đã dùng cho `manual40`, bỏ cặp có bản dài hơn 12.000 ký tự (18 cặp bị bỏ trước khi đủ 120). Mẫu chứa 34 trong 40 cặp `manual40` (13 local, 11 outside, 10 không phải a→b). Tầng taxonomy: 65 `out_ab`, 9 `local_ab`, 46 `not_a_to_b`.
- Mù cặp: 240 hàm chia 14 lô, ID ngẫu nhiên, hai bản của một cặp không bao giờ chung lô. Giám khảo không được nói đây là PrimeVul hay có cặp, không được dùng web, shell hay file khác.
- Mỗi hàm trả về: `verdict`, xác suất `p`, CWE, dòng nghi nhất, lý do, `needs` (thông tin ngoài hàm nào sẽ giải quyết, hoặc `none`), `recognized` (có nhận ra hàm hay CVE không).
- Ba nhánh: `code` (chỉ mã, 120 cặp); `hint` (60 cặp, đánh dấu `>>` vùng bản vá đụng tới ±1 dòng ở cả hai bản, tức định vị hoàn hảo); `ctx` (60 cặp, kèm ngữ cảnh kho mã mà dự án đã dựng trong `inputs/ctx_test_pairs.jsonl`).
- Thang năng lực: chạy thêm nhánh `code` với mô hình yếu hơn (Haiku) để xem `Net` có tăng theo năng lực không.
- Mã: [`e2_make_batches.py`](e2_make_batches.py), [`e2_score.py`](e2_score.py); khoá giải `e2_key.json`.

**Tiêu chí phán định, đặt trước.**

| Kết quả nhánh `code` của giám khảo mạnh | Diễn giải |
|---|---|
| `Net ≤ +15%` | Giới hạn **thông tin**: ngay cả mô hình mạnh hơn rất nhiều cũng không tách được hai bản khi chỉ nhìn một hàm. Mọi phương án giữ đầu vào một hàm đều bế tắc. |
| `Net ≥ +30%` | Giới hạn **năng lực**: tín hiệu có trong hàm, mô hình nhỏ chưa đọc ra. Hướng đi là chưng cất lập luận từ mô hình mạnh. |
| Ở giữa | Chưa phân định; xem phân tầng và nhánh `hint`. |

Nhánh `hint` là trần của mọi cách "định vị rồi mới phán": nếu định vị hoàn hảo cũng không nâng `Net` rõ rệt thì hướng dùng mô hình dòng để giúp mức hàm không còn đường.

**Hạn chế biết trước.**

1. Giám khảo đã thấy các kho mã nguồn mở này lúc huấn luyện, có thể nhớ cả CVE lẫn bản vá. Vì vậy kết quả là **chặn trên** của năng lực thật; nếu chặn trên đã thấp thì kết luận "giới hạn thông tin" càng chắc. Nếu cao thì phải xem trường `recognized` và kiểm tra dòng nghi nhất có trúng vùng bản vá không.
2. `n = 120` cặp: khoảng tin cậy 95% của `Net` rộng cỡ ±10 điểm.
3. Mẫu loại hàm rất dài (khoảng 13% số cặp).
4. Giám khảo chấm 16–18 hàm một lượt, khác với cách gọi từng hàm của `llm_audit.py`.

## 21/11 20:10 — E2 bắt đầu chạy; E1b: đặc trưng tầm thường

**E2.** Đã giao 14 lô nhánh `code` cho 14 giám khảo Fable 5.2 (đầu ra nằm ở thư mục tạm của phiên, sẽ chép vào `e2_out/` khi xong).

**E1b, làm gì.** Đo xem các đặc trưng đếm đơn giản xếp hạng trong cặp được đến đâu (quy ước: ít hơn thì coi là bản lỗi), trên 564 cặp:

| Đặc trưng | Rank thô | Rank khử độ dài | `Net@med` |
|---|---:|---:|---:|
| số ký tự | 87.0 | 56.1 | +1.8 |
| số token | 84.8 | 55.1 | +2.7 |
| số dòng | 80.2 | 54.8 | +2.0 |
| số phép so sánh | 72.5 | 46.9 | +2.5 |
| số `if (` | 69.1 | 52.2 | +3.2 |

Bản vá sửa trung vị `4` dòng, bằng `5.8%` số dòng của hàm.

**Rút ra.** Quy tắc "bản dài hơn là bản vá" đã xếp đúng `87.0%` số cặp, cao hơn mọi probe (77–83% thô). Sau khi khử độ dài các đặc trưng đếm rơi về mức ngẫu nhiên, còn probe giữ `≈ 78%`, TF-IDF `69.7%`. Vậy probe có mang thông tin vượt phép đếm, cỡ 9 điểm trên túi từ. Nhưng mọi đặc trưng, kể cả probe, đều cho `Net` tuyệt đối rất thấp vì cùng một lý do: khác biệt trong cặp (4 dòng) quá nhỏ so với khác biệt giữa các hàm.

## 21/11 20:20 — E3: VD-S toàn tập test có bị trói vào việc tách cặp không (0 CU)

**Làm gì:** `e3_vds_coupling.py` (chỉ thư viện chuẩn) đọc `fulltest_scores.jsonl` của 9 nhánh trong `results/gd3_1_probe_qwen25_7b/scores/`, tính ngưỡng tại FPR 0,5% / 1% / 5% có trọng số, FNR tại đó, nguồn gốc báo động giả, và phản thực "bỏ 562 bản vá khỏi tập lành". Kết quả đầy đủ: `e3_vds_coupling.out.txt`.

**Vì sao:** tôi nghi rằng VD-S (FNR tại FPR 0,5%) không thể tốt nếu không tách được bản lỗi với bản vá, vì 562 bản vá nằm trong tập lành và ngân sách chỉ có 126 báo động giả.

**Kết quả:**

- Trần lý thuyết của máy dò không tách được cặp: recall <= (126 + 131)/695 = 37,0%, tức VD-S >= 63,0%. Muốn VD-S <= 50% thì cần P-C tại ngưỡng nghiêm ngặt >= 16,0% ngay cả khi bắt hết 131 hàm lỗi lẻ; nếu chỉ bắt được một nửa hàm lỗi lẻ thì cần P-C >= 27,6%.
- Đo thực tế: mọi nhánh hiện có đạt VD-S 97,6–100%, kém rất xa cái trần 63%. Tại ngưỡng 0,5%, bản vá chỉ chiếm 0–12% số báo động giả (bản vá là 2,23% khối lượng hàm lành), và bỏ hẳn bản vá khỏi tập lành thì VD-S gần như không đổi (ví dụ `zero_shot_yesno` 97,7 -> 97,7; `probe_mixed_benign` 97,6 -> 97,3). Recall trên 131 hàm lỗi lẻ cũng chỉ 0–3,1%.

**Nhận định (của tôi):** giả thuyết "VD-S đang bị bản vá chặn" SAI ở mức hiện tại. Thứ đang chặn VD-S là điểm số không tách nổi hàm lỗi khỏi hàm lành BÌNH THƯỜNG ở vùng điểm cao nhất, kể cả hàm lỗi không có cặp. Ràng buộc do bản vá chỉ bắt đầu có hiệu lực khi một phương pháp đã xuống tới VD-S khoảng 63%. Hệ quả: chỉ tiêu cặp (Net) và chỉ tiêu toàn tập (VD-S) là hai bế tắc riêng, giải được cái này chưa chắc giải được cái kia. Lưu ý độ thô: mỗi hàm lành lấy mẫu nặng 12,327 nên ở FPR 0,5% chỉ có 9–10 hàm lành quyết định ngưỡng.

## 21/11 20:21 — DỪNG GIỮA CHỪNG: hết hạn mức sử dụng

Lượt làm việc bị cắt vì chạm hạn mức dùng của tài khoản, không phải vì xong việc. Trạng thái để làm tiếp:

- Đã xong và đã ghi: E1, E1b, E3 (đều 0 CU). Chưa tiêu CU Colab nào.
- E2 nhánh `code`: 14 giám khảo Fable phóng lúc 20:10, tới 20:19 CHƯA có file kết quả nào trong `<scratchpad>\e2\out\`. Nếu các tác tử bị cắt theo hạn mức thì phải phóng lại (đề còn nguyên trong `<scratchpad>\e2\batches\`, khoá ở `e2_key.json`; nếu scratchpad bị dọn thì sinh lại bằng `e2_make_batches.py`, cùng seed sẽ ra cùng đề).
- E2 nhánh `hint` (7 lô) và `ctx` (11 lô), và nhánh `code` với mô hình nhỏ: CHƯA phóng (lần phóng `hint` bị từ chối vì trần 20 tác tử song song).
- Sáu nhánh khảo sát (lit_1..lit_4, repo_1, repo_2): chưa nhánh nào ghi file.
- Chưa làm: chấm E2 (`e2_score.py`), đối chiếu tài liệu, xác định bế tắc cuối cùng, viết kết luận và phương án.
- CHƯA có kết luận "đột phá được hay không". Những gì có tới giờ chỉ là bằng chứng một phần (E1, E1b, E3).

## 21/11 20:23 — Làm tiếp sau gián đoạn

- Hạn mức dùng đã mở lại. Ba nhánh nền bị ngắt giữa chừng (tổng hợp repo exp1–4/exp6, kiểm kê file điểm, nhánh tài liệu "bài toán mức hàm có đặt đúng không") đã được gọi chạy tiếp từ chỗ dừng, không phóng bản mới.
- 14 giám khảo nhánh `code` vẫn đang chạy, chưa có file kết quả.
- Trong lúc chờ: đọc lại `PLAN_V3_BREAKTHROUGH.md`, `TONG_KET_24-25_10.md`, `results/joint_rescore_summary.md`, `results/counterfactual_synth1.json`, `results/patch_taxonomy/manual_labels_test40.json` để phần tổng hợp không bỏ sót thứ dự án đã thử.

**Ghi nhận từ các ghi chú cũ (đọc lại, không phải kết quả mới):**

- Danh sách hướng đã thử ở mức hàm và kết cục: encoder mức dòng làm máy dò hàm (ngang ngẫu nhiên sau khử độ dài; full-test ROC 0,23–0,31, tức ngược chiều vì bám độ dài); `balance_length`, contrastive, guard tổng hợp (`synth1`: pair acc 59,6 raw / 57,8 debiased, điểm phản thực "xoá dòng rồi đo độ tụt" 44,6–60,3); LLM 9B hỏi đáp với prompt plain / audit / hint / rand / ctx / ctxfake (Net +3,4 đến +8,5 ở mọi biến thể, kể cả lọc ngưỡng 85% và lọc "sink nằm trong hint"); OpenVul 4B; probe Tầng 1; LoRA mới qua phép thử kỹ thuật.
- `manual40` do Claude gán ngày 25/10, MỘT lượt, CÓ nhìn diff, không có người gán thứ hai. Nhãn "local" ở đó nghĩa là "biết bản vá rồi thì lý do cần vá nằm trong thân hàm", KHÔNG có nghĩa là người đọc mù tìm ra được chỗ đó. Tỉ lệ 15/40 vì vậy là cận trên lạc quan của phần "quyết định được tại chỗ".

## 21/11 20:24 — Khung lập luận về giới hạn thông tin (suy luận của tôi, chờ E2 kiểm)

Ghi lại để sau này đối chiếu với số đo, chưa phải kết luận.

1. Gọi `x` là thân hàm, `c` là mọi thứ ngoài hàm (nơi gọi, hợp đồng của hàm được gọi, bất biến của cấu trúc). Nhãn "có lỗ hổng" phụ thuộc cả `x` lẫn `c`. Máy dò chỉ thấy `x` thì điểm tốt nhất có thể là `P(lỗi | x)`, trung bình trên mọi `c` tương thích với `x`.
2. Với một cặp (bản lỗi `v`, bản vá `f`): `v` thiếu một điều kiện mà `f` có. Nếu điều kiện đó có cần hay không là do `c` quyết định, thì `P(lỗi | v)` chỉ nhỉnh hơn `P(lỗi | f)` một chút. Hệ quả: xếp hạng trong cặp vẫn đúng (bản ít phòng vệ hơn có điểm cao hơn), nhưng hai điểm nằm cùng phía của mọi ngưỡng tuyệt đối. Đây đúng là hình dạng E1 đo được ở các probe: đúng chiều 91–100%, đổi phán quyết chỉ 6–12% số cặp.
3. Một hàm dài có nhiều thao tác "trông nguy hiểm mà không có phòng vệ tại chỗ". Bản vá chỉ đóng MỘT chỗ. Người đọc đa nghi sẽ báo cả hai bản (P-V), người đọc cả tin sẽ bỏ qua cả hai (P-B). P-C chỉ xuất hiện khi chỗ bị vá là chỗ đáng ngờ duy nhất hoặc rõ rệt nhất. Bản vá chạm trung vị 4 dòng, tức 5,8% số dòng của hàm.
4. Dự đoán kiểm được bằng E2: (a) giám khảo mạnh sẽ có P-V + P-B cao và Net thấp ở nhánh `code`; (b) trường `needs` sẽ khác "none" ở đa số hàm; (c) nếu đánh dấu vùng cần nhìn (nhánh `hint`) mà Net tăng mạnh thì nút thắt là ĐỊNH VỊ, còn nếu không tăng thì nút thắt là THIẾU NGỮ CẢNH. Nếu (a) sai, tức giám khảo mạnh đạt Net cao, thì lập luận này sai và hướng chưng cất từ mô hình mạnh mở ra.

## 21/11 20:26 — E4: luật tầm thường trên toàn bộ 25.911 hàm test, tính chính xác (0 CU)

**Làm gì:** `e4_fulltest_trivial.py` đọc thẳng `data/primevul/primevul_test.jsonl` (đủ 25.911 hàm, không lấy mẫu nên không dính độ thô của manifest) và `primevul_train.jsonl` (để tính tỉ lệ lỗi theo dự án). Mỗi luật là MỘT con số tính từ văn bản hàm, không train gì. Kết quả: `e4_fulltest_trivial.out.txt`.

**Vì sao:** E3 cho thấy VD-S không bị bản vá chặn, vậy cần biết các mô hình đang đứng ở đâu so với mức "không hiểu gì".

| luật / mô hình | ROC-AUC | AUPRC | VD-S | recall@5% FPR | F1 tốt nhất (ngưỡng tiên tri) |
|---|---:|---:|---:|---:|---:|
| log(số ký tự) | 0,8121 | 0,1284 | 94,10% | 31,65% | 20,96 |
| log(số dòng) | 0,8119 | 0,1284 | 93,96% | 31,22% | 20,60 |
| log(số lời gọi hàm) | 0,8143 | 0,1236 | 94,68% | 32,09% | 21,04 |
| log(số nhánh if/for/while/case) | 0,7904 | 0,1104 | 94,53% | 27,91% | 18,94 |
| log(số API "nguy hiểm": memcpy, malloc, free...) | 0,6112 | 0,0560 | 95,68% | 15,40% | 12,94 |
| mật độ API nguy hiểm trên ký tự | 0,5978 | 0,0336 | 99,42% | 6,76% | 10,90 |
| tỉ lệ lỗi của dự án trong train | 0,6386 | 0,0424 | 99,28% | 6,04% | 9,04 |
| ModernBERT `pv1` (train trên PrimeVul) | 0,7848 | 0,0845 | 97,12% | 19,86% | 14,23 |

Ngẫu nhiên: ROC 0,5, AUPRC 0,0268. Trung vị số ký tự: hàm lỗi 2.398, hàm lành 471. ROC của độ dài tính TRONG cùng dự án vẫn là 0,7719, nên đây không phải hiệu ứng "dự án nào hay có lỗi".

**Đọc kết quả:**

1. Luật "hàm càng dài càng nghi" thắng ModernBERT đã train trên chính PrimeVul ở MỌI chỉ tiêu toàn tập (ROC 0,81 so với 0,78; AUPRC 0,128 so với 0,085; VD-S 94,1% so với 97,1%). Đối chiếu Plan v3 mục 4.2: probe tốt nhất (`probe_mixed_benign`) ROC 0,7811, AUPRC 0,0857 cũng thua độ dài. Tức là ở chỉ tiêu toàn tập, chưa mô hình nào của dự án vượt được một con số đếm ký tự.
2. F1 tốt nhất của luật độ dài là 21,0. Theo trí nhớ của tôi, bài PrimeVul gốc báo F1 khoảng 18–21 và VD-S khoảng 89–91% cho các mô hình code fine-tune (CẦN nhánh tài liệu L1 xác minh số này, tôi chưa kiểm). Nếu đúng thì F1 công bố nằm ngang mức của luật độ dài; riêng VD-S công bố (recall khoảng 10% ở FPR 0,5%) thì nhỉnh hơn luật độ dài (5,9%).
3. Độ dài là một tiên nghiệm hợp lệ (nhiều mã hơn thì nhiều chỗ sai hơn), nhưng không phải là "phát hiện lỗ hổng": nó không nói gì về bản lỗi so với bản vá (E1: `length_only` Net +1,4%).

**Nhận định (của tôi):** bài toán mức hàm trên PrimeVul hiện có HAI cái trần khác bản chất. Chỉ tiêu toàn tập: mô hình chưa vượt nổi tiên nghiệm độ dài. Chỉ tiêu cặp: mô hình không tách nổi hai bản gần giống nhau. "Debiased ROC" 0,45–0,59 của dự án nói đúng điều thứ nhất bằng một con số khác.

## 20:28 — E4b: sau khi khử độ dài, mô hình còn đọc được gì trên toàn tập test? (0 CU)

Việc làm: chia 25.911 hàm test thành 20 tầng theo phân vị độ dài của hàm lỗi, tính ROC trong từng tầng rồi lấy trung bình có trọng số. File: `e4b_length_stratified.out.txt`.

| điểm | ROC trong tầng độ dài |
|---|---:|
| ModernBERT `pv1` (train trên PrimeVul) | 0,6845 |
| số lời gọi hàm | 0,6038 |
| số lời gọi / ký tự | 0,5736 |
| số thao tác nguy hiểm | 0,5552 |
| số ký tự (độ dài còn sót trong tầng) | 0,5513 |

Đọc: encoder CÓ mang tín hiệu ngoài độ dài trên toàn tập (khoảng 0,68), cao hơn mọi luật đếm. Dòng "Debiased ROC ≈ 0,50" cho ModernBERT trong Plan v3 vì vậy không khớp phép đo này; dòng đó là suy luận, chưa phải số đo. Hạn chế: tầng thấp nhất chứa 9.130 hàm lành nên độ dài còn sót 0,55; cần chia mịn hơn mới sạch.

## 20:30 — E2b: thiết kế, GHI TRƯỚC KHI CHẤM (0 CU)

Câu hỏi: một người đọc mạnh có tách được hàm lỗi KHÔNG ghép cặp khỏi hàm lành bình thường tốt hơn luật độ dài không?

- Mẫu lấy từ `inputs/fulltest_rest.jsonl` (hàm không thuộc cặp test nào), hạt giống 20261122: `U` = 60 hàm lỗi lẻ; `Bn` = 60 hàm lành lấy ngẫu nhiên; `Bm` = 60 hàm lành khớp độ dài từng đôi với `U`. Tổng 180 hàm, 10 lô `full_B01..B10`. Script: `e2b_make_batches.py`, khoá: `e2b_key.json`, chấm: `e2b_score.py`.
- Mốc trên CÙNG mẫu (đã chạy trước khi có giám khảo): ROC `U`-vs-`Bm` của độ dài 0,498; ModernBERT `pv1` 0,635 [0,536; 0,732]; `probe_mixed_benign` 0,644; `zero_shot_yesno` 0,552.
- Cách đọc ghi trước: giám khảo phải vượt rõ 0,64 trên `U`-vs-`Bm` thì mới nói được là nó đọc ra nhiều hơn mô hình nhỏ; nếu quanh 0,64 thì trên hàm ngoài cặp không có gì để chưng cất.

## 20:33 — Hết hạn mức sử dụng lần hai, một phần tác tử bị ngắt

- Bị ngắt vì HTTP 429 (hạn mức 5 giờ, mở lại 01:20): giám khảo `code` lô B03, B11, B13, B14; ba nhánh khảo sát L1, L2, R1. Công việc của chúng được lưu, có thể gọi tiếp sau 01:20.
- Đã xong: giám khảo `code` B02, B07, B12 (51/240 hàm); `full` B01, B02 (36/180 hàm); khảo sát L3, L4, R2.
- Chưa phóng: `hint` B03–B07, `full` B03–B10. Bỏ hẳn nhánh `ctx` và nhánh Haiku để tiết kiệm.
- Kết quả giám khảo được chép vào `research_2026-11/e2_out/` (bản gốc ở thư mục tạm).
- Các file khảo sát `lit_1`…`lit_4`, `repo_1`, `repo_2` đã có trên đĩa (L1, L2, R1 có thể dang dở). Tất cả là báo cáo của tác tử, CHƯA được tôi kiểm chứng.

## 20:39 — E2/E2b: kết quả TẠM trên phần đã về. Dự đoán "giới hạn thông tin" của tôi bị bác, nhưng có nhiễu ghi nhớ

Hai bản của một cặp nằm ở hai lô khác nhau nên mới 3/14 lô thì chỉ có 2 cặp đủ đôi. Tôi dùng đẳng thức `Net = P-C − P-R = tỉ lệ báo lỗi ở bản lỗi − tỉ lệ báo lỗi ở bản vá` để ước lượng sớm (script `e2_partial.py`).

Nhánh `code` (giám khảo Fable 5.2, mù cặp, chỉ thấy thân hàm), 51 hàm:

| | bản lỗi | bản vá |
|---|---:|---:|
| số hàm | 22 | 29 |
| bị báo lỗi | 21 (95,5%) | 5 (17,2%) |
| `p` trung bình | 79 | 26 |

- `Net` ước lượng +78,2 [+59,9; +93,1]; ROC của `p` giữa bản lỗi và bản vá 0,883.
- Theo tiêu chí ghi lúc 20:08 (`Net ≥ +30%` → giới hạn năng lực), kết quả rơi về phía "năng lực", ngược với dự đoán (a) của tôi lúc 20:24 (giám khảo mạnh sẽ có `P-V + P-B` cao, `Net` thấp). Dự đoán (b) thì đúng: giám khảo ghi `needs ≠ none` ở 70,6% số hàm, nhưng vẫn ra phán quyết đúng.
- NHIỄU LỚN: giám khảo tự khai "nhận ra CVE" ở 43/51 hàm, "nhận ra dự án" ở 8/51, không hàm nào "không nhận ra". Có lời giải thích đọc như nhớ bản vá (ví dụ "loopback uses qemu_receive_packet, avoiding reentrant receive"). PrimeVul gồm CVE công khai từ trước 2024, nằm trong dữ liệu huấn luyện của giám khảo. Con số +78 vì vậy là trần có lẫn ghi nhớ, chưa chứng minh được "đọc mã là đủ".
- So với tài liệu (theo báo cáo L4, chưa kiểm): mô hình mạnh nhất có truy cập kho mã đạt `P-C` 42% trên 200 cặp PrimeVul. Mức ở đây cao gấp đôi mà không có kho mã, càng gợi ý ghi nhớ hoặc khác biệt giao thức.

Nhánh `full` (hàm ngoài cặp), 36/180 hàm:

| nhóm | n | bị báo lỗi | `p` trung bình | tự khai nhớ CVE |
|---|---:|---:|---:|---:|
| hàm lỗi lẻ `U` | 12 | 91,7% | 74,4 | 100% |
| lành ngẫu nhiên `Bn` | 13 | 0% | 7,0 | 0% |
| lành khớp độ dài `Bm` | 11 | 36,4% | 39,2 | 9,1% |

- ROC `U`-vs-`Bm` 0,803 [0,591; 0,977] (mốc mô hình nhỏ 0,64, độ dài 0,50); `U`-vs-`Bn` 1,000.
- Cùng nhiễu: giám khảo "nhớ CVE" ở 100% hàm lỗi và gần 0% hàm lành. Không tách được "đọc ra lỗi" khỏi "nhận ra hàm nổi tiếng".

Việc cần để gỡ nhiễu (E5, thiết kế ở mục sau): lặp lại đúng giao thức trên các cặp vá lỗi SAU mốc kiến thức của giám khảo (tháng 6/2026), nơi nó không thể nhớ bản vá.

## 20:49 — E2 nhánh `code` đủ 14/14 lô: kết quả chính thức

Giám khảo Fable 5.2, mù cặp, chỉ thấy thân hàm, 120 cặp test PrimeVul (240 hàm). File: `e2_out/code_fable_B*.jsonl`, bảng đầy đủ: `e2_score.out.txt`.

| | P-C | P-V | P-B | P-R | Net | rank theo `p` |
|---|---:|---:|---:|---:|---:|---:|
| giám khảo (phán quyết) | 68,3 | 18,3 | 11,7 | 1,7 | **+66,7 [+57,5; +75,8]** | 88,3 [82,5; 93,8] |
| probe Qwen2.5-7B (cùng cặp) | 10,0 | 52,5 | 36,7 | 0,8 | +9,2 [+4,2; +15,0] | 77,5 |
| Qwen3.5-9B prompt `plain` (cùng cặp) | 10,8 | 71,7 | 13,3 | 4,2 | +6,7 [0,0; +13,3] | 57,1 |

- Theo tiêu chí ghi lúc 20:08: `Net ≥ +30%` → phía "giới hạn năng lực". Dự đoán (a) của tôi sai.
- Định vị: trong 104 bản lỗi bị báo, dòng nghi nhất nằm trong vùng bản vá ±2 dòng ở 73,1%; `P-C` "đúng lý do" ≈ 53,3% số cặp.
- Theo kiểu bản vá: `add_only` +57,1; `modify` +73,2. Theo nhãn tay `manual40`: local +92,3 (n = 13), outside +72,7 (n = 11). Giám khảo vẫn phân biệt được cả những cặp mà tôi từng xếp là "cần thông tin ngoài hàm".
- NHIỄU GHI NHỚ, số liệu: giám khảo tự khai "nhận ra CVE" ở 99/120 cặp, ở đó Net +74,7 [+65,7; +82,8]; ở 21 cặp chỉ "nhận ra dự án", Net còn +28,6 [0,0; +57,1]. Tự khai không phải thước đo sạch (phát hiện ra lỗi cũng làm nó khai "CVE"), nhưng chênh lệch này đủ để KHÔNG được kết luận "đọc mã là đủ" từ E2.
- So với tài liệu (L1, chưa kiểm): mô hình mạnh nhất có truy cập kho mã, `P-C` 42,0 / Net +39,5 trên 200 cặp, và chính bài đó thừa nhận nhiễm dữ liệu. Mức 68,3 ở đây không có kho mã.

Quyết định: dừng các lô còn lại của nhánh `hint` (mới 2/7) và `full` (mới 2/10), vì cùng dính nhiễu ghi nhớ; dồn hạn mức cho phép đối chứng E5.

## 20:50 — E5: thiết kế, GHI TRƯỚC KHI CHẤM (0 CU)

Câu hỏi: giám khảo ĐỌC ra lỗi từ thân hàm, hay NHỚ bản vá của CVE cũ?

Cách thử: lặp lại y nguyên giao thức E2 (cùng lời nhắc, mù cặp, hai bản của một cặp ở hai lô khác nhau) trên cặp hàm của nhân Linux, chia theo ngày quanh mốc kiến thức của giám khảo (tháng 6/2026):

- `post`: 45 cặp, commit sửa có ngày tác giả 07/08/2026 – 31/10/2026 (bản sửa vào mainline 7.3 / 7.4). Giám khảo không thể đã thấy bản vá hay thông báo CVE.
- `pre`: 45 cặp, commit sửa 24/12/2024 – 28/04/2025 (mainline 6.13 – 6.15). Cùng nguồn, cùng quy trình, nằm trong dữ liệu huấn luyện.
- Nguồn: danh sách CVE chính thức của nhân Linux (`vulns.git` trên kernel.org) cho commit sửa; nội dung file trước và sau commit lấy từ kho `torvalds/linux` qua `gh api` (chỉ đọc kho công khai).
- Luật chọn giống PrimeVul: commit sửa đúng một file `.c`, mọi dòng đổi nằm trong đúng một hàm; hàm 400–12.000 ký tự; bỏ commit chỉ đổi chú thích. Lấy theo thứ tự xáo trộn hạt giống 20261121, không chọn tay.
- Script: `e5_collect.py` → `e5_pairs.jsonl`; `e5_make_batches.py` → đề + `e5_key.json`; `e5_score.py`.

Cách đọc, ghi trước:

1. `Net(post) ≥ +30%`: người đọc mạnh quyết định được từ thân hàm cả khi chưa từng thấy bản vá → bế tắc của mô hình nhỏ là NĂNG LỰC, hướng chưng cất từ thầy mạnh mù nhãn có cơ sở.
2. `Net(post) ≤ +15%` trong khi `Net(pre)` cao: con số E2 là ghi nhớ; chưa ai (kể cả mô hình mạnh nhất) cho thấy quyết định được từ một hàm → giả thuyết giới hạn thông tin đứng vững.
3. Ở giữa: chưa phân định.
4. `Net(pre) − Net(post)` là cỡ của hiệu ứng ghi nhớ trong cùng một nguồn.

Hạn chế biết trước: (i) CVE nhân Linux từ 2024 được cấp cho gần như mọi bản sửa lỗi, nên khác phân bố PrimeVul và có thể khó hơn; nhóm `pre` cùng nguồn là để tách yếu tố này. (ii) n = 45 mỗi nhóm, khoảng tin cậy của Net cỡ ±15 điểm. (iii) Bản lỗi của nhóm `post` đã tồn tại trước mốc (như mã bình thường), chỉ bản vá là mới. (iv) Chỉ một dự án.

## 20:53 — E5: dữ liệu, kiểm tra trước khi chấm (0 CU)

- Nguồn: danh sách CVE công khai của nhân Linux (`git.kernel.org/.../security/vulns.git`, clone về scratchpad) + nội dung commit/file của kho công khai `torvalds/linux`, đọc qua `gh api` (chỉ đọc). Script: `e5_collect.py`.
- Luật chọn như PrimeVul: commit sửa đúng một file `.c`, mọi dòng thay đổi nằm trong đúng một hàm; bỏ thay đổi chỉ-comment; hàm dài 400–12.000 ký tự.
- Trạng thái ứng viên đã xét: đạt 90, đạt nhưng thừa 4, không nằm trong một hàm 44, sai ngày 41, sai độ dài 9.
- `pre` (TRƯỚC mốc): 45 cặp, ngày tác giả 2024-12-24 .. 2025-04-28, bản sửa vào 6.13–6.15; kiểu vá: modify 28 / add_only 16 / del_only 1; trung vị 1.167 ký tự; bản vá dài hơn ở 37 cặp.
- `post` (SAU mốc): 45 cặp, ngày tác giả 2026-08-07 .. 2026-10-31 (ngày commit 2026-08-15 .. 2026-11-05), bản sửa vào 7.3/7.4; kiểu vá: modify 30 / add_only 13 / del_only 2; trung vị 1.641 ký tự; bản vá dài hơn ở 39 cặp.
- Đã xem tay hai diff, đúng (ví dụ CVE-2025-37766: `if (!speed)` → `if (!speed || speed > UINT_MAX/8)`).
- Đề: `e5_make_batches.py` → 180 hàm, 10 lô (17–19 hàm/lô, ~1.460 dòng), hai bản của một cặp luôn ở hai lô khác nhau, pre/post trộn lẫn. Khoá: `e5_key.json`.
- Giám khảo: Fable 5.2, mỗi lô một phiên mới, lời đề y nguyên E2 (chỉ đổi tên lô). Chỗ lệch đã biết: lời đề nói "các dự án khác nhau" trong khi cả 180 hàm đều của nhân Linux; giữ nguyên để so được với E2.

## 20:57 — E5: KẾT QUẢ. Năng lực "đọc ra lỗi" của giám khảo ở E2 chủ yếu là trí nhớ

10/10 lô về đủ, 180/180 hàm có phán quyết, không lô nào phải chạy lại. Bản sao kết quả: `e5_out/`; bảng đầy đủ: `e5_score.out.txt` (script `e5_score.py`).

| nhóm | P-C | P-V | P-B | P-R | Net [KTC 95%] | xếp hạng theo `p` | báo lỗi: bản lỗi / bản vá |
|---|---:|---:|---:|---:|---:|---:|---:|
| `pre` (bản vá 12/2024–04/2025, giám khảo có thể đã thấy) | 75,6 | 4,4 | 20,0 | 0,0 | **+75,6 [+62,2; +86,7]** | 84,4 [74,4; 93,3] | 80,0% / 4,4% |
| `post` (bản vá 08–10/2026, sau mốc kiến thức 06/2026) | 8,9 | 0,0 | 88,9 | 2,2 | **+6,7 [−2,2; +15,6]** | 55,6 [41,1; 68,9] | 8,9% / 2,2% |

- **Net(pre) − Net(post) = +68,9 [+53,3; +84,4]**; chênh xếp hạng +28,9 [+12,2; +46,7].
- Theo luật đã ghi trước lúc chấm (mục 20:50): `Net(post) ≤ +15` trong khi `Net(pre)` cao → **kết quả E2 (+66,7 trên PrimeVul) là trí nhớ; chưa ai chứng minh được rằng quyết định mức hàm làm được từ riêng thân hàm.** Giả thuyết giới hạn thông tin không bị bác.
- Phân bố `p`: `pre` bản lỗi trung vị 72, bản vá 12; `post` bản lỗi trung vị 17, bản vá 15. Tức là không phải do ngưỡng dè dặt: điểm liên tục cũng gần như không tách.
- Giám khảo KHÔNG dùng mẹo độ dài: luật "bản ngắn hơn là bản lỗi" xếp hạng đúng 87,8% ở `post`, giám khảo chỉ 55,6%.
- Tự khai nhận ra: `pre` khai "cve" ở 48/90 hàm; `post` khai "cve" ở 3/90 (cả ba đều cho `p` thấp, không phải nhận ra thật). Trong `pre`, cặp có ít nhất một bản khai "cve" (n=33): Net +90,9; cặp không bản nào khai "cve" (n=12): Net +33,3. Tức là trí nhớ có cả phần không tự nhận biết được.
- Định vị ở `pre`: 86,1% bản lỗi bị báo có dòng nghi ngờ nằm trong vùng vá ±2; "đúng lý do" 64,4% số cặp.
- `post` không phải bằng 0: 4/45 bản lỗi bị báo, và đọc tay thì cả bốn lý do đều trùng tên bản vá (rò bộ nhớ ở đường lỗi của `gpiod_set_array_value_complex` và `amdgpu_gem_userptr_ioctl`, không huỷ đăng ký LED ở `asus_wmi_led_exit`, không kiểm giá trị trả về ở `gic_acpi_parse_iaffid`). Chỉ số định vị ±2 dòng (25%) là quá chặt cho các bản vá kiểu "thêm lệnh giải phóng ở chỗ khác". Báo nhầm trên bản vá: 1/45. Tức là người đọc mạnh bắt được khoảng 9% lỗi chưa từng thấy, với độ chính xác cao; phần còn lại nó cho là an toàn.
- `needs = none` chỉ ở 44–53% số hàm; ở phần còn lại giám khảo nêu đích danh thứ nằm ngoài hàm (ngữ nghĩa của hàm được gọi, bên gọi có giữ khoá/tham chiếu không, vòng đời đối tượng).

Giới hạn của E5 (phải đọc kèm):
1. Một giám khảo, một lần chạy, n = 45 cặp mỗi nhóm.
2. Chỉ nhân Linux. Từ 2024 nhân Linux cấp CVE cho gần như mọi bản sửa lỗi, nên phân bố lỗi khác PrimeVul (nhiều lỗi vòng đời, khoá, rò tài nguyên; ít tràn bộ đệm kinh điển). Con số +6,7 là cho phân bố này, không tự động chuyển sang PrimeVul. Điều chuyển được là **độ chênh trong cùng một nguồn**: cùng luật chọn, cùng dự án, khác nhau ở chỗ bản vá có nằm trong dữ liệu huấn luyện của giám khảo hay không.
3. Bất đối xứng còn lại: bản lỗi của `post` vốn là mã mainline trước mốc, giám khảo có thể đã thấy nó như mã bình thường ("quen nên cho là an toàn"). Chưa tách được yếu tố này (xem mục kế).
4. Hệ quả cho tài liệu: mọi kết quả LLM mạnh trên cặp PrimeVul (CVE trước 2024) đều dính nhiễu này. Ví dụ SBVul (arXiv 2611.06135, đã mở bài gốc kiểm): Opus 5.5 P-C 42% trên 200 cặp, bài tự ghi "most CVEs date from 2021 and 2022, before the training cut-off of all models", và Opus hầu như không dùng công cụ đọc kho (2,3 lần gọi mỗi hàm) — khớp với cách đọc "nhớ" hơn là "tra".

## 20:59 — Phụ lục E5: không tách được yếu tố "mã quen nên cho là an toàn"

Thử tách 45 cặp `post` theo phiên bản đưa lỗi vào (lấy từ JSON của CVE): chỉ 2/45 lỗi được đưa vào từ 7.2 trở đi (tức sau mốc kiến thức); 43 lỗi còn lại nằm trong mainline từ trước mốc (có lỗi từ 2.6.12). Hai cặp là quá ít để nói gì. Giới hạn số 3 của E5 giữ nguyên.

## 21:00 — E6: thiết kế, GHI TRƯỚC KHI CHẤM (0 CU)

Câu hỏi: E5 cho thấy người đọc mạnh không tách được bản lỗi / bản vá chưa từng thấy khi chỉ có thân hàm. Có hai cách giải thích: (a) thiếu thông tin ngoài hàm; (b) nhãn "bản trước khi vá" tự nó không đọc ra được, có thêm mã cũng vậy. E6 thử phần rẻ nhất của (a).

- Mẫu: đúng 45 cặp `post` của E5 (90 hàm), ID mới, đề mới, phiên giám khảo mới.
- Thêm vào sau mỗi hàm: mã lấy từ CÙNG phiên bản file (script `e6_make_batches.py`), tối đa 300 dòng, ưu tiên hàm được hàm đích gọi (≤ 80 dòng mỗi hàm), khối định nghĩa struct/macro/biến toàn cục có tên xuất hiện trong hàm đích (≤ 40 dòng), rồi hàm gọi hàm đích (≤ 60 dòng). Thực tế: trung vị 102 dòng ngữ cảnh mỗi hàm (3–281); tổng 259 hàm được gọi, 88 khối định nghĩa, 82 hàm gọi. Commit chỉ đổi một hàm nên ngữ cảnh của hai bản như nhau, không làm lộ bản nào là bản vá.
- 10 lô (8–10 hàm, ~1.850 dòng), hai bản của một cặp ở hai lô khác nhau. Khoá: `e6_key.json`.
- Lời đề: như E5, thêm một đoạn nói rõ khối CONTEXT là mã cùng file, chỉ để tham khảo, không phán quyết trên nó.
- So sánh: theo cặp, trên cùng 45 cặp, `Net(E6) − Net(E5 post)` với bootstrap theo cặp.

Luật đọc (ghi trước):
1. `Net(E6) − Net(E5) ≥ +20` → thông tin ngoài hàm là nút thắt ngay cả với người đọc mạnh, và ngữ cảnh cùng file đã đủ gỡ một phần lớn → hướng "mức hàm + ngữ cảnh" có trần cao hơn hẳn "chỉ thân hàm".
2. `≤ +10` → ngữ cảnh cùng file không gỡ được. Không kết luận được gì về ngữ cảnh toàn kho; nhưng phương án "thêm vài hàm lân cận vào đầu vào" mất chỗ dựa.
3. Ở giữa → chưa phân định.

Giới hạn biết trước: ngữ cảnh chỉ trong một file và cắt theo ngân sách; lỗi nhân Linux thường cần mã ở file khác. Kết quả âm vì vậy yếu hơn kết quả dương.

## 21:13 — E6: KẾT QUẢ. Khoảng 100 dòng mã cùng file kéo Net từ +6,7 lên +37,8 trên cùng 45 cặp (0 CU)

Đủ 90/90 phán quyết (10 lô, mỗi lô một phiên giám khảo mới). Chấm: `e6_compare.py`, đầu ra đầy đủ ở `e6_compare.out.txt`, phán quyết gốc ở `e6_out/`.

| Trên cùng 45 cặp `post` | P-C | P-V | P-B | P-R | Net | Xếp hạng theo p | Báo lỗi bản lỗi / bản vá |
|---|---|---|---|---|---|---|---|
| E5: chỉ thân hàm | 8,9 | 0,0 | 88,9 | 2,2 | +6,7 | 55,6 | 8,9% / 2,2% |
| E6: thân hàm + ngữ cảnh cùng file | 37,8 | 0,0 | 62,2 | 0,0 | **+37,8** | 73,3 | 37,8% / 0,0% |

- `Net(E6) − Net(E5) = +31,1 [+17,8; +46,7]` (bootstrap theo cặp, B = 4000). Xếp hạng: +17,8 [+1,1; +34,4].
- Theo luật đã ghi trước (≥ +20): **ngữ cảnh cùng file gỡ được phần lớn**. Lưu ý: cận dưới khoảng tin cậy là +17,8, thấp hơn ngưỡng +20; điểm ước lượng qua ngưỡng, khoảng tin cậy thì chưa nằm trọn trên ngưỡng.
- Chuyển trạng thái E5 → E6: PB→PB 28, PB→PC 12, PC→PC 4, PR→PC 1. Không cặp nào xấu đi. Không bản vá nào bị báo lỗi (0/45), tức giám khảo không báo bừa khi được cho thêm mã.
- p trung bình: bản lỗi 20,3 → 31,8; bản vá 15,6 → 15,3. Ngữ cảnh chỉ đẩy điểm của bản lỗi lên, không đẩy bản vá.
- `needs=none` gần như không đổi (44,4% → 41,1%): giám khảo vẫn khai là còn thiếu thông tin ở hơn nửa số hàm.

Đọc tay 17 bản lỗi bị báo, so lý do của giám khảo với tên bản vá: phần lớn khớp (SMB2_read không kiểm vùng dữ liệu; nvme ANA log tràn dưới; dm-crypt lmk với AEAD; gud tên TV mode thiếu NUL; pegasus rx_skb; nvmet_pr_preempt dùng sau khi giải phóng; eisa lặp vô hạn; asymmetric keys thiếu ID; gic không kiểm giá trị trả về; amdgpu rò GEM; asus LED; gpiolib rò bộ nhớ; sun4i-gpadc dọn dẹp khi lỗi; vhost-scsi trang chưa xoá trắng). Hai ca lý do nêu ra KHÔNG rõ là cùng lý do với bản vá: `alloc_requests` (giám khảo nói con trỏ treo sau khi cấp phát hỏng; bản vá nói "remove bogus context initialization") và một phần `qce_aead_ccm_prepare_buf_assoclen`. Tôi chưa mở diff từng ca để đối chiếu dòng, nên **không** nêu tỉ lệ "đúng lý do" bằng số; ước lượng thô là 15/17.

Cách đọc:
1. Cùng một người đọc, cùng 45 cặp chưa từng thấy, khác nhau duy nhất ở ~100 dòng mã cùng file: tỉ lệ bắt đúng tăng từ 4/45 lên 17/45, báo nhầm bản vá từ 1/45 xuống 0/45. Vậy ở E5 thứ thiếu là **thông tin**, không phải năng lực đọc.
2. Vẫn còn 28/45 cặp không tách được dù có ngữ cảnh cùng file. Phần này hoặc cần mã ở file khác, hoặc tự nó không đọc ra được. E6 không phân biệt hai khả năng đó.
3. Ghép với E5: "chỉ thân hàm" có trần thấp ngay cả với người đọc mạnh nhất hiện có (Net ≈ +7 khi không nhớ được bản vá). Mọi mô hình nhỏ huấn luyện để chỉ đọc thân hàm đều nằm dưới trần đó trừ khi nó học thuộc.

Giới hạn: một giám khảo, một lần chạy, n = 45, chỉ nhân Linux, ngữ cảnh chỉ một file. E5 và E6 chạy ở hai phiên khác nhau với hai đề khác nhau (đề E6 dài hơn), nên một phần chênh có thể do dao động giữa lần chạy; chưa đo dao động này (chưa chạy lại E5 lần hai).

## 21:25 — E7 (đối chứng ngoài nhân Linux): MỚI THU XONG DỮ LIỆU, CHƯA CHẤM. Dừng vì hết hạn mức sử dụng (0 CU)

Mục đích: E5/E6 chỉ trên nhân Linux (nơi gần như mọi bản sửa đều được cấp CVE). E7 lặp lại trên CVE C/C++ ngoài nhân Linux để xem kết luận có riêng cho nhân Linux không.

Đã làm (script `e7_collect.py`, ba bước `nvd` → `lang` → `gh`):
- NVD API công khai: 55.601 CVE công bố 2026-08-10..2026-11-21 (`post`) và 15.572 CVE công bố 2024-12-15..2025-04-10 (`pre`). Giữ CVE có đúng một commit GitHub, bỏ kho nhân Linux: 6.446 (`post`) và 609 (`pre`).
- Ngôn ngữ chính của 2.461 kho (GitHub GraphQL): kho C/C++ cho 1.256 ứng viên `post`, 71 ứng viên `pre`.
- Lọc như E5 (một file C/C++ bị sửa, mọi dòng đổi nằm trong một hàm, 400–12.000 ký tự, tối đa 4 cặp mỗi dự án, ngày commit đúng nhóm): **45 cặp `post`** (29 dự án: zephyr, FFmpeg, sqlite, ImageMagick, freeswitch, ...; commit 2026-08-01..2026-11-13; CWE chủ yếu 787/125/476/190) và **13 cặp `pre`** (11 dự án; hết ứng viên, không lấy thêm được trong cửa sổ này). Kết quả ở `e7_pairs.jsonl`.
- Kiểm nhanh: bản lỗi ngắn hơn bản vá ở 41/45 (`post`) và 12/13 (`pre`), tức luật "bản ngắn hơn là bản lỗi" vẫn mạnh như ở PrimeVul; phải báo mốc này cạnh mọi kết quả.

CHƯA làm: dựng đề (nhánh chỉ thân hàm cho cả 58 cặp; nhánh kèm ngữ cảnh cùng file cho 45 cặp `post`, cần sửa `e6_make_batches.py` để dùng bộ tách hàm tổng quát của `e7_collect.py` và tên file cache kiểu `<owner>__<repo>__<sha16>`), ghi luật đọc trước khi chấm, gọi giám khảo, chấm. Nhóm `pre` chỉ 13 cặp nên khoảng tin cậy sẽ rộng; muốn chắc hơn thì mở thêm một cửa sổ NVD 2024-08..2024-12.

Luật đọc dự kiến (ghi ở đây TRƯỚC khi có bất kỳ phán quyết nào): dùng lại đúng ngưỡng của E5 và E6. `Net(post, chỉ thân hàm) ≤ +15` → kết luận của E5 không riêng cho nhân Linux; `≥ +30` → E5 là đặc thù nhân Linux, phải rút lại phần khái quát. `Net(ngữ cảnh) − Net(thân hàm) ≥ +20` → kết luận của E6 lặp lại được.

## 21:25 — Việc còn dở khi dừng

1. E7: như trên.
2. Chưa chép phần kiểm chứng số liệu tài liệu vào nhật ký (đã mở bài gốc PrimeVul, OpenVul, SBVul, arXiv 2609.32890, 2610.27257; con số AEGIS trong `lit_1` chưa kiểm được; bảng cặp của OpenVul đọc qua bản tóm tắt, chưa đối chiếu nguyên văn).
3. Chưa viết tài liệu kết luận. Nhận định tạm của tôi, dựa trên E1–E6: bế tắc ở "chỉ thân hàm" là giới hạn thông tin (người đọc mạnh nhất, trên bản vá chưa từng thấy: Net +6,7; thêm ~100 dòng cùng file: +37,8), và số liệu LLM mạnh trên cặp PrimeVul bị thổi phồng bởi ghi nhớ (chênh +68,9 điểm Net trong cùng một nguồn). Hướng có trần cao hơn là "hàm + ngữ cảnh". Nhận định này còn chờ E7 và chưa đo dao động giữa các lần chạy.

## 01:34 (22/11) — E7: dựng đề xong, thu hẹp phạm vi theo yêu cầu tiết kiệm hạn mức, GHI TRƯỚC KHI CHẤM

- Người dùng yêu cầu hạ effort vì tốn hạn mức. Thay đổi so với dự kiến: (1) BỎ nhóm `pre` 13 cặp (E2 trên PrimeVul đã là mốc "trước mốc kiến thức" ngoài nhân Linux); (2) giám khảo chạy ở effort `medium` thay vì mặc định như E5/E6. Hệ quả: so hai nhánh trong E7 với nhau thì sạch (cùng effort); so số tuyệt đối của E7 với E5/E6 thì có thêm một khác biệt là effort, phải nêu kèm.
- Đề (`e7_make_batches.py`): nhánh `func` 90 hàm / 7 lô (~1.430 dòng), khoá `e7f_key.json`; nhánh `ctx` 90 hàm / 11 lô (~1.750 dòng), khoá `e7c_key.json`. Ngữ cảnh: trung vị 88 dòng (0–297); 232 hàm được gọi, 75 khối định nghĩa, 74 hàm gọi; **12/90 hàm không tìm được ngữ cảnh nào trong file** (chủ yếu C++ có định nghĩa nằm ở header), nên nhánh `ctx` của E7 yếu hơn E6 về lượng thông tin.
- Luật đọc: như đã ghi ở mục 21:25 hôm trước, không đổi.

## 01:34 (22/11) — Kiểm chứng số liệu tài liệu trọng yếu (đã mở bài gốc; 0 CU)

Các số dưới đây do tác tử đọc trang mở bài gốc và chép lại; "nguyên văn" nghĩa là chép từ bảng/câu trong bài, "tóm tắt" nghĩa là tác tử thuật lại và tôi chưa đối chiếu từng ô.

| Nguồn | Số liệu | Mức kiểm |
|---|---|---|
| PrimeVul, arXiv 2403.18624v2, bảng V | P-C của mô hình tinh chỉnh: CodeT5 1,06; CodeBERT 1,77; UnixCoder 1,60; StarCoder2-7B 2,30; CodeGen2.5-7B 3,01. VD-S 88,78–91,51 | nguyên văn |
| PrimeVul, bảng VIII | GPT-4 CoT: P-C 12,94 / P-V 54,26 / P-B 24,47 / P-R 8,33. GPT-3.5 tinh chỉnh: 1,24 / 5,32 / 90,96 / 2,48. Dòng "Random Guess": 22,70 / 26,24 / 26,42 / 24,65 | nguyên văn |
| OpenVul, arXiv 2602.14012 | Qwen3-4B: gốc P-C 7,45; SFT 14,95; GRPO 21,08 (P-R 5,08). Qwen3-235B không huấn luyện 16,26 | **tóm tắt** |
| OpenVul | Đầu vào CÓ ngữ cảnh liên thủ tục (biến toàn cục, kiểu, macro, hàm được gọi); thầy không thấy nhãn khi lọc; đúng/sai do LLM chấm theo nguyên nhân gốc | nguyên văn |
| SBVul, arXiv 2611.06135, bảng V (200 cặp) | Opus 5.5 xhigh: 84 P-C / 103 P-V / 8 P-B / 5 P-R (P-C 42,0%). Có công cụ đọc kho. "most CVEs date from 2021 and 2022, before the training cut-off of all models". Opus gọi công cụ trung bình 2,3 lần mỗi hàm | nguyên văn |
| arXiv 2609.32890 | Xếp hạng trong cặp: đầu dò tuyến tính 0,81–0,82; phán quyết sinh ra 0,50–0,57; luật "bên ngắn hơn" 0,91. Cặp cân độ dài: đầu dò 0,78. Cặp mà bản vá XOÁ mã: đầu dò 0,55. "Some pairs cannot be decided from the function alone" | nguyên văn |
| arXiv 2610.27257 | Hướng hiệu trung bình căn đúng 87–88% số cặp; AUROC tuyệt đối đỉnh 0,648 (0,64–0,66 sau khi khử độ dài). Dữ liệu KHÔNG phải PrimeVul | nguyên văn |

Sửa so với các bản khảo sát `lit_*.md`:
1. Con số AEGIS trong `lit_1` không nằm trong bài SBVul và tôi chưa tìm được nguồn: coi như CHƯA kiểm.
2. "P-C" của OpenVul không so thẳng được với P-C của PrimeVul: đầu vào có ngữ cảnh, và đúng/sai chấm theo nguyên nhân gốc. Không tìm thấy biến thể "chỉ thân hàm" trong bài.
3. Không bài nào ở trên có thử nghiệm trên bản vá SAU mốc kiến thức của mô hình, cũng không bài nào tách "chỉ thân hàm" khỏi "có ngữ cảnh" trên cùng tập cặp. E5/E6 của tôi lấp đúng hai chỗ đó (ở cỡ mẫu nhỏ).

Khớp với số của tôi: đầu dò chỉ đúng hướng mà không đổi được phán quyết (E1: đúng hướng 91–100% cặp, đổi phán quyết 6–12%) trùng với phát hiện của 2609.32890 và 2610.27257; luật độ dài mạnh hơn mô hình (E4) trùng với "bên ngắn hơn 0,91".

## 01:37 (22/11) — E7 nhánh chỉ thân hàm: KẾT QUẢ. Bác việc khái quát E5 ra ngoài nhân Linux

Đủ 90/90 phán quyết (7 lô, giám khảo effort `medium`, mỗi lô khoảng 1 phút và ~108 nghìn token). Chấm: `e7_score.py`, đầu ra ở `e7_score.out.txt`, phán quyết gốc ở `e7_out/`.

- 45 cặp C/C++ ngoài nhân Linux, vá 08–11/2026, chỉ thân hàm: P-C 37,8 / P-V 8,9 / P-B 53,3 / P-R 0,0, **Net +37,8 [+24,4; +51,1]**; xếp hạng theo p 85,6 [75,6; 93,3] (mốc "bản ngắn hơn là bản lỗi": 92,2); báo lỗi 46,7% bản lỗi / 8,9% bản vá; p trung bình 45,4 / 22,4.
- Tự khai nhận ra: "project" 85/90, "cve" 1/90. `needs=none` 28,9%.
- Định vị: 12/21 bản lỗi bị báo có dòng nghi ngờ trong vùng vá ±2. Chưa đọc tay 9 ca còn lại.
- **Luật ghi trước: Net ≥ +30 → kết luận "thân hàm không đủ thông tin" của E5 là đặc thù nhân Linux.** Dự đoán của tôi (E7 sẽ thấp như E5) SAI.
- Tách theo loại: CWE tràn/ngoài biên/số nguyên (n=30) Net +46,7; CWE khác (n=15) Net +20,0. Hàm ngắn hơn trung vị: +45,5; dài hơn: +30,4. Kiểu add_only +38,5; modify +37,5. Ở E5 sau mốc, 41/45 bản vá nhân Linux không thuộc loại biên/độ dài (Net +7,3). Cách tách ở E5 dựa trên từ khoá trong tên bản vá, thô.
- Bốn cặp P-V (freeswitch ws_read_frame, illumos ipmgmt_handler, mikmod DSM_Load, gct token_get_fd): ở bản vá giám khảo nêu một lý do KHÁC với lỗi đã vá (một kiểm tra khác còn thiếu). Chưa xác minh các lý do đó có phải lỗi thật.

Quyết định: KHÔNG chạy nhánh kèm ngữ cảnh của E7 lúc này (11 lô, ước khoảng 1,2 triệu token) vì người dùng yêu cầu tiết kiệm hạn mức và câu hỏi chính đã có trả lời. Đề đã dựng sẵn ở thư mục tạm, khoá ở `e7c_key.json`; dựng lại được bằng `e7_make_batches.py --arm ctx`.

Kết luận tổng hợp và phương án: `KET_LUAN.md`.
