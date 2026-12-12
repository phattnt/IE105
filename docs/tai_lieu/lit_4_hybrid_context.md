# Khảo sát tài liệu 4 — Hướng lai: ngữ cảnh, truy hồi tri thức, phân tích tĩnh + LLM, đa tác tử, định vị → quyết định, từ chối trả lời

Ngày viết: 21/11/2026. Bổ sung cho `../khao_sat_tai_lieu.md` (bản 23/10/2026). Phạm vi 2023 – 11/2026, ưu tiên 2025–2026.

**Câu hỏi.** Ngoài bộ phân loại "một hàm → một nhãn", hướng nào có bằng chứng kiểm chứng được là cải thiện **quyết định theo từng hàm** (C/C++, cặp vulnerable/patched của PrimeVul), và hướng nào chạy được với LLM mở ≤10B trên một GPU 24 GB?

## Cách đọc

- **Nguồn.** Chỉ dùng số từ trang gốc (arXiv abs/HTML, ar5iv). Số nào tôi không tự đọc được từ nguồn gốc đều gắn nhãn mức đọc. Không điền chỗ trống bằng trí nhớ.
- **Mức đọc** (ghi ở cột "Tin cậy"):
  - `TV` — đọc toàn văn HTML.
  - `TV*` — toàn văn nhưng trang bị cắt ở 100.000 ký tự, phần cuối/phụ lục chưa đọc.
  - `A` — chỉ đọc abstract.
  - `S` — chỉ thấy qua tóm tắt của công cụ tìm kiếm, chưa mở bài.
  - `ĐL` — số do một bài khác chạy lại, độc lập với tác giả gốc.
- **Tin cậy.**
  - `Cao`: số đọc từ bảng của bài, nhất quán nội bộ, có đối chứng trong bài hoặc nguồn độc lập ủng hộ.
  - `TB`: đọc từ bài, một nguồn, chưa ai chạy lại.
  - `Thấp`: chỉ abstract / tóm tắt tìm kiếm, có dấu hiệu bất thường, hoặc bài đã rút.
- **Giới hạn.** Tôi đọc qua công cụ trích xuất (một mô hình trả lời câu hỏi trên nội dung trang), không tự soát từng bảng trong PDF. `TV*` chỉ đánh dấu các trang tôi biết chắc bị cắt; có thể còn trang khác.
- **Metric cặp.** P-C: đúng cả hai; P-V: gắn cờ cả hai; P-B: cho qua cả hai; P-R: đảo ngược. Net (VP-S) = P-C − P-R. Mốc ngẫu nhiên theo khảo sát cũ của dự án: P-C 22,7%, P-R 24,7%. Tập test cặp PrimeVul có 435 cặp.

## 0. Kết luận nhanh

1. **Trong các bài đã đọc, không bài nào chạy đối chứng ngữ cảnh giả / không liên quan.** Đối chứng gần nhất là "3 callee ngẫu nhiên" của PacVD: F1 66,14, ngang với đưa mọi callee (66,18), so với 60,89 khi không có ngữ cảnh và 69,09 của phương pháp đề xuất.
2. **Thêm ngữ cảnh thô lúc suy luận cho kết quả không nhất quán hoặc âm** ở năm nguồn độc lập (JitVul, 2604.08417, CPRVul, VulEval, Reva).
3. **RAG tri thức không chuyển sang mô hình mở.** Vul-RAG đạt trung bình 0,20 trên cặp PrimeVul qua 22 mô hình 3–32B. Knowledge base "oracle" dựng từ chính tập test đạt trung bình 0,51, tối đa 0,73 — đó là cỡ của hiệu ứng rò rỉ.
4. **Phân tích tĩnh + LLM xác minh từng cảnh báo** là họ duy nhất có chạy lại độc lập trong công nghiệp (lọc 94–98% FP, recall 0,75–0,88). Đơn vị quyết định là cảnh báo có đường đi liên hàm, không phải cặp hàm; mô hình 7–8B làm bước lọc tệ đi (IRIS).
5. **Đa tác tử:** phần tạo khác biệt là vai phán quyết/kiểm chứng. Số công bố giảm mạnh khi bên khác chạy lại với backbone hoặc tập khác (VulTrial 18,6% → 8,0–8,3%); với LLaMA-3.1-8B net chỉ +3,0%.
6. **Định vị → quyết định:** FocusVul — bài duy nhất báo cáo mô hình nhỏ tăng mạnh P-C nhờ vùng học được — đã bị tác giả rút khỏi arXiv. Không bài nào có đối chứng vị trí ngẫu nhiên.
7. **Mô hình quyết định nhỏ tách vul khỏi benign tốt hơn nhiều so với tách khỏi bản vá của chính nó:** AUC 0,731 so với 0,564 (2611.16565). Trùng với quan sát của dự án.
8. **Không có bước nhảy 2026 cho quyết định theo hàm giá rẻ.** Các mốc cao nhất không rò rỉ: SBVul 42% (Opus 5.5 xhigh + truy cập repo, 200 cặp), ReasonVul 40,0%, VulAgentRL 37,8% (7B nhưng cần 4×H100 và teacher Opus 4.7). ObliVul 59,7% chưa đáng tin.

## 1. Ngữ cảnh cho quyết định

### 1a. Thêm ngữ cảnh lúc suy luận, không huấn luyện

