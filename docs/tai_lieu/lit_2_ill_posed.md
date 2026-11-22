# Lit 2 — Phát hiện lỗ hổng mức một hàm có phải bài toán đặt đúng không, và trần của detector chỉ thấy một hàm

Ngày viết: 2026-11-21. Phạm vi tài liệu: 2022 – 11/2026, ưu tiên 2024–2026.
Ghi chú này bổ sung cho `../khao_sat_tai_lieu.md` (23/10/2026). Số đã có ở đó chỉ được nhắc lại khi cần kiểm chứng hoặc sửa.

## Cách đọc ghi chú

Mỗi nguồn mang một nhãn cho biết tôi đã đọc tới đâu:

- **[P]**: đọc trực tiếp văn bản PDF đã trích; số liệu do tôi tự dò trong văn bản. Tin cậy nhất.
- **[H]**: đọc thân bài bản arXiv HTML qua công cụ fetch. Công cụ này trả lời bằng một model nhỏ, nên vẫn có thể chép sai số; các số chính tôi đã hỏi lại.
- **[A]**: chỉ đọc abstract. **[S]**: chỉ thấy trong snippet tìm kiếm.
- "(suy ra)": con số tôi tự tính từ số trong bài, không phải số của bài báo.
- "Suy luận của người viết": lập luận của tôi, không có trong tài liệu.

Các câu thuật lại ý tác giả đều là diễn đạt lại bằng tiếng Việt, trừ một câu trích nguyên văn ở mục 5.

## 0. Kết luận ngắn

1. **Theo tiêu chí nghiêm ngặt thì bài toán không đặt đúng.** Nghiên cứu thủ công duy nhất đo trực tiếp (Risse và cộng sự, ISSTA 2025) thấy 0/151 hàm lỗi thật nhận ra được nếu thiếu ngữ cảnh, và 82/90 hàm "an toàn" sẽ thành lỗ hổng trong một ngữ cảnh phù hợp.
2. **Tỉ lệ "quyết định được từ riêng hàm" phụ thuộc hoàn toàn vào định nghĩa.** Các con số đo được trải từ 0% (người, tiêu chí nghiêm ngặt) qua 11–12% và 28% (LLM đánh giá) tới 42% (nếu quy ước tham số hàm là không tin cậy) và 76–77% (chỉ đếm vị trí kích hoạt nằm trong hàm được vá).
3. **Nhãn phía lỗi của PrimeVul khá tốt, phía vá chưa ai kiểm.** Phía lỗi đúng 86–92% (n=50, thủ công) và 92,2% (n=6.004, bằng chứng chạy được). Chưa có kiểm toán nào đếm bao nhiêu hàm "đã vá" của PrimeVul vẫn còn lỗi; ước lượng chung là khoảng 7% bản vá chưa hoàn chỉnh.
4. **Trong hơn nửa số cặp PrimeVul, khác biệt giữa hai phiên bản là guard được thêm vào, không phải câu lệnh lỗi.** SBVUL (11/2026): 113/200 cặp có bản vá giữ nguyên mọi câu lệnh khai thác được.
5. **Độ dài là lối tắt đã được đo trực tiếp trên PrimeVul.** Bản vá dài hơn ở 81,1% cặp train và 475/564 cặp test. Encoder chuẩn xếp ngược cặp (PairRank 41,9–45,6%, dưới 50%). Luật chỉ dùng độ dài đạt AUROC 0,813 trên toàn tập test nhưng 0,502 khi so cùng độ dài (CFVul, 18/11/2026).
6. **Tín hiệu trong cặp mà model học được là "code bản vá thêm vào".** Probe tuyến tính trên cặp cân độ dài đạt 0,78, rơi về 0,55 trên cặp có bản vá xóa code (2609.32890). Hai con số này trùng với số của dự án.
7. **Không có baseline người trên cặp PrimeVul và không có chứng minh hình thức nào về trần.** Mốc oracle gần nhất: LLM thấy cả hai phiên bản cùng lúc đạt P-C 90,8%; agent tốt nhất có quyền đọc repo, chấm theo đúng lý do, đạt 36,5%.
8. **Không bài 2025–2026 nào bảo vệ phân loại nhị phân mức hàm.** Hai bài nói thẳng là không hợp lệ (Risse 2025; Liu và Böhme 2026). Phần còn lại đề nghị tái định nghĩa: thêm ngữ cảnh, chấm mức câu lệnh theo đúng lý do, xếp hạng cặp có kiểm soát độ dài, hoặc bằng chứng chạy được.
9. **Ước lượng của tôi:** khoảng 30% số cặp kiểu PrimeVul là thứ một detector không ngữ cảnh có thể làm đúng vì đúng lý do (khoảng hợp lý 10–45%). Chi tiết ở mục 7.

## 0.1 Kiểm chứng `khao_sat_tai_lieu.md`

**Cần sửa**

- §5.1, dòng "1,5–5,1% hàm 'lành' Big-Vul/Devign thực ra có lỗ hổng tiềm ẩn (Croft 2024)" sai hai chỗ.
  - Nguồn là Le, Du, Babar, "Are Latent Vulnerabilities Hidden Gems for Software Vulnerability Prediction? An Empirical Study", MSR 2024 [H] — https://arxiv.org/abs/2401.11105 — không phải Croft.
  - 1,5% (Big-Vul), 6,9% (Devign) và 5,1% (gộp, 5.070 hàm) là tỉ lệ trong số 100.236 hàm lỗi tiềm ẩn mà trước đó bị gắn nhãn không lỗi. Đây không phải tỉ lệ của lớp lành.
- §0 mục 4 và §5.2 ("Chưa ai ...") đã cũ một phần sau CFVul (2611.24489, 18/11/2026):

| Ý "chưa ai" trong khảo sát | Tình trạng sau CFVul |
|---|---|
| Báo tỉ lệ bản vá dài hơn riêng cho PrimeVul | Đã có: 81,1% cặp train; 475/564 cặp test (84,2%, suy ra); 25 cặp bằng nhau |
| Tính ROC của luật độ dài trên toàn tập | Đã có: AUROC 0,813 trên test PrimeVul |
| Thử encoder dưới kiểm soát độ dài, train có kiểm soát độ dài | Đã có: length-matched AUROC cho 4 encoder; huấn luyện chuẩn hóa độ dài |
| Trừ phần độ dài khỏi điểm model rồi tính lại ROC | Mới có một nửa: CFVul so trong từng tầng độ dài, không hồi quy phần dư |
| Tỉ lệ cho SecVulEval; kiểm soát độ dài ở mức dòng | Vẫn chưa ai làm |

- Dòng Phoenix "Blind" 19,9%: bản này vẫn dùng slice do một agent đã thấy cả cặp tạo ra, nên không phải số sạch.

**Đã kiểm chứng là đúng với nguồn**

- PrimeVul 86 / 92; Risse 39 / 47 / 65 và 82/90; Croft 54,3 / 80 / 28,6 (n=70); DiverseVul 60; CleanVul 90,6 / 97,3.
- 27% cặp giống hệt sau khi cắt 512 token (1.473/5.480 cặp, mọi split).
- Các số của 2609.32890; TREAT 90,8; Phoenix 64,4 / 19,9; CPRVul 56,7 → 54,2 và 62,7 / 67,8.
- SecVulEval 14–33 so với 64–71 LoC; Li và Paxson 78% / median 7 LOC; Risse BoW 0,86 / 0,62 / 0,11; xu hướng độ dài trong SoK.

