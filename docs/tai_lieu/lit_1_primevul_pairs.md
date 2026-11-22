# Khảo sát 1 (21/11/2026): kết quả trên cặp PrimeVul, số đọc từ nguồn gốc

Phạm vi: mọi bài / preprint / model card / leaderboard 2024 → 11/2026 có báo kết quả trên **PrimeVul paired test** (hoặc tập con nêu rõ), hoặc VD-S trên full test. Bổ sung và kiểm lại `khao_sat_tai_lieu.md` (23/10/2026).

## 0. Cách đọc

**Cách làm.** WebSearch + WebFetch, đọc bản HTML arXiv (và PDF ACL của ReVD). WebFetch tóm tắt bằng model nhỏ nên có thể đọc sai; các số quan trọng được kiểm chéo bằng số học (số cặp cộng lại đúng N, tỉ lệ = số nguyên / N, Acc khớp Recall/FPR) hoặc đọc lần hai với yêu cầu trích nguyên văn. Trang arXiv dài hơn 100.000 ký tự chỉ được đọc phần đầu trừ khi ghi khác. Quota WebFetch hết ở cuối phiên, các việc dở nằm ở mục 3.

**Ký hiệu.** P-C / P-V / P-B / P-R = đúng cả hai / gắn cờ cả hai / bỏ cả hai / đảo ngược (% số cặp; số trong ngoặc là số cặp). **Net = P-C − P-R** (tên khác: VP-S). "(suy ra)" = tôi tự tính từ số của bài, bài không công bố số đó. "n/r" = bài không báo.

**Đồng nhất thức dùng để suy ra** (tập cặp cân bằng, chấm theo nhãn): Recall = P-C + P-V; FPR = P-V + P-R; nên **Net = Recall − FPR = 2·Accuracy − 1**. Khi chỉ có Precision P và Recall R: FPR = R(1−P)/P. Mọi Net tính bằng cách này đều ghi "(suy ra)".

**Cờ giao thức.**

| Cờ | Nghĩa |
|---|---|
| `F` | chỉ thân một hàm, mỗi hàm một lượt gọi độc lập |
| `F+KB` | một hàm + tri thức truy xuất không lấy từ repo của hàm (CWE database, KB dựng từ train, luật CERT…) |
| `CTX` | có ngữ cảnh repo (callers/callees/CPG) hoặc tool đọc repo |
| `JUDGE` | chấm bằng LLM-judge đòi đúng nguyên nhân (CORRECT / P-Pass); không so được với chấm theo nhãn |
| `SPLIT` | không phải tập 435 / 564 cặp chuẩn (split riêng hoặc tập con) |
| `LEAK` | lúc chấm có thông tin từ bản vá / CVE / commit, hoặc model nhìn cả hai nửa của cặp |

**Mẫu số, điểm dễ nhầm nhất.**