| Bài | URL | Thiết lập | Baseline → kết quả | Đối chứng, chạy lại | Tin cậy |
|---|---|---|---|---|---|
| PacVD ("Context-Enhanced Vulnerability Detection Based on LLM") | https://arxiv.org/abs/2504.16877 | NVD-New, C/C++, 623 mẫu (340 vul / 283 non-vul). Callee trong 3 tầng gọi, tóm lược bằng Joern ở 4 mức A1–A4. GPT-4o, DeepSeek-R1/V3, CodeLlama-34b | F1 không ngữ cảnh → tốt nhất: DeepSeek-R1+CoT 60,89 → 69,09; GPT-4o+IC 60,93 → 68,88 (Acc 43,81 → 52,53; recall ≈ 98,5); CodeLlama-34b+BP 55,97 → 67,48 (Acc 47,27 → 63,45). Âm: A4 kém A3 (66,67 so với 69,09); CodeLlama+CoT ở A2 F1 29,09; DeepSeek-V3 few-shot ở A3 F1 7,41 | **Có đối chứng chọn ngẫu nhiên** (RS-C: 3 callee ngẫu nhiên, để nguyên): F1 66,14 so với 66,18 khi đưa mọi callee (DeepSeek-R1+CoT); GPT-4o+IC: 65,75. Với CodeLlama-34b, RS-C F1 48,78, thấp hơn không ngữ cảnh. Không có ngữ cảnh giả. Không có metric cặp | TB cho số đọc; Thấp cho kết luận "chọn lọc hơn ngẫu nhiên" (xem nhận xét 2) · TV |
| CORRECT | https://arxiv.org/abs/2504.13474 | 2.000 cặp, 364 dự án, 99 CWE (MoreFixes / PrimeVul / ReposVul); đánh giá trên 400 cặp. Ngữ cảnh = callee + macro, global, khai báo kiểu, import; độ sâu 2; cflow + Joern; trung bình 13.249 token ngữ cảnh so với 1.574 token hàm. 13 mô hình, có Qwen2.5-7B/14B/32B, Llama-3.1-8B, các bản R1-distill, DeepSeek-R1, o3-mini. LLM-judge chấm cả lập luận | Không ngữ cảnh: accuracy 0,50–0,55, không tăng theo kích thước mô hình. Có ngữ cảnh (strict): DeepSeek-R1 67%, mô hình nhỏ ≈ 60%; tỉ lệ cặp đúng (1,0) tối đa 37% so với 25% ngẫu nhiên; (1,1) ≈ 10%. o3-mini high so với medium tăng < 0,05. "Patch ignored": 37,5% (không reasoning) → 9,5% (reasoning) | Không có ngữ cảnh không liên quan. Giá trị từng mô hình chỉ nằm trong hình. Một bản R1-distill 7B bị loại do đầu ra bất thường | TB · TV* |
| VulEval | https://arxiv.org/abs/2404.15596 | 4.196 CVE, 232.239 hàm C/C++. Phụ thuộc trích bằng cflow. "Upper" = phụ thuộc liên quan lỗ hổng lấy từ bản vá (oracle). "Pred" = phụ thuộc truy hồi (Jaccard hoặc edit similarity) | F1 mức hàm → Upper → Pred, chia ngẫu nhiên: CodeBERT 39,30 → 42,43 → 37,34; CodeT5 42,47 → 44,04 → 39,02; UniXcoder 29,03 → 40,48 → 37,46; LineVul 40,41 → 41,71 → 38,16; PDBERT 41,64 → 42,82 → 37,38; PILOT 39,64 → 23,98 → 21,33; ChatGPT 12,03 → 14,25 → 12,66; CodeLlama-7B 1,74 → 4,36 → 3,91. Chia theo thời gian: mọi F1 < 20 (CodeBERT 4,74 → 9,27 → 6,75; PDBERT 9,20 → 19,09 → 6,83) | Retriever ngẫu nhiên chỉ có ở tác vụ truy hồi (Pre@1 56,90 so với Jaccard 69,70), không có ở tác vụ phát hiện. Với phụ thuộc truy hồi, 5/6 mô hình fine-tune giảm F1 so với mức hàm (chia ngẫu nhiên) | Cao · TV |
| SecVulEval | https://arxiv.org/abs/2505.19828 | Nhãn "ngữ cảnh cần" do GPT-4.1 sinh từ bản vá + commit message + CVE (đúng 82,98 ± 9,68%) | F1 mức hàm: Claude-3.7 53,89; GPT-4.1 52,25. Mức câu lệnh tốt nhất 23,83. Mô hình hiếm khi nêu đúng ngữ cảnh cần: hàm ngoài 27–37%; định nghĩa kiểu 7–41%; global 6,6–34,5%; tham số hàm 0–5%. Hàm phát hiện được có trung vị 14–33 LoC, hàm bỏ sót 64–71 LoC | **Thân bài không có so sánh phát hiện có/không ngữ cảnh** | TB · TV |
| JitVul | https://arxiv.org/abs/2503.03586 | 879 cặp, 91 CWE, dựng trên PrimeVul. Plain so với Dep-Aug (top-5 caller/callee theo Jaccard) so với ReAct (tác tử tự gọi `get_callers` / `get_callees` / `get_definition`) | pAcc (%), GPT-4o, 4 kiểu prompt: Plain 1,02 / 15,02 / 4,44 / 17,63; Dep-Aug 1,03 / 18,66 / 2,39 / 18,79; ReAct 17,63 / 19,13 / 18,91 / 18,89. GPT-4o-mini: Plain 3,36–11,76; Dep-Aug 2,05–7,27; ReAct 12,61–20,17. **Llama-3.1-8B:** Plain F1 58,05 / pAcc 0,84; ReAct F1 9,09 / pAcc 4,20 (sai định dạng, mặc định benign) | F1 của ReAct thấp hơn Plain 4,15–13,95 điểm. Ngữ cảnh thêm tĩnh không thắng Plain một cách nhất quán. Không có ngữ cảnh không liên quan | Cao · TV |
| "Vulnerability Detection with Interprocedural Context in Multiple Languages" (Lira et al.) | https://arxiv.org/abs/2604.08417 | 509 lỗ hổng ReposVul, **không có mẫu âm** → chỉ đo recall. Code-only so với +callee so với +caller | Accuracy trên C: Haiku 4.5 0,980 / 0,980 / 0,979; Gemini 3 Flash 0,994 / 0,958 / 0,968; GPT-5 Mini 0,905 / 0,843 / 0,795; GPT-4.1 Mini 0,756 / 0,510 / 0,688 | Tác giả kết luận ngữ cảnh liên thủ tục không cải thiện nhất quán và code-only cho kết quả tốt nhất. Không đo FPR, không có distractor | TB (kết quả âm, chỉ recall) · TV |
| Mono | https://arxiv.org/abs/2506.03651 | MegaVul; ngữ cảnh do mono dựng; 13 LLM trên 1.128 cặp | F1 +3–15%; phát hiện theo cặp +1,5–7,2%; DeepSeek-R1 đạt 47% (theo ghi chép của tôi là chỉ số theo cặp; chưa đối chiếu lại bảng) | 89% CVE cần lập luận liên thủ tục; ~16,7% "undecidable"; 31% bản vá không liên quan bảo mật. Không có ngữ cảnh ngẫu nhiên | TB · TV |
| "How Much Does the Harness Matter, and for Whom?" | https://arxiv.org/abs/2610.28802 | Một repo TypeScript + 21 instance C/C++ của CyberGym. Ngữ cảnh CPG từ CodeQL so với prompt tối thiểu và prompt đã kỹ nghệ | Sec-TP so với prompt tối thiểu: Gemma-4-31B 13,0 → 25,5 (+96%); GLM-5.1 30,5 → 42,0; Composer 72,5 → 87,0; GPT-5.5 80 → 80. So với prompt đã kỹ nghệ, ngữ cảnh chỉ giúp Gemma và làm GLM giảm 71,5 → 42,0; FP% của GLM tăng 13,3 → 29,4 | Tác giả tự ghi đối chứng khớp độ dài là việc tương lai. Mẫu nhỏ, phần lớn không phải C/C++ | TB · TV |
| VulContextBench | https://arxiv.org/abs/2609.32601 | Benchmark ngữ cảnh "vàng" cho tác tử | Tác tử xem phần lớn ngữ cảnh vàng nhưng báo cáo ít hơn 37–73 điểm phần trăm (Qwen3-Coder-Next xem 86,3% dòng, dẫn 12,9%) | Chưa đọc thân bài | Thấp · A |

### 1b. Ngữ cảnh đi cùng huấn luyện hoặc tác tử