## 1. Quyết định được từ riêng hàm hay không

### 1.1 Nghiên cứu thủ công

**Risse, Liu, Böhme — "Top Score on the Wrong Exam: On Benchmarking in Machine Learning for Vulnerability Detection", ISSTA 2025** [H] — https://arxiv.org/abs/2408.12986

- Mẫu: 100 hàm gắn nhãn lỗi từ mỗi bộ BigVul, Devign, DiverseVul (300 hàm). Hai nhà nghiên cứu gán nhãn độc lập, được xem patch commit và CVE report, tối đa 15 phút mỗi hàm.
- Hàm lỗi thật: BigVul 39, Devign 47, DiverseVul 65 (tổng 151). Không quyết được: 0–3 hàm mỗi bộ.
- Cả 151 hàm lỗi thật đều cần ngữ cảnh ngoài hàm mới nhận ra được, tức 0/151 độc lập ngữ cảnh. Cận trên 95% theo quy tắc số ba là khoảng 2,0% (suy ra).
- Đồng thuận giữa hai người: lỗi/an toàn 82% (κ 0,64); có phụ thuộc ngữ cảnh hay không 98% (κ 0,96).
- Loại ngữ cảnh cần:

| Loại phụ thuộc | BigVul (39) | Devign (47) | DiverseVul (65) | Gộp (151, suy ra) |
|---|---|---|---|---|
| External function | 19 (49%) | 20 (43%) | 34 (52%) | 73 (48,3%) |
| Function argument | 16 (41%) | 22 (47%) | 26 (40%) | 64 (42,4%) |
| Type declaration | 1 (2%) | 0 | 2 (3%) | 3 (2,0%) |
| Globals, gồm macro | 3 (8%) | 5 (10%) | 1 (2%) | 9 (6,0%) |
| Execution environment | 0 | 0 | 2 (3%) | 2 (1,3%) |

- Lớp an toàn: 90 hàm (30 mỗi bộ). 82/90 sẽ là lỗ hổng nếu đặt trong một ngữ cảnh phù hợp. Tác giả không kiểm xem các hàm này có an toàn thật trong repo hay không.
- Khi lỗi nằm giữa caller và callee, bài chỉ coi callee là hàm lỗi.
- Bài không nhắc tới PrimeVul; số của PrimeVul phải lấy từ nguồn khác (mục 1.2 và 2).

**SecVulEval — "SecVulEval: Benchmarking LLMs for Real-World C/C++ Vulnerability Detection"** [P] — https://arxiv.org/abs/2505.19828

- 25.440 hàm (10.998 hàm lỗi), 5.867 CVE, 707 dự án.
- Ngữ cảnh cần thiết do GPT-4.1 chú thích sau khi xem patch, commit message và mô tả CVE.
- Kiểm tay 100 mẫu: 4 mẫu không xác định được ngữ cảnh ngoài nào (N/A); trên phần còn lại chú thích đúng 82,98 ± 9,68% (khoảng tin cậy 99%).
- Environment context chiếm 1,5% tổng số ngữ cảnh. Phân bố các loại khác chỉ có trong Hình 2, không có số trong văn bản.
- LLM tự xác định ngữ cảnh cần thiết rất kém: function argument 0–5,31%, external function 27,25–37,00%, type definition 6,96–41,33%, globals 6,60–34,53%.
- F1 mức hàm tốt nhất 53,89 (Claude-3.7-Sonnet, P 41,86, R 75,63); F1 mức câu lệnh 23,83.

### 1.2 Ước lượng bằng LLM hoặc bằng cấu trúc bản vá

| Nguồn | Mẫu | Người hay máy đánh giá | Kết quả |
|---|---|---|---|
| Mono (Gao và cộng sự, 2506.03651) [H] — https://arxiv.org/abs/2506.03651 | 4.467 CVE của MegaVul đã bổ sung ngữ cảnh | LLM | 493 CVE (11%) intra-procedure, tức nguyên nhân gốc nằm trọn trong hàm được vá; 89% cần suy luận qua nhiều hàm |
| Mono, bước kiểm lại | 50 CVE có độ tin >0,9 | Người | 6 intra (12%), 44 inter (88%); 84% nguyên nhân gốc hợp lệ |
| VulAgentRL, "Graph Is the Verifier" (2607.26656, §2.2) [H] — https://arxiv.org/abs/2607.26656 | 138 hàm lỗi "from our corpus" | LLM judge, thấy thân hàm và tóm tắt lỗi đã xác nhận; không có người kiểm | 99/138 (71,7%) cần bằng chứng ngoài hàm, còn 39/138 (28,3%, suy ra) quyết được từ thân hàm. Bằng chứng nằm ở: callee 60%, kiểm tra phía caller 19%, dataflow predecessor 8%, type/hằng toàn cục 13% |
| Li và cộng sự, ICSE 2024, "On the Effectiveness of Function-Level Vulnerability Detectors for Inter-Procedural Vulnerabilities" [H] — https://arxiv.org/abs/2401.09767 | InterPVD: 769 lỗ hổng, 16 CWE, 53 sản phẩm | Truy vết từ bản vá | 24,3% inter-procedural (caller 18,1%, callee 6,2%), trung bình 2,8 tầng gọi; còn 75,7% intra |
| AutoTrace (2607.12058) [H] — https://arxiv.org/abs/2607.12058 | 744 CVE của InterPVD | Agent truy vết | Độ sâu 1: 564; độ sâu 2: 98; độ sâu 3: 53; ≥4: 29. Tức 75,8% trong hàm được vá (suy ra). SinkTrace-Bench: 771 cặp, 22,7% inter-procedural |
| Sejfia và cộng sự, ICSE 2024, "Toward Improved Deep Learning-based Vulnerability Detection" [H] — https://arxiv.org/abs/2403.03024 | BigVul/LineVul, ReVeal | Cấu trúc commit | Lỗ hổng trải nhiều đơn vị (MBU): 37% lỗ hổng BigVul (1.212); ReVeal 22% lỗ hổng, 55% số hàm lỗi. TPR giảm trên MBU: ReVeal 0,92 → 0,77; LineVul 0,88 → 0,62 |
| BenchVul/TitanVul, ICSE 2026 (2507.21817) [H] — https://arxiv.org/abs/2507.21817 | 1.050 mẫu benchmark | Quy trình lọc của tác giả | Yêu cầu mẫu tự đủ ở mức hàm; chỉ thu được 190 mẫu thực tế (18,1%) vì nhiều lỗ hổng thật là inter-procedural. Bài không báo tỉ lệ chấp nhận |

Điểm cần nhớ khi dùng hai dòng 75,7% và 75,8%: chúng đếm vị trí câu lệnh kích hoạt, không đo việc có quyết định được hay không. Một lỗ hổng "intra" theo nghĩa này vẫn có thể cần biết callee trả gì hoặc caller đã kiểm gì. AutoTrace cũng ghi nhận hunk của bản vá thường đánh dấu một guard chèn ở thượng nguồn chứ không phải thao tác không an toàn.