- Bài gốc PrimeVul: Table III ghi paired test **564** cặp (train 4.354 / dev 562 / test 564; tổng 5.480). Table VIII khớp mẫu số 564: GPT-4 CoT 12,94% = 73/564, 8,33% = 47/564; Random Guess = 128/148/149/139 trên 564 (suy ra), tức là **một lần gieo ngẫu nhiên thực nghiệm**, bài không mô tả cách tính. [PrimeVul](https://arxiv.org/html/2403.18624v2) Table III, VIII.
- Hầu hết bài sau dùng file phát hành v0.1 với **435** cặp test (870 hàm; train 3.789 / valid 480). README của repo chỉ nói v0.1 "only include vulnerabilities that we successfully retrieved their metadata", không ghi số. [GitHub](https://github.com/DLVulDet/PrimeVul). Người review PR NeMo Gym cũng hỏi đúng điểm lệch 435 so với 564 này ([PR #2841](https://github.com/NVIDIA-NeMo/Gym/pull/2841)).
- Các mẫu số khác gặp trong tài liệu: 433 (CLEAR), 430 (MetaVul held-out), 427 (Phoenix), 422 (ObliVul), 419 = 838 mẫu (VulInstruct), 200 (2609.32890, SBVul, TREAT), 131 (ablation VulTriage), 480 (White-Basilisk, suy ra, là tập validation).
- Dự án đang chấm trên 564 cặp (theo `NHAT_KY.md`). So với tài liệu phải ghi rõ mẫu số; cần xác nhận file 564 cặp của ta là file nào.
- Mốc "ngẫu nhiên": gieo đồng xu cân cho kỳ vọng 25% mỗi ô, Net 0. Null "gắn cờ độc lập" với tỉ lệ gắn cờ p: P-C = P-R = p(1−p), Net 0 ([2609.32890](https://arxiv.org/html/2609.32890)).
- Độ nhiễu (tính của tôi): SE(Net) = sqrt((P-C + P-R − Net²)/N). Với P-C 20%, P-R 10%: khoảng 95% là ±5,1 điểm ở N = 435, ±4,4 ở N = 564, ±7,5 ở N = 200. Chênh Net dưới 5 điểm giữa hai bài trên 435 cặp nằm trong nhiễu.

---

## 1. Bảng kết quả

Cột chung: Nguồn (bảng) · Model (tham số) · Input · Huấn luyện · Tập test · P-C · P-V · P-B · P-R · Net · Khác và lưu ý.

### 1.1 Bài gốc PrimeVul (564 cặp, chấm theo nhãn, `F`)

Nguồn: Ding et al., "Vulnerability Detection with Code Language Models: How Far Are We?", ICSE 2025. Tham số model lấy từ Table IV. Net do tôi trừ. F1 và VD-S là trên **full test** (VD-S = FNR tại FPR ≤ 0,5%).

| # | Nguồn (bảng) | Model (tham số) | Input | Huấn luyện | Tập test | P-C | P-V | P-B | P-R | Net | Khác và lưu ý |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 | [PrimeVul](https://arxiv.org/html/2403.18624v2) Table V | CodeT5 (60M) | F | fine-tune PrimeVul train | 564 cặp + full test | 1,06 | 12,94 | 84,75 | 1,24 | −0,18 | F1 19,70; VD-S 89,93 |
| A2 | cùng nguồn, Table V | CodeBERT (125M) | F | fine-tune | như trên | 1,77 | 11,35 | 86,17 | 0,71 | +1,06 | F1 20,86; VD-S 88,78 |
| A3 | Table V | UniXcoder (125M) | F | fine-tune | như trên | 1,60 | 12,06 | 85,11 | 1,24 | +0,36 | F1 21,43; VD-S 89,21 |
| A4 | Table V | StarCoder2 (7B) | F | fine-tune | như trên | 2,30 | 8,16 | 88,30 | 1,24 | +1,06 | F1 18,05; VD-S 89,64 |
| A5 | Table V | CodeGen2.5 (7B) | F | fine-tune | như trên | 3,01 | 10,82 | 84,22 | 1,95 | +1,06 | F1 19,61; VD-S 91,51 |
| A6 | Table VI | UniXcoder + class weight 5 / 20 / 30 / 40 | F | fine-tune | như trên | 1,77 / 0,89 / 2,13 / 1,42 | 18,97 / 25,71 / 18,09 / 22,52 | 78,55 / 72,16 / 78,01 / 74,82 | 0,71 / 1,24 / 1,77 / 1,24 | +1,06 / −0,35 / +0,36 / +0,18 | F1 25,29 / 24,26 / 24,49 / 26,28; VD-S 90,65 / 88,92 / 90,07 / 88,49 |
| A7 | Table VII | UniXcoder + CLR | F | fine-tune + contrastive | như trên | 1,77 | 11,35 | 85,82 | 1,06 | +0,71 | F1 21,73; VD-S 90,07 |
| A8 | Table VII | UniXcoder + CA-CLR | F | fine-tune + class-aware contrastive | như trên | 2,30 | 15,96 | 81,38 | 0,35 | +1,95 | F1 24,46; VD-S 90,50 |
| A9 | Table VIII | GPT-3.5 two-shot | F | không | 564 cặp | 5,67 | 13,83 | 77,84 | 2,66 | +3,01 | |
| A10 | Table VIII | GPT-3.5 CoT | F | không | 564 cặp | 6,21 | 4,79 | 83,51 | 5,50 | +0,71 | |
| A11 | Table VIII | GPT-3.5 fine-tune | F | fine-tune | 564 cặp | 1,24 | 5,32 | 90,96 | 2,48 | −1,24 | fine-tune làm tệ hơn prompt |
| A12 | Table VIII | GPT-4 two-shot | F | không | 564 cặp | 5,14 | 71,63 | 21,45 | 1,77 | +3,37 | |
| A13 | Table VIII | GPT-4 CoT | F | không | 564 cặp | 12,94 | 54,26 | 24,47 | 8,33 | **+4,61** | 73 / 306 / 138 / 47 cặp (suy ra) |
| A14 | Table VIII | Random Guess | – | – | 564 cặp | 22,70 | 26,24 | 26,42 | 24,65 | −1,95 | một lần gieo thực nghiệm |

### 1.2 Một hàm, không truy xuất, không fine-tune trên PrimeVul (`F`; 435 cặp trừ khi ghi khác)

| # | Nguồn (bảng) | Model (tham số) | Input | Huấn luyện | Tập test | P-C | P-V | P-B | P-R | Net | Khác và lưu ý |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 | [VulTrial](https://arxiv.org/html/2505.10961) Table 1 | CoT (prompt của Ding), GPT-3.5 | F | không | 435 | 4,1 (18) | 3,7 (16) | 87,6 (381) | 4,6 (20) | −0,5 | |
| B2 | Table 1 | GPTLens, GPT-3.5 | F | không | 435 | 4,6 (20) | 89,2 (388) | 0,7 (3) | 5,5 (24) | −0,9 | |
| B3 | Table 1 | VulTrial (4 agent), GPT-3.5 | F | không | 435 | 15,6 (68) | 9,2 (40) | 60,9 (265) | 14,3 (62) | +1,4 | cả test tốn $7,46 |
| B4 | Table 1 | CoT, GPT-4o | F | không | 435 | 9,2 (40) | 9,9 (43) | 74,3 (323) | 6,7 (29) | +2,5 | MetaVul Table 2 ghi lại đúng hàng này: P 0,5355; R 0,1908; FPR 0,1655 |
| B5 | Table 1 | GPTLens, GPT-4o | F | không | 435 | 10,1 (44) | 55,4 (241) | 28,0 (122) | 6,4 (28) | +3,7 | |
| B6 | Table 1 | **VulTrial, GPT-4o** | F | không | 435 | 18,6 (81) | 41,1 (179) | 28,7 (125) | 11,5 (50) | **+7,1** | ≈ $32 cho cả test |
| B7 | VulTrial, bảng fine-tune moderator | VulTrial GPT-4o + moderator fine-tune | F | fine-tune moderator trên 50 cặp validation | 435 | 22,1 (96) | 35,4 (154) | 30,8 (134) | 11,7 (51) | **+10,3** | tune agent khác đều tệ hơn (xem 2.4) |
| B8 | VulTrial Table 6 | CoT, LLaMA-3.1-8B | F | không | 435 | 0,9 (4) | 0,7 (3) | 97,7 (425) | 0,7 (3) | +0,2 | |
| B9 | Table 6 | GPTLens, LLaMA-3.1-8B | F | không | 435 | 18,4 (80) | 36,3 (158) | 23,7 (103) | 21,6 (94) | −3,2 | |
| B10 | Table 6 | VulTrial, LLaMA-3.1-8B (8B) | F | không | 435 | 20,5 (89) | 27,6 (120) | 34,5 (150) | 17,5 (76) | +3,0 | P-C cao nhưng Net thấp; cutoff 12/2023 trước ngày PrimeVul phát hành |
| B11 | [VulTriage](https://arxiv.org/html/2605.09461) Table 1 (trích lại) | ConColl / ConfColl, GPT-4o | F | không | 435 | 5,1 (22) | 77,5 (337) | 14,9 (65) | 2,5 (11) | +2,5 | bài gốc ConColl chưa đọc |
| B12 | [MetaVul](https://arxiv.org/html/2610.40721v1) Table 2 | seed harness, GPT-4o | F, không tool, mỗi hàm một phiên mới | không | 435 | 17,0 (74) | 40,9 (178, suy ra) | 29,2 (127, suy ra) | 12,9 (56, suy ra) | +4,1 (suy ra) | Acc 0,5207; P 0,5185; R 0,5793; FPR 0,5379 |
| B13 | MetaVul Table 2 | **harness iter 12 (tìm bằng DeepSeek V4 Flash trên tập khác), GPT-4o** | F, không tool | không trên PrimeVul; harness tối ưu trên 202 cặp TitanVul + CWEval | 435 | 23,7 (103) | 19,1 (83, suy ra) | 43,2 (188, suy ra) | 14,0 (61, suy ra) | **+9,7 (suy ra)** | Acc 0,5483; P 0,5636; R 0,4276; FPR 0,3310; iter 12 được chọn là harness chuyển giao "with the highest accuracy" trong 6 harness thử; một lần chạy, không CI |
| B14 | [ReasonVul](https://arxiv.org/html/2605.18153) Table 5 | "Abductive only": DeepSeek-V3-0324 | F | không | 435 | 27,81 | n/r | n/r | ≈ 3,4 (suy ra) | **+24,4 (suy ra từ Acc 62,18)** | lệch xa các lần đo DeepSeek-V3 khác (B15, 1.2b); một lần chạy, T = 0 |
| B15 | [Phoenix](https://arxiv.org/html/2604.19012) Table 4 | DeepSeek-V3 zero-shot; Qwen2.5-72B zero-shot | F | không | 435 | 15,4 (67); 11,3 (49) | n/r | n/r | n/r | n/r | F1 0,469 (DeepSeek-V3) |
| B16 | [ReVD](https://aclanthology.org/2025.findings-acl.467) Table 1 | CoT: GPT-4; Llama3.1-70B; Qwen2.5-32B-Coder; Qwen2.5-Coder-7B; Llama-3.1-8B | F | không | 435 | n/r | n/r | n/r | n/r | +3,44; −0,46; 0,00; −0,46; −3,68 (VP-S bài báo) | Acc 51,72 / 49,77 / 50,00 / 49,77 / 48,16; F1 43,40 / 55,90 / 26,64 / 29,86 / 40,58 |

**1.2a MetaVul trên 430 cặp held-out (bỏ 5 cặp trùng tập tối ưu), chỉ có P-C.** Nguồn: repo của bài, [report.md](https://raw.githubusercontent.com/ARiSE-Lab/MetaVul/main/results/cve_year/report.md) và [summary.csv](https://raw.githubusercontent.com/ARiSE-Lab/MetaVul/main/results/cve_year/summary.csv); mức tăng trong bài: [MetaVul](https://arxiv.org/html/2610.40721v1) (Figure 3 và phần chữ). Giao thức: `F`, mỗi hàm một phiên mới, không nhãn, không bộ nhớ; Claude Code chạy "with no tools and an empty system prompt"; nhánh Codex có quyền đọc và không mạng. Một lần chạy mỗi cấu hình, không CI, không báo P-V / P-B / P-R cho các backbone này.

| Backbone | P-C seed | P-C harness được chọn | Dải P-C qua các iteration | Ghi chú |
|---|---|---|---|---|
| DeepSeek V4 Flash | 13,3 | **39,07 (iter 9)** | 13,26 – 39,07; iter 15 = 26,51 | bài báo "+25,8 điểm (2,9×)" = 39,07 − 13,26; iteration cuối chỉ còn 26,51, dao động rất lớn; tiêu chí chọn iteration chưa kiểm |
| Claude Opus 5 (dùng harness tìm bằng Opus 4.6) | ≈ 22,5 (suy ra từ +14,7) | **37,2 (iter 3)** | 32,09 – 37,21 | |
| Claude Opus 4.6 | ≈ 9,3 (suy ra từ +8,4) | 17,7 (iter 3) | 15,12 – 21,86 | |
| Inkling-Small | 8,8 | 20,7 (iter 12) | 8,84 – 23,95 | |
| Nemotron 3.5 Lightning 30B-A3B | 12,8 | 21,2 (iter 12) | 9,07 – 21,16 | |
| GLM-5.3 | 18,4 | ≈ 24,0 (suy ra từ +5,6) | 18,37 – 25,58 | |
| GLM-4.7 Flash | 15,8 | ≈ 23,7 (suy ra từ +7,9) | 14,65 – 27,91 | |
| GPT-OSS-120B | 14,4 | ≈ 19,1 (suy ra từ +4,7) | 14,42 – 20,70 | |
| GPT-4o | 16,5 (71) | 23,3 (100; iter 12) | 16,51 – 23,49 | trên 430 cặp: R 0,4256; FPR 0,3302; Net +9,5 (suy ra) |

Bài cho biết harness tìm được giảm false positive 33–60% và giảm số hàm bị gắn cờ 31–49% (Table 3); "Pairwise accuracy generally increases with precision while recall decreases". Phân tích theo năm CVE không thấy xu hướng đơn điệu (rho từ −0,17 đến +0,09); 45% số cặp là CVE 2022.

**1.2b "Protocol effects" (Cichoń và Dmitruk), 200 trong 435 cặp PrimeVul, `F`, một system prompt, mỗi phía lấy mẫu 3 lần ở T = 0,7 rồi lấy đa số.** Nguồn: [2609.32890](https://arxiv.org/html/2609.32890) Tables 3, 6, 7. Net là số bài báo; CI ≈ ±0,05 ở n = 200.

| Model | P-C | P-R | Net | F1 |
|---|---|---|---|---|
| grok-4.3 | 0,18 | 0,04 | **+0,14** | 0,61 |
| deepseek-r1 | 0,17 | 0,04 | **+0,14** | 0,63 |
| gpt-5.2 | 0,08 | 0,01 | +0,07 | 0,66 |
| qwen3-8b (8B) | 0,17 | 0,11 | +0,06 | 0,53 |
| opus-4.8 | 0,09 | 0,04 | +0,05 | 0,60 |
| qwen3-coder | 0,07 | 0,01 | +0,05 | 0,43 |
| deepseek-v3.2 | 0,07 | 0,10 | −0,03 | 0,53 |

Cùng bài, tập gộp (`SPLIT`: 1.000 trong 5.705 cặp PrimeVul + ARVO + CVE khác, không phải riêng PrimeVul; Tables 2, 5): Qwen3.6-27B-abliterated +0,219; grok-4.3 +0,217; Qwen3.6-27B +0,205; opus-4.8 +0,158; Qwen3-14B +0,141; deepseek-r1 +0,127; gpt-oss-20b +0,127. Model ≤ 10B trên tập gộp: Qwen3-8B Net +0,122 (P-C 0,217; P-R 0,095; chạy tự host trên đủ 5.705 cặp: +0,091); Qwen3-4B +0,096 (0,181 / 0,085); DeepSeek-R1-0528-Qwen3-8B +0,069; Qwen3-1.7B +0,033; DeepSeek-R1-Distill-Qwen-7B +0,012.

**1.2c MiST, 435 cặp (870 mẫu), `F`, chỉ báo P-C** (không có P-V / P-B / P-R nên không tính được Net). Nguồn: [MiST](https://arxiv.org/html/2609.18496) Table 1, Table 14, Table 8. Hai cột = prompt trả lời thẳng / prompt CoT.

| Model | P-C direct | P-C CoT | Huấn luyện |
|---|---|---|---|
| Qwen3-8B (Table 1; Table 14 ghi 2,2 / 13,6) | 2,0 | 13,0 | không |
| Qwen3-32B (Table 14: 4,7 / 16,4) | 4,0 | 16,0 | không |
| Qwen3-235B | 4,5 | 14,6 | không |
| GPT-5.4-mini; GPT-5.4-nano | 8,4; 9,0 | 10,1; 9,2 | không |
| Foundation-Sec-8B; Qwen3-8B-Primus; Primus-8B; RedSage-8B-DPO | 0,0; 0,3; 0,3; 1,6 | 17,8; 17,1; 13,4; 14,8 | model bảo mật có sẵn |
| DeepHat-7B; Lily-Cyber-7B | 12,0; 0,0 | 3,9; 7,1 | model bảo mật có sẵn |
| Primus-70B; CyberPal2.0-20B | 1,0; 0,8 | 17,6; 14,1 | model bảo mật có sẵn |
| Qwen3-8B-PrimeVul (SFT thẳng trên PrimeVul train/valid) | 2,8 | 13,5 | SFT |
| MiST-8B-SFT; MiST-8B-DPO (chỉ mid-training bảo mật) | 14,0; 10,0 (Table 14: 10,3) | 18,0; 15,0 (15,2) | mid-training |
| **MiST-8B-DPO-PrimeVul** | 16,3 | **19,2** | mid-training + SFT PrimeVul |
| Qwen3-32B-PrimeVul | 5,2 | 18,2 | SFT |
| MiST-32B-SFT; MiST-32B-DPO | 10,0; 8,0 (8,6) | 17,0; 15,0 (15,3) | mid-training |
| **MiST-32B-DPO-PrimeVul** | 16,4 | **21,3** | mid-training + SFT PrimeVul |

### 1.3 Một hàm, model được fine-tune (`F`)

| # | Nguồn (bảng) | Model (tham số) | Input | Huấn luyện | Tập test | P-C | P-V | P-B | P-R | Net | Khác và lưu ý |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | [ReVD](https://aclanthology.org/2025.findings-acl.467) Table 1 ([arXiv](https://arxiv.org/html/2506.07390)) | **ReVD, Qwen2.5-Coder-7B-Instruct (7B)** | F (một đoạn code) | triplet SFT (full FT, 3 epoch, tối đa 2.048 token) + COPO (LoRA, 3 vòng); ~28k mẫu suy luận do Qwen2.5-Coder-32B viết từ code trước/sau, diff, CVE-ID, CWE-ID, mô tả CVE, commit message của tập train | 435 (70/435 = 16,09% và 505/870 = 58,05% khớp, suy ra) | n/r | n/r | n/r | n/r | **+16,09 (VP-S bài báo)** | Acc 58,05; F1 63,83. Bài **chỉ** báo Acc, F1, VP-S. Không bàn về rò rỉ. Mẫu train < 4.096 token |
| C2 | ReVD Table 1 | ReVD, Llama-3.1-8B (8B) | F | như trên | 435 | n/r | n/r | n/r | n/r | +12,41 | Acc 56,21; F1 54,91 |
| C3 | ReVD Table 1 | ReVD, StarCoder2-7B (7B) | F | như trên | 435 | n/r | n/r | n/r | n/r | +11,26 | Acc 55,63; F1 68,74 |
| C4 | ReVD Table 1 | baseline fine-tune: CodeBERT; UniXcoder; LineVul; StarCoder2-7B | F | fine-tune | 435 | n/r | n/r | n/r | n/r | +2,07; −0,23; −0,46; +0,23 | Acc 51,03 / 49,89 / 49,77 / 50,11; F1 16,47 / 16,48 / 17,70 / 0,91 |
| C5 | [AEGIS](https://arxiv.org/html/2603.20637) Table 1 (ghi lại ReVD) | ReVD, Qwen2.5-Coder-7B-Instruct | F | như C1 | 435 | 17,93 (78) | n/r | n/r | 2,30 (10, suy ra) | +15,63 (68; VP-S trong bảng AEGIS) | Acc 57,82; F1 63,70; lệch nhẹ so với C1; không rõ AEGIS chạy lại hay lấy dự đoán có sẵn. Đây là nguồn của "~17,9 / ~2,3" trong khảo sát cũ |
| C6 | [VulTrial](https://arxiv.org/html/2505.10961) Table 1 | CodeBERT; CodeT5; UniXcoder; LineVul (checkpoint phát hành) | F | fine-tune trên full train | 435 | 1,15 (5); 0 (0); 0,92 (4); 1,61 (7) | 8,5 (37); 13,1 (57); 6,0 (26); 20,5 (89) | 88,7 (386); 85,7 (373); 92,6 (403); 77,2 (336) | 1,61 (7); 1,15 (5); 0,46 (2); 0,69 (3) | −0,46; −1,15; +0,46; +0,92 | |
| C7 | VulTrial Table 1 | cùng encoder, train **chỉ trên cặp** | F | fine-tune trên paired train | 435 | 0; 0; 1,38 (6); 0 | 435; 434; 412; 434 cặp | 0; 1; 17; 1 cặp | 0 | 0; 0; +1,38; 0 | train trên cặp thì đoán gần như tất cả là lỗi |
| C8 | [CLEAR](https://arxiv.org/html/2608.03134v2) Table 1 | CodeBERT; UniXcoder | F | fine-tune | **433** | 3,00; 6,23 | 54,96; 64,66 | 39,72; 28,40 | 2,30; 0,69 | +0,69; +5,54 (VPS bài báo) | |
| C9 | [VulAgent](https://arxiv.org/html/2509.11523) Table 1 | UniXcoder SFT | F | fine-tune | 435 | 7,62 | n/r | n/r | 0,92 | +6,69 | |
| C10 | [White-Basilisk](https://arxiv.org/html/2507.08540v4) Table 3 | White-Basilisk (200M; Mamba + linear attention + MoE) | F, đoạn 2.048 token, chuỗi dài | pretrain 2M mẫu C/C++; fine-tune PrimeVul train | **480 cặp (suy ra: 62 / 202 / 206 / 10 khớp đúng 4 tỉ lệ; 480 là số cặp của file validation)** | 12,92 | 42,08 | 42,92 | 2,08 | +10,84 | bài viết: chọn checkpoint theo F1 trên **test**, báo số trên **validation**; hàng GPT-4 và Random trong cùng bảng là số 564 cặp của bài gốc; không seed, không CI |
| C11 | [VulReaD](https://arxiv.org/html/2602.10787) Table 4 | VulReaD (student Qwen2.5-7B / LLaMA-3.1-8B / deepseek-coder-7b; ORPO với suy luận theo knowledge graph) | F, tối đa 4.096 token | SFT + ORPO trên PrimeVul | "ReVD's original splits", không ghi số mẫu | n/r | n/r | n/r | n/r | n/r | chỉ P 65 / R 66 / F1 64, so với ReVD 58 / 64 / 53. Bảng tự mâu thuẫn (F1 không khớp P và R; hàng ReVD trùng đáng ngờ với Acc 58,05 và F1 63,83 của bài ReVD). Nếu coi là nhị phân trên cặp cân bằng thì Net ≈ +30 (suy ra), **không dùng được** |
| C12 | [Semantic Trap](https://arxiv.org/html/2601.22655v3) Table III | Qwen3-8B; Qwen2.5-Coder-7B; Llama-3.1-8B; DeepSeek-LLM-7B; DeepSeek-Coder-6.7B (LoRA r = 8, 3 epoch) | F | SFT có hoặc không có suy luận, trên tập V2P (hàm lỗi so với bản vá) gộp DiverseVul + PrimeVul + CVEFixes | `SPLIT`: test V2P riêng, chia 9:1 theo commit, không ghi số | n/r | n/r | n/r | n/r | n/r | Acc V2P→V2P không suy luận 55,6–58,3 (FPR 45,8–68,3); có suy luận 51,7–53,9 (FPR 40,5–54,0). Không phải PrimeVul paired test |

### 1.4 Một hàm + tri thức truy xuất, không ngữ cảnh repo (`F+KB`)

| # | Nguồn (bảng) | Model (tham số) | Input | Huấn luyện | Tập test | P-C | P-V | P-B | P-R | Net | Khác và lưu ý |
|---|---|---|---|---|---|---|---|---|---|---|---|
| D1 | [VulTriage](https://arxiv.org/html/2605.09461) Table 1 | **VulTriage, GPT-4o** | hàm + "Control Info" (AST/CFG/DFG diễn giải từ chính hàm đó) + mục CWE database truy xuất (tên, mô tả, ví dụ code lỗi; ≤ 2 truy vấn, top-K ≤ 2, BGE-M3) + tóm tắt chức năng do LLM viết; không caller/callee | không | 435 | 33,79 (147) | 47,59 (207) | 11,95 (52) | 6,67 (29) | **+27,1** | P 0,6000; R 0,8138; FPR 0,5425; Acc 0,6356; F1 0,6907 (khớp số học). **Một lần chạy ở T = 0,7, không CI, không lặp**, không kiểm định so với VulTrial, không bàn contamination, không nói các lượt gọi trong cặp có độc lập không; 34,5 giây mỗi mẫu |
| D2 | VulTriage, bảng ablation | VulTriage đầy đủ trên tập con | như D1 | không | **131 cặp** (cách chọn không giải thích) | 42,0 (55) | 42,0 (55) | 13,7 (18) | 2,3 (3) | +39,7 | cao hơn hẳn số toàn tập (33,8 / +27,1): tập con không đại diện |
| D3 | [CLEAR](https://arxiv.org/html/2608.03134v2) Table 1 | CLEAR, gpt-4o-mini | hàm + knowledge graph (VCKG) dựng **chỉ từ train** | không | **433** | 19,17 | 4,62 | 67,67 | 8,55 | +10,62 (VPS bài báo) | |
| D4 | CLEAR Table 4 | CLEAR, gpt-5-mini | như D3 | không | 433 | 27,48 | 3,23 | 61,43 | 7,85 | **+19,63** | |
| D5 | CLEAR Table 4 | CLEAR, gemini-3.1-flash-lite; gpt-4.1-nano; gemini-2.5-flash | như D3 | không | 433 | 21,48; 21,25; 19,40 | 32,10; 18,24; 35,57 | 33,03; 42,03; 22,63 | 13,39; 18,48; 22,40 | +8,08; +2,77; −3,00 | P-C gần nhau nhưng Net trải từ −3 đến +20 theo backbone |
| D6 | CLEAR Table 1 (baseline do CLEAR chạy lại) | CoT; Vul-RAG; GPTLens; VulTrial | F hoặc F+KB | không | 433 | 6,47; 8,78; 0,46; 8,31 | 67,90; 42,26; 95,84; 76,67 | 18,94; 38,57; 2,08; 7,85 | 6,70; 10,39; 1,62; 7,16 | −0,23; −1,62; −1,15; +1,15 | VulTrial chạy lại ở đây chỉ còn 8,31% (bài gốc 18,6% với GPT-4o) |
| D7 | [ReasonVul](https://arxiv.org/html/2605.18153) Table 2 | **ReasonVul**: Deductive = Phi4 14B + top-5 luật SEI CERT C; Inductive = Llama4 17B + 1 cặp lỗi/vá truy xuất từ ReposVul (6.956 cặp, đã "removing any examples that also appear in our downstream evaluation benchmarks", không nói cách so khớp); Abductive = DeepSeek-V3-0324 chỉ hàm; tranh luận ≤ 2 vòng | F+KB | không | 435 | 40,00 (174) | 39,8 (173, suy ra) | 19,8 (86, suy ra) | 0,5 (2, suy ra) | **+39,5 (suy ra từ Acc 69,77)** | P 66,48; R 79,77; F1 72,52; FPR 40,23. Bài chỉ báo PairAcc. **Luật "không đồng thuận thì coi là benign" được đánh giá ngay trên test (+4,14 PairAcc)**; PairAcc trên validation ở 2 vòng là 30,42 so với 40,00 trên test (bài không giải thích); một lần chạy, T = 0, không CI; không bàn memorization |
| D8 | ReasonVul Table 5 | từng reasoner riêng: Deductive; Inductive | F+KB | không | 435 | 25,28; 20,92 | n/r | n/r | n/r | +16,3; +10,1 (suy ra từ Acc 58,16; 55,06) | |
| D9 | ReasonVul Table 2 (baseline chạy lại) | VulTrial; GPTLens; SAVul; Vul-RAG; MoEVD; VulSim; VulnSage; CausalVul; FVD-DPM; LineVul; DeepDFA; Coca; VulChecker | nhiều loại | – | 435 | 22,07; 13,56; 11,03; 10,57; 8,97; 8,51; 8,28; 5,74; 5,52; 4,36; 4,36; 4,14; 3,67 | n/r | n/r | n/r | VulTrial: +10,3 (suy ra từ Acc 55,17) | hàng VulTrial trùng số bản fine-tune moderator (96/435) |
| D10 | [RRR](https://arxiv.org/html/2609.37669) | Vul-RAG tái lập với model mở | F+KB | không | PrimeVul Paired | 0,22 ± 0,01 (tốt nhất, Qwen2.5-Coder-14B); trung bình 0,20 | n/r | n/r | n/r | n/r | KB dựng từ train PrimeVul: 0,22–0,24 |
| D11 | Phoenix Table 4 và SOTA2 (**nguồn thứ cấp**) | RASM-Vul, DeepSeek-V3 | hàm + KB vector 5 chỉ mục (theo mô tả của Phoenix) | không | 435 | 21,4 (93) | n/r | n/r | n/r | ≈ +20 (suy ra từ P 0,572 và R 0,802 thứ cấp) | F1 0,668. Trang MDPI trả HTTP 403 hai lần; snippet tìm kiếm của abstract chỉ xác nhận F1 66,79% |

### 1.5 Có ngữ cảnh repo hoặc tool (`CTX`), chấm theo nhãn

| # | Nguồn (bảng) | Model (tham số) | Input | Huấn luyện | Tập test | P-C | P-V | P-B | P-R | Net | Khác và lưu ý |
|---|---|---|---|---|---|---|---|---|---|---|---|
| E1 | [VulAgent](https://arxiv.org/html/2509.11523) Table 1, 2 | VulAgent, GPT-4o | hàm + ngữ cảnh Joern (304 / 435 cặp có ngữ cảnh) | không | 435 | 26,67 | n/r | n/r | 10,11 | **+16,55** | FPR 36,78; F1 56,11; 8,83 lượt gọi LLM và 7.037 token output mỗi mẫu |
| E2 | VulAgent Table 2 | VulAgent, Qwen3-235B; DeepSeek v3.1 | như E1 | không | 435 | 25,75; 17,70 | n/r | n/r | 11,03; 8,74 | +14,71; +8,96 | |
| E3 | VulAgent Table 3 | VulAgent GPT-4o, không ngữ cảnh → có ngữ cảnh | F → CTX | không | mẫu số của bảng này chưa kiểm được | 17,50 → 28,73 | n/r | n/r | 7,50 → 10,70 | +10,00 → +18,03 | |
| E4 | [AEGIS](https://arxiv.org/html/2603.20637) Table 1 | **AEGIS (k = 2), DeepSeek-V3.1** | Phase I: manh mối từ một hàm; Phase II: cắt lát CPG Joern mức repo, mở rộng xuyên file | không | 435 | 28,05 (122) | n/r | n/r | 14,5 (63, suy ra) | **+13,6 (59; VP-S bài báo)** | Acc 56,78; F1 53,82; FPR 36,78 (khớp đồng nhất thức); $0,093 mỗi mẫu; một backbone duy nhất; không bàn contamination hay số lần chạy |
| E5 | AEGIS Table 1 (tái lập) | LLMxCPG (Qwen2.5-Coder-32B sinh truy vấn CPG) | CTX | LoRA (theo bài gốc) | 435 | 6,44 (28) | n/r | n/r | 4,14 (18, suy ra) | +2,30 (10) | bài LLMxCPG gốc chỉ báo trên 40 lỗi + 40 lành: Acc 0,725; P 1,0; R 0,45 ([LLMxCPG](https://arxiv.org/html/2507.16585)) |
| E6 | AEGIS Table 1 (ghi lại) | VulInstruct | CTX + KB | không | 435 | 11,49 (50) | n/r | n/r | 6,67 (29, suy ra) | +4,83 (21) | khác số tự báo của VulInstruct (chấm JUDGE, xem 1.6) |
| E7 | [SBVul](https://arxiv.org/html/2611.06135) Table V | Qwen3.8-27B (medium) | tên hàm + mã + đường dẫn + **tool đọc file và tìm chuỗi trên checkout repo**; không thấy CVE, commit, diff; mỗi hàm chấm độc lập | không | `SPLIT` 200 cặp ngẫu nhiên (trong 414 cặp checkout được), 104 project, một lần chạy | 23,5 (47) | 18,0 (36) | 53,5 (107) | 5,0 (10) | +18,5 | P 0,643; R 0,415; F1 0,505; MCC 0,198 |
| E8 | SBVul Table V | DeepSeek V4.1 Flash (high) | như E7 | không | 200 | 29,5 (59) | 54,0 (108) | 10,0 (20) | 6,5 (13) | +23,0 | |
| E9 | SBVul Table V | Claude Sonnet 5.5 (medium) | như E7 | không | 200 | 26,0 (52) | 32,5 (65) | 37,0 (74) | 4,5 (9) | +21,5 | |
| E10 | SBVul Table V | Claude Opus 5.5 (medium) | như E7 | không | 200 | 39,0 (78) | 49,5 (99) | 9,0 (18) | 2,5 (5) | +36,5 | |
| E11 | SBVul Table V | **Claude Opus 5.5 (xhigh)** | như E7 | không | 200 | 42,0 (84) | 51,5 (103) | 4,0 (8) | 2,5 (5) | **+39,5** | F1 0,756; MCC 0,449. Bài thừa nhận contamination (CVE chủ yếu 2021–2022, trước cutoff); bản vá vẫn bị kết luận là lỗi ở 23–61% trường hợp; 28 / 200 hàm lỗi bị mọi cấu hình bỏ sót |
| E12 | [VulAgentRL](https://arxiv.org/html/2607.26656) Table 1 | **Qwen2.5-Coder-7B-Instruct (7B), SFT + GRPO** | hàm + tool CPG Joern | SFT trên lời giải của Claude Opus 4.7 (thầy được gợi ý CWE-ID ở hàm lỗi) + GRPO (R = 0,6 verdict + 0,2 grounding + 0,2 CWE) | `SPLIT`: chia 8:1:1 theo repo trên 1.122 hàm PrimeVul / 275 repo; **bài không ghi số cặp test** (≈ 56 nếu là 10%, ước lượng của tôi) | 37,8 | n/r | n/r | ≈ 11 (suy ra) | **≈ +27 (suy ra: +26,6 theo Acc 0,633; +27,4 theo P 0,659 và R 0,567)** | F1 0,603. Bootstrap p = 0,041 so với Opus 4.7. Không có ablation bỏ tool, không bàn contamination |
| E13 | VulAgentRL Table 1 | cùng harness: Claude Opus 4.7; GPT-5.5; base 0-shot; chỉ SFT | hàm + tool CPG | xem cột model | split riêng như E12 | 27,3; 15,2; 6,6; 26,4 | n/r | n/r | n/r | ≈ +24,2; +12,2; +4,6; +9,0 (suy ra từ Acc 0,621; 0,561; 0,523; 0,545) | chỉ SFT: P-C 26,4 nhưng Net chỉ ≈ +9 |
| E14 | VulAgentRL Table 1 (baseline chạy lại) | PrimeVul CoT; VulTrial; JitVul ReAct | F hoặc CTX | không | split riêng | 20,2; 22,1; 5,1 | n/r | n/r | n/r | ≈ +14,2; +10,4; 0,0 (suy ra từ Acc 0,571; 0,552; 0,500) | |
| E15 | [JitVul](https://arxiv.org/html/2503.03586) Table 2 (ACL 2025) | GPT-4o: Plain CoT; Dep-Aug CoT; ReAct CoT. GPT-4o-mini: Plain CoT; ReAct few-shot | F; + top-5 phụ thuộc cố định; ReAct tự gọi tool lấy caller/callee | không | `SPLIT` 879 cặp chọn từ PrimeVul | 15,02; 18,66; 19,13. 3,36; 20,17 | n/r | n/r | n/r | n/r | chỉ báo pAcc (= P-C) |
| E16 | [CPRVul](https://arxiv.org/html/2602.06751) Table 3 | CPRVul, Qwen2.5-Coder-7B; 32B (LoRA) | hàm + ngữ cảnh chọn lọc từ CPG của bản lỗi | LoRA với vết suy luận GPT-4.1 dựng từ diff + CVE/CWE + commit (chỉ lúc train) | `SPLIT`: tập con 5.508 hàm ≤ 1.024 token, không ghi split và số cặp | n/r | n/r | n/r | n/r | ≈ +25,4; ≈ +35,6 (suy ra từ Acc 62,70; 67,78, **chỉ đúng nếu test là cặp cân bằng**) | chỉ báo Accuracy; baseline: GPT-4.1 zero-shot 51,90; CodeBERT 53,21; UniXcoder 56,65; không bàn rò rỉ |

### 1.6 Chấm bằng LLM-judge hoặc benchmark riêng dựng từ PrimeVul (`JUDGE` / `SPLIT`; không so trực tiếp với 1.1–1.5)

**OpenVul và VULPO.** Benchmark có ngữ cảnh dựng từ PrimeVul + SecVulEval, chia theo ngày commit, test 1.970 mẫu = 985 cặp; input = hàm + ngữ cảnh (globals, types, macros, callees; VULPO: call graph 2 bước); P-Pass@1 đòi phía lỗi đúng nguyên nhân theo judge (GPT-OSS-120B). Nguồn: [OpenVul](https://arxiv.org/html/2602.14012) Table 5; [VULPO](https://arxiv.org/html/2511.11896) Table III. Net do tôi trừ.

| Model | Huấn luyện | P-Pass@1 (≈ P-C) | P-V | P-B | P-R | Net | F1 |
|---|---|---|---|---|---|---|---|
| Qwen3-4B (4B) | không | 7,45 | 1,18 | 87,61 | 3,76 | +3,7 | 15,20 |
| Qwen3-4B-SFT (rejection sampling từ thầy DeepSeek-R1-0528) | SFT | 14,95 | 2,39 | 79,70 | 2,97 | +12,0 | 28,26 |
| **OpenVul (Qwen3-4B, SFT + GRPO)** | SFT + RL | 21,08 | 4,94 | 68,91 | 5,08 | **+16,0** | 38,25 (P-Pass@8 47,01) |
| **VULPO-4B** | SFT + RL | 22,60 | 5,38 | 65,77 | 6,24 | **+16,4** | 40,09 (P-Pass@8 53,91) |
| Qwen3-4B + DPO; + MARCO | preference; khác | 16,94; 11,52 | 2,89; 1,36 | 76,05; 85,51 | 4,11; 1,61 | +12,8; +9,9 | 31,28; 22,24 |
| Qwen3-4B theo công thức ReVD; theo công thức R2Vul | SFT kiểu rationalization | 4,63; 5,36 | 2,37; n/r | 78,19; n/r | 14,81; 7,96 | −10,2; −2,6 | 11,28; n/r |
| R2VUL-7B; VulnLLM-R-7B (checkpoint phát hành, zero-shot) | model phát hành | 3,78; 5,08 | 5,32; 1,75 | 81,33; 89,61 | 9,57; 3,57 | −5,8; +1,5 | 14,68; 12,18 |
| DeepSeek-R1-0528-Qwen3-8B; gpt-oss-20b | không | 11,78; 12,98 | 1,57; 2,89 | 82,82; 81,62 | 3,83; 2,50 | +8,0; +10,5 | 22,48; 26,18 |
| o4-mini; Qwen3-235B; gemini-2.5-flash | không | 15,98; 16,26; 19,66 | 2,21; 2,21; 3,31 | 80,74; 78,55; 75,18 | 1,08; 2,98; 1,85 | +14,9; +13,3; +17,8 | 29,94; 29,86; 35,85 |
| DeepSeek-R1-0528; DeepSeek-V3.1; GPT-OSS-120B (hàng cuối chỉ có ở VULPO) | không | 21,55; 22,50; 22,16 | 3,48; 3,59; 4,20 | 69,37; 71,95; 71,03 | 5,61; 1,95; 2,61 | +15,9; +20,6; +19,6 | 37,32; 39,64; 39,58 |

**Các nguồn JUDGE khác.**

| # | Nguồn (bảng) | Model | Input | Tập test | P-C | P-V | P-B | P-R | Net | Lưu ý |
|---|---|---|---|---|---|---|---|---|---|---|
| F1 | [VulInstruct](https://arxiv.org/html/2511.04014v2) Table 1 (FSE 2026) | VulInstruct, DeepSeek-V3 | hàm + ngữ cảnh (callees, types, imports, globals) + đặc tả từ KB bản vá CORRECT + đặc tả sinh từ CVE truy xuất ở NVD có lọc thời gian | "official PrimeVul pair-wise test split (838 samples, 50% vulnerable / 50% patched)" = **419 cặp** | 17,2 | n/r | n/r | 9,8 (suy ra) | +7,4 (VP-S bài báo) | chấm CORRECT lenient, judge GPT-5 (đồng thuận với người 82% trên 50 ca); Acc 53,9; F1 45,0 |
| F2 | VulInstruct Table 1 (baseline chạy lại, cùng cách chấm) | Ding CoT DeepSeek-V3; ReVD (Qwen2.5-Coder, trained); VulTrial GPT-4o; VulTrial DeepSeek-V3; GPTLens DeepSeek-V3; Vul-RAG DeepSeek-V3 | nhiều loại | 419 cặp | 3,9; 7,4; 12,3; 6,6; 13,0; 2,5 | n/r | n/r | n/r | +1,4; **−0,9**; +6,9; +2,7; +2,7; +1,0 | ReVD dưới cách chấm này Net âm |
| F3 | VulInstruct (v1 Table 3; v2 Table 5) | baseline → + VulInstruct: GPT-OSS-120B; Claude-Sonnet-4; DeepSeek-R1 | như F1 | 419 cặp | 15,9 → 17,6; 3,2 → 6,9; 18,9 → 22,8 | n/r | n/r | n/r | 10,1 → 11,8; 2,2 → 7,3; 4,4 → **13,7** | |
| F4 | [SBVul](https://arxiv.org/html/2611.06135) (tiêu chí right-reason; tiêu chí lenient CORRECT) | Qwen3.8-27B; DeepSeek V4.1 Flash; Sonnet 5.5; Opus 5.5 medium; Opus 5.5 xhigh | CTX | 200 cặp | right-reason: 17,5; 21,0; 22,0; 32,5; 36,5 (35 / 42 / 44 / 65 / 73 cặp). Lenient: 27,0; 57,5; 42,5; 67,5; 75,5 (54 / 115 / 85 / 135 / 151) | n/r | n/r | n/r | n/r | cùng một lần chạy, tiêu chí chấm đổi P-C từ 36,5 lên 75,5; MCC right-reason ≈ 0 trừ Opus |
| F5 | [MAVUL](https://arxiv.org/html/2510.00317) Table II | MAVUL, GPT-4o; so với CoT; JitVul; GPTLens; VulTrial | CTX (tool get_function_body / get_callers / get_callees) | `SPLIT` 200 cặp từ JitVul đã làm sạch | 17,5; 1,5; 3,5; 13,5; 8,0 | 5,5; 7,5; 0,0; 22,0; 9,0 | 43,5; 24,0; 81,0; 43,0; 65,5 | 33,5; 67,0; 15,5; 21,5; 17,5 | **−16,0**; −65,5; −12,0; −8,0; −9,5 | mọi phương pháp Net âm dưới cách chấm này |
| F6 | [CORRECT](https://arxiv.org/html/2504.13474v1) | DeepSeek-R1 tốt nhất | CTX (ngữ cảnh trung bình 13.249 token), judge GPT-4o | `SPLIT` 400 cặp từ MoreFixes + PrimeVul + ReposVul | tỉ lệ (1,0) tốt nhất 37% (ngẫu nhiên 25%) | (1,1) ≈ 10% | n/r | n/r | n/r | tỉ lệ theo từng model chỉ có trong Figure 5 |

### 1.7 Số cao nhưng `LEAK`, chấm chung cặp, hoặc không giải thích được

| # | Nguồn (bảng) | Model | Vì sao không dùng làm mốc | Tập test | P-C | P-V | P-B | P-R | Net |
|---|---|---|---|---|---|---|---|---|---|
| G1 | [Phoenix](https://arxiv.org/html/2604.19012) Table 4 | Qwen3.5-9B (agent 1, 3) + Qwen2.5-Coder-14B (agent 2), không fine-tune | Agent 1 nhận "a vulnerable function (Bad Code) and its patched counterpart (Good Code), along with the CVE description and developer commit message"; Agent 3 chấm từng mẫu theo đặc tả sinh từ đó | 427 / 435 | 64,4 (275) | n/r | n/r | ≈ 1 (suy ra) | ≈ +63 (suy ra từ P 0,792; R 0,860); F1 0,825 |
| G2 | Phoenix Table 4, Section 4.4 | "Phoenix (Blind)", Qwen3.5-9B | **vẫn rò**: "Blind (Sliced Zero-Shot): Agent 1's sliced code, no Gherkin features", mà lát cắt của Agent 1 giữ "the patched lines plus only the strictly necessary surrounding context", tức được dẫn hướng bởi bản vá | 427 | 19,9 (85) | n/r | n/r | ≈ 5,2 (suy ra) | ≈ +14,7 (suy ra từ P 0,599; R 0,444) |
| G3 | [TREAT](https://arxiv.org/html/2510.17163) App. B.8, Table 14 | GPT-4.1; Qwen3-235B; DeepSeek-R1; GPT-5; Claude-Sonnet-4; GPT-4o; Gemini-2.5-Pro; LLaMA-3.1-8B | "the model is shown both the vulnerable and patched versions of a function and returns a pair of labels" | 200 cặp | 90,8; 85,2; 81,7; 80,3; 73,3; 41,5; 25,6; 9,3 | 2,2; 6,8; 12,0; 13,5; 18,0; 28,2; 72,4; 6,5 | 0,0; 2,9; 2,2; 2,5; 2,8; 14,2; 0,5; 50,7 | 7,0; 5,1; 4,2; 3,7; 5,8; 16,2; 1,5; 33,5 | +83,8; +80,1; +77,5; +76,6; +67,5; +25,3; +24,1; −24,2 |
| G4 | [SecCodePRM](https://arxiv.org/html/2602.10418) Table 2, 3, 11 | Qwen2.5-Coder-7B + đầu phân loại, train trên PrimeVul Paired | giao thức không rõ (reward từng bước ánh xạ sang nhãn hàm thế nào; hai bản có được nhìn cùng nhau không); test ghi 854 : 854, không khớp 435 hay 564; P-B 6,34 mâu thuẫn với Acc 96,83; không bàn rò rỉ | 854 cặp (theo Table 11) | 93,66 | 0 | 6,34 | 0 | +93,66 |
| G5 | [ObliVul](https://arxiv.org/html/2610.11801) Table 3 | Qwen2.5-Coder-7B-Instruct + cảnh báo static analyzer + CPG cục bộ + bộ gộp "VAFI" | Sec. 3.5 nói không dùng bản vá lúc test nhưng Sec. 5.1.1 viết các output "combine the respective outputs of vulnerable and fixed versions to perform paired risk adjustment"; P-B đúng 0,00 ở gần hết các hàng; baseline LineVul 33,89% P-C trái với mọi bài khác (0–7 / 435) | 422 / 435 | 59,72 (252) | 27,73 | 0,00 | 12,56 | +47,16 |
| G6 | [RRR](https://arxiv.org/html/2609.37669) | Vul-RAG với **oracle KB dựng từ test** | chẩn đoán có chủ đích, "diagnostic rather than deployable" | PrimeVul Paired | trung bình 0,51; Qwen2.5-Coder-14B 0,66; Qwen3.6-27B 0,73 | n/r | n/r | n/r | n/r |

Thêm: TREAT cũng báo accuracy một-hàm trên 200 mẫu cân bằng (Claude-Sonnet-4 69,5; GPT-5 67,3; DeepSeek-R1 56,5; Gemini-2.5-Pro 54,5; LLaMA-3.1-8B 54,5; o3-mini 50,5). Chưa kiểm được 200 mẫu đó có phải hai nửa của cặp hay không nên không suy ra Net.

### 1.8 VD-S và F1 trên full test

| Nguồn (bảng) | Model (tham số) | Tập | VD-S (FNR tại FPR ≤ 0,5%) | F1 | Lưu ý |
|---|---|---|---|---|---|
| [PrimeVul](https://arxiv.org/html/2403.18624v2) Table V–VII | CodeT5 60M; CodeBERT 125M; UniXcoder 125M; StarCoder2 7B; CodeGen2.5 7B | full test | 89,93; 88,78; 89,21; 89,64; 91,51 | 19,70; 20,86; 21,43; 18,05; 19,61 | class weight và contrastive: VD-S 88,49 – 90,65 (A6–A8), không cải thiện |
| [White-Basilisk](https://arxiv.org/html/2507.08540v4) Table 1 | White-Basilisk 200M: chuyên PrimeVul; hợp nhất 5 bộ | **validation** (25.430 mẫu), checkpoint chọn theo F1 trên test | 72,4; 76,7 | 29,1; 23,3 | Acc 0,963; 0,952. Số VD-S tốt nhất tìm được, nhưng không phải full test và có chọn checkpoint trên test; baseline chép từ bài PrimeVul |
| [Szolnoki và Antal](https://arxiv.org/html/2611.06373v1) Table 1 (EASE '26) | CodeBERT; GraphCodeBERT; UniXCoder; 770 lần chạy (LR × độ dài 128/256/512 × batch × 3 seed × 5 cách xử lý mất cân bằng) | "PrimeVul test"; bài không nói full hay paired, không ghi cỡ | 99,0–99,4; 99,2–99,7; 99,1–99,5 | 66,4–66,7 | MCC ≤ 0,035; ROC-AUC ≤ 0,544. F1 ≈ 0,667 trùng với "đoán tất cả là lỗi" trên tập cân bằng, gợi ý họ chấm trên cặp (suy luận của tôi, bài không xác nhận) |

Không tìm thấy bài nào khác (2025–2026) báo VD-S trên full test của PrimeVul. Các bài encoder trong danh sách khảo sát cũ (VulnScout-C 2603.28309, FusionVul 2606.08553, VulStyle 2604.26313) **không nhắc tới PrimeVul** trong 100.000 ký tự đầu; "From Lab to Reality" 2512.10485 chỉ trích PrimeVul ở related work (xem 1.10).

### 1.9 Leaderboard

| Nguồn | Nội dung | Đánh giá |
|---|---|---|
| [SOTA2, "PrimeVul Paired test"](https://www.sota2.com/research/sota/vulnerability-detection-on-primevul-paired-test) | số cặp đúng / 435: Phoenix 275; VulTriage 147 (207 / 52 / 29); VulTrial + FT 96; RASM-Vul 93 (F1 66,8; P 57,2; R 80,2); Phoenix (Blind) 85; VulTrial 81 (179 / 125 / 50); DeepSeek-V3 zero-shot 67; Qwen2.5-72B 49; GPTLens 44; Ding CoT GPT-4o 40; ConColl 22; LineVul 7; encoder 0–6 | trang tổng hợp thứ cấp, chép từ các bài; xếp Phoenix (LEAK) đứng đầu, không gắn cờ giao thức |
| [SOTA2, "PrimeVul Paired (full)"](https://www.sota2.com/research/sota/vulnerability-detection-on-primevul-paired-full) | SecCodePRM 93,66 / 0 / 6,34 / 0; Random 22,7; GPT-4 CoT 12,94; … Qwen2.5-PRM-7B 3,41 / 82,07 / 11,34 / 3,17; CodeBERT 0,35 / 1,95 / 86,17 / 0,71 | trộn số 564 cặp của bài gốc với SecCodePRM; hàng CodeBERT (0,35 / 1,95) khác Table V bài gốc (1,77 / 11,35) |
| [NVIDIA NeMo Gym PR #2841](https://github.com/NVIDIA-NeMo/Gym/pull/2841) (mở 28/8/2026, về draft 18/11/2026) | thêm benchmark PrimeVul paired: v0.1 test 435 cặp / 870 dòng, mỗi task một hàm, zero-shot, metric chính P-C | **không có số baseline** |
| [PrimeVul GitHub](https://github.com/DLVulDet/PrimeVul) | README | không có leaderboard, không ghi số cặp từng file |

### 1.10 Nguồn trong danh sách cần kiểm nhưng **không** có số trên cặp PrimeVul

| Nguồn | Kết quả kiểm |
|---|---|
| [R2Vul](https://arxiv.org/html/2504.04699v2) (Weyssow et al., 7/8/2025) | **không dùng PrimeVul** (bộ đa ngôn ngữ riêng; F1 C 77,20 cho 7B). Số duy nhất liên quan là checkpoint R2VUL-7B chấm trên benchmark OpenVul/VULPO: 3,78 P-Pass@1, P-R 9,57 (1.6) |
| [VulnLLM-R](https://arxiv.org/html/2512.07533v1) (Nie et al., 8/12/2025) | "PrimeVul-filtered" nằm trong cả train lẫn test; test mức hàm C/C++ 775 lành / 507 lỗi gộp SVEN + Juliet + PrimeVul-filtered; số chỉ ở hình; **không pair metric, không VD-S**. Bài tự ghi: dùng bản vá làm mẫu lành khuyến khích shortcut, train trên PrimeVul thô cho kết quả kém. Checkpoint 7B trên benchmark OpenVul/VULPO: 5,08, P-R 3,57 |
| [LLMxCPG](https://arxiv.org/html/2507.16585) (22/7/2025) | chỉ tập con 40 + 40 mẫu, không pair metric; tái lập bởi AEGIS trên 435 cặp: P-C 6,44% (E5) |
| ["Context-Enhanced Vulnerability Detection Based on Large Language Model"](https://arxiv.org/html/2504.16877) (Yang et al., 23/4/2025) | dùng bộ NVD-New riêng (623 mẫu); **không PrimeVul, không pair metric** trong 100.000 ký tự đầu; vài cấu hình ngữ cảnh làm tệ đi |
| [SecVulEval](https://arxiv.org/html/2505.19828) (26/5/2025) | 25.440 hàm; **không chấm PrimeVul, không pair metric**; F1 mức hàm tốt nhất 53,89 (Claude-3.7-Sonnet); ngữ cảnh do GPT-4.1 trích khi **đã biết bản vá, commit message, mô tả CVE** |
| [GRPO-VD 2507.03051](https://arxiv.org/html/2507.03051) (Simoni et al., 3/7/2025) | train DiverseVul, test DiverseVul / BigVul / CleanVul; **không PrimeVul** |
| [DagVul](https://arxiv.org/html/2602.06687) (6/2/2026) | benchmark riêng từ PrimeVul + ReposVul + R2Vul, F1 có kiểm suy luận; không pair metric |
| [VulnLens](https://arxiv.org/html/2610.37797) (27/10/2026) | test 526 hàm (266 / 260, không phải cặp) từ PrimeVul, 10 CWE: Acc 75,5; GPT-5.5 68,1; DeepSeek V4 Pro 71,3; không VD-S, không pair metric |
| [Revisiting PLMs](https://arxiv.org/html/2507.16887) (ASIA CCS 2025) | split thời gian riêng, balanced accuracy; **1.473 / 5.480 cặp PrimeVul (27%) giống hệt nhau sau khi cắt 512 token** |
| [From Lab to Reality 2512.10485](https://arxiv.org/html/2512.10485) | benchmark VentiVul riêng (263 cặp, CVE từ 5/2025): PACC ≤ ≈ 5,5% cho mọi model DL; LineVul (train Devign) CDR 100% nhưng PACC 0%; không có số PrimeVul trong 100.000 ký tự đầu |
| [VulnScout-C](https://arxiv.org/html/2603.28309); [FusionVul](https://arxiv.org/html/2606.08553); [VulStyle](https://arxiv.org/html/2604.26313) | không nhắc PrimeVul (chấm CASTLE; Devign / ReVeal / SVulD / DiverseVul; Devign / BigVul / REVEAL / VulDeePecker / DiverseVul) |

---

## 2. Trả lời bốn câu hỏi

### 2.1 Net tốt nhất đã kiểm được

"Đã kiểm" ở đây = đọc từ nguồn gốc và khớp số học nội bộ. **Không có số nào dưới đây được một nhóm khác lặp lại**; các lần chạy lại hiện có đều cho kết quả thấp hơn bài gốc (VulTrial 18,6% → 8,31% khi CLEAR chạy lại với gpt-4o-mini; ReVD +16,1 → −0,9 dưới CORRECT judge; LLMxCPG → 6,44%; Vul-RAG ≈ 0,20).

**(a) Input một hàm, mọi model**

| Nhóm | Tốt nhất | Net | P-C | Nguồn | Độ tin |
|---|---|---|---|---|---|
| `F`, có fine-tune | ReVD, Qwen2.5-Coder-7B | +16,09 | n/r (17,93 theo AEGIS) | C1, C5 | tác giả tự báo; không lặp lại được ở giao thức khác |
| `F`, không fine-tune model chính | VulTrial GPT-4o + moderator tune 50 cặp | +10,3 | 22,1 | B7 | đếm cặp khớp; nhiều bài trích lại |
| `F`, harness tìm trên tập khác | MetaVul, GPT-4o | +9,7 (suy ra) | 23,7 | B13 | một lần chạy |
| `F`, zero-shot một prompt, 200 cặp | grok-4.3; deepseek-r1 | +0,14 ± 0,05 | 0,18; 0,17 | 1.2b | có CI, có null model |
| `F`, GPT-4 CoT bài gốc, 564 cặp | GPT-4 CoT | +4,61 | 12,94 | A13 | |
| `F`, chỉ có P-C (Net không báo) | MetaVul: DeepSeek V4 Flash iter 9; Opus 5 | không có | 39,07; 37,2 (430 cặp) | 1.2a | dao động theo iteration (39,07 → 26,51) |
| `F`, số lẻ loi | "Abductive only" DeepSeek-V3 của ReasonVul | +24,4 (suy ra) | 27,81 | B14 | trái với các lần đo DeepSeek-V3 khác (P-C 15,4; Net −0,03) |
| `F+KB` | VulTriage, GPT-4o | **+27,1** | 33,8 | D1 | một lần chạy T = 0,7, không CI |
| `F+KB` | ReasonVul (3 model + luật CERT + cặp ReposVul) | **+39,5 (suy ra)** | 40,0 | D7 | luật mặc định chỉnh trên test; valid 30,42 so với test 40,00 |
| `F+KB` | CLEAR, gpt-5-mini | +19,6 | 27,5 | D4 | 433 cặp |

**(b) Input một hàm, model mở ≤ 10B**

| Tốt nhất | Net | P-C | Nguồn | Ghi chú |
|---|---|---|---|---|
| ReVD Qwen2.5-Coder-7B (Llama-3.1-8B; StarCoder2-7B) | +16,09 (+12,41; +11,26) | n/r | C1–C3 | fine-tune trên PrimeVul train với suy luận sinh từ diff + CVE |
| White-Basilisk 200M | +10,84 | 12,92 | C10 | 480 cặp validation (suy ra), checkpoint chọn trên test |
| MiST-8B-DPO-PrimeVul (CoT) | n/r | 19,2 | 1.2c | không có P-R |
| VulTrial với LLaMA-3.1-8B | +3,0 | 20,5 | B10 | |
| Qwen3-8B zero-shot | +0,06 (200 cặp PrimeVul); +0,09 đến +0,12 (tập gộp) | 0,17 | 1.2b | |
| Encoder ≤ 220M | −1,2 đến +6,7 | 0–7,6 | A1–A8, C6–C9 | |

Đặt cạnh dự án: Net +5 đến +10 với model mở 7B, một hàm, trên 564 cặp đã nằm trên mọi số ≤ 10B một-hàm được đo độc lập (0 đến +6), và dưới duy nhất con số tự báo của ReVD. Cổng +14% tương đương mức ReVD tự báo và mức frontier zero-shot tốt nhất trên 200 cặp (+0,14 ± 0,05).

**(c) Có ngữ cảnh repo, mọi model**

| Tốt nhất | Net | P-C | Nguồn | Ghi chú |
|---|---|---|---|---|
| SBVul, Claude Opus 5.5 xhigh, tool đọc repo | +39,5 | 42,0 | E11 | 200 cặp, một lần chạy, contamination được thừa nhận |
| VulAgentRL, Qwen2.5-Coder-7B + tool CPG | ≈ +27 (suy ra) | 37,8 | E12 | split riêng, không rõ số cặp test |
| VulAgent GPT-4o | +16,55 (toàn 435); +18,03 (bảng có ngữ cảnh) | 26,67; 28,73 | E1, E3 | |
| AEGIS, DeepSeek-V3.1 | +13,6 | 28,05 | E4 | |

**(d) Có ngữ cảnh, model mở ≤ 10B**

- Chấm theo nhãn: chỉ có VulAgentRL (Qwen2.5-Coder-7B, ≈ +27 suy ra, split riêng). **Không có số nào trên 435 cặp chuẩn.** Model mở nhỏ nhất của SBVul là Qwen3.8-27B (+18,5).
- Benchmark có ngữ cảnh + JUDGE (985 cặp): VULPO-4B +16,4; OpenVul-4B +16,0 (1.6).
- Phoenix (Qwen3.5-9B) là LEAK, kể cả bản "Blind".

### 2.2 Có bước nhảy lớn (Net > +25%) nào **không** giải thích được bằng ngữ cảnh, rò rỉ, hay nhìn cả cặp?

**Chưa có cái nào được lặp lại độc lập.** Mọi báo cáo Net > +25%:

| Báo cáo | Net | Giải thích |
|---|---|---|
| SecCodePRM | +93,7 | giao thức không rõ, số tự mâu thuẫn (G4) |
| TREAT (GPT-4.1 …) | đến +83,8 | model nhìn cả hai bản (G3) |
| Phoenix | ≈ +63 | bản vá + CVE + commit lúc chấm (G1) |
| RRR oracle KB | P-C 0,51–0,73 | KB dựng từ test, có chủ đích (G6) |
| ObliVul | +47,2 | "paired risk adjustment", P-B = 0, baseline vô lý (G5) |
| SBVul Opus 5.5 | +36,5; +39,5 | tool đọc repo + model frontier + 200 cặp (E10, E11) |
| CPRVul 7B / 32B | ≈ +25; ≈ +36 (suy ra có điều kiện) | ngữ cảnh + tập con tự lọc + chỉ báo accuracy (E16) |
| VulAgentRL | ≈ +27 (suy ra) | tool CPG + split riêng nhỏ (E12) |
| VulReaD | ≈ +30 (suy ra, không tin) | bảng tự mâu thuẫn, không pair metric (C11) |
| **ReasonVul** | ≈ +39,5 (suy ra) | **không** do ngữ cảnh repo hay nhìn cặp; nhưng: truy xuất cặp lỗi/vá từ ReposVul (khử trùng không mô tả), luật mặc định chỉnh trên test (+4,14), valid 30,42 so với test 40,00, P-R ≈ 0,5% thấp bất thường, một lần chạy |
| **VulTriage** | +27,1 | **không** do ngữ cảnh repo, rò rỉ hay nhìn cặp (theo những gì bài mô tả); nhưng: một lần chạy ở T = 0,7, không CI, tập ablation 131 cặp lệch hẳn toàn tập |

Hai hàng cuối là hai tuyên bố duy nhất chưa bị giải thích, cả hai đều `F+KB` với LLM cỡ GPT-4o / DeepSeek-V3, không phải model ≤ 10B. Cần theo dõi thêm MetaVul: P-C 37–39% với đúng một hàm, không tool (Opus 5; DeepSeek V4 Flash), nhưng bài không báo Net cho các backbone đó; với GPT-4o cùng phương pháp Net chỉ ≈ +9,7.

### 2.3 Thành phần nào được ghi công, kèm số ablation

| Thành phần | Bằng chứng | Nguồn |
|---|---|---|
| **Ngữ cảnh repo** | VulAgent GPT-4o: P-C 17,50 → 28,73, Net +10,0 → +18,0. AEGIS: recall định vị manh mối 16,3% (chỉ Phase I, k = 1) → 71,3% (I + II). JitVul GPT-4o: Plain CoT 15,02 → ReAct CoT 19,13 (+4,1). MAVUL: bỏ tool và architect 9,0; có tool không architect 3,5; đủ 17,5 (nhưng P-R 33,5) | [VulAgent](https://arxiv.org/html/2509.11523) Table 3; [AEGIS](https://arxiv.org/html/2603.20637); [JitVul](https://arxiv.org/html/2503.03586) Table 2; [MAVUL](https://arxiv.org/html/2510.00317) |
| **Xác minh / tranh luận nhiều agent** | VulTrial GPT-4o: CoT 40 → 81 cặp (Net +2,5 → +7,1); bỏ moderator 32 / 37 / 338 / 28; bỏ code author 63 / 277 / 52 / 43; bỏ moderator + review board 9 / 407 / 5 / 14. AEGIS: bỏ dialectical structure 122 → 57 (VP-S 59 → 26); bỏ meta-auditing → 94 (35). ReasonVul: bỏ Abductive 40,00 → 24,60; bỏ Inductive → 31,95; bỏ Deductive → 35,00 | [VulTrial](https://arxiv.org/html/2505.10961); AEGIS; [ReasonVul](https://arxiv.org/html/2605.18153) Table 5 |
| **Truy xuất tri thức** | VulTriage (131 cặp): P-C 55 → 45 khi bỏ Knowledge, 42 khi bỏ Control Info, 42 khi bỏ Explain; P-R 3 → 10 / 8 / 18. CLEAR: bỏ VCKG 19,17 → 8,08, P-R 8,55 → 40,18, VPS +10,62 → −32,10; bỏ Root Cause 13,63; bỏ Fix Intent 14,32; bỏ Precondition 16,17; bỏ Entrypoint 18,24; truy xuất mức instance 4,62 (VPS −0,23), mức chunk 6,00 (+2,31). VulInstruct (JUDGE): đủ 17,2 / +7,4; bỏ đặc tả miền 14,2 / +1,0; bỏ đặc tả chung 16,2 / +3,7; bỏ sinh đặc tả động 11,9 / −0,9. RRR: KB từ train chỉ 0,22–0,24 so với 0,20–0,22 | [VulTriage](https://arxiv.org/html/2605.09461); [CLEAR](https://arxiv.org/html/2608.03134v2) Table 2, 3; [VulInstruct](https://arxiv.org/html/2511.04014v2) Table 2; [RRR](https://arxiv.org/html/2609.37669) |
| **Chưng cất suy luận (SFT)** | ReVD Qwen2.5-Coder-7B: bỏ BVD + T-SFT VP-S 2,07; bỏ COPO 11,49; đủ 16,09; bỏ instance curriculum 14,94; bỏ task curriculum 14,25. CPRVul 32B: bỏ suy luận Acc 67,78 → 52,54 (−15,24); bỏ chọn lọc ngữ cảnh → 65,42. OpenVul: SFT rejection sampling 7,45 → 14,95; kiểu rationalization 5,36 / 4,63 (dưới base). VulAgentRL: base 6,6 → SFT 26,4 P-C nhưng Net chỉ +4,6 → +9,0 (suy ra) | [ReVD](https://aclanthology.org/2025.findings-acl.467) Table 2, 3; [CPRVul](https://arxiv.org/html/2602.06751); [OpenVul](https://arxiv.org/html/2602.14012); [VulAgentRL](https://arxiv.org/html/2607.26656) |
| **RL** | VulAgentRL: SFT 0,264 → + GRPO chỉ verdict 0,277 → + CWE 0,289 → **+ grounding (trích đúng nút bằng chứng trong đồ thị) 0,378**; Acc 0,545 → 0,633 (Net ≈ +9 → ≈ +27, suy ra). OpenVul: SFT 14,95 → GRPO 21,08; DPO 16,94; ORPO 15,13; MARCO 11,52. VULPO: 22,60; difficulty-adaptive scaling: không 19,91; mức nhãn 20,58; mức mẫu 20,13; cả hai 22,60 | VulAgentRL (ablation A1–A4); OpenVul Table 5; [VULPO](https://arxiv.org/html/2511.11896) Table IV |
| **Mid-training miền bảo mật** | MiST-8B-SFT không mid-training 2,9 / 14,3 so với có 14,0 / 18,0 (direct / CoT); thêm SFT PrimeVul sau mid-training 10,3 → 16,3 (direct), 15,2 → 19,2 (CoT) | [MiST](https://arxiv.org/html/2609.18496) Table 8, 14 |
| **Tìm harness / prompt tự động** | MetaVul GPT-4o: 74 → 103 cặp; gain đến từ precision (FPR 0,538 → 0,331) trong khi recall giảm (0,579 → 0,428); backbone khác +4,7 đến +25,8 điểm P-C | [MetaVul](https://arxiv.org/html/2610.40721v1) Table 2 |
| **Có CoT (không phải nghĩ dài hơn)** | GPT-4 two-shot 5,14 → CoT 12,94 (nhưng P-R 1,77 → 8,33). Qwen3-8B direct 2,0–2,2 → CoT 13,0–13,6 | PrimeVul Table VIII; MiST Table 1, 14 |
| **Sức mạnh backbone** | SBVul cùng harness: Qwen3.8-27B +18,5 → Sonnet 5.5 +21,5 → DeepSeek V4.1 Flash +23,0 → Opus 5.5 +36,5 / +39,5. MetaVul cùng harness: Opus 4.6 17,7 so với Opus 5 37,2. CLEAR: gpt-4o-mini +10,6 so với gpt-5-mini +19,6 | [SBVul](https://arxiv.org/html/2611.06135); MetaVul repo; CLEAR Table 4 |
| **Ensemble nhiều reasoner** | ReasonVul: reasoner đơn tốt nhất 27,81 → ba reasoner 40,00. Không tìm thấy bằng chứng ensemble nào khác trên cặp PrimeVul | ReasonVul Table 5 |
| (không phải kỹ thuật) thông tin đáp án | Phoenix 19,9 → 64,4; RRR 0,20 → 0,51–0,73 | G1, G6 |

Nhận xét rút từ bảng: (i) các bước tăng P-C lớn nhất có kiểm chứng ablation đến từ ngữ cảnh (+11 P-C), grounding reward (+8,9 P-C), và xác minh / moderator (+10 đến +15 P-C); (ii) nhiều kỹ thuật tăng P-C mà không tăng Net tương ứng (SFT của VulAgentRL, VulTrial với LLaMA-3.1-8B, MAVUL), nên chỉ báo P-C là chưa đủ; (iii) gain của MetaVul và CLEAR chủ yếu là giảm FPR.

### 2.4 Kết quả âm tính tường minh

1. **Mẹo cho encoder không giúp gì.** Class weight, CLR, CA-CLR: P-C 0,89–2,30 (PrimeVul Table VI, VII). 770 lần chạy với class weight / under- và oversampling / focal loss / tối ưu ngưỡng / temperature scaling: VD-S 0,990–0,997, MCC ≤ 0,035 ([2611.06373](https://arxiv.org/html/2611.06373v1)). Train chỉ trên cặp thì đoán lỗi 412–435 / 435 cặp (VulTrial Table 1).
2. **Fine-tune thẳng không có suy luận không giúp LLM.** GPT-3.5 fine-tune P-C 1,24, kém two-shot 5,67 và CoT 6,21 (PrimeVul Table VIII). Qwen3-8B SFT PrimeVul: 2,2 → 2,8 (direct), 13,6 → 13,5 (CoT) (MiST Table 14).
3. **Chưng cất suy luận kiểu rationalization (thầy nhìn diff rồi viết lý do) không chuyển sang giao thức khác.** Công thức ReVD trên Qwen3-4B: 4,63 P-Pass@1 với P-R 14,81, dưới base 7,45; công thức R2Vul 5,36 (OpenVul Table 5). ReVD dưới CORRECT judge: P-C 7,4, VP-S −0,9 (VulInstruct Table 1). Checkpoint R2VUL-7B và VulnLLM-R-7B zero-shot: 3,78 và 5,08, dưới cả Qwen3-4B gốc.
4. **SFT có suy luận đổi recall lấy FPR, accuracy trên cặp lỗi/vá giảm.** Qwen3-8B V2P→V2P: Acc 57,47 → 52,62, F1 66,06 → 54,33, FPR 62,48 → 42,95; Qwen2.5-Coder-7B: 58,08 → 53,36. Train trên dữ liệu lỗi so với hàm thường (V2N) rồi test trên bản vá: FPR ≈ 94% ([Semantic Trap](https://arxiv.org/html/2601.22655v3) Table III).
5. **Thiết kế RL sai là hỏng.** Lọc theo độ khó −14,65% tương đối; curriculum không gain (18,77 so với 18,78); GRPO không khởi động bằng SFT kém hẳn; SFT 5 epoch làm GRPO tệ hơn 9,1% tương đối so với 3 epoch; reward đoán CWE dẫn tới reward hacking (đoán an toàn); reward chỉ theo verdict dưới SFT; MARCO dưới SFT (OpenVul). VULPO: reward chỉ theo kết quả dưới SFT, quá 3 epoch SFT hại. VulAgentRL: GRPO không SFT thì không gọi tool lần nào; GRPO chỉ verdict đẩy P-V lên 31,7% (so với 19,0%); ra ngoài phân phối (TitanVulOOD) P-C 0,378 → 0,302. GRPO-VD: cộng reward tĩnh 0,5 / 0,5 thì model gán mọi thứ là lỗi.
6. **Tranh luận nhiều hơn không tốt hơn.** VulTrial: 1 → 2 → 3 vòng: 96 → 87 → 81; fine-tune agent khác moderator: 54 / 52 / 72 / 34 / 32 / 45 cặp (so với 81 không tune, 96 chỉ tune moderator). GPTLens: P-V 55–96%, Net −3,2 đến +3,7.
7. **Ngữ cảnh không tự động giúp.** Ngữ cảnh thô làm encoder tụt: UniXcoder 56,65 → 54,22, CodeBERT 53,21 → 52,51 (CPRVul). Bổ sung top-5 phụ thuộc cố định không ổn định; Llama-3.1-8B hỏng định dạng ReAct, pAcc 4,20 (JitVul). MAVUL: Net −16 vì P-R 33,5. LLMxCPG tái lập trên 435 cặp chỉ 6,44% P-C.
8. **Truy xuất không tự động giúp.** Vul-RAG: Net −1,62 (CLEAR chạy lại), P-C 2,5 (VulInstruct chạy lại), ≈ 0,20 (RRR); "Oracle retrieval does not solve vulnerability detection" dù KB dựng từ test (0,51–0,73, chưa tới 1). CLEAR với gemini-2.5-flash: Net −3,0; bỏ VCKG: Net −32,1.
9. **Nghĩ dài hơn không giúp.** gpt-5.2 ngân sách output 1.024 → 32.768 token: P-C 0,067 → 0,089 (khoảng −0,022 đến +0,067, 90 cặp) ([2609.32890](https://arxiv.org/html/2609.32890)). o3-mini medium → high: < 0,05 accuracy; suy luận dài làm giảm recall ("overthinking") ([CORRECT](https://arxiv.org/html/2504.13474v1)).
10. **Điểm cặp phần lớn đo tỉ lệ gắn cờ.** 37 / 68 model có CI 95% của Net chứa 0; F1 tương quan với tỉ lệ gắn cờ cả hai (Spearman +0,86), với P-C chỉ +0,16; Qwen3-8B bản base Net −0,02 so với instruct +0,12 (2609.32890).
11. **Đúng nhãn không có nghĩa là đúng lý do.** SBVul: theo tiêu chí right-reason MCC ≈ 0 trừ Opus; bản vá vẫn bị kết luận lỗi 23–61%; 28 / 200 hàm lỗi bị mọi cấu hình bỏ sót. DagVul: 36,4% phán quyết nhị phân đúng đến từ suy luận sai.
12. **Kết quả tìm harness không ổn định.** MetaVul, DeepSeek V4 Flash: 39,07 ở iter 9 nhưng 26,51 ở iter 15; gain đi kèm recall giảm.
13. **Cho nhìn cả cặp vẫn không cứu model nhỏ.** TREAT: LLaMA-3.1-8B P-C 9,3, P-R 33,5; GPT-3.5 P-C 13,0, P-R 47,9.
14. **Trần kỹ thuật của encoder 512 token.** 27% cặp PrimeVul giống hệt nhau sau khi cắt 512 token (Revisiting PLMs). 89,4% cặp có TF-IDF cosine > 0,90, trung vị 0,992 (2611.06373, 4.416 cặp).

---

## 3. Chưa kiểm chứng được

1. **RASM-Vul** (Zhao et al., Electronics 15(3):612, [MDPI](https://www.mdpi.com/2079-9292/15/3/612)): trang trả HTTP 403 hai lần. P-C 93 / 435 = 21,4%, P 0,572, R 0,802 chỉ có từ nguồn thứ cấp (Phoenix Table 4, SOTA2); F1 66,79% chỉ từ snippet tìm kiếm của abstract. Mức "+6,0 nhờ retrieval" trong khảo sát cũ chưa kiểm được.
2. **MetaVul**: precision / recall / FPR / Net của các backbone ngoài GPT-4o (nằm ở Supp. S5, không đọc được); tiêu chí chọn iteration được báo (DeepSeek V4 Flash iter 9 là cực đại trên held-out); nhiệt độ, số lần chạy. Ba lượt đọc thêm repo bị dừng vì hết quota WebFetch.
3. **VulAgentRL**: số cặp test của split riêng; P-V / P-B / P-R; Net chỉ là suy ra và hai cách suy ra lệch nhau 0,8 điểm (hàng GPT-5.5 lệch 4 điểm, có thể tập test không cân bằng).
4. **ReasonVul**: P-V / P-B / P-R (chỉ suy ra); cách khử trùng ReposVul với test; hai nửa cặp có được chấm độc lập không; vì sao validation 30,42 mà test 40,00.
5. **VulTriage**: tính độc lập của các lượt gọi trong cặp; cách chọn 131 cặp ablation; phương sai giữa các lần chạy; tập dùng để chỉnh prompt.
6. **ReVD**: P-C và P-R gốc (bài không báo; 17,93 / 2,30 là từ bảng của AEGIS, không rõ chạy lại hay không); có CVE test nào lọt vào dữ liệu suy luận lúc train không (bài không bàn).
7. **VulInstruct**: vì sao 838 mẫu (419 cặp) chứ không phải 870; hàng "w/o dynamic specification generation" có đúng là biến thể "đưa thẳng mô tả CVE" hay không (bài chỉ báo F1 36,5% cho biến thể đó); 30.000 ký tự cuối của v2 chưa đọc.
8. **CORRECT**: tỉ lệ cặp theo từng model chỉ có trong Figure 5.
9. **VulnLLM-R**: số PrimeVul-filtered chỉ có trong hình; phụ lục chưa đọc.
10. **ObliVul**: nghĩa chính xác của "pair-adjusted function-level risk scores"; vì sao P-B = 0,00. **SecCodePRM**: cách ánh xạ reward từng bước sang nhãn hàm; tập test 854 cặp là gì.
11. **Szolnoki và Antal (2611.06373)**: VD-S 0,990–0,997 là trên full test hay paired test (bài không nói; F1 ≈ 0,667 gợi ý tập cân bằng).
12. **White-Basilisk**: tập paired dùng trong Table 3 (480 cặp là suy ra số học); nguồn của hàng GPT-4 và Random; cách đặt ngưỡng VD-S; 6.863 ký tự cuối chưa đọc.
13. **VulAgent Table 3**: mẫu số của hai hàng có / không ngữ cảnh (bài nói 304 / 435 cặp có ngữ cảnh; các tỉ lệ 17,50 / 28,73 không khớp số nguyên trên 304).
14. **AEGIS**: số lần chạy, contamination, ngữ cảnh repo lấy ở commit nào cho hai nửa của cặp; hàng UniXcoder trong Table 1 tôi ghi không chắc.
15. **TREAT**: 200 mẫu cân bằng trong thiết lập một-hàm có phải hai nửa của cặp không.
16. **VulReaD Table 4**: split, số mẫu, student nào, hàng ReVD lấy từ đâu.
17. **Semantic Trap**: cỡ tập test; 21.345 ký tự cuối chưa đọc; không tách riêng phần PrimeVul.
18. **From Lab to Reality** (41.826 ký tự cuối), **VulnScout-C**, **FusionVul** (phần cuối): chưa đọc; phần đã đọc không có số PrimeVul.
19. **SOTA2**: trang tổng hợp thứ cấp; hàng "Qwen2.5-PRM-7B 3,41 / 82,07 / 11,34 / 3,17" và hàng CodeBERT 0,35 chưa đối chiếu được với bài gốc.
20. **ConColl / ConfColl**: bài gốc chưa đọc (số lấy qua VulTriage Table 1 và MetaVul Table 2).
21. **Tên bài đầy đủ** của VULPO, CLEAR, MAVUL, VulAgent, MiST (tác giả): tôi không ghi lại lúc đọc nên chỉ dùng tên ngắn + mã arXiv.
22. **Độ phủ tìm kiếm**: WebSearch chỉ trả kết quả US; không loại trừ được bài bị sót (nhất là workshop / tạp chí không có trên arXiv). Không tìm thấy model card nào trên Hugging Face báo số cặp PrimeVul.
23. **File 564 cặp của dự án**: chưa đối chiếu được với file 435 cặp v0.1 mà tài liệu dùng.

---

## 4. Phụ lục: đối chiếu các số trong `khao_sat_tai_lieu.md` (mục 0, 2.1, 3, 3.1)

| Số trong khảo sát cũ | Kết quả kiểm | Sửa / bổ sung |
|---|---|---|
| Ding 2024 encoder P-C 1,1–3,0; class weight 0,9–2,1, F1 21 → 26, P-V 22,5; CA-CLR 2,3 | **đúng** (Table V–VII) | là trên 564 cặp |
| GPT-4 CoT 12,9 / 8,3 / +4,6; Ngẫu nhiên 22,7 / 24,7 / −2 | **đúng** | nằm trong bảng ghi "435 cặp" nhưng thực ra là **564 cặp**; "ngẫu nhiên" là một lần gieo thực nghiệm |
| VulTrial 18,6 (81) / 11,5 / +7,1; + FT moderator 22,1 (96) / 11,7 / +10,3; GPTLens 10,1 / 6,4 / +3,7; CoT GPT-4o 9,2 / 6,7 / +2,5; encoder 0–1,6 | **đúng** (đếm cặp cộng đủ 435) | |
| VulTriage 33,8 (147) / 6,7 (29) / +27,1, "sạch" | số **đúng** | một lần chạy T = 0,7, không CI; ablation trên 131 cặp |
| AEGIS 28,0 (122) / 14,5 (63) / +13,6; $0,093 | **đúng** | |
| VulAgent có ngữ cảnh 28,7 / 10,7 / +18,0; không ngữ cảnh 17,5 | **đúng** (Table 3) | toàn 435 cặp: 26,67 / 10,11 / +16,55; mẫu số Table 3 chưa rõ |
| CLEAR gpt-4o-mini 19,2 / 8,6 / +10,6; gpt-5-mini 27,5 / n/r / +19,6 | **đúng** | 433 cặp; P-R của gpt-5-mini **có báo**: 7,85 |
| ReasonVul 40,0, "sạch*" | số **đúng** | Net +39,5 chỉ là suy ra; luật mặc định chỉnh trên test; valid 30,42 |
| VulAgentRL 37,8; Opus 4.7 cùng harness 27,3; SFT +19,8 (6,6 → 26,4); verdict +1,3, CWE +1,2, grounding +8,9 | **đúng** | split riêng không rõ cỡ; thầy được gợi ý CWE; Net của bước SFT chỉ ≈ +9 |
| ReVD "~17,9 / ~2,3 / 16,1" | **sai nguồn** | bài ReVD chỉ báo Acc 58,05 / F1 63,83 / VP-S 16,09; 17,93 và 2,30 là từ Table 1 của AEGIS (VP-S ở đó 15,63) |
| VulInstruct (838 mẫu) 17,2 / ~9,8 / +7,4, "sạch*" | số **đúng**; 838 mẫu xác nhận | chấm **CORRECT lenient bằng GPT-5** và có ngữ cảnh + KB, không so được với chấm theo nhãn; AEGIS ghi VulInstruct theo nhãn: 11,49 / +4,83 |
| VULPO-4B 22,6 / 6,2 / +16,4 = DeepSeek-V3.1 22,5 | **đúng** | benchmark có ngữ cảnh + JUDGE (985 cặp), **không phải** PrimeVul paired test; DeepSeek-V3.1 có Net +20,6, cao hơn VULPO |
| MAVUL 17,5 / 33,5 / −16; "+8,5" nhờ ngữ cảnh | **đúng** | JUDGE, 200 cặp JitVul |
| MiST 8B 2,8 → 16,3; 32B 5,2 → 16,4; CoT 21,3; "10,3 → 16,3" | **đúng** (Table 14) | chỉ có P-C, không tính được Net |
| "1k → 32k token chỉ +0,02" (đặt cạnh MiST) | số **đúng**, **sai chỗ** | là của 2609.32890 (gpt-5.2, 90 cặp), không phải MiST |
| RASM-Vul 21,4 (93); "+6,0" | **chưa kiểm được** (403) | chỉ nguồn thứ cấp |
| Phoenix 64,4% rò rỉ; "bản Blind 19,9%" | **đúng** | bản **Blind cũng rò** (lát cắt do Agent 1 tạo từ cặp + CVE + commit) |
| TREAT GPT-4.1 90,8 / 7,0 / +83,8 | **đúng** | |
| "Vul-RAG 0,20 → 0,51–0,73 (RRR)" | **đúng** | là oracle KB có chủ đích; KB từ train chỉ 0,22–0,24 |
| CLEAR bỏ đồ thị 19,2 → 8,1; VulTrial bỏ moderator 96 → 32; AEGIS 122 → 57; ReasonVul −15,4; VULPO SFT → RL +7,65; GPT-4 two-shot → CoT +7,8; JitVul ReAct +4,1 | **đúng** | "VulInstruct đặc tả so với CVE thô +5,3" = 17,2 − 11,9 (hàng "w/o dynamic specification generation"), tên hàng chưa chắc trùng nghĩa |
| 2609.32890: 37 / 68 không phân biệt được với null; ρ 0,86 / 0,16; bản vá dài hơn 87,5% | **đúng** | PrimeVul chỉ là 200 trong 435 cặp; phần lớn bảng là tập gộp 3 nguồn |
| "27% cặp giống hệt sau cắt 512 token" | **đúng** (1.473 / 5.480) | |
| CPRVul 62,7 / 67,8 so với UniXcoder 56,7; ngữ cảnh thô 56,7 → 54,2 | **đúng** | tập con tự lọc, chỉ accuracy |
| "Trần sạch với open ≤ 14B trên 435 cặp ≈ 18–21% P-C / ≈ 16% ròng (ReVD, MiST-8B)" | **cần hạ độ tin** | MiST không có Net; Net của ReVD chỉ tác giả báo và không lặp lại được; số ≤ 10B một-hàm đo độc lập là 0 đến +6 |
| Danh mục nguồn: VulnScout-C, FusionVul, VulStyle, GRPO-VD, From Lab to Reality, SecVulEval, R2Vul | không có số cặp PrimeVul | xem 1.10 |

## 5. Danh mục nguồn chính (đã mở và đọc)

PrimeVul, Ding et al., ICSE 2025: https://arxiv.org/html/2403.18624v2 · VulTrial, Widyasari et al., "Let the Trial Begin: A Mock-Court Approach to Vulnerability Detection using LLM-Based Agents", ICSE '26: https://arxiv.org/html/2505.10961 · VulTriage, Tang et al., "VulTriage: Triple-Path Context Augmentation for LLM-Based Vulnerability Detection": https://arxiv.org/html/2605.09461 · Phoenix, Wang và Huang, "Security Is Relative: Training-Free Vulnerability Detection via Multi-Agent Behavioral Contract Synthesis": https://arxiv.org/html/2604.19012 · VulInstruct, Zhu et al., "VulInstruct: Teaching LLMs Root-Cause Reasoning for Vulnerability Detection via Security Specifications", FSE 2026: https://arxiv.org/html/2511.04014v2 · MiST, "MiST: Mid-Training LLMs for Cybersecurity": https://arxiv.org/html/2609.18496 · OpenVul, Li, Yu, Wang, "From SFT to RL: Demystifying the Post-Training Pipeline for LLM-based Vulnerability Detection": https://arxiv.org/html/2602.14012 · VULPO, Li, Yu, Qi, Wang: https://arxiv.org/html/2511.11896 · AEGIS, Fang et al., "AEGIS: From Clues to Verdicts -- Graph-Guided Deep Vulnerability Reasoning via Dialectics and Meta-Auditing": https://arxiv.org/html/2603.20637 · VulAgentRL, Li et al., "Graph Is the Verifier: Agentic Reinforcement Learning for Interprocedural Vulnerability Detection": https://arxiv.org/html/2607.26656 · CLEAR, Yun et al.: https://arxiv.org/html/2608.03134v2 · ReasonVul, Peng et al., "Three Heads Are Better Than One…": https://arxiv.org/html/2605.18153 · Szolnoki và Antal, "Reassessing Dataset Quality and Fine-Tuning Practices for Vulnerability Detection on PrimeVul dataset", EASE '26: https://arxiv.org/html/2611.06373v1 · ReVD, Wen et al., Findings of ACL 2025, tr. 8935–8949: https://aclanthology.org/2025.findings-acl.467 và https://arxiv.org/html/2506.07390 · R2Vul: https://arxiv.org/html/2504.04699v2 · VulnLLM-R: https://arxiv.org/html/2512.07533v1 · LLMxCPG: https://arxiv.org/html/2507.16585 · "Context-Enhanced Vulnerability Detection Based on Large Language Model": https://arxiv.org/html/2504.16877 · VulAgent, Wang et al.: https://arxiv.org/html/2509.11523 · SBVul, Pinzger et al., "SBVUL: Statement-Based Vulnerability Detection": https://arxiv.org/html/2611.06135 · ObliVul, Tan et al.: https://arxiv.org/html/2610.11801 · MetaVul, Ceka et al., "MetaVul: Agentic Harness Discovery for Vulnerability Detection": https://arxiv.org/html/2610.40721v1 và https://github.com/ARiSE-Lab/MetaVul · SecCodePRM, Yu et al., "SecCodePRM: A Process Reward Model for Code Security": https://arxiv.org/html/2602.10418 · TREAT: https://arxiv.org/html/2510.17163 · CORRECT, Li et al., "Everything You Wanted to Know About LLM-based Vulnerability Detection But Were Afraid to Ask": https://arxiv.org/html/2504.13474v1 · JitVul, Yildiz et al., ACL 2025: https://arxiv.org/html/2503.03586 · MAVUL, Li et al.: https://arxiv.org/html/2510.00317 · CPRVul, Li et al., "Beyond Function-Level Analysis: Context-Aware Reasoning for Inter-Procedural Vulnerability Detection": https://arxiv.org/html/2602.06751 · SecVulEval: https://arxiv.org/html/2505.19828 · DagVul: https://arxiv.org/html/2602.06687 · VulnLens, Trad et al., "Structured Security Explanations for Learning-Based Vulnerability Detection": https://arxiv.org/html/2610.37797 · RRR, Kaniewski et al., "Retrieve, Reproduce, Reveal: Dissecting Retrieval-Augmented Software Vulnerability Detection": https://arxiv.org/html/2609.37669 · Revisiting PLMs, ASIA CCS 2025: https://arxiv.org/html/2507.16887 · Cichoń và Dmitruk, "A Function-Level Vulnerability Score Measures Flag Rate More Than the Model: Protocol Effects on Paired Benchmarks": https://arxiv.org/html/2609.32890 · White-Basilisk, Lamprou et al., "White-Basilisk: A Hybrid Model for Code Vulnerability Detection": https://arxiv.org/html/2507.08540v4 · Semantic Trap, Huang et al., "Do Fine-Tuned LLMs Understand Vulnerabilities? An Investigation into the Semantic Trap": https://arxiv.org/html/2601.22655v3 · GRPO-VD, Simoni et al., "Improving LLM Reasoning for Vulnerability Detection via Group Relative Policy Optimization": https://arxiv.org/html/2507.03051 · VulReaD, Mukhtar et al., "VulReaD: Knowledge-Graph-guided Software Vulnerability Reasoning and Detection": https://arxiv.org/html/2602.10787 · From Lab to Reality: https://arxiv.org/html/2512.10485 · VulnScout-C: https://arxiv.org/html/2603.28309 · FusionVul: https://arxiv.org/html/2606.08553 · VulStyle: https://arxiv.org/html/2604.26313 · SOTA2: https://www.sota2.com/research/sota/vulnerability-detection-on-primevul-paired-test và https://www.sota2.com/research/sota/vulnerability-detection-on-primevul-paired-full · NeMo Gym PR: https://github.com/NVIDIA-NeMo/Gym/pull/2841 · PrimeVul repo: https://github.com/DLVulDet/PrimeVul