| Bài | URL | Thiết lập | Baseline → kết quả | Đối chứng, chạy lại | Tin cậy |
|---|---|---|---|---|---|
| LLMxCPG (USENIX Security 2025) | https://arxiv.org/abs/2507.16585 | Qwen2.5-Coder-32B sinh truy vấn CPGQL, QwQ-32B-Preview phân loại trên lát cắt; LoRA r=8; A100 80 GB. Lát cắt bớt 67,84–90,93% code | Số của tác giả: PrimeVul 40/40 Acc 0,725, P 1,0, R 0,45, F1 0,62; SVEN 259 cặp Acc 0,602, R 0,953, F1 0,705; ReposVul Acc 0,634; PKCO-25 Acc 0,600 | Không metric cặp, không lát cắt ngẫu nhiên; ablation lát cắt so với cả hàm (Phụ lục C) chưa đọc. `ĐL`: AEGIS chạy lại trên 435 cặp PrimeVul: Acc 51,15, P-C 28 cặp (6,4%), VP-S 10; CPRVul: Acc 50,36; VulWeaver (Java): P-C 0,30, P-R 0,25 | Thấp cho số gốc (chạy lại ≈ ngẫu nhiên) · TV* |
| VulnLLM-R | https://arxiv.org/abs/2512.07533 | Qwen2.5-7B-Instruct chưng cất lập luận từ DeepSeek-R1 + QwQ-32B; dữ liệu SecCodePLT / SVEN / Juliet / PrimeVul đã lọc / SecLLMHolmes / ARVO. Khung tác tử: call graph CodeQL; ngữ cảnh = các hàm dọc 3 đường gọi ngẫu nhiên từ harness + công cụ lấy hàm theo tên; thử trên 5 dự án AIxCC | Điểm số chỉ nằm trong hình (chưa trích được). Tác giả thừa nhận mô hình hay báo FP do thiếu ngữ cảnh; lấy mẫu song song 1 / 4 / 8 / 16 không cho lợi ích nhất quán | Không có so sánh có/không khung tác tử dạng số. `ĐL` (VULPO, trên ContextVul): VulnLLM-R-7B P-Pass@1 5,08; P-B 89,61; P-V 1,75; P-R 3,57 | Thấp · TV* |
| RepoAudit (ICML 2025) | https://arxiv.org/abs/2501.18160 | Tác tử duyệt repo cho NPD / MLK / UAF; 15 dự án, trung bình 251 KLoC; mỗi lần hỏi LLM một hàm; giới hạn ngữ cảnh gọi K=4; có validator | Claude 3.5 Sonnet: 40 TP / 11 FP (precision 78,43%), 21/21 lỗi đã biết, $2,54/dự án. DeepSeek-R1: 46 TP, 88,46%. o3-mini: 42 TP, 82,35%. Infer: 7 TP / 2 FP. CodeGuru: 0 TP / 18 FP | Bỏ abstraction: TP −47,5%, FP +181,82%, precision 40,38%. Bỏ validator: FP 31 (+245,45%). Không có mô hình nhỏ | TB · TV |
| VulAgent | https://arxiv.org/abs/2509.11523 | GPT-4o, ngữ cảnh Joern; 304/435 cặp có ngữ cảnh | PrimeVul: P-C 17,50 → 28,73; P-R 7,50 → 10,70; VP-S 10,00 → 18,03 (tập con không rõ). Table 1: P-C 26,6, P-R 10,1. SVEN: 20,48 → 26,51 | Không đối chứng. `ĐL` (Reva, LLM mở 27–30B), P-C / P-R: 13,3 / 9,0; 20,2 / 11,3; 14,3 / 8,7 | TB · TV |
| VULPO | https://arxiv.org/abs/2511.11896 | ContextVul: call graph 2 bước, macro, kiểu, global, include; tới 32.768 token. Qwen3-4B; SFT rồi RL | P-Pass@1: 7,45 (gốc) → 14,95 (SFT) → 22,60 (VULPO-4B; P-B 65,77; P-V 5,38; P-R 6,24). DeepSeek-V3.1 22,50; GPT-OSS-120B 22,16 | **Không có ablation có/không ngữ cảnh.** Phần cứng: 4×A100 (SFT) + 8+4 GPU (RL) | TB · TV |
| CPRVul | https://arxiv.org/abs/2602.06751 | Tập cân bằng ≤1.024 token; teacher GPT-4.1 chọn ngữ cảnh và viết lập luận (teacher thấy diff / CVE / commit lúc huấn luyện) | Ngữ cảnh thô **làm giảm** encoder: UniXcoder 56,65 → 54,22; CodeBERT 53,21 → 52,51. Ngữ cảnh đã chọn nhưng không lập luận cũng giảm (55,26 / 52,11). Qwen2.5-32B: đủ 67,78; bỏ selection 65,42; **bỏ reasoning 52,54**. Bản 7B: 62,70 | Không đối chứng ngẫu nhiên; chỉ accuracy, không metric cặp | TB · TV |
| VulAgentRL | https://arxiv.org/abs/2607.26656 | Qwen2.5-Coder-7B + công cụ CPG; teacher Opus 4.7 (chỉ biết lớp CWE, không thấy diff); chia tách theo repo; 4×H100 | P-C: 0-shot 0,066 → SFT 0,264 → +GRPO chỉ thưởng verdict 0,277 → +CWE 0,289 → +evidence grounding 0,378. Opus 4.7: 0,273; GPT-5.5: 0,152. OOD: 0,093 → 0,302 | Không có nhánh "chỉ hàm, không công cụ"; chưa ai chạy lại | TB · TV |
| VulWeaver | https://arxiv.org/abs/2604.10767 | Java, DeepSeek V3.2; ngữ cảnh toàn cục + meta-prompting | P-C 0,55 (đủ) → 0,26 (bỏ ngữ cảnh toàn cục) → 0,12 (thay meta-prompting bằng CoT); P-R 0,01 | Không đối chứng; Java | TB · TV |
| Reva | https://arxiv.org/abs/2610.35829 | Attention probe 0,57M tham số trên hidden state của LLM 27–30B. Prompt có threat model của module, kết quả Semgrep, call site + chữ ký hàm phụ, kiểu / macro. Huấn luyện trên 3.789 cặp train PrimeVul với ranking loss; ~1 s/hàm | Test PrimeVul: Acc 58,9–60,0; **P-C 20,2–22,3; P-R 2,3–3,0** (ensemble 23,2 / 1,8). Hỏi thẳng verdict trên cùng prompt: ngang ngẫu nhiên ở validation, thấp hơn probe 7,4–8,7 điểm ở test | **Bỏ ngữ cảnh repo: −1,0 điểm; chỉ thân hàm: −1,9 điểm; cả hai không có ý nghĩa thống kê.** Không có baseline chỉ-độ-dài; không thử mô hình ≤14B; CV 66,2% so với test 60,0% | TB · TV |
| CTX-Coder (AAAI-26) | doi:10.1609/aaai.v40i2.37087 | Cross-attention lên các hàm ngữ cảnh; mô hình 10B | Theo tóm tắt tìm kiếm: vượt Qwen2.5-14B | Chưa đọc bài | Thấp · S |

### Nhận xét mục 1

1. **Không có đối chứng ngữ cảnh giả.** Gần nhất là RS-C của PacVD, vốn chọn ngẫu nhiên *trong các callee thật*. Bài harness (2610.28802) tự ghi đối chứng khớp độ dài là việc tương lai. Reva chỉ có ablation bỏ ngữ cảnh. Đối chứng "fake context" của dự án chưa có tiền lệ công bố mà tôi tìm được.
2. **Đối chứng ngẫu nhiên duy nhất không ủng hộ việc chọn lọc.** Với DeepSeek-R1+CoT, 3 callee ngẫu nhiên đạt 5,25 trong 8,20 điểm F1 tăng thêm (≈ 64%) và ngang với đưa mọi callee. Hai điểm ngờ thêm, đều là suy luận số học của tôi, bài không nêu:
   - Recall 96–100% với accuracy 52–53% nghĩa là mô hình gắn cờ gần hết. Tập có 54,6% mẫu dương, nên "gắn cờ tất cả" đã cho F1 ≈ 70–71%, cao hơn F1 tốt nhất 69,09. Chỉ CodeLlama-34b (Acc 63,45) vượt mốc tầm thường này.
   - Các bộ precision / recall / accuracy của Table 5 khớp với hai ma trận nhầm lẫn khác cỡ: cột PacVD ≈ 118 dương / 101 âm (N = 219 hoặc gấp đôi), cột RS-C ≈ 43 dương / 49 âm (N = 92 hoặc bội số). Nếu đúng, hai cột không cùng tập mẫu, và so với mốc "gắn cờ tất cả" của chính tập con thì RS-C (+2,4 điểm F1) còn nhỉnh hơn PacVD (−0,9).
3. **Ngữ cảnh thô thêm tĩnh: không nhất quán hoặc âm ở năm nguồn độc lập.**
   - JitVul: Dep-Aug so với Plain gần như không đổi ở GPT-4o (1,02 → 1,03) và giảm ở GPT-4o-mini CoT+FS (11,76 → 4,68).
   - Lira et al.: code-only tốt nhất; GPT-4.1 Mini 0,756 → 0,510 khi thêm callee.
   - CPRVul: UniXcoder 56,65 → 54,22.
   - VulEval: với phụ thuộc truy hồi, 5/6 mô hình fine-tune giảm F1.
   - Reva: bỏ ngữ cảnh chỉ mất 1,0–1,9 điểm, không có ý nghĩa thống kê.
4. **Ngữ cảnh có ích rõ khi đi cùng lập luận được huấn luyện, hoặc tác tử tự truy hồi với mô hình mạnh.** CPRVul: bỏ reasoning mất 15,2 điểm, bỏ selection chỉ mất 2,4. JitVul ReAct nâng pAcc của GPT-4o vanilla 1,02 → 17,63 nhưng F1 giảm, và Llama-3.1-8B sụp (F1 58,05 → 9,09).
5. **Mô hình càng mạnh càng ít lợi từ ngữ cảnh dựng sẵn** (harness: Gemma-4-31B +96%, GPT-5.5 0%).
6. **"Upper" của VulEval là oracle lấy từ bản vá.** Không dùng nó làm bằng chứng cho lợi ích của ngữ cảnh.
7. **Mô hình hiếm khi tự xác định được ngữ cảnh cần** (SecVulEval: tham số hàm 0–5%; VulContextBench: xem 86,3% dòng, dẫn 12,9%).

## 2. Truy hồi tri thức