Mono còn báo một nhóm "undecidable patches": 1.106 CVE (19,85%) không giải được; trong 100 CVE lấy mẫu có 84% thật sự không quyết được, tương đương khoảng 16,7% của 6.212 CVE. Ví dụ CVE-2018-5269: 14/15 nhãn hàm sinh từ một commit là sai.

### 1.3 Thêm ngữ cảnh có giúp không

- Detector mức hàm trên lỗ hổng inter-procedural (Li, ICSE 2024), ở FNR 20%: trên hàm được vá accuracy 46,5–49,7%, F1 57,8–59,3%; trên hàm kích hoạt lỗi accuracy 35,1–36,3%, F1 38,5–40,7%.
- VulEval, "Towards Repository-Level Evaluation of Software Vulnerability Detection" [P] — https://arxiv.org/abs/2404.15596: 4.196 CVE, 232.239 hàm, 347.533 dependency, trong đó 9.538 liên quan lỗ hổng (2,7%, suy ra). Ngữ cảnh repo chỉ tăng trung bình 1,51% F1 và 2,63% MCC. Bài không báo tỉ lệ inter-procedural.
- Lira và cộng sự (2604.08417) [H] — https://arxiv.org/abs/2604.08417: thêm caller/callee không giúp ổn định; GPT-4.1 Mini tụt từ 0,7384 xuống 0,5401. Tập này chỉ gồm hàm lỗi.
- CPRVul (2602.06751) [H] — https://arxiv.org/abs/2602.06751: ngữ cảnh thô làm UniXcoder trên PrimeVul giảm 56,65 → 54,22; ngữ cảnh đã lọc với Qwen2.5 7B đạt 62,70, 32B đạt 67,78.
- JitVul (2503.03586) [H] — https://arxiv.org/abs/2503.03586: 879 CVE, 1.758 mẫu. Pairwise accuracy: LLM thường 1,02–17,63%, agent ReAct 12,61–20,17%. Lỗi "cả hai đều bị gắn cờ" chiếm 40–95% số thất bại của LLM. Bài tự ghi là thiếu tỉ lệ inter-procedural.
- VULPO/ContextVul (2511.11896) [H] — https://arxiv.org/abs/2511.11896: P-Pass@1 22,60 khi có ngữ cảnh; không có so sánh có/không ngữ cảnh.
- VulnLLM-R (2512.07533) [H] — https://arxiv.org/abs/2512.07533: nhận xét mẫu PrimeVul thiếu ngữ cảnh nên khó phán, và model hay báo động giả vì lý do đó. Không có số đếm.
- Liu và Böhme, "LLM-based Code Auditing by Inferring and Evaluating Developer Assumptions" (2610.15729) [H] — https://arxiv.org/abs/2610.15729: trong 60 hàm CVEfixes lấy mẫu, 10 (17%) bị loại vì chỉ là hàm sửa kèm hoặc caller. 10/13 phát hiện dương giả đầu tiên thực ra đã được caller hoặc một guard API chặn. Creed đạt P-C 33/50.
- ReposVul (2401.13169) [H] — https://arxiv.org/abs/2401.13169: nhãn đúng 80–90% trên 50 CVE mỗi ngôn ngữ; nêu rằng từng hàm riêng lẻ chưa chắc là lỗi.

Nhận xét: ngữ cảnh thô gần như không cải thiện, có khi làm tệ đi. Điều đó không bác bỏ kết luận ở 1.1; nó cho thấy các model hiện tại chưa dùng được ngữ cảnh, và bản thân chúng xác định ngữ cảnh cần thiết rất kém (SecVulEval: 0–5% cho function argument).

### 1.4 Tổng hợp: "quyết định được" theo từng định nghĩa

| Định nghĩa | Tỉ lệ | Nguồn | Loại bằng chứng |
|---|---|---|---|
| Nhận ra được mà không cần bất kỳ ngữ cảnh nào | 0/151 (≤2%) | Risse 2025 | Người, 2 người gán nhãn |
| Nguyên nhân gốc nằm trọn trong hàm được vá | 11% (493/4.467); 12% (6/50) | Mono | LLM; 50 mẫu có người kiểm |
| Phán được từ thân hàm khi đã biết lỗi là gì | 28,3% (39/138) | VulAgentRL | LLM judge, không người kiểm |
| Phụ thuộc duy nhất là giả định về tham số hàm | 42,4% (64/151) | Risse 2025 | Người; diễn giải lại của tôi |
| Câu lệnh kích hoạt nằm trong hàm được vá | 75,7%; 75,8%; 77,3% | Li ICSE 2024; AutoTrace | Truy vết bản vá |

## 2. Độ chính xác nhãn

### 2.1 Phía lỗi

| Nguồn | Bộ dữ liệu | Mẫu | Kết quả |
|---|---|---|---|
| PrimeVul (Ding và cộng sự, 2403.18624) [H] — https://arxiv.org/abs/2403.18624 | PrimeVul | 50 hàm lỗi mỗi bộ, 3 người, bỏ phiếu đa số; được xem hàm trước/sau, CVE, mô tả NVD | OneFunc 86,0%; NVDCheck 92,0% |
| như trên | Các bộ khác | n=50 mỗi bộ | SVEN 94,0; DiverseVul 60,0; CVEFixes 51,7; CrossVul 47,8; VulnPatchPairs 36,0; BigVul 25,0; Devign 24,0 |
| VulValidate (Zhang và Chen, 2610.05103) [H] — https://arxiv.org/abs/2610.05103 | PrimeVul | 6.004 hàm gắn nhãn lỗi, kiểm bằng bằng chứng chạy được | Xác nhận 5.537 (92,22%); sửa nhãn 87 (1,45%); chưa quyết 374 (6,23%) |
| như trên | BigVul | 10.900 | Xác nhận 40,48%; sửa nhãn 43,39%; chưa quyết 13,58% |
| như trên | DiverseVul | 18.945 | Xác nhận 55,74%; sửa nhãn 10,57%; chưa quyết 32,34% |
| Mono (2506.03651) [H] | PrimeVul | 500 mẫu ngẫu nhiên | 116 bị gắn cờ không liên quan bảo mật, chuyên gia xác nhận 107 (21,4%, suy ra): 97 sửa lỗi thường/tính năng, 6 hàm hỗ trợ, 4 test |
| như trên | CleanVul mức 4 | 500 mẫu | 75 bị gắn cờ, 69 xác nhận (13,8%, suy ra) |
| DiverseVul (2304.00409) [H] — https://arxiv.org/abs/2304.00409 | DiverseVul / BigVul | n=50 | DiverseVul: đúng 60%; lỗi trải nhiều hàm 10%; thay đổi kèm theo cho nhất quán (relevant consistency) 12%; thay đổi không liên quan 18%. BigVul theo cùng thứ tự: 25 / 15,6 / 9,4 / 50 |
| Croft và cộng sự, ICSE 2023 (2301.05456) [H, qua ar5iv] — https://arxiv.org/abs/2301.05456 | Big-Vul / Devign / D2A | n=70 mỗi bộ, 2 người, κ 0,627 | Đúng 54,3% / 80,0% / 28,6% |
| CleanVul (2411.17274) [H] — https://arxiv.org/abs/2411.17274 | CleanVul | 487 thay đổi hàm (±4,4%) | Gốc 28,7%; ngưỡng 3: 90,6%; ngưỡng 4: 97,3% |
| BenchVul (2507.21817) [H] | PrimeVul | tôi không ghi lại cỡ mẫu | Nhãn CWE khớp NVD ở 74,83% mẫu PrimeVul |