| Bài | URL | Thiết lập | Baseline → kết quả | Đối chứng, rò rỉ | Tin cậy |
|---|---|---|---|---|---|
| Vul-RAG (v3, TOSEM 2026) | https://arxiv.org/abs/2406.11147 | PairVul: CVE nhân Linux, 2.903 cặp / 1.325 CVE; chia ngẫu nhiên 1:4 **theo cặp**; test 586 cặp / 420 CVE; KB 2.317 cặp / 1.154 CVE. Truy hồi tri thức mức nguyên nhân – cách sửa | Pair accuracy, prompt cơ bản → Vul-RAG: GPT-4o 0,08 → 0,32; Claude 3.5 0,06 → 0,27; Qwen2.5-Coder-32B 0,07 → 0,26; DeepSeek 0,14 → 0,30. RAG mức code 0,05–0,11; fine-tune 0,04 | 420 + 1.154 = 1.574 > 1.325, nên **ít nhất 249 CVE của test cũng có cặp trong KB** (suy luận của tôi; bài không phân tích). Bài nêu một ca truy hồi đúng tri thức cùng CVE mà vẫn FN. FN: 63,2% do không có tri thức liên quan. FP: 52,4% do cách sửa không khớp | TB · TV |
| Revisiting Vul-RAG | https://arxiv.org/abs/2606.04739 | Chạy lại trên PairVul với 15 mô hình mở; L40S 48 GB cho ≤16B | 0,22–0,29. Mô hình nhỏ: DeepSeek-R1-Distill-Llama-8B 0,29; Qwen3-4B 0,25; Qwen3-8B 0,24; Qwen2.5-Coder-3B 0,24; **Qwen2.5-Coder-7B 0,08** | Tác giả tự nhận mức tốt nhất chỉ hơn mốc ngẫu nhiên 0,25 bốn điểm. Không có baseline không truy hồi; không phân tích trùng CVE | TB · TV |
| RRR | https://arxiv.org/abs/2609.37669 | Benchmark hợp nhất trên cặp PrimeVul; 22 mô hình mở 3–32B; KB dựng từ train | Pairwise accuracy trung bình: Vul-RAG 0,20 (tốt nhất 0,22 ± 0,01, Qwen2.5-Coder-14B); VulTriage 0,12 (0,06–0,21); Llama-VD 0,08; SVD-Bench 0,08; GRACE 0,03. Retrieval MRR 0,54 trên PairVul so với 0,35 trên PrimeVul | **KB "oracle" dựng từ chính tập test: trung bình 0,51, tối đa 0,73** (Qwen3.6-27B); Llama3.2-3B chỉ 0,13. Bảng không có hàng LLM thuần. Tác giả kết luận hiệu năng RAG đã công bố không chuyển giao | Cao · TV |
| CLEAR | https://arxiv.org/abs/2608.03134 | gpt-4o-mini; đồ thị tri thức dựng chỉ từ train | P-C 19,17; P-V 4,62; P-B 67,67; P-R 8,55. Bỏ đồ thị: P-C 8,08, **P-R 40,18**. Truy hồi mức instance: 4,62. Backbone khác (Table 4), P-C / P-R: gpt-5-mini 27,48 / 7,85; gemini-3.1-flash-lite 21,48 / 13,39; gpt-4.1-nano 21,25 / 18,48; gemini-2.5-flash 19,40 / 22,40 | Không kiểm trùng CVE train–test. Baseline họ chạy lại trên gpt-4o-mini: Vul-RAG 8,78 (P-R 10,39), VulTrial 8,31. Net phụ thuộc mạnh vào backbone: −3,0 đến +19,6 | TB · TV |
| ReasonVul | https://arxiv.org/abs/2605.18153 | Phi-4 (14B) + Llama-4-Scout-17B + DeepSeek-V3; RAG trên luật CERT C và ReposVul; tranh luận nhiều vòng | PairAcc 40,00; FPR 40,23. Bỏ abductive 24,60; bỏ inductive (RAG ReposVul) 31,95; bỏ deductive 35,00; tác tử đơn 20,92–27,81. Số vòng (validation): 21,67 → 26,46 → 30,42 | Có nói đã lọc trùng nhưng không kiểm ở mức CVE. Không có cấu hình toàn mô hình nhỏ. Chưa ai chạy lại | TB · TV |
| VulTriage ("Triple-Path Context Augmentation") | https://arxiv.org/abs/2605.09461 | GPT-4o; truy hồi cơ sở CWE + CFG/DFG diễn đạt bằng lời + giải thích | 435 cặp: P-C 147 (33,8%) / P-V 207 / P-B 52 / P-R 29. Ablation trên 131 cặp: 55 → 42 / 45 / 42 khi bỏ từng nhánh | **Không lặp lại trên mô hình mở.** `ĐL`: RRR 0,06–0,21; Reva: P-C 14,0–26,0 với P-R 6,9–8,3 | Thấp cho khả năng chuyển giao · TV |
| VulInstruct | https://arxiv.org/abs/2511.04014 | Đặc tả an toàn. "General": rút từ 1.338 cặp CORRECT có trước mốc test PrimeVul. "Domain": rút lúc chạy từ 173.070 CVE của NVD, chỉ lấy CVE công bố trước CVE đích. DeepSeek-V3; chấm kiểu CORRECT (lenient) với GPT-5 làm judge | DeepSeek-V3: CoT P-C 3,9 → 17,2 (VP-S 1,4 → 7,4; F1 19,5 → 45,0). Bỏ domain: 14,2 (VP-S 1,0). Bỏ general: 16,2 (VP-S 3,7). Backbone khác: DeepSeek-R1 18,9 → 22,8 (VP-S 4,4 → 13,7); GPT-OSS-120B 15,9 → 17,6; Claude Sonnet 4 3,2 → 6,9 | Có kiểm soát thời gian ở mức CVE (loại CVE đích và CVE sau nó). Cùng bảng: Vul-RAG 2,5; VulTrial 6,6 (DeepSeek-V3) và 12,3 (GPT-4o, moderator đã fine-tune); GPTLens 13,0. Metric có chấm lập luận nên **không so trực tiếp** với P-C ở bài khác. Không có mô hình nhỏ | TB · TV |

### Nhận xét mục 2

1. **Có và không có truy hồi.** Mức tăng lớn (0,06–0,14 → 0,26–0,32) chỉ thấy trên PairVul, tức một nguồn dữ liệu (nhân Linux) chia theo cặp. Trên cặp PrimeVul với mô hình mở, Vul-RAG trung bình 0,20, dưới mốc ngẫu nhiên 22,7% của dự án.
2. **Rò rỉ.**
   - PairVul: trùng CVE giữa test và KB là gần như chắc chắn theo số đếm (suy luận của tôi).
   - RRR định lượng trần rò rỉ: 0,20 → 0,51 trung bình, 0,73 tối đa khi KB chứa tập test.
   - Phoenix (mục 4) rò rỉ trực tiếp qua mô tả CVE và commit message.
   - VulInstruct là bài duy nhất tôi thấy có kiểm soát thời gian ở mức CVE.
3. **Mô hình ≤10B.** Trên PairVul: Qwen2.5-Coder-7B 0,08; R1-Distill-Llama-8B 0,29 (ngẫu nhiên 0,25). Không có bằng chứng dương nào ở cỡ này.
4. **Truy hồi tác động lên P-R nhiều hơn P-C** ở CLEAR (P-R 40,18 → 8,55 trong khi P-C 8,08 → 19,17), và kết quả đảo dấu theo backbone.

## 3. Phân tích tĩnh + LLM xác minh theo sink / cảnh báo