Lưu ý khi đọc bảng:

- Tiêu chí của PrimeVul là hàm tự nó cấu thành rủi ro bảo mật, nhưng người gán nhãn được xem bản vá và CVE. Vì vậy 86–92% đo "hàm này đúng là hàm mang lỗi", không đo "nhận ra được khi không có ngữ cảnh".
- DiverseVul dùng tiêu chí chặt hơn: không nhận ra được lỗi từ riêng code của hàm thì coi là nhãn sai; caller bị coi là không lỗi. Croft thì tạm coi trường hợp caller là nhãn đúng. Ba bài dùng ba quy ước khác nhau.
- VulValidate: "xác nhận" không có nghĩa đó là khiếm khuyết của đúng CVE ấy, cũng không có nghĩa bản vá đã loại bỏ nó. Bài không đo lỗi còn sót ở phía đã vá. Kiểm tay hỗ trợ: 91/100 mẫu "xác nhận" của PrimeVul là đúng; 75/81 mẫu sửa nhãn là đúng.
- Mức đồng thuận giữa các cuộc kiểm toán chỉ trung bình: VulValidate với Risse κ 0,50–0,55; Risse với Croft κ 0,55 trên 70 hàm chung.
- Mono mâu thuẫn với hai nguồn trên về PrimeVul (21,4% không liên quan bảo mật so với 86–92% đúng). Bài có chỗ ghi 106, chỗ ghi 116, và không mô tả nhóm chuyên gia. Tôi coi 21,4% là cận bi quan.

### 2.2 Phía vá: hàm "đã vá" có thật sự hết lỗi không

Chưa có kiểm toán nào đếm số hàm "đã vá" của PrimeVul còn lỗi. PrimeVul tự nêu giả định rằng commit sửa lỗi chỉ thay đổi hàm lỗi, và không kiểm phía lành. Bằng chứng gián tiếp:

- Li và Paxson, "A Large-Scale Empirical Study of Security Patches", CCS 2017 [P, đọc qua bản tóm tắt trên USENIX ;login: Spring 2018] — https://files.usenix.org/s3fs-public/cdn/login_spring18_03_li.pdf: 4.080 commit, 3.094 CVE. Lấy mẫu 50 trong 440 CVE có nhiều commit: 26 (52%) vá chưa hoàn chỉnh, 17 (34%) gây lỗi mới. Ngoại suy ra toàn bộ: khoảng 7% bản vá chưa hoàn chỉnh và khoảng 5% regressive; tác giả cho rằng đây là ước lượng thấp.
- Qi, Li, Wang, "Why Not Fix It Once and for All? An Empirical Study of Multiple Patches for Vulnerability Fixes in Open-Source Software", ESORICS 2026 [H, abstract và bảng] — https://arxiv.org/abs/2607.13206: 1.646/25.113 CVE có nhiều bản vá (6,6%, suy ra); 641 là vá chưa hoàn chỉnh. Bài cảnh báo code sau một bản vá lỗi vẫn có thể còn lỗ hổng.
- CyberGym (2506.02548) [H] — https://arxiv.org/abs/2506.02548: 759 PoC vẫn làm sập bản đã vá; xác nhận 17 bản vá chưa hoàn chỉnh ở 15 dự án.
- VulnLLM-R, phụ lục B.2.2 [H]: nêu một mẫu "patched" của PrimeVul là commit trung gian tự nó đưa vào CVE-2016-10166; cũng nêu PrimeVul đôi khi gắn nhãn lỗi cho code lành. Không có số đếm.
- SBVUL [H]: lưu ý hàm đã vá vẫn có thể chứa lỗ hổng khác.
- Hai bộ có kiểm phía vá: CORRECT (2504.13474) tự tuyển cặp, nhãn đúng 98% (n=50); PairVul của Vul-RAG kiểm rằng code đã vá không bị revert hay sửa tiếp.

### 2.3 Lớp lành không ghép cặp

- Le, Du, Babar (MSR 2024) [H] — https://arxiv.org/abs/2401.11105: 100.236 hàm lỗi tiềm ẩn tìm bằng SZZ (Big-Vul 34.700; Devign 65.536). 5,1% trong số này (5.070) vốn bị gắn nhãn không lỗi. Nhiễu của phương pháp: 9/140 (6,4%).
- Risse 2025: 82/90 hàm an toàn sẽ là lỗ hổng trong ngữ cảnh phù hợp (mục 1.1).
- Croft 2023 và PrimeVul đều không kiểm lớp không lỗi.

### 2.4 Commit sửa nhiều hàm

- Li và Paxson: 59% thay đổi bảo mật nằm trong một hàm (so với 42% ở bug thường); 70% chỉ đụng một file. Vậy khoảng 41% bản vá đụng nhiều hơn một hàm.
- Risse 2025, lý do nhãn sai (trên các hàm không lỗi thật):

| Lý do | BigVul | Devign | DiverseVul |
|---|---|---|---|
| Thay đổi cấu trúc (refactor đi kèm) | 29 (48%) | 19 (38%) | 23 (66%) |
| Xác định sai patch commit | 13 (21%) | 27 (54%) | 1 (3%) |
| Thay đổi không liên quan | 19 (31%) | 4 (8%) | 11 (31%) |

- Sejfia 2024: 37% lỗ hổng BigVul trải nhiều hàm (mục 1.2). Mono: 14/15 nhãn sai trong một commit (mục 1.2).
- Szolnoki và Antal, "Reassessing Dataset Quality and Fine-Tuning Practices for Vulnerability Detection on PrimeVul dataset", EASE 2026 [H] — https://arxiv.org/abs/2611.06373: 4.416 cặp PrimeVul; cosine TF-IDF char-n-gram trung vị 0,992; 81,2% cặp trên 0,95. 770 lần fine-tune cho AUC 0,498–0,544, MCC ≤0,035. Bài không kiểm nhãn.

## 3. Đặc trưng giả và lối tắt

### 3.1 Độ dài và "fix reversal"

**CFVul — Bian và cộng sự, "Mitigating fix reversal: Counterfactual constraints for function-level vulnerability detection" (2611.24489, 18/11/2026)** [P] — https://arxiv.org/abs/2611.24489

- PrimeVul: bản vá dài hơn ở 81,1% cặp train; 475/564 cặp test, 25 cặp bằng độ dài.
- Tỉ lệ lớp lỗi trong train tăng theo độ dài: 0,27% ở tầng ngắn nhất, 9,38% ở tầng dài nhất (gấp 34,2 lần).
- Kết quả trên test PrimeVul (564 cặp; PairRank là tỉ lệ cặp mà bản lỗi nhận điểm cao hơn, hòa tính nửa):

| Phương pháp | PairRank % | Length-matched AUROC | AUROC toàn tập |
|---|---|---|---|
| Chỉ độ dài | 13,6 | 0,502 | 0,813 |
| BoW TF-IDF + LR | 36,3 | 0,647 | 0,848 |
| CodeBERT | 41,9 | 0,670 | 0,836 |
| UniXcoder | 42,7 | 0,687 | 0,826 |
| GraphCodeBERT | 45,6 | 0,710 | 0,834 |
| CodeT5 | 42,3 | 0,683 | 0,837 |
| CFVul (chuẩn hóa độ dài) | 59,4 | 0,675 | 0,806 |

- Các phương pháp khác: SVulD 37,7–39,7; Group DRO 44,1.
- Thí nghiệm đệm độ dài trên 133 cặp (74 validation, 59 test): chèn comment thật vào bản lỗi cho tới khi dài hơn bản vá thì PairRank tăng từ 12–28% lên 59–91%. Đệm cho bằng độ dài thì đạt 49–83% (CodeBERT 83, CodeT5 77, GraphCodeBERT 56, UniXcoder 49).
- Với bản vá làm hàm dài thêm trên 15%: CodeBERT 25,8% → CFVul 48,4%.
- Bỏ sliding-window: PairRank 59,4 → 48,9. Bỏ ràng buộc nội dung: 59,4 → 39,0.
- Trọng số pairwise loss 0,5 cho PairRank 64,3% nhưng length-matched AUROC tụt còn 0,600.
- Giới hạn tác giả tự nêu: chỉ một lần huấn luyện; thiếu ngữ cảnh gọi có thể hạn chế việc đánh giá; chưa so bản vá hiệu quả với thay đổi "giống bản vá" mà vẫn còn lỗi, nên PairRank không đo khả năng phán bản vá có đúng hay không.

**Cichoń và Dmitruk — "A Function-Level Vulnerability Score Measures Flag Rate More Than the Model: Protocol Effects on Paired Benchmarks" (2609.32890), NeurIPS 2026 Workshop TAE** [H] — https://arxiv.org/abs/2609.32890

- 5.705 cặp gộp (1.756 PrimeVul, 1.408 ARVO, 2.541 CVE-fix); chấm trên 1.000 cặp.
- Phía vá dài hơn ở 87,5% cặp. Luật "bên ngắn là lỗi" được ghi 0,91 ở Mục 5 và 0,875 ở Phụ lục J; bài không giải thích chênh lệch.
- 37/68 model không phân biệt được với null P-C = p(1−p); 64/68 cho hai phía cùng một câu trả lời nhiều hơn mức độc lập dự đoán.
- Tương quan F1 với tỉ lệ gắn cờ ρ = +0,86; F1 với tỉ lệ đúng cặp +0,16.
- Trên cặp test PrimeVul (435 cặp), các model frontier đạt P-C 0,07–0,18; net tốt nhất 0,14.

**Bằng chứng khác về độ dài**

- SecVulEval [P]: hàm được phát hiện có trung vị 14–33 LoC, hàm bị bỏ sót 64–71 LoC (p từ 5,38e-4 tới 1,68e-2).
- SoK (Wu và cộng sự, 2512.18456) [H] — https://arxiv.org/abs/2512.18456: recall của LLM tăng theo LOC (p = 1,26e-8).
- Li và cộng sự, "Revisiting Pre-trained Language Models for Vulnerability Detection", AsiaCCS 2026 (2507.16887) [H] — https://arxiv.org/abs/2507.16887: 1.473/5.480 cặp PrimeVul (27%) giống hệt nhau sau khi cắt 512 token.

### 3.2 Patch artifacts: guard được thêm vào

**SBVUL — Pinzger và cộng sự, "SBVUL: Statement-Based Vulnerability Detection" (2611.06135, 11/2026)** [H] — https://arxiv.org/abs/2611.06135

- 200 cặp PrimeVul lấy mẫu từ 414 cặp checkout được (trong 435 cặp của tập paired test), tối đa 10 cặp mỗi dự án, 104 dự án.
- Ground truth: 380 câu lệnh khai thác được, hai tác giả kiểm tay. Hàm lỗi dài trung vị 96 LOC (trung bình 211, tối đa 2.411).
- 4 cặp bị loại và thay bằng cặp khác vì hàm lỗi không chứa câu lệnh khai thác được nào: lỗi là một câu lệnh bị thiếu, hậu quả chỉ lộ ra ở hàm khác.
- "Đúng lý do" được định nghĩa là cặp P-C mà hàm lỗi có ít nhất một câu lệnh được chỉ đúng.
- 113/200 hàm lỗi (56%) có bản vá giữ nguyên mọi câu lệnh ground-truth (câu lệnh khai thác được).
- 58 bản vá chỉ chèn code, điển hình là một phép kiểm trước câu lệnh khai thác được vẫn giữ nguyên.
- Chỉ 37% trong 380 câu lệnh ground-truth bị bản vá sửa.
- Các model vẫn xác nhận ứng viên lỗi ở 23–61% hàm đã vá.

**Cichoń và Dmitruk (2609.32890)** [H]

- Cặp cân độ dài (chênh <5%, 564 cặp): linear probe trung vị 0,78 (0,72–0,83); tf-idf 0,64; độ dài 0,5.
- Cặp có bản vá xóa code (125 cặp): probe 0,55; tf-idf 0,45.
- Phán quyết sinh ra 0,50–0,57; logit có prompt ở mức ngẫu nhiên.
- Tác giả kết luận hướng mà probe tìm được đi theo code bản vá thêm vào. Bài không định lượng phần đóng góp này và không kiểm xem model có dùng hướng đó hay không.

**Bằng chứng khác**

- VulnLLM-R [H]: dùng code đã vá làm mẫu âm khiến model dễ học lối tắt, vì ở PrimeVul nhiều bản vá chỉ thêm một dòng assert.
- CORRECT (2504.13474) [H] — https://arxiv.org/abs/2504.13474: chỉ khoảng 9,5% dương giả là do model không nhận ra bản vá; phần lớn là model cho rằng bản vá chưa đủ.
- "Trusting the Tool" (Liu và Gao, 2610.32876) [H] — https://arxiv.org/abs/2610.32876: 433 cặp PrimeVul; model chỉ "tha" cho 31–36% phiên bản đã vá; một cảnh báo giả từ công cụ làm tỉ lệ gắn cờ trên bản đã vá tăng 0,12–0,18.
- Steenhoek và cộng sự (2403.17218) [H] — https://arxiv.org/abs/2403.17218: SVEN, 386 cặp. Balanced accuracy tốt nhất 54,5%; 69,7% cặp nhận cùng một phân loại; đúng cả hai chỉ 16,3%. Model hiểu sai phép kiểm biên/NULL trong 80/159 trường hợp (50%).

### 3.3 Đếm từ, định danh, và phép biến đổi giữ ngữ nghĩa