| Bài | URL | Thiết lập | Baseline → kết quả | Đối chứng, ghi chú | Tin cậy |
|---|---|---|---|---|---|
| IRIS (ICLR 2025) | https://arxiv.org/abs/2405.17238 | Java, 120 lỗ hổng. LLM suy ra source/sink cho CodeQL rồi lọc đường đi. Ngữ cảnh xác minh: ±5 dòng quanh source/sink, ≤10 bước đường đi | Số lỗ hổng phát hiện (FDR): CodeQL 27 (90,03%); +GPT-4 55 (84,82%); +Llama-3 8B 41 (95,55%; F1 0,058); +DeepSeekCoder 7B 52 (95,40%) | Bước LLM lọc đường đi **cải thiện precision với mô hình lớn, làm tệ đi với mô hình nhỏ** | Cao · TV |
| LLift (OOPSLA 2024) | https://arxiv.org/abs/2308.00245 | Lỗi UBI trong nhân Linux; GPT-4; lấy hàm theo nhu cầu; ~7.000 token/ca | Random-1000: 26 dương, 13 đúng (precision 50%); recall 100% trên lỗi đã biết. Ablation F1: prompt đơn giản 0,13 → thiết kế đầy đủ 0,93 | Không có mô hình mở | TB · TV (ar5iv) |
| BugLens (ASE 2025) | https://arxiv.org/abs/2504.11711 | Cảnh báo taint của Suture trên nhân Linux; lập luận nhiều bước có hướng dẫn; ~$0,10/ca | Precision 0,10 → 0,72 ở recall 1,00 (24 TP; FP 227 → 9). o3-mini F1 0,94; DeepSeek-R1 0,77 | Prompt đơn giản: F1 0,24 (FN 18); Claude 51 FP, DeepSeek 42 FP. Không có mô hình nhỏ | TB · TV |
| KNighter (SOSP 2025) | https://arxiv.org/abs/2503.09002 | LLM sinh checker Clang Static Analyzer từ 61 bản vá; tác tử triage | 39 checker hợp lệ; FP rate 32,2% sau triage; triage: 7 TP / 22 FP / 50 TN / 0 FN. 92 lỗi nhân mới, 30 CVE | Tác giả coi việc cho LLM quét trực tiếp là quá đắt | TB · TV |
| LLM4FPM | https://arxiv.org/abs/2411.03079 | **Qwen2.5-32B chạy cục bộ**; lát cắt chính xác quanh cảnh báo; 4,7 s/cảnh báo | Juliet F1 88,65–93,48 → 97,21–99,75. Dự án thật: loại 37/43 FP | Không có mô hình ≤10B | TB · TV |
| LLM4PFA | https://arxiv.org/abs/2506.10322 | GPT-4o-mini; rút ràng buộc theo từng hàm dọc call trace + Z3 kiểm tính khả thi đường đi. 364 cảnh báo, 45 lỗi thật (kernel / OpenSSL / Libav) | Lọc 72–96% FP, giữ 42/45 lỗi (recall 0,93) | Bỏ ngữ cảnh lặp: tỉ lệ lọc FP 0,26 so với 0,71 | TB, có `ĐL` ở hàng dưới · TV |
| Nghiên cứu công nghiệp ở Tencent | https://arxiv.org/abs/2601.18844 | 433 cảnh báo C/C++ nội bộ (76% là FP); chạy lại nhiều kỹ thuật | Prompt cơ bản loại 26–52% FP (accuracy 0,40–0,55). LLM4SA 84–96%. LLM4PFA 94–98% với recall 0,75–0,88 | Bộ phát hiện học sâu gần như vô dụng (Devign accuracy 0,44; LineVul recall 0). Lỗi dồn vào hàm dài hơn trung bình ~96 dòng | Cao (chạy lại độc lập) · TV |
| ZeroFalse | https://arxiv.org/abs/2510.02534 | Java + CodeQL; prompt chuyên theo CWE | gpt-oss-20b (3,6B active): F1 0,884 (OWASP) và 0,904 (cảnh báo thật); prompt chung chỉ 0,523 | Mô hình lớn hơn không đồng đều tốt hơn. Java | TB · TV |
| "Sifting the Noise" | https://arxiv.org/abs/2601.22952 | 50 cảnh báo C/C++ từ OSS-Fuzz, cộng OWASP; tác tử duyệt repo | OSS-Fuzz: tác tử F1 95,5 so với LLM một prompt 51,6; một prompt với ngữ cảnh oracle vẫn 51,6; bỏ điều hướng liên tệp 62,5. OWASP: FP rate còn 6,3%, giữ 77,7% TP | Ngữ cảnh oracle đưa một lần không giúp; vòng lặp tác tử mới giúp | TB · TV |
| OpenAnt | https://arxiv.org/abs/2606.19149 | Lọc reachability (giảm tới 97%) → LLM → kiểm chứng đối kháng → exploit trong sandbox; $230–443/dự án | Phễu OpenSSL: 15.232 → 390 → 49 → 28 → 3 → 1. Tổng: 376 gắn cờ → 190; 75,8% trong số đó xác nhận động | Không đo recall | TB · TV |
| ObliVul (preprint) | https://arxiv.org/abs/2610.11801 | Cảnh báo CPG + "safety obligations" do Qwen2.5-Coder-7B khôi phục + kiểm chứng phản thực + bộ gộp huấn luyện trên cặp train PrimeVul | **Tự báo cáo** P-C 59,72; P-V 27,73; P-B 0; P-R 12,56 trên 422 cặp. Bỏ structured semantics 7,58; bỏ counterfactual validation 14,22 | **Dấu hiệu bất thường:** baseline LineVul của chính bài đạt P-C 33,89 (mọi nơi khác 0–1,6%); không nêu tên analyzer; có nhắc "random forest"; bảng mâu thuẫn nội bộ; không có chi phí; baseline không cùng giao thức | Thấp · TV |
| "Look Here, Then Decide" | https://arxiv.org/abs/2611.16565 | Intern-Decision-4B (Qwen3.5-4B fine-tune), chấm bằng một forward pass. Bộ dò deterministic (incomplete-fix miner + shape localizer) quyết định chỗ nhìn. 9,8 quyết định/giây trên RTX 4090 | **AUC 0,731 (vul so với benign) nhưng 0,564 (vul so với bản vá của chính nó; CI 0,52–0,61).** Mô hình 1–8B khác: 0,50–0,62. Hai tầng 4B+27B: 0,57. Ngưỡng 0,5: recall 15%, FPR 6% | Điểm không được hiệu chỉnh (xác suất nêu trung bình 0,35 so với tỉ lệ thật 0,005); tác giả chỉ dùng để xếp hạng. Top-25 trúng 21% (1,4× ngẫu nhiên). 187 phát hiện memory-safety trên >4.000 dự án, xác nhận bằng ASan + mô hình mạnh hơn + người | Cao cho kết quả âm trên cặp · TV |
| PathAgent (NeurIPS 2026 poster) | chưa có URL gốc đã đọc | Tác tử kiểm tính khả thi đường đi | Theo tóm tắt tìm kiếm: loại 79% FP, recall 0,94 | Chưa đọc | Thấp · S |
| LATTE; GPTScan | https://arxiv.org/abs/2310.08275 ; https://arxiv.org/abs/2308.03314 | Binary; smart contract | Lệch mục tiêu (không phải mã nguồn C/C++ theo hàm) | Chưa đọc | Thấp · S |

### Nhận xét mục 3

1. **Thiết kế có cấu trúc quan trọng hơn việc "hỏi LLM".** Prompt đơn giản cho F1 0,13–0,24; thiết kế đầy đủ cho 0,93–0,94 (LLift, BugLens). Ở Tencent, prompt cơ bản loại 26–52% FP, kỹ thuật kiểm tính khả thi đường đi loại 94–98%.
2. **Recall trên code thật.** LLM4PFA giữ 42/45 lỗi; chạy lại ở Tencent giữ 0,75–0,88, tức mất 12–25% lỗi thật. Recall tổng còn bị chặn bởi analyzer gốc (IRIS: CodeQL một mình thấy 27/120).
3. **Khả thi với "một hàm + ngữ cảnh hạn chế + mô hình nhỏ cục bộ":**
   - Các kỹ thuật trên cần cảnh báo có source / sink / đường đi và call trace liên thủ tục. Với hàm PrimeVul rời, chỉ làm được quy tắc nội hàm.
   - Bằng chứng duy nhất ở cỡ 7–8B là IRIS (Java) và nó âm. Mô hình cục bộ nhỏ nhất có kết quả dương là gpt-oss-20b (Java) và Qwen2.5-32B (C/C++). Tôi không tìm thấy đánh giá ≤10B nào trên cảnh báo C/C++.
   - Trên cặp PrimeVul chỉ có ObliVul, hiện chưa đáng tin. Reva đưa kết quả Semgrep vào prompt và ablation bỏ ngữ cảnh không có ý nghĩa.
   - "Bộ dò xác định + mô hình 4B quyết định" (2611.16565) cho AUC 0,564 trên cặp.
4. **Triển khai thật dựa vào xác nhận bằng thực thi** (ASan, exploit trong sandbox), không dựa vào điểm của mô hình.

## 4. Đa tác tử, tranh luận, phiên toà

| Bài | URL | Thiết lập | Baseline → kết quả | Đối chứng, chạy lại | Tin cậy |
|---|---|---|---|---|---|
| VulTrial (kèm số GPTLens trong cùng bảng) | https://arxiv.org/abs/2505.10961 | Phiên toà nhiều vai (có code author, moderator, review board); 435 cặp PrimeVul | Số cặp P-C / P-V / P-B / P-R. GPT-4o: CoT 40 / 43 / 323 / 29; GPTLens 44 / 241 / 122 / 28; VulTrial 81 / 179 / 125 / 50 (18,6%); moderator fine-tune trên 50 cặp: 96 / 154 / 134 / 51 (22,1%). **LLaMA-3.1-8B:** CoT 4 / 3 / 425 / 3; GPTLens 80 / 158 / 103 / 94; VulTrial 89 / 120 / 150 / 76 (P-C 20,5%; net +3,0%) | Ablation vai: bỏ moderator 32 / 37 / 338 / 28; bỏ code author 63 / 277 / 52 / 43; bỏ moderator + review board 9 / 407 / 5 / 14. Thêm vòng làm giảm: 96 → 87 → 81. Fine-tune vai khác làm giảm (54, 52, 72; cả bốn: 45). `ĐL`: 8,31 (CLEAR, gpt-4o-mini); 8,0 (MAVUL); 0,16 (VulWeaver, Java) | Cao cho số gốc; Thấp cho khả năng chuyển giao · TV* |
| MAVUL | https://arxiv.org/abs/2510.00317 | GPT-4o; 200 cặp JitVul; tác tử có công cụ + architect | P-C 17,5; **P-R 33,5** (net −16,0). Bỏ công cụ 9,0; bỏ architect 3,5. Số vòng: 3,5 → 10,0 → 17,5 | DeepSeek-R1 gọi công cụ đúng rất ít. Hàng baseline CoT in là 1,5 / 7,5 / 24,0 / 67,0 (đáng ngờ) | TB · TV |
| AEGIS | https://arxiv.org/abs/2603.20637 | DeepSeek-V3.1; tìm manh mối → lát cắt Joern → kiểm chứng biện chứng (dialectical) → audit; $0,093/mẫu | P-C 122 (28,0%); P-R 63; VP-S 59; FPR 36,8 | Bỏ cấu trúc biện chứng: P-C 57. Bỏ audit: P-C 94, FPR 60,9. Top-1 recall của manh mối: 16,3% (chỉ LLM) → 71,3% (có lát cắt Joern). **Không có manh mối ngẫu nhiên; không thử backbone khác** | TB · TV* |
| Phoenix | https://arxiv.org/abs/2604.19012 | Đa tác tử; tác tử 1–2 thấy cả hai phiên bản + mô tả CVE + commit message | 64,4% so với cấu hình "Blind" 19,9% | **Rò rỉ đã xác nhận**; con số sạch là 19,9% | Cao (là rò rỉ) · TV |
| SBVul | https://arxiv.org/abs/2611.06135 | Hai tác tử: (1) đề cử câu lệnh nghi vấn, được read / grep repo; (2) kiểm chứng: confirm / rule out / uncertain. 200 cặp PrimeVul có câu lệnh lỗi kiểm tay | P-C: **Qwen 3.8-27B 23,5%** (47 / 36 / 107 / 10); DeepSeek V4.1 Flash 29,5%; Sonnet 5.5 26%; Opus 5.5 39%; **Opus 5.5 xhigh 42%** (84 / 103 / 8 / 5) | **Không có ablation, không có ứng viên ngẫu nhiên.** Ứng viên vẫn được "confirm" ở 23–61% hàm đã vá. Qwen: ~5 phút/hàm | TB · TV |
| MetaVul | https://arxiv.org/abs/2610.40721 | Tìm kiếm tự động harness prompt, chỉ dùng thân hàm | GPT-4o: P-C 74 → 103 trên 435 (17,0% → 23,7%); FPR 0,54 → 0,33. Held-out: +5,6 đến +25,8 điểm | Không có mô hình ≤14B | TB · TV |
| ReasonVul | https://arxiv.org/abs/2605.18153 | Ba kiểu lập luận abductive / inductive / deductive tranh luận (chi tiết ở mục 2) | PairAcc 40,00; tác tử đơn 20,92–27,81 | Xem mục 2 | TB · TV |

### Nhận xét mục 4

1. **Vai phán quyết / kiểm chứng tạo khác biệt.** VulTrial bỏ moderator: 81 → 32. AEGIS bỏ cấu trúc biện chứng: 122 → 57. Thêm vai hay thêm vòng không đơn điệu: giảm ở VulTrial, tăng ở MAVUL và ReasonVul.
2. **Hệ đa tác tử chuyển P-B thành P-V nhiều hơn thành P-C.** GPTLens 241/435 cặp bị gắn cờ cả hai; VulTrial 179; Opus 5.5 xhigh 103/200. Khớp quan sát của dự án là LLM zero-shot gắn cờ cả hai hàm của cặp.
3. **Với mô hình 8B:** VulTrial P-C 20,5% nhưng P-R 17,5%, net +3,0%. GPTLens net −3,2%.
4. **Chạy lại độc lập thấp hơn nhiều** so với số gốc (8,0–8,3% so với 18,6%). Các lần chạy lại dùng backbone rẻ hơn hoặc tập khác, nên đây không phải lặp lại nguyên trạng.
5. **Tìm kiếm prompt chỉ trên thân hàm** (MetaVul) cho +6,7 điểm P-C trên GPT-4o, cùng cỡ với nhiều hệ đa tác tử.

## 5. Định vị dẫn dắt phát hiện

| Bài | URL | Thiết lập | Baseline → kết quả | Đối chứng, ghi chú | Tin cậy |
|---|---|---|---|---|---|
| FocusVul ("Learning to Focus: Context Extraction for Efficient Code Vulnerability Detection with Language Models") | https://arxiv.org/abs/2505.17460 | CodeBERT học "vùng liên quan lỗ hổng" từ dòng diff của 6.443 cặp train PrimeVul → lát cắt Joern → fine-tune bộ phát hiện | Số ở v1, P-C không / có FocusVul: CodeBERT 6,91 → 26,04; CodeT5 1,38 → 28,34; StarCoder2-7B 6,44 → 18,85; Llama-3.1-8B 7,13 → 28,49 (P-R 1,08). VDS@0,5 của CodeBERT: 89,80 → 53,24 | **ĐÃ RÚT.** v2 (08/07/2025) và v3 (14/07/2025) bị tác giả rút với ghi chú "Due to fundamental errors in the methodology, I have to withdraw this paper". Không có vùng ngẫu nhiên, không có cận oracle. Ablation "vùng học lúc train, heuristic lúc test" cho F1 thấp hơn cả không cắt (CodeBERT 16,90 so với 18,39) | **Không dùng làm bằng chứng** · TV (v1) |
| Steenhoek et al. | https://arxiv.org/abs/2311.04109 | Câu lệnh lấy từ danh sách API / toán tử cố định, đánh dấu (Mark) hoặc chèn lên đầu (Prepend); bộ dữ liệu cũ, nhãn nhiễu | Prepend cải thiện 11/16 thiết lập (tối đa +9,57 F1). Mark cải thiện 7/16 và có thể sụp (CodeT5 trên Devign: 4,67) | Không đối chứng ngẫu nhiên; không metric cặp | TB · TV (ar5iv) |
| AEGIS (phần manh mối) | https://arxiv.org/abs/2603.20637 | Manh mối do LLM đề xuất, lát cắt Joern quanh manh mối | Nhiều manh mối hơn thì tệ hơn: k = 2 / 3 / 10 → P-C 122 / 112 / 93 | Không có manh mối ngẫu nhiên | TB · TV* |
| SBVul (thống kê nhãn) | https://arxiv.org/abs/2611.06135 | 200 cặp có câu lệnh lỗi kiểm tay | **Chỉ 37% câu lệnh lỗi thật bị bản vá thay đổi; ở 56% hàm, bản vá không đụng câu lệnh lỗi nào** | Không có ứng viên ngẫu nhiên | TB · TV |
| "Look Here, Then Decide" (phần định vị) | https://arxiv.org/abs/2611.16565 | Bộ dò deterministic chọn chỗ nhìn, mô hình 4B quyết định | Bộ dò gắn cờ 39% trong 75 hàm CVE; top-25 trúng 21% (1,4× ngẫu nhiên); AUC trên cặp 0,564 | Chỉ so với ngẫu nhiên ở mức xếp hạng, không ở mức gợi ý dòng | TB · TV |
| Registered report 2507.20977 | https://arxiv.org/abs/2507.20977 | Java repair; thiết kế có gợi ý vị trí lệch ±2 / 4 / 8 dòng | **Chưa có kết quả** | Tóm tắt tìm kiếm ghi nhầm giả thuyết thành kết luận | Thấp · TV |
| LOVA | https://arxiv.org/abs/2410.15288 | Highlight từng dòng theo chỉ số rồi đọc attention để định vị | Là bài định vị, không đo tác động lên quyết định mức hàm | Chưa đọc | Thấp · S |

### Nhận xét mục 5

1. **Không tìm thấy bài nào đưa điểm dòng học được vào bộ phát hiện kèm đối chứng vị trí ngẫu nhiên.** Kết luận này dựa trên hai lượt tìm chuyên biệt và các bài định vị → quyết định đã đọc ở trên; thiếu bằng chứng không có nghĩa là không tồn tại.
2. **Sau khi FocusVul bị rút, không còn bằng chứng dương nào** cho chuỗi "vùng học được → cắt → phát hiện" với mô hình nhỏ.
3. **Vì sao gợi ý dòng khó tách cặp** (diễn giải của tôi từ số của SBVul): phần lớn câu lệnh lỗi vẫn nguyên trong hàm đã vá, nên gợi ý trỏ vào câu lệnh lỗi sẽ trỏ cùng một chỗ ở cả hai hàm. Cái phân biệt hai hàm thường là phần được thêm vào, không phải câu lệnh lỗi.
4. **Nhiều manh mối hơn làm giảm kết quả** (AEGIS), và kiểu chèn gợi ý ảnh hưởng mạnh (Steenhoek: Prepend ổn hơn Mark).

## 6. Dự đoán chọn lọc, từ chối trả lời, điểm vận hành precision cao