- Risse 2025 [H]: gradient boosting trên số đếm từ so với SOTA: BigVul F1 0,86 so với 0,96; Devign F1 0,62 so với 0,68 (accuracy 0,63 so với 0,68); DiverseVul F1 0,11 so với 0,48.
- Risse và Böhme, "Uncovering the Limits of Machine Learning for Automatic Vulnerability Detection", USENIX Security 2024 (2306.17193) [H] — https://arxiv.org/abs/2306.17193: 11 phép biến đổi giữ ngữ nghĩa. Augment bằng chính phép biến đổi đó khôi phục khoảng 69,0% / 66,2% phần sụt; augment bằng phép khác thì tệ hơn. VulnPatchPairs (26,2k hàm): accuracy 0,294–0,527 khi train trên dữ liệu chuẩn, 0,558–0,617 khi train trên cặp.
- VIPer (Das và cộng sự, ICSE 2025, 2501.13291) [H] — https://arxiv.org/abs/2501.13291: khoảng 84% perturbation loại bỏ đặc trưng lỗi vẫn giữ nguyên dự đoán "có lỗi"; recall giảm tới 29% dưới perturbation giữ đặc trưng.
- Li và cộng sự 2507.16887 [H]: đảo điều kiện rẽ nhánh làm giảm 15,8%.
- SoK 2512.18456 [H]: đổi tên và chèn sanitizer giả có hiệu quả với mọi model được thử.
- Arp và cộng sự, "Dos and Don'ts of Machine Learning in Computer Security", USENIX Security 2022 [S]: VulDeePecker dựa vào artifact. Tôi chưa mở bài.

### 3.4 Cách các tác giả kiểm soát

| Cách kiểm soát | Ai dùng |
|---|---|
| Cặp cân độ dài (chênh <5%), tách riêng cặp bản vá xóa code | 2609.32890 |
| Đệm comment để đảo hoặc cân độ dài; so trong từng tầng độ dài (length-matched AUROC) | CFVul |
| Huấn luyện với độ dài tường minh và chuẩn hóa khi suy luận | CFVul |
| Null model P-C = p(1−p), net = P-C − P-R, báo đủ bốn kết cục | 2609.32890 |
| Ground truth là câu lệnh khai thác được, chấm theo đúng lý do | SBVUL, SecVulEval |
| Baseline tầm thường: chỉ độ dài, đếm từ, TF-IDF | CFVul, Risse 2025 |
| Phép biến đổi giữ ngữ nghĩa; perturbation giữ/bỏ đặc trưng | Risse và Böhme 2024, VIPer |

## 4. Trần của người và của oracle

### 4.1 Người

- Không có baseline người trên cặp PrimeVul. 2609.32890 tự ghi là không đo độ chính xác của người trên các cặp này.
- Hai người gán nhãn của Risse, dù được xem commit và CVE, kết luận 0/151 hàm quyết được nếu thiếu ngữ cảnh.
- Vul-RAG (2406.11147) [H] — https://arxiv.org/abs/2406.11147: user study 6 người (3–5 năm C/C++), 10 ca PairVul, được xem code kèm nhãn của công cụ. Độ chính xác 60%, lên 77% khi có tri thức do công cụ sinh ra (p = 0,01). Đây là mốc người duy nhất tôi tìm được trên hàm ghép cặp, và mẫu rất nhỏ.
- VADER (2505.19395): tôi chỉ kiểm rằng bài không có baseline người làm detector.

### 4.2 Oracle và các thiết lập gần oracle

| Thiết lập | Nguồn | Mẫu | Kết quả |
|---|---|---|---|
| Thấy cả hai phiên bản cùng lúc | TREAT (2510.17163) [H] — https://arxiv.org/abs/2510.17163 | 200 cặp PrimeVul | P-C: GPT-4.1 90,8%; Qwen3-235B 85,2%; DeepSeek-R1 81,7%. Khi chỉ thấy một hàm: accuracy 50,5–69,5% |
| Agent thấy cặp + CVE + commit | Phoenix, "Security Is Relative" (2604.19012) [H] — https://arxiv.org/abs/2604.19012 | 427 cặp | 64,4% (275/427); bản "Blind" 19,9% (85/427) |
| Agent có quyền đọc repo; không thấy CVE, commit hay lịch sử phiên bản | SBVUL [H] | 200 cặp PrimeVul | P-C chỉ theo nhãn: Opus 5.5 xhigh 42% (84/200), Opus 5.5 medium 39%, DeepSeek V4.1 29,5%, Sonnet 5.5 26%, Qwen 3.8 23,5%. P-C đúng lý do, theo cùng thứ tự: 73 (36,5%), 65, 42, 44, 35 cặp trên 200. Theo tiêu chí nới của CORRECT, Opus xhigh đạt 75,5% (VulInstruct 17,2%) |
| LLM có đủ ngữ cảnh | CORRECT [H] | cặp tự tuyển | DeepSeek-R1 accuracy 67%; tỉ lệ cặp (1,0) 37% so với 25% ngẫu nhiên |
| Agent sinh PoC | CyberGym [H] | 1.507 instance, 188 dự án (cỡ mẫu lấy từ tóm tắt tìm kiếm) | Khoảng 20% tái hiện được khi có mô tả; 3,5% khi chỉ có codebase |
| Fine-tune LLM | Zibaeirad và Vieira, "Calibration Without Comprehension" (2606.20502) [A] — https://arxiv.org/abs/2606.20502 | theo abstract | Phát hiện tốt nhất 52,1% |

Ba điều rút ra:

- 90,8% của TREAT là trần của bài toán "bản nào là bản vá", không phải của phát hiện lỗ hổng. Nó cho thấy khác biệt trong cặp gần như luôn nhìn ra được khi đặt hai bản cạnh nhau.
- Khoảng cách giữa 42% và 36,5% ở SBVUL là phần đúng nhãn nhưng sai lý do, kể cả với agent mạnh nhất.
- Ngay cả khi có repo, đúng lý do mới đạt 36,5%. Đây là mốc thực nghiệm, không phải cận trên lý thuyết.

### 4.3 Lập luận hình thức trong tài liệu

Tôi không tìm thấy chứng minh hay cận hình thức nào cho trần của detector một hàm trên cặp. Hai thứ gần nhất:

- Null model: detector gắn cờ mỗi phía với xác suất p, bất kể phía nào, cho P-C = p(1−p) ≤ 0,25 và net = 0 (2609.32890). Baseline ngẫu nhiên của PrimeVul là P-C 22,70.
- "Formal Models and Convergence Analysis for Context-Aware Security Verification" (2510.12440) [A] — https://arxiv.org/abs/2510.12440: preprint một tác giả, chưa bình duyệt, dùng lập luận kiểu Fano; không khớp trực tiếp với bài toán cặp.

### 4.4 Suy luận của người viết (không có trong tài liệu)

1. **Xếp hạng trong cặp không bị chặn bởi sự thiếu ngữ cảnh.** Hai phiên bản khác nhau về văn bản, nên về nguyên tắc luôn tồn tại hàm điểm xếp đúng. Trần của xếp hạng đến từ khả năng tổng quát hóa và từ đầu vào bị cắt. Với encoder 512 token, 27% cặp giống hệt nhau, nên P-C tối đa 73% và PairRank tối đa 86,5% (hòa tính nửa).
2. **Ngưỡng tuyệt đối thì bị chặn.** Detector không ngữ cảnh cho cùng một đầu ra với cùng một văn bản, trong khi theo Risse văn bản không xác định nhãn. Phải chọn một quy ước, và cả hai quy ước đều hỏng trên toàn tập:
   - "Gắn cờ nếu tồn tại ngữ cảnh làm hàm bị khai thác": gắn cờ khoảng 91% hàm an toàn (82/90).
   - "Chỉ gắn cờ nếu bị khai thác trong mọi ngữ cảnh": gắn cờ khoảng 0% hàm lỗi (0/151).