| Bài | URL | Thiết lập | Kết quả | Ghi chú | Tin cậy |
|---|---|---|---|---|---|
| "Beyond Confidence" | https://arxiv.org/abs/2610.21248 | Devign; 7 mô hình tới Qwen2.5-Coder-7B; 13 tín hiệu bất định | AUARC 0,681–0,754. Hiệu chỉnh giảm ECE 12,9% → 2,2% nhưng **AUARC không đổi**; lỗi tự tin cao vẫn còn | Devign có nhãn nhiễu; không phải dữ liệu cặp | TB · TV |
| "Calibration Without Comprehension" | https://arxiv.org/abs/2606.20502 | Cặp từ nhân Linux; có nhãn abstain; fine-tune Qwen3-4B | Coverage 36,9% → 80–96%, nhưng accuracy tổng tốt nhất 52,1% (+2,1 điểm so với ngẫu nhiên) | Không báo cáo selective accuracy hay đường risk–coverage | TB · TV |
| "Look Here, Then Decide" | https://arxiv.org/abs/2611.16565 | Như mục 3 | Ngưỡng 0,5: recall 15% ở FPR 6%. Xác suất nêu trung bình 0,35 so với tỉ lệ thật 0,005 | Tác giả khuyến nghị chỉ dùng điểm để xếp hạng | Cao · TV |
| 2605.23243 | https://arxiv.org/abs/2605.23243 | Chỉ đọc abstract | Mô hình frontier có FPR 10–50%; một mô hình chuyên biệt đạt precision 0,904, FPR 9,7% | Chưa đọc thân bài | Thấp · A |
| "When to Answer and When to Defer" (ICSE-NIER 2026) | https://arxiv.org/abs/2605.19369 | Khung ước lượng bất định + hiệu chỉnh + abstain rồi gọi công cụ | Abstract không có số. Tóm tắt bên thứ ba nêu >90% selective accuracy ở 80% coverage, nhưng cho defect prediction | Không rõ có đánh giá vulnerability detection hay không | Thấp · A |
| Mono | https://arxiv.org/abs/2506.03651 | MegaVul; phân loại CVE theo phạm vi lập luận cần | Chỉ 11% CVE không cần lập luận liên thủ tục; ~16,7% "undecidable" | Cho biết cỡ của phần "bằng chứng cục bộ đủ" | TB · TV |
| Protocol effects | https://arxiv.org/abs/2609.32890 | 68 mô hình | F1 đi theo tỉ lệ gắn cờ (ρ 0,86), không theo độ đúng cặp (0,16); 37/68 mô hình không phân biệt được với null | Đã có trong khảo sát cũ; lần này chỉ kiểm lại abstract | TB · A |

### Nhận xét mục 6

1. **Không tìm thấy bài nào đánh giá bộ phát hiện "chỉ trả lời khi bằng chứng cục bộ đủ" bằng đường risk–coverage trên dữ liệu cặp.**
2. **Hiệu chỉnh không cải thiện xếp hạng.** ECE giảm nhưng AUARC đứng yên, nên abstain theo độ tự tin không tách được lỗi.
3. **Điểm vận hành precision cao.** Số liệu thật duy nhất tôi có là 15% recall ở 6% FPR (mô hình 4B). Với VD-S (FNR ở FPR 0,5%), sau khi FocusVul bị rút tôi không còn kết quả cải thiện nào đáng tin.
4. **Phần quyết định được từ một hàm có thể rất nhỏ:** theo Mono, 11% CVE là nội hàm.

## 7. Có bước nhảy nào trong 2026 không?

| Hệ | P-C trên cặp PrimeVul | Mô hình, tài nguyên | Ghi chú |
|---|---|---|---|
| SBVul (11/2026) | 42% (Opus 5.5 xhigh); 23,5% (Qwen 3.8-27B); 200 cặp | Tác tử có truy cập repo; Qwen ~5 phút/hàm | Không ablation |
| ReasonVul (05/2026) | 40,00; FPR 40,23 | Phi-4 14B + Llama-4-Scout-17B + DeepSeek-V3 | Chưa ai chạy lại |
| VulAgentRL (07/2026) | 37,8% | Qwen2.5-Coder-7B; 4×H100; teacher Opus 4.7 | SFT riêng đã đạt 26,4% |
| VulTriage (05/2026) | 33,8% (GPT-4o) | API | Chạy lại trên mô hình mở: 6–26% |
| AEGIS (03/2026) | 28,0% | DeepSeek-V3.1; $0,093/mẫu | Một backbone |
| CLEAR (08/2026) | 19,17 (gpt-4o-mini); 27,48 (gpt-5-mini) | API | Net −3,0 đến +19,6 theo backbone |
| MetaVul (10/2026) | 23,7% (GPT-4o) | Tìm kiếm prompt, chỉ thân hàm | Không mô hình nhỏ |
| Reva (10/2026) | 20,2–22,3; P-R 2,3–3,0 | LLM 27–30B + probe 0,57M tham số; ~1 s/hàm | Rẻ nhất, ít đảo ngược nhất |
| ObliVul (10/2026) | 59,72 trên 422 cặp | Qwen2.5-Coder-7B + analyzer không nêu tên | Chưa đáng tin |
| "Look Here, Then Decide" (11/2026) | AUC 0,564 vul so với bản vá | Qwen3.5-4B fine-tune; RTX 4090 | Kết quả âm trên cặp; giá trị nằm ở xếp hạng + ASan |

Trả lời:

- **Cho quyết định theo hàm giá rẻ: không.** Mốc không rò rỉ tăng từ khoảng 34–38% lên 40–42%, nhưng nhờ mô hình frontier có truy cập repo (SBVul) hoặc tổ hợp mô hình 14B+17B+API (ReasonVul).
- **Bước tiến với mô hình ≤10B đến từ huấn luyện, không từ ngữ cảnh.** VulAgentRL: 6,6% → 26,4% (SFT) → 37,8% (GRPO có thưởng evidence grounding), với 4×H100 và teacher Opus 4.7.
- **Số công bố co lại khi bên khác chạy lại** (đổi sang mô hình mở, backbone rẻ hơn hoặc tập khác): VulTriage 33,8% → 6–26%; Vul-RAG 0,26–0,32 (PairVul) → 0,20 (cặp PrimeVul); VulTrial 18,6% → 8,0–8,3%.
- **Phát hiện lỗi thật ở quy mô lớn dựa vào xác nhận bằng thực thi**, tức là né bài toán phân loại theo hàm: 187 phát hiện xác nhận bằng ASan (2611.16565); OpenAnt xác nhận động 75,8% số còn lại sau lọc.
- **Chỉ qua tóm tắt tìm kiếm, chưa kiểm chứng:** chung kết AIxCC (08/2025) tìm 54/63 lỗ hổng cấy và 18 lỗi thật; CyberGym bản gốc ≈ 20% cho tổ hợp tốt nhất, CyberGym-E2E (06/2026) 66,2% end-to-end với GPT-5.4; Project Glasswing quét >1.000 dự án mã mở và báo cáo 23.019 vấn đề, 6.202 mức cao / nghiêm trọng (số từ báo chí thứ cấp, tôi không tìm thấy mô tả quy trình xác nhận).

## 8. Đối chiếu với khảo sát cũ (`khao_sat_tai_lieu.md`)

**Xác nhận lại được từ nguồn gốc:** VulTrial 81 / 96 và bỏ moderator 32; AEGIS 122 / 57 và 16,3% → 71,3%; VulTriage 147; VulAgent 17,5 → 28,7; MAVUL 17,5 / 33,5; CPRVul 56,7 → 54,2; VulAgentRL 6,6 / 26,4 / 37,8; VULPO 22,6; Phoenix rò rỉ; ReasonVul 40,0; CLEAR 19,2 → 8,1 và gpt-5-mini 27,48; RRR 0,20 → 0,51–0,73; JitVul; VulInstruct 17,2 / VP-S 7,4.

**Cần bổ sung hoặc thận trọng hơn:**

- VulTriage 33,8% nên ghi kèm số chạy lại trên mô hình mở (6–26%).
- LLMxCPG chạy lại trên 435 cặp chỉ đạt P-C 6,4%.
- VulInstruct dùng metric có chấm lập luận, không so trực tiếp với P-C thông thường.
- Dòng "VulInstruct đặc tả so với CVE thô +5,3" và "838 mẫu": tôi không tìm thấy trong bản arXiv v1 đã đọc hết.
- Không thêm FocusVul vào khảo sát như một bằng chứng; bài đã rút.
- RASM-Vul chưa kiểm lại.

## 9. Tổng hợp