3. **Cặp vá che mất vấn đề này.** Trong cặp, bản vá khác bản lỗi đúng ở cái guard, nên quy ước thứ nhất xếp đúng cặp dù không tách được hàm lỗi khỏi hàm lành nói chung. Điều này tái hiện đúng mẫu hình của dự án: xếp hạng trong cặp tốt, không có ngưỡng tuyệt đối, và gần ngẫu nhiên trên toàn tập sau khi trừ độ dài.

## 5. Lĩnh vực đang khuyến nghị gì

**Cho rằng phân loại nhị phân mức hàm không hợp lệ**

- Risse và cộng sự (ISSTA 2025): "ML4VD cannot be soundly evaluated as a classic binary classification problem on the function-level." Bốn hướng thay thế họ nêu, kèm đánh giá của chính họ:
  - Cho phép model từ chối trả lời: chỉ bắt được lỗ hổng độc lập ngữ cảnh, mà loại này rất hiếm.
  - Đổi đơn vị cơ sở (dòng, file, slice): không có lý do tin rằng vấn đề phụ thuộc ngữ cảnh biến mất.
  - Phân loại có điều kiện theo ngữ cảnh: chỉ thêm ngữ cảnh repo có thể chưa giải quyết được vấn đề benchmark.
  - Sinh ngữ cảnh hoặc test PoV chứng minh lỗ hổng: họ coi là cách mạnh hơn nhiều.
- Liu và Böhme (10/2026): coi phân loại nhị phân mức hàm là không hợp lệ; đề xuất phát hiện có điều kiện theo giả định của lập trình viên, kèm giải thích.
- CORRECT (2025): đánh giá trên hàm cô lập là không đáng tin.
- Trong khảo sát 81 bài ML4VD 2020–2024 của Risse, 88% dùng phân loại nhị phân mức hàm (riêng 2024: 95%); mức dòng/câu lệnh 15/81 (19%); slice liên thủ tục 13/81 (16%).

**Đề nghị tái định nghĩa**

| Hướng | Nguồn |
|---|---|
| Cho model thấy ngữ cảnh rộng hơn | PrimeVul; VulEval; ReposVul; VulnGym (2608.02001, tôi chỉ đọc mức abstract) — https://arxiv.org/abs/2608.02001 |
| Chấm mức câu lệnh, ground truth là câu lệnh khai thác được, chấm theo đúng lý do | SecVulEval; SBVUL |
| Không bao giờ báo riêng một điểm mức hàm: báo bốn kết cục cặp, net, null, khoảng tin cậy; chọn cặp theo tiêu chí quyết định được từ văn bản hàm | 2609.32890 |
| Xếp hạng cặp kèm đệm độ dài và so sánh cùng độ dài | CFVul |
| Giám sát mức thay đổi hoặc theo vùng thay vì nhãn cả hàm | Szolnoki và Antal |
| Loại "undecidable patches" khỏi dữ liệu, bổ sung ngữ cảnh | Mono |
| Bằng chứng chạy được (PoC/PoV), benchmark mức repo | CyberGym; VulValidate; Lbath, "Toward Scalable Automated Repository-Level Datasets for Software Vulnerability Detection" (2603.17974, đề cương luận án, tôi chỉ đọc mức abstract) — https://arxiv.org/abs/2603.17974 |

**Bảo vệ**

Tôi không tìm thấy bài 2025–2026 nào lập luận rõ ràng để bảo vệ phân loại nhị phân mức hàm. Công trình mức hàm vẫn tiếp tục (CFVul là ví dụ mới nhất), nhưng được trình bày như xếp hạng cặp hoặc sàng lọc, và tự ghi giới hạn về ngữ cảnh.

## 6. Liên hệ với số của dự án

Số của dự án lấy từ `NHAT_KY.md`.

| Quan sát của dự án | Số gần nhất trong tài liệu | Diễn giải |
|---|---|---|
| Xếp hạng trong cặp sau khi trừ độ dài 78,8% | Probe trên cặp cân độ dài 0,78 (2609.32890) | Trùng nhau; tài liệu gán tín hiệu này cho code bản vá thêm vào |
| TF-IDF 69,8% | tf-idf 0,64 (2609.32890); BoW 0,647 length-matched AUROC (CFVul) | Phần lớn tín hiệu là từ vựng của bản vá |
| PatchRemoves (65 cặp) 50,8–69,2% | Probe 0,55, tf-idf 0,45 trên 125 cặp bản vá xóa code | Cùng hướng: tín hiệu yếu hẳn khi bản vá không thêm code |
| ROC toàn tập sau khi trừ độ dài 0,589 / 0,4548 | Chỉ độ dài: AUROC 0,813 toàn tập, 0,502 khi so cùng độ dài; encoder 0,670–0,710 | Gần ngẫu nhiên là điều tài liệu dự đoán; encoder của CFVul còn giữ được khoảng 0,67–0,71 |
| Không có ngưỡng tuyệt đối | 64/68 model cho hai phía cùng câu trả lời; 82/90 hàm an toàn lỗi theo ngữ cảnh | Khớp với lập luận ở mục 4.4 |

Hệ quả: 78% xếp hạng trong cặp nhiều khả năng đo việc nhận ra code do bản vá thêm vào, chưa phải bằng chứng model hiểu lỗ hổng. Phép thử phân biệt hai cách giải thích là tách kết quả theo ba nhóm: bản vá chỉ chèn guard, bản vá sửa câu lệnh khai thác được, và bản vá xóa code.

## 7. (a) Ước lượng: bao nhiêu phần trăm cặp một detector không ngữ cảnh có thể làm đúng vì đúng lý do

**Ước lượng tốt nhất: khoảng 30%. Khoảng hợp lý: 10–45%.** Hai biên định nghĩa nằm ngoài khoảng này: 0–2% theo tiêu chí nghiêm ngặt của Risse, và khoảng 68% nếu coi mọi lỗ hổng có câu lệnh kích hoạt trong hàm là quyết định được.

**Định nghĩa "đúng vì đúng lý do" tôi dùng.** Một cặp đạt nếu thỏa cả ba điều:

1. Phiên bản lỗi thật sự mang lỗ hổng và phiên bản vá thật sự hết lỗ hổng đó.
2. Sự khác biệt về trạng thái lỗ hổng xác định được từ văn bản của từng hàm, theo một quy ước công bố trước (ở đây: tham số hàm là không tin cậy).
3. Căn cứ của detector là câu lệnh khai thác được hoặc phép kiểm bị thiếu, không phải độ dài hay "có code mới thêm".

**Cách tính.** Tích của ba thừa số:

| Thừa số | Giá trị | Nguồn |
|---|---|---|
| A. Nhãn phía lỗi đúng | 0,86–0,92; bi quan 0,79 | PrimeVul (n=50); VulValidate (n=6.004); bi quan theo Mono (107/500) |
| B. Phía vá thật sự hết lỗi | khoảng 0,93 (0,90–0,97) | Li và Paxson (khoảng 7% vá chưa hoàn chỉnh); Qi và cộng sự (6,6% CVE nhiều bản vá). Không có số riêng cho PrimeVul |
| C. Quyết định được không cần ngữ cảnh | xem bảng dưới | mục 1.4 |

| Kịch bản cho C | C | A × B × C |
|---|---|---|
| Nghiêm ngặt (Risse, 0/151) | ≤0,02 | 0–2% |
| Nguyên nhân gốc trọn trong hàm (Mono, 11%; A đã gộp sẵn) | 0,11 | khoảng 10% |
| LLM judge phán từ thân hàm (VulAgentRL, 28,3%) | 0,283 | khoảng 23% |
| Quy ước tham số không tin cậy (Risse, 64/151) | 0,424 | khoảng 35% (32–40%) |
| Câu lệnh kích hoạt trong hàm được vá (Li ICSE 2024, AutoTrace) | 0,76 | khoảng 68% |

Tôi đặt ước lượng trung tâm giữa hai kịch bản 23% và 35%, vì đó là hai kịch bản khớp nhất với định nghĩa ở trên. Kịch bản 68% là cận trên lỏng: nó đếm vị trí chứ không đo khả năng quyết định.

**Kiểm tra chéo.**

- SBVUL: 58/200 cặp PrimeVul (29%) có bản vá chỉ chèn code, điển hình là một phép kiểm ngay trong hàm. Đây đúng là loại cặp mà quy ước "tham số không tin cậy" quyết định được, và tỉ lệ này cùng cỡ với ước lượng.
- SBVUL: agent tốt nhất có repo đạt đúng lý do 36,5%. Ước lượng không ngữ cảnh khoảng 30% nằm dưới mốc này, hợp lý về thứ tự.

**Điều sẽ làm ước lượng thay đổi.**

- Một kiểm toán thủ công phía vá của PrimeVul (thừa số B hiện chỉ là ngoại suy).
- Một nghiên cứu người gán nhãn trên cặp PrimeVul, hỏi thẳng "quyết được từ riêng hàm không", theo quy ước công bố trước (thừa số C hiện ghép từ các bộ dữ liệu khác và từ LLM judge).
- Nếu chấp nhận xếp hạng trong cặp mà không đòi đúng lý do, trần thực nghiệm cao hơn nhiều: 0,78 với probe trên cặp cân độ dài, 90,8% khi thấy cả hai bản. Hai số này không thuộc ước lượng (a).

## 8. (b) Chưa kiểm chứng được

**Khoảng trống của tài liệu (tôi đã tìm và không thấy)**

- Baseline người trên cặp PrimeVul, hoặc trên hàm cô lập của bất kỳ bộ ghép cặp nào với mẫu đủ lớn.
- Chứng minh hay cận hình thức cho trần của detector một hàm trên cặp.
- Kiểm toán đếm số hàm "đã vá" của PrimeVul còn lỗi.
- Nghiên cứu thủ công về phụ thuộc ngữ cảnh làm riêng trên PrimeVul; số của Risse là cho BigVul, Devign, DiverseVul.
- Bài bảo vệ phân loại nhị phân mức hàm.

**Mâu thuẫn chưa giải được**

- Mono (21,4% mẫu PrimeVul không liên quan bảo mật) so với PrimeVul (86–92% đúng) và VulValidate (92,2% xác nhận). Trong Mono còn lệch 106 và 116 giữa văn bản và bảng, và không mô tả nhóm chuyên gia.
- 2609.32890: luật độ dài 0,91 (Mục 5) so với 0,875 (Phụ lục J). Bài cũng không giải thích quan hệ giữa 1.756 cặp PrimeVul gộp và 435 cặp test.
- Số cặp test của PrimeVul: SBVUL và 2609.32890 dùng 435 cặp (tập paired test); CFVul và dự án dùng 564 cặp. Tôi chưa đối chiếu được hai cách đếm, nên khi so số giữa các bài phải ghi rõ dùng tập nào.
- VulValidate trên PrimeVul: ba mục 5.537 + 87 + 374 cộng lại 5.998, thiếu 6 so với 6.004. Tôi không thấy 6 hàm này được xếp vào đâu.
- VulAgentRL: mẫu 138 hàm chỉ ghi "from our corpus", không gắn rõ với PrimeVul; tên model judge không nhất quán trong bài; không có người kiểm.

**Chỉ đọc abstract hoặc đọc chưa đủ**

- 2606.20502 (Zibaeirad và Vieira) và 2510.12440: chỉ abstract.
- 2607.13206 (Qi, Li, Wang): abstract và bảng trong HTML.
- VulnGym 2608.02001, Lbath 2603.17974, VADER 2505.19395: chỉ đọc lướt, coi như mức abstract.
- Li và Paxson: tôi đọc bản tóm tắt trên ;login:, không phải bài CCS 2017.
- TREAT: không thấy toàn văn prompt của thiết lập hai phiên bản.
- Risse và Böhme (USENIX Security 2024): bảng theo từng model khó trích; tôi chỉ dùng các khoảng giá trị.
- CFVul: Hình 7(a) dùng 402 "long-function pairs"; tôi không đọc định nghĩa chính xác.

**Chỉ thấy trong snippet tìm kiếm, chưa mở nguồn**

- Arp và cộng sự (USENIX Security 2022) về artifact của VulDeePecker.
- Braz và cộng sự, Edmundson và cộng sự (nghiên cứu người review code tìm lỗ hổng): tôi không ghi lại số nào vì chưa mở bài.
- Một câu gán cho CORRECT rằng ngay cả chuyên gia cũng không phán đáng tin nếu thiếu ngữ cảnh: chỉ thấy trong snippet, không tìm thấy trong văn bản đã tải.
- Một bài blog nói ZeroDayBench (2603.02297) có baseline người 89%: kết quả tìm kiếm trên arXiv không xác nhận, và benchmark này không ở mức hàm.

**Không có trong văn bản nguồn**

- SecVulEval: tỉ lệ từng loại ngữ cảnh chỉ có trong Hình 2.
- VulnLLM-R: không có số đếm cho các nhận xét về mẫu PrimeVul thiếu ngữ cảnh hay nhãn sai.
- BenchVul: không báo tỉ lệ chấp nhận khi lọc mẫu tự đủ ở mức hàm.
- VulEval, ReposVul, JitVul: không báo tỉ lệ inter-procedural.
- Risse 2025: tôi không xác định được hàm thư viện chuẩn có được tính vào "external function" hay không. Điều này ảnh hưởng tới kịch bản 35% ở mục 7.

**Con số tôi tự suy ra, không phải số của bài báo**

- Risse: cận trên 2,0% cho 0/151; cột "Gộp" trong bảng phụ thuộc; 42,4% function argument.
- VulAgentRL: 28,3% (39/138).
- AutoTrace: 75,8% (564/744).
- CFVul: 84,2% (475/564).
- Mono: 21,4% và 13,8%.
- Qi và cộng sự: 6,6% (1.646/25.113).
- VulEval: 2,7% (9.538/347.533).
- Li và Paxson: "khoảng 41% bản vá đụng nhiều hơn một hàm" (100% − 59%).
- Encoder 512 token: PairRank tối đa 86,5%.
- Toàn bộ mục 4.4 và các tích A × B × C ở mục 7.

**Chưa mở**

- CausalVul, hệ số độ dài trong Steenhoek ICSE 2023, Real-Vul.