### (a) Ba hướng có bằng chứng kiểm chứng mạnh nhất

**1. Xác minh theo cảnh báo với lập luận có cấu trúc (phân tích tĩnh + LLM).**

- Bằng chứng: BugLens precision 0,10 → 0,72 ở recall 1,00; LLM4PFA lọc 72–96% FP, giữ 42/45 lỗi; LLM4FPM với Qwen2.5-32B cục bộ loại 37/43 FP.
- Mức kiểm chứng: cao nhất trong khảo sát này, vì có chạy lại độc lập trong công nghiệp (94–98% FP bị loại, recall 0,75–0,88).
- Yêu cầu: analyzer sinh cảnh báo có source / sink / đường đi; call trace liên thủ tục; prompt nhiều bước hoặc SMT; mô hình cỡ GPT-4o-mini, o3-mini, 20–32B cục bộ.
- Hạn chế: đo trên cảnh báo, chưa ai đo trên cặp PrimeVul một cách đáng tin; mô hình 7–8B làm bước lọc tệ đi (IRIS).

**2. Huấn luyện có giám sát theo cặp, kèm lập luận hoặc chứng cứ.**

- Bằng chứng: VulAgentRL 6,6% → 26,4% → 37,8% (7B, chia tách theo repo); VULPO-4B 7,45 → 14,95 → 22,60; CPRVul bỏ reasoning mất 15,2 điểm; Reva (probe + ranking loss) P-C 20,2–22,3 với P-R 2,3–3,0.
- Mức kiểm chứng: ablation trong từng bài, chưa ai chạy lại. Các điểm dữ liệu độc lập cùng chiều: chưng cất lập luận không có mục tiêu theo cặp chỉ đạt 5,08 (VulnLLM-R-7B do VULPO đo); fine-tune chỉ với nhãn gần như không giúp (Vul-RAG: 0,04; 2606.20502: +2,1 điểm; 2611.16565: AUC 0,564).
- Yêu cầu: vết lập luận từ teacher (Opus 4.7, GPT-4.1, DeepSeek-R1); RL cần 4×H100 hoặc 4×A100 + 12 GPU; biến thể probe chỉ cần forward pass và một probe 0,57M tham số nhưng mới được thử ở 27–30B.

**3. Kiểm chứng có cấu trúc đối kháng sau khi khoanh manh mối.**

- Bằng chứng: AEGIS 28,0% (bỏ biện chứng 122 → 57; audit giảm FPR 60,9 → 36,8); VulTrial 18,6–22,1% (bỏ moderator 81 → 32); SBVul 23,5% với mô hình mở 27B, 42% với Opus 5.5 xhigh; ReasonVul 40,0%.
- Mức kiểm chứng: ablation trong bài; chạy lại độc lập với backbone hoặc tập khác cho số thấp hơn nhiều (VulTrial 8,0–8,3%). Không bài nào có manh mối ngẫu nhiên.
- Yêu cầu: backbone mạnh (DeepSeek-V3.1, GPT-4o, Opus 5.5); nhiều lượt gọi mỗi hàm ($0,093/mẫu ở AEGIS; ~5 phút/hàm ở SBVul với 27B); Joern hoặc truy cập repo.

**Không đủ bằng chứng để xếp vào nhóm này:** thêm ngữ cảnh thô (mục 1), RAG tri thức trên mô hình mở (mục 2), gợi ý dòng / cắt theo vùng học được (mục 5), hiệu chỉnh hoặc abstain (mục 6).

### (b) Khả thi với mô hình cục bộ ≤10B và khoảng 30 GPU-giờ trên L4

Các ước lượng thời gian dưới đây là ước lượng thô của tôi, không phải số từ bài.

| Hướng | Chạy được ≤10B, ~30 giờ L4? | Bằng chứng ở cỡ này | Đánh giá |
|---|---|---|---|
| Probe trên hidden state + ranking loss theo cặp (kiểu Reva, thuộc hướng 2) | Có. Khoảng 8.500 forward pass, cỡ vài giờ | Chỉ có ở 27–30B; chưa có baseline chỉ-độ-dài | **Khả thi nhất.** Cùng họ với Tier 1 probing của dự án; cần thêm đối chứng độ dài |
| SFT / QLoRA theo cặp có vết lập luận từ teacher (giai đoạn SFT của hướng 2) | Có về bộ nhớ; thời gian tuỳ độ dài chuỗi. Cần API teacher để sinh vết | VulAgentRL SFT 26,4% (7B, nhưng trên 4×H100, có công cụ CPG); VULPO SFT 14,95 (4B) | Khả thi một phần: chỉ SFT, không RL |
| Xác minh theo cảnh báo trong phạm vi hàm + lát callee (hướng 1) | Chạy được (chỉ suy luận) | Âm hoặc không có: IRIS 7–8B làm lọc tệ đi; không có đánh giá ≤10B trên C/C++ | Chạy được, bằng chứng yếu |
| Kiểm chứng đối kháng nhiều vai với 8B (hướng 3) | Chạy được trên tập con; đủ 870 hàm thì vượt ngân sách | VulTrial + LLaMA-3.1-8B: P-C 20,5%, P-R 17,5%, net +3,0% | Chạy được nhưng lợi ích gần bằng 0 |
| Vul-RAG với ≤10B | Chạy được | Qwen2.5-Coder-7B 0,08; trung bình 0,20 trên cặp PrimeVul | Không đáng làm |
| RL (GRPO) với công cụ; tác tử repo với mô hình frontier; xác nhận bằng thực thi | Không | 4×H100; ~5 phút/hàm với 27B; hạ tầng build + sandbox | Ngoài ngân sách |

Gợi ý thứ tự ưu tiên (nhận định của tôi):

1. Giữ và báo cáo đối chứng "fake context" của dự án: chưa bài nào có, và các kết quả âm ở mục 1 cho thấy hiệu ứng ngữ cảnh thật có thể nhỏ.
2. Đặt mục tiêu theo cặp (ranking loss) lên trước việc thêm ngữ cảnh: đây là chỗ duy nhất có bằng chứng dương với chi phí thấp.
3. Nếu thử gợi ý dòng lần nữa, thêm đối chứng vị trí ngẫu nhiên và trỏ vào phần *khác nhau giữa hai hàm*, không chỉ câu lệnh lỗi.

### (c) Chưa kiểm chứng được

- **FocusVul:** mọi con số (bài đã rút vì lỗi phương pháp; không rõ lỗi cụ thể là gì).
- **ObliVul 59,72%:** nhiều dấu hiệu bất thường; chưa có mã, chưa ai chạy lại.
- **PacVD:** suy luận của tôi rằng các cột Table 5 không cùng tập mẫu; chênh lệch giữa mức tăng nêu trong văn bản và trong bảng.
- **Vul-RAG / PairVul:** mức trùng CVE giữa test và KB (tôi suy ra ≥ 249 CVE từ số đếm; bài không báo cáo).
- **VulEval:** "phụ thuộc liên quan lỗ hổng" có phải là hàm sửa trong cùng commit hay không (bài không nói rõ; JitVul phê bình điểm này).
- **CORRECT:** giá trị từng mô hình (chỉ có trong hình); phần cuối trang chưa đọc.
- **VulnLLM-R:** điểm số chính (chỉ có trong hình); hiệu quả của khung tác tử.
- **LLMxCPG:** ablation lát cắt so với cả hàm ở Phụ lục C.
- **Mono:** con số 47% của DeepSeek-R1 là chỉ số nào.
- **VulAgent:** tập con dùng cho mức tăng 17,50 → 28,73.
- **VulInstruct:** "đặc tả so với CVE thô +5,3" và "838 mẫu" trong khảo sát cũ.
- **MAVUL:** hàng baseline CoT in bất thường.
- **Reva:** hành vi ở mô hình ≤14B; baseline chỉ-độ-dài.
- **RASM-Vul:** chưa kiểm lại.
- **Chỉ đọc abstract:** VulContextBench (2609.32601), 2605.23243, 2605.19369, Protocol effects (2609.32890, lần này).
- **Chỉ qua tóm tắt tìm kiếm:** CTX-Coder, PathAgent, LATTE, GPTScan, LOVA, kết quả chung kết AIxCC, CyberGym, Project Glasswing, Big Sleep / CodeMender; SoK 2602.07666 chưa đọc.
- **Kết luận "không tìm thấy":** (i) đối chứng ngữ cảnh giả, (ii) đối chứng vị trí ngẫu nhiên cho gợi ý dòng, (iii) risk–coverage trên dữ liệu cặp. Cả ba dựa trên số lượt tìm có hạn.
- **Ước lượng GPU-giờ ở mục (b):** chưa đo.
