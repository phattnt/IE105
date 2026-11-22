# Khảo sát tài liệu 3: công thức huấn luyện nào thật sự có tác dụng cho mô hình nhỏ

Ngày viết: 21/11/2026. Người viết: tác tử con L3 (Claude), theo phân công trong [`NHAT_KY.md`](../../experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/NHAT_KY.md).

Phạm vi: phát hiện lỗ hổng **mức hàm** cho C/C++, ưu tiên PrimeVul; mô hình mở ≤ 10B tham số chạy trên một GPU 24 GB; tài liệu 2023 đến 11/2026, ưu tiên 2025–2026. File này bổ sung cho [`khao_sat_tai_lieu.md`](khao_sat_tai_lieu.md) (viết 23/10/2026). Chỗ nào khảo sát cũ đã đúng thì chỉ ghi "khớp"; phần viết dài là các khoảng trống và các bài mới.

## Cách đọc file này

- Nguồn: chỉ dùng bài gốc (arXiv, kỷ yếu hội nghị, trang nhà xuất bản). Mức đã đọc ghi ngay cạnh tên bài:
  - `[HTML]`: đã đọc toàn bộ hoặc phần lớn bản HTML của bài;
  - `[HTML một phần]`: bản HTML hỏng hoặc chỉ đọc được một phần, có ghi thiếu gì;
  - `[abstract]`: **chỉ đọc tóm tắt**;
  - `[tìm kiếm]`: chỉ thấy trong kết quả tìm kiếm, chưa mở bài;
  - `[chưa bình duyệt]`: bản nháp hoặc dataset card, không qua phản biện.
- Số được trích bằng công cụ đọc trang (một mô hình nhỏ đọc bản HTML rồi trả lời câu hỏi), không phải chép tay từ PDF. Tôi đã tự kiểm tính nhất quán nội tại ở những chỗ làm được (mục 1.3). Trước khi đưa một số vào kết luận của nhật ký, cần mở lại bảng gốc.
- Cột "Độ tin" là đánh giá của người viết về việc con số đó nói được gì cho bài toán của ta (PrimeVul, chia theo thời gian, đo theo cặp, mô hình nhỏ). Nó không chấm chất lượng bài báo.
- Chỗ nào là phép tính hoặc suy luận của người viết thì ghi "(tự tính)" hoặc "phán đoán".
- Quy ước số: dấu chấm là dấu thập phân; số hàng nghìn viết liền.

## 0. Kết luận ngắn

1. **Chỉ một họ công thức có bằng chứng lặp lại trên dữ liệu chia theo thời gian, đo theo cặp, cho mô hình nhỏ**: SFT trên lời giải thích do teacher không được xem nhãn sinh ra (rejection sampling), sau đó RL on-policy (GRPO) với phần thưởng ở mức nguyên nhân gốc hoặc bằng chứng. Qwen3-4B trên ContextVul (985 cặp test): `P-C` 7.45 → 14.95 (SFT) → 21.08 (GRPO) → 22.60 (VULPO). Qwen2.5-Coder-7B có công cụ CPG trên một tập con PrimeVul: 6.6 → 26.4 → 37.8. Cả hai đều cấp ngữ cảnh ngoài hàm, cần teacher mạnh, LLM chấm điểm 120B và nhiều ngày GPU. Không có công cụ thì kết quả vẫn quanh mức đoán ngẫu nhiên 22.7.
2. **Ba công thức chưng cất nổi tiếng không sống sót khi nhóm khác chấm lại.** R2Vul (checkpoint gốc và bản cài lại trên Qwen3-4B), ReVD (bản cài lại), VulnLLM-R (checkpoint gốc) đạt `P-C` 3.78–5.36 trên ContextVul, thấp hơn Qwen3-4B chưa train (7.45). Bản cài lại ReVD có `P-R` 14.81, tức ròng khoảng −10.
3. **SFT chỉ với nhãn trên PrimeVul gần như vô ích cho LLM**: Qwen3-8B 2.2 → 2.8 (MiST); StarCoder2-7B 2.30, GPT-3.5 fine-tune 1.24 (bài PrimeVul).
4. **Huấn luyện theo cặp hoặc contrastive với patched twin làm hard negative chỉ có bằng chứng tăng chỉ số theo cặp trong phân phối.** PatchCon: 4.86 → 32.64 trên split ngẫu nhiên, còn 24.03 với CVE chưa thấy và 16.22 sau mốc thời gian. Ievtushenko et al.: 39.5 trong phân phối, 18.9–22.5 khi lệch phân phối (dưới mức tung đồng xu 25). **Không bài nào cho thấy lợi ích trên hàm không ghép cặp.** TrapEval và Risse & Böhme cho thấy không chuyển giao theo cả hai chiều: train theo cặp rồi test với negative không liên quan thì FPR 63–83%; train với negative không liên quan rồi test theo cặp thì FPR 94–95%.
5. **Probe trên hidden state: hai bài độc lập khớp với kết quả của dự án.** arXiv 2609.32890: xếp hạng trong cặp 0.78 trên cặp cùng độ dài, về mức ngẫu nhiên (0.55) khi bản vá xoá mã. Melo et al.: xếp hạng theo cặp 87–88% nhưng phân loại tuyệt đối chỉ AUROC 0.648, không tăng theo cỡ mô hình, probe MLP không hơn. Cả hai đều không thử chuyển giao sang hàm không ghép cặp.
6. **Độ dài**: không tìm thấy bài nào huấn luyện với hàm benign cân độ dài. Một bài tháng 10/2026 (chỉ đọc abstract) ghép độ dài 1-1 trên Devign, BigVul, DiverseVul thì PR-AUC chỉ còn hơn 0.50 từ 1.0 đến 6.5 điểm; khoảng tin cậy của BigVul và DiverseVul chứa 0.50.
7. **Dữ liệu tổng hợp và cỡ mô hình**: trên PrimeVul, dữ liệu tổng hợp làm F1 của LineVul/CodeT5 thay đổi từ −0.64 đến +0.16; LLM 7B–34B fine-tune không hơn đáng kể encoder 125M trong cùng giao thức.

## 1. Mốc tham chiếu

### 1.1 PrimeVul

- Chia theo ngày commit. Bộ đầy đủ: train 5574 hàm lỗi / 178853 hàm benign; dev 699 / 24731; test 695 / 25216.
- Bộ cặp (hàm lỗi và bản vá của nó): 4354 / 562 / 564 cặp, tổng 5480. Bài gốc và phần lớn bài sau báo trên 435 cặp test (870 hàm). Tôi chưa đối chiếu được vì sao có hai con số 435 và 564; xem `lit_1_primevul_pairs.md`.
- 27% số cặp (1473 / 5480) trở thành giống hệt nhau sau khi cắt ở 512 token ("Revisiting PLMs", arXiv 2507.16887). Khớp với khảo sát cũ.

### 1.2 Chỉ số theo cặp

- `P-C`: đúng cả hai; `P-V`: báo lỗi cả hai; `P-B`: báo sạch cả hai; `P-R`: đảo ngược.
- Mức đoán ngẫu nhiên trong bài PrimeVul: 22.70 / 26.24 / 26.42 / 24.65.
- Ròng = `P-C` − `P-R`. Các bài gọi nó là VP-S hoặc net. PACC và P-Pass@1 trùng với `P-C`.
- Nhật ký của dự án đã ghi: `P-C` đứng riêng không đáng tin, chỉ ròng mới đáng tin. Vì vậy ở dưới tôi tính thêm cột ròng mỗi khi bài gốc cho đủ số.

### 1.3 Hai đẳng thức dùng để tự kiểm số (tự tính)

Với một tập cặp cân bằng, tính theo phần trăm:

- accuracy = 50 + (`P-C` − `P-R`) / 2;
- F1 = 200 × (`P-C` + `P-V`) / (100 + `P-C` + 2 × `P-V` + `P-R`).

Tôi dùng hai đẳng thức này để kiểm số đã trích. Kết quả: cả 14 hàng của bảng 2.1 khớp đẳng thức F1 trong sai số làm tròn; cả 5 hàng ReVD khớp đẳng thức accuracy. Hệ quả: khi một bài chỉ báo accuracy và VP-S trên tập cặp thì hai số đó là **cùng một thông tin**, không suy ra được `P-C` và `P-R` riêng rẽ.

## 2. (a) Chưng cất lời giải thích và RL cho mô hình nhỏ

Hai cách tạo dữ liệu lời giải thích cần phân biệt:

- **rationalization**: teacher được xem nhãn, diff hoặc mô tả CVE rồi viết lời giải thích;
- **rejection sampling**: teacher không được xem nhãn, chỉ giữ lại những chuỗi suy luận tự ra đáp án đúng.

| Bài (mức đọc) | URL | Dữ liệu / giao thức | Baseline → kết quả | Kiểm soát lối tắt | Độ tin |
|---|---|---|---|---|---|
| R2Vul, 2025 `[HTML]` | [2504.04699](https://arxiv.org/abs/2504.04699) | Fix commit từ NVD, 5 ngôn ngữ, 18k mẫu, GPT-4o chấm lại nhãn. **Negative là hàm không liên quan, tỉ lệ 1:1, không phải patched twin.** Chia ngẫu nhiên 80/10/10. Qwen2.5-Coder 0.5B / 1.5B / 7B, teacher Qwen2.5-Coder-32B, ORPO (λ = 0.3), LoRA r = 8 | Macro-F1 mô hình 7B: đầu phân loại 75.58 → SFT lời giải thích 74.74 → R2Vul 81.47. Riêng C: 73.85 → 71.87 → 77.20 (CodeBERT 70.00). 1.5B đạt 81.03 | Khử trùng lặp bằng MD5. Không PrimeVul, không chỉ số cặp, không kiểm soát độ dài hay định danh. λ chỉnh trên test. Ở tỉ lệ 1:10 precision còn 25–27. Test ngoài duy nhất: 106 hàm Java | Thấp |
| VulnLLM-R, 2025 `[HTML]` | [2512.07533](https://arxiv.org/abs/2512.07533) | Qwen2.5-7B-Instruct; teacher DeepSeek-R1 + QwQ-32B; rejection sampling (giữ chuỗi đúng ngắn nhất), sửa theo "constitution", SFT hai giai đoạn. Dữ liệu: SVEN, Juliet, PrimeVul đã lọc (4736 benign / 4497 lỗi), ARVO, SecLLMHolmes. Benign gồm cả bản vá và hàm thường. Cách chia không ghi | F1 chính nằm trong hình, không trích được. **GRPO/DAPO sau chưng cất làm tỉ lệ bỏ sót tăng mạnh nên bị bỏ. DPO làm giảm F1** (Python / C / Java 0.723 / 0.737 / 0.870 → 0.601 / 0.631 / 0.607). Theo cỡ, F1 C/C++: 7B 0.601, Qwen3-8B 0.649, 32B 0.683 | Khử trùng theo n-gram 20 token. Không chỉ số cặp. Các số ở ô bên trái có dấu hiệu lẫn giữa hai bảng (0.601 xuất hiện ở cả hai nơi), cần mở bảng gốc | Thấp |
| ReVD, Findings ACL 2025 `[HTML]` | [2506.07390](https://arxiv.org/abs/2506.07390), [ACL](https://aclanthology.org/2025.findings-acl.467) | 28k mẫu lời giải thích; teacher Qwen2.5-Coder-32B **được xem diff, CVE và commit message** (rationalization). "Triplet SFT" là tổng ba số hạng cross-entropy, không phải margin loss. Thêm COPO | PrimeVul, accuracy / F1 / VP-S: UniXcoder 49.89 / 16.48 / −0.23; Qwen2.5-Coder-7B CoT 49.77 / 29.86 / −0.46; **ReVD-Qwen 58.05 / 63.83 / 16.09**; ReVD-Llama 56.21 / 54.91 / 12.41. Bỏ BVD + T-SFT: accuracy 51.03; bỏ COPO: 55.75 | Cách chia, khử trùng và cỡ test không ghi; một lần chạy. **Không báo `P-C`, `P-V`, `P-B`, `P-R`** | Thấp |
| OpenVul ("From SFT to RL"), 2026 và VULPO, 2025 `[HTML]` | [2602.14012](https://arxiv.org/abs/2602.14012), [2511.11896](https://arxiv.org/abs/2511.11896) | ContextVul: cặp từ PrimeVul + SecVulEval kèm ngữ cảnh liên thủ tục; **chia theo thời gian**, khử trùng, bỏ comment; 985 cặp test. Qwen3-4B, teacher DeepSeek-R1-0528, LLM chấm GPT-OSS-120B | Xem bảng 2.1. `P-C` 7.45 → 14.95 → 21.08 → 22.60 | Có chỉ số cặp đầy đủ. Không kiểm soát độ dài hay định danh; không có biến thể chỉ-một-hàm; chỉ một backbone 4B; ReVD và MARCO được cài lại "best-effort" | Vừa đến cao |
| GRPO-VD (Simoni et al.), 2025, đang phản biện `[HTML]` | [2507.03051](https://arxiv.org/abs/2507.03051) | LLaMA 3B / 8B, Qwen2.5 3B, train trên DiverseVul | Accuracy trên DiverseVul: SFT 0.50–0.62 → GRPO 0.58–0.67. OOD: BigVul 0.55–0.64, CleanVul 0.57–0.60. Phần thưởng tĩnh làm mô hình báo lỗi mọi thứ | SFT và GRPO dùng siêu tham số và prompt khác nhau. Không PrimeVul, không chỉ số cặp, không ghi khử trùng | Thấp |
| VulAgentRL, 2026 `[HTML]` | [2607.26656](https://arxiv.org/abs/2607.26656) | Qwen2.5-Coder-7B; SFT trên quỹ đạo dùng công cụ của Claude Opus 4.7, rồi GRPO với công cụ CPG; 4×H100. PrimeVul rút còn 1122 hàm, chia 8:1:1 theo repository | `P-C`: zero-shot 0.066 → SFT 0.264 → + GRPO thưởng theo phán quyết 0.277 → + thưởng CWE 0.289 → + thưởng bằng chứng **0.378**. Opus 4.7: 0.273 (p = 0.041) | Chia theo repository. Số cặp test không ghi; nếu chia 8:1:1 thì khoảng 56 cặp (tự tính). Không có biến thể chỉ-một-hàm nên không tách được tác dụng của huấn luyện và của công cụ | Vừa |
| MiST, 2026 `[HTML]` | [2609.18496](https://arxiv.org/abs/2609.18496) | Mid-training theo miền trước khi SFT; đo trên cặp PrimeVul | Xem bảng 2.2. SFT nhãn: Qwen3-8B 2.2 → 2.8; MiST-8B-DPO 10.3 → 16.3 | Không có khoảng tin cậy. Mid-training chạy trên 8×B200 (8B: 17.33 GPU-giờ) | Vừa |
| CPRVul, 2026 `[HTML]` | [2602.06751](https://arxiv.org/abs/2602.06751) | Teacher GPT-4.1 được xem fix diff; LoRA r = 256; hàm ≤ 1024 token; cách chia không ghi | **Accuracy** PrimeVul (không phải `P-C`): UniXcoder 56.65; CPRVul-7B 62.70; CPRVul-32B 67.78. Bỏ pha lời giải thích: 52.54. Bỏ chọn ngữ cảnh: 65.42. Ngữ cảnh thô làm encoder tệ đi (UniXcoder 56.65 → 54.22) | Không chỉ số cặp; không kiểm soát độ dài | Thấp đến vừa |
| Bản tái lập VulnLLM-R `[chưa bình duyệt]` | [dataset card](https://huggingface.co/datasets/Euraika/VulnLLM-R-Interprocedural-Ceiling) | PrimeVul `test_paired`, **564 cặp** | `P-C` 17.4%, accuracy 53.0%, suy ra ròng khoảng 6.0 và `P-R` khoảng 11.4 (tự tính). LoRA chỉ-phán-quyết trên 3000 hàm: 17.2. Tự chưng cất: 17.1. Chưng cất từ teacher mạnh, 212 chuỗi: 20.0; **tăng lên 1307 chuỗi: 14.2**. Đổi backbone 27B: 0.0 (đầu ra không phân tích được) | Bản nháp của tác giả, một lần chạy | Thấp, nhưng là nguồn duy nhất đo trên đúng 564 cặp |

### 2.1 Chấm lại độc lập trên ContextVul (gộp từ hai bài OpenVul và VULPO, cùng nhóm tác giả)

Cột "Ròng" do tôi tính. Trước khi trích cần kiểm hàng nào thuộc bài nào.

| Mô hình | `P-C` | F1 | `P-B` | `P-V` | `P-R` | Ròng |
|---|---:|---:|---:|---:|---:|---:|
| Qwen3-4B zero-shot | 7.45 | 15.20 | 87.61 | 1.18 | 3.76 | 3.69 |
| + SFT (lời giải thích, rejection sampling) | 14.95 | 28.26 | 79.70 | 2.39 | 2.97 | 11.98 |
| + DPO | 16.94 | 31.28 | 76.05 | 2.89 | 4.11 | 12.83 |
| + ORPO | 15.13 | 28.79 | 77.42 | 2.94 | 4.51 | 10.62 |
| OpenVul (GRPO) | 21.08 | 38.25 | 68.91 | 4.94 | 5.08 | 16.00 |
| VULPO-4B | 22.60 | 40.09 | 65.77 | 5.38 | 6.24 | 16.36 |
| DeepSeek-V3.1 | 22.50 | 39.64 | 71.95 | 3.59 | 1.95 | 20.55 |
| DeepSeek-R1-0528 | 21.55 | 37.32 | 69.37 | 3.48 | 5.61 | 15.94 |
| Qwen3-235B | 16.26 | 29.86 | 78.55 | 2.21 | 2.98 | 13.28 |
| R2VUL-7B (checkpoint gốc, zero-shot) | 3.78 | 14.68 | 81.33 | 5.32 | 9.57 | −5.79 |
| VulnLLM-R-7B (checkpoint gốc) | 5.08 | 12.18 | 89.61 | 1.75 | 3.57 | 1.51 |
| Qwen3-4B theo công thức R2Vul | 5.36 | 12.26 | 84.87 | 1.81 | 7.96 | −2.60 |
| Qwen3-4B theo công thức ReVD | 4.63 | 11.28 | 78.19 | 2.37 | 14.81 | −10.18 |
| Qwen3-4B-MARCO (GRPO chỉ thưởng phát hiện) | 11.52 | 22.24 | 85.51 | 1.36 | 1.61 | 9.91 |

Các kết quả phụ trong cùng hai bài:

- Rejection sampling hơn rationalization 201.7% tương đối về `P-C`. Tác giả cho rằng đây là lý do R2Vul, ReVD, VulnLLM-R thất bại.
- Phần thưởng chỉ ở mức phát hiện kết thúc **thấp hơn** điểm xuất phát SFT. Phần thưởng mức CWE gây reward hacking (báo sạch tất cả).
- GRPO không có cold-start SFT thì tệ hơn nhiều. SFT 5 epoch trước GRPO tệ hơn 3 epoch 9.1%.
- Lịch theo cặp so với ngẫu nhiên: 18.90 so với 18.77 trên toàn bộ dữ liệu; 17.07 so với 16.02 trên dữ liệu đã lọc theo độ khó. Curriculum không cho lợi ích.
- Thang độ khó của VULPO: 19.91 → 22.60.
- Trong 138 ca phát hiện đúng ở mức nhị phân, 88.4% sai ở mức CWE.
- Mô hình 4B sau huấn luyện (21.08) vượt Qwen3-235B zero-shot (16.26).
- Mọi mô hình trong bảng đều có `P-B` 66–90%, tức phần lớn cặp bị báo sạch cả hai.

### 2.2 MiST: `P-C` trên cặp PrimeVul, trả lời trực tiếp / CoT

| Mô hình | Trước SFT trên PrimeVul | Sau SFT nhãn trực tiếp |
|---|---:|---:|
| Qwen3-8B | 2.2 / 13.6 | **2.8 / 13.5** |
| Qwen3-32B | 4.7 / 16.4 | 5.2 / 18.2 |
| MiST-8B-DPO | 10.3 / 15.2 | 16.3 / 19.2 |
| MiST-32B-DPO | 8.6 / 15.3 | 16.4 / 21.3 |

Không có mid-training: 2.9 / 14.3; có: 14.0 / 18.0. Mọi số đều dưới mức ngẫu nhiên 22.7.

### 2.3 Rút ra cho họ (a)

- Bằng chứng tốt nhất hiện có là chuỗi SFT (teacher mù nhãn) → GRPO với phần thưởng chi tiết. Nó tăng cả `P-C` lẫn ròng (3.69 → 11.98 → 16.00). Bước SFT một mình đã cho phần lớn mức tăng ròng và là bước duy nhất vừa với một GPU 24 GB.
- Kết quả này đến từ một nhóm tác giả, một backbone 4B, có ngữ cảnh liên thủ tục. Chưa ai lặp lại ở chế độ chỉ-một-hàm.
- Dùng ReVD làm mốc "trần sạch" là không an toàn: bài gốc không báo `P-C`, và bản cài lại cho ròng âm.
- Phán đoán: tăng số chuỗi chưng cất không chắc có lợi. Điểm dữ liệu duy nhất (212 → 1307 chuỗi: 20.0 → 14.2) đi ngược, nhưng nó chưa bình duyệt và chỉ một lần chạy.
- Phán đoán: trên cùng 564 cặp, ròng khoảng 6.0 của VulnLLM-R (tự tính từ bản tái lập chưa bình duyệt) không cao hơn `Net@med` +6.7% đến +10.6% mà probe đóng băng của dự án đã đạt. Hai giao thức khác nhau (phán quyết sinh văn bản so với ngưỡng trung vị trên điểm) nên chỉ so được về cỡ.

## 3. (b) Đa nhiệm với định vị: giám sát mức dòng hoặc lời giải thích có giúp quyết định mức hàm không?

| Bài (mức đọc) | URL | Dữ liệu / giao thức | Baseline → kết quả | Kiểm soát lối tắt | Độ tin |
|---|---|---|---|---|---|
| VulLLM, 2024 `[HTML]` | [2406.03718](https://arxiv.org/abs/2406.03718) | CodeLlama-13B LoRA; train trên DiverseVul + Devign, thêm nhiệm vụ định vị và diễn giải (GPT-4). Chia ngẫu nhiên | F1 tổng: UniXcoder 61.61 → VulLLM 66.54. Bỏ đa nhiệm: 60.35 (BigVul −11.00, ReVeal −11.65). F1 dưới tấn công: 20.30 → 34.12 | **Không có ablation theo từng nhiệm vụ**, nên không tách được phần của định vị. Không PrimeVul | Thấp |
| MSIVD, 2024 `[HTML]` | [2406.05892](https://arxiv.org/abs/2406.05892) | CodeLlama-13B QLoRA. BigVul và PreciseBugs (chia theo thời gian) | F1 BigVul / PreciseBugs: chưa train 0.74 / 0.22; fine-tune nhãn 0.71 / 0.31; một vòng 0.81 / 0.33; nhiều vòng với lời giải thích, dòng lỗi và bản sửa 0.90 / 0.48. Đoán ngẫu nhiên trên PreciseBugs: 0.29 | **Không có ablation tách riêng định vị** | Thấp đến vừa |
| DCVD, NeurIPS 2026 poster `[HTML]` | [2605.11015](https://arxiv.org/abs/2605.11015) | Chỉ BigVul; test trên một tập con 30% | Bỏ giám sát mức câu lệnh: F1 mức hàm 93.85 → 84.68 | Cách chia và khử trùng không ghi; siêu tham số chỉnh trên test | Thấp |
| EDAT-MTL, 2025 `[HTML]` | [2506.23534](https://arxiv.org/abs/2506.23534) | CodeBERT; nhiệm vụ mức dòng + nhiệm vụ loại CWE; chỉ BigVul | F1 loại CWE 0.4857 → 0.5965 | Không có chỉ số nhị phân mức hàm; bảng ablation có thể ghi nhầm nhãn | Thấp |
| Steenhoek et al., 2023 `[HTML]` | [2311.04109](https://arxiv.org/abs/2311.04109) | Chèn trước các câu lệnh có khả năng lỗi; 16 cấu hình mô hình × dữ liệu | F1 tăng ở 11/16 cấu hình, cao nhất +9.57 (UniXcoder trên D2A). Chú thích đường đi lỗi không giúp | Dữ liệu cũ, không PrimeVul | Vừa |
| VULPO và VulAgentRL (xem mục 2) | | | VULPO: phần thưởng định vị giúp "ở một mức độ" (chỉ định tính). VulAgentRL: phần thưởng bằng chứng +8.9 `P-C` (cộng dồn, có công cụ) | Không tách được khỏi các thành phần khác | Thấp đến vừa |
| FocusVul, 2025 `[bị rút]` | [2505.17460](https://arxiv.org/abs/2505.17460) | Bộ chọn vùng mã học được, trên PrimeVul | v1 nêu `P-C` CodeBERT 6.91 → 26.04, Llama-3.1 7.13 → 28.49 | **Bài đã bị rút**, lý do tác giả ghi: "fundamental errors in the methodology". Không được dùng làm bằng chứng | Không dùng |
| LLMxCPG, 2025 `[HTML]` | [2507.16585](https://arxiv.org/abs/2507.16585) | Hai mô hình 32B; test PrimeVul chỉ 40 + 40 hàm | Accuracy 0.725. Fine-tune trên chuỗi lời giải thích không giúp | Test quá nhỏ; không vừa 24 GB | Thấp |
| SBVUL, 11/2026 `[abstract]` | [2611.06135](https://arxiv.org/abs/2611.06135) | Tác tử, làm việc theo câu lệnh; 200 cặp PrimeVul | 42.0% với Opus 5.5 so với 33.8% tốt nhất trước đó. Xác nhận câu lệnh ứng viên ở 23–61% số hàm đã vá | Không phải công thức huấn luyện | Chỉ abstract |
| "Revisiting PLMs", 2025 `[HTML]` | [2507.16887](https://arxiv.org/abs/2507.16887) | Cắt đầu vào về các dòng liên quan lỗ hổng | Khoảng +4% cho mô hình nhỏ | Không rõ có dùng oracle hay không | Thấp |

Rút ra cho họ (b):

- **Không có ablation sạch nào trên dữ liệu kiểu PrimeVul cho thấy giám sát định vị một mình cải thiện quyết định mức hàm.** Các mức tăng lớn đều đến từ BigVul hoặc split ngẫu nhiên, và đều gộp định vị với lời giải thích.
- Kết quả của dự án (ModernBERT với nhãn dòng: định vị tốt, quyết định mức hàm về mức ngẫu nhiên sau khi kiểm soát độ dài) không bị tài liệu nào phản bác.
- Tín hiệu dương duy nhất gần với định vị là phần thưởng bằng chứng của VulAgentRL, nhưng nó nằm trong một hệ có công cụ.

## 4. (c) Huấn luyện theo cặp, contrastive, phản thực, hard negative

| Bài (mức đọc) | URL | Dữ liệu / giao thức | Baseline → kết quả | Kiểm soát lối tắt | Độ tin |
|---|---|---|---|---|---|
| Bài PrimeVul, 2024 `[HTML]` | [2403.18624](https://arxiv.org/abs/2403.18624) | PrimeVul, chia theo thời gian, UniXcoder | `P-C`: CLS 1.60 → + CLR 1.77 → + CA-CLR 2.30 (F1 21.43 → 24.46). Trọng số lớp: F1 21.43 → 26.28 nhưng `P-C` 1.60 → 1.42 | Bộ dữ liệu đã khử trùng và chia theo thời gian | Cao |
| SVulD, 2023 `[HTML]` | [2308.11237](https://arxiv.org/abs/2308.11237) | Big-Vul, UniXcoder | F1 / accuracy trên hàm đã vá: baseline 0.303 / 0.462; SimCL (patched twin làm negative) 0.313 / 0.511; SimDFE 0.324 / 0.510; R-Drop 0.336 / 0.606. Mọi biến thể contrastive đều giảm recall | Big-Vul, không PrimeVul | Thấp |
| PatchCon, 4/11/2026 `[HTML]` | [2611.06583](https://arxiv.org/abs/2611.06583) | CodeBERT; CE + 0.01 × SupCon có trọng số (patched twin nhân 2 làm hard negative); max-pooling theo đoạn tới 2048 token. PairVul-Linux 4314 cặp, **chia ngẫu nhiên ở mức cặp** | Xem bảng 4.1. PACC 0.0486 → **0.3264**; CVE chưa thấy 0.2403; sau mốc thời gian 0.1622 | Một seed; chỉ đánh giá cân bằng; false positive trên hàm thường "not evaluated"; nhạy với trọng số (w_p = 4 cho 0.1736); không kiểm soát lối tắt độ dài | Vừa cho chỉ số cặp trong phân phối; thấp cho mọi thứ khác |
| Ievtushenko et al., 10/2026 `[HTML]` | [2610.14296](https://arxiv.org/abs/2610.14296) | 8065 cặp đã khử trùng từ PrimeVul, TitanVul, VulGate; các nhóm lệch theo mẫu, dự án, thời gian | Accuracy: CodeBERT CE 0.605; CE + SupCon với batch đủ cặp 0.614; **Qwen2.5-Coder-7B QLoRA phân loại, sampler giữ cặp 0.627** (FPR trên bản vá 0.394). Đúng cả cặp: 39.5% trong phân phối; 22.5% mẫu chưa thấy; 19.8% theo thời gian; 18.9% khác dự án | SupCon không cải thiện OOD. Không có hàm benign không ghép cặp; không kiểm soát độ dài | Vừa |
| TrapEval, 2026 `[HTML]` | [2601.22655](https://arxiv.org/abs/2601.22655) | LoRA r = 8 trên năm LLM 6.7–8B; chia theo commit. V2P = lỗi so với bản vá; V2N = lỗi so với hàm thường không liên quan | Xem bảng 4.2 | Không huấn luyện trộn, không kiểm soát độ dài, không chỉ số cặp | Vừa đến cao cho kết luận "không chuyển giao" |
| Risse & Böhme, USENIX Security 2024 `[HTML]` | [2306.17193](https://arxiv.org/abs/2306.17193) | VulnPatchPairs; các phép biến đổi giữ ngữ nghĩa | Train trên dữ liệu chuẩn: 0.657 trên chuẩn, 0.434 trên VulnPatchPairs. Train trên VulnPatchPairs: 0.57–0.62 ở đó, chỉ 0.55–0.58 trên chuẩn. Augment bằng đúng phép biến đổi lúc test khôi phục 69% phần mất; phép khác làm tệ hơn | Chính bài là một phép kiểm soát lối tắt | Cao (mô hình thế hệ encoder) |
| ReVD "triplet SFT" (xem mục 2) | | | Mức tăng chỉ được báo gộp với dữ liệu lời giải thích | Không tách được | Thấp |
| OpenVul, lịch theo cặp (xem mục 2.1) | | | Khoảng 0 đến +1 `P-C` | | Vừa |
| VISION, 2025 `[HTML]` | [2508.18933](https://arxiv.org/abs/2508.18933) | GNN, chỉ CWE-20; 13778 hàm PrimeVul thật + 13778 phản thực do GPT-4o-mini sinh | Test là hỗn hợp thật và phản thực để riêng; không có tập test thật độc lập | Số trong abstract không khớp hoàn toàn với bảng | Thấp |
| VulGate ("Data and Context Matter"), 2025 `[HTML một phần]` | [2508.16625](https://arxiv.org/abs/2508.16625) | 236663 hàm từ 10 bộ; "hard negative" là cặp hàm có cosine ≥ 0.90 (khoảng 89% tập train) | Nêu mức tụt chỉ 4–6% từ dữ liệu đã thấy sang PrimeVul | Bản HTML hỏng ở phần kết quả. **Không có ablation có và không có hard negative.** Không chỉ số cặp | Thấp |

### 4.1 PatchCon trên PairVul-Linux

| Mô hình | PACC (= `P-C`) |
|---|---:|
| UniXcoder | 0.0046 |
| CodeBERT | 0.0486 |
| ContraBERT | 0.0671 |
| SCL-CVD | 0.1505 |
| DELTA | 0.2060 |
| Vul-RAG (GPT-4o, tính lại trên split riêng của nó) | 0.2923 |
| PatchCon | **0.3264** (accuracy 0.603) |

- Ablation: chỉ đưa cặp vào đầu vào 0.0903; thêm max-pooling 0.2384; thêm SupCon không trọng số 0.2708; bỏ cặp bản vá 0.0718.
- CVE chưa thấy (154 cặp): 0.2403. VentiVul sau mốc thời gian (111 cặp): 0.1622, so với SCL-CVD 0.1351, DELTA 0.1261, CodeBERT 0.0450.
- Tự tính: accuracy 0.603 trên cặp cân bằng tương ứng ròng khoảng 20.6, tức `P-R` khoảng 12.0. Mức tung đồng xu độc lập cho PACC là 25%.

### 4.2 TrapEval: train một kiểu negative, test kiểu khác (không dùng lời giải thích)

| Train → test | Accuracy | FPR |
|---|---:|---:|
| V2P → V2P | 55.6–58.3 | 45.8–68.3 |
| V2P → V2N | 51.8–55.3 | 63.0–83.0 |
| V2N → V2N | 75.4–81.6 | 21.7–30.2 |
| V2N → V2P | 57.6–58.7 (recall khoảng 97%) | 94.4–95.2 |

Khi thêm lời giải thích chưng cất: V2P → V2P 51.7–53.9; V2N → V2N 61.9–68.4 (đều giảm).

### 4.3 Rút ra cho họ (c)

- Huấn luyện theo cặp **có** tăng chỉ số theo cặp, nhưng mức tăng lớn chỉ thấy trên split ngẫu nhiên và co lại nhanh: 32.6 → 24.0 → 16.2 (PatchCon), 39.5 → 18.9–22.5 (Ievtushenko). Trên PrimeVul chia theo thời gian, contrastive chỉ cho +0.7 `P-C`.
- **Không bài nào đo mô hình train theo cặp trên hàm không ghép cặp ở tỉ lệ thực tế rồi báo có lợi.** Hai bài đo trực tiếp việc chuyển giao (TrapEval, Risse & Böhme) đều cho kết quả âm theo cả hai chiều. PatchCon ghi rõ là chưa đánh giá false positive trên hàm thường.
- Khoảng trống chưa ai thử: huấn luyện **trộn** cặp với hàm benign không ghép cặp. TrapEval không có nhánh trộn. Đây đúng là vùng mà phương án QLoRA của dự án định bước vào.

## 5. (d) Loại đặc trưng giả, huấn luyện bền vững, độ dài như biến nhiễu

| Bài (mức đọc) | URL | Dữ liệu / giao thức | Baseline → kết quả | Kiểm soát lối tắt | Độ tin |
|---|---|---|---|---|---|
| CausalVul, ICSE 2024 `[HTML]` | [2310.07958](https://arxiv.org/abs/2310.07958) | Devign và Big-Vul; backdoor adjustment | Trong phân phối F1 +0.02 đến +0.05 (CodeBERT Devign 0.61 → 0.66). Chéo bộ dữ liệu vẫn rất thấp: Devign → Big-Vul 0.11 → 0.13; Big-Vul → Devign 0.08 → 0.18; UniXcoder 0.07 → 0.21 | Đặc trưng giả chỉ gồm tên biến và tên API. **Không có độ dài.** Không PrimeVul | Vừa cho điều nó đo; không trả lời câu hỏi độ dài |
| Wang, Hu, Wei, "Evaluating AI-Based Function-Level Vulnerability Ranking: Length Effects and Cross-Project Generalization", CMC, trực tuyến 30/10/2026 `[abstract]` | [trang bài](https://www.techscience.com/cmc/online/detail/28852), DOI 10.32604/cmc.2026.091200 | Devign, BigVul, DiverseVul; TF-IDF + LR, code metrics + LR, GraphCodeBERT | Độ dài tương quan dương với nhãn lỗi ở BigVul và DiverseVul, không ở Devign. Bỏ đặc trưng độ dài: PR-AUC giảm 31.7–39.1% (BigVul), 12.9–20.6% (DiverseVul). **Sau khi ghép độ dài 1-1, PR-AUC chỉ hơn 0.50 từ 1.0 đến 6.5 điểm; khoảng tin cậy của BigVul và DiverseVul chứa 0.50.** Chia tách theo dự án: PR-AUC giảm 23.7–60.5% | Chính bài là phép kiểm soát độ dài. Không PrimeVul, không cặp, không LLM | Vừa (chỉ abstract) |
| Melo et al., EMNLP Findings 2026 `[HTML]` (chi tiết ở mục 6) | [2610.27257](https://arxiv.org/abs/2610.27257) | Probe trên 8 LLM 6.7B–15B | Mã lỗi dài hơn khoảng 20% trong DeltaSecommits. Hồi quy bỏ số token: AUROC vẫn 0.64–0.66 | Có hồi quy độ dài; không có baseline tf-idf, không nhãn xáo trộn | Vừa |
| PatchCon, White-Basilisk | xem mục 4 và 8 | | Có báo theo khoảng độ dài, không có kiểm soát độ dài | | |

Rút ra cho họ (d):

- Không tìm thấy bài nào **huấn luyện** với hàm benign cân độ dài, hoặc dùng độ dài làm biến trong backdoor adjustment.
- Câu "chưa ai" của khảo sát cũ về độ dài nay đã lỗi thời một phần: bài CMC ghép độ dài 1-1, Melo et al. hồi quy độ dài khỏi probe. Cả hai đều không làm trên cặp PrimeVul và không dùng LLM fine-tune, nên phần đo của dự án (trừ độ dài khỏi điểm mô hình trên PrimeVul rồi tính lại ROC) vẫn chưa ai công bố.
- Phán đoán: kết quả của CMC (sau khi cân độ dài, tín hiệu còn 1.0–6.5 điểm PR-AUC) cùng cỡ với Debiased ROC 0.589 của dự án. Hai con số trên hai bộ dữ liệu khác nhau, chỉ nên coi là cùng hướng.

## 6. (e) Probe trên hidden state

### 6.1 arXiv 2609.32890 là gì `[HTML, bản v2]`

- Tên: "A Function-Level Vulnerability Score Measures Flag Rate More Than the Model: Protocol Effects on Paired Benchmarks". Tác giả: Maciej Cichoń, Bartłomiej Dmitruk. Nộp 26/9/2026, v2 19/10/2026; cs.LG; NeurIPS 2026 Workshop on Trust-AI-Eval. URL: <https://arxiv.org/abs/2609.32890>.
- Đây là **bài về giao thức đánh giá**, có một phần probe; không phải bài chuyên về probe và không đề xuất công thức huấn luyện.
- Mô hình: 7 mô hình API + 61 mô hình mở tự chạy (1.5B–36B), tổng 68.
- Benchmark: PrimeVul paired (435 cặp, chấm 200), VulnPatchPairs (1146 / 200), PairVul (578 / 200), JitVul (808 / 200), SecLLMHolmes (33). Tập gộp cho probe: 5705 cặp (1756 PrimeVul, 1408 ARVO, 2541 fix commit từ CVE), rút 1000 cặp.
- Luận điểm chính: F1 mức hàm tương quan với `P-V` (Spearman +0.86, khoảng tin cậy +0.74 đến +0.92), gần như không tương quan với `P-C` (+0.16, khoảng −0.16 đến +0.46). Tức là F1 đo tỉ lệ báo lỗi nhiều hơn là đo khả năng phân biệt.
- 37/68 mô hình có khoảng tin cậy của điểm ròng chứa 0. Bài cũng viết "37 of the 61 open models", hai mẫu số không khớp nhau.
- Probe: logistic regression (C = 0.5) trên hidden state đã chuẩn hoá, mean-pooling, mọi tầng, báo tầng tốt nhất, 5 fold nhóm theo dự án, 67 checkpoint.

| Tập con | Probe (xếp hạng trong cặp) | tf-idf |
|---|---|---|
| Cùng độ dài (lệch < 5%, n = 564) | 0.72–0.83, trung vị 0.78 | 0.64 |
| Lệch 5–20% (n = 319) | 0.80–0.89 | 0.85 |
| Lệch > 20% (n = 117) | khoảng 0.85 | khoảng 0.85 |
| Bản vá xoá mã (n = 125) | 0.41–0.64, trung vị 0.55 | 0.45 |
| Tất cả, tầng tốt nhất | 0.758–0.834 | 0.728 |

- Đối chứng: nhãn xáo trộn 0.42–0.50; phán quyết sinh văn bản 0.50–0.57; logit khi prompt 0.45–0.55; activation oracle 0.43–0.52.
- Bản vá dài hơn ở 87.5% số cặp. Luật "ngắn hơn là lỗi" đạt 0.875 ở Phụ lục J nhưng 0.91 ở Mục 5; bài không giải thích chỗ lệch.
- Tương quan giữa chênh độ dài và điểm trong cặp: tf-idf r = −0.59, probe r = −0.33.
- Hạn chế do chính bài nêu: hướng của probe "corresponds to code a patch adds"; probe được train trên mọi cặp chứ không riêng cặp cùng độ dài; không có đối chứng mô hình khởi tạo ngẫu nhiên; chưa thử xem mô hình có dùng hướng đó hay không.
- **Bài không thử chuyển giao sang hàm không ghép cặp và không thử chéo bộ dữ liệu.**

So với dự án: xếp hạng trong cặp sau khử độ dài 78.8% (TF-IDF 69.8%) và `PatchRemoves` 50.8–69.2% trên 65 cặp, theo `NHAT_KY.md`. Con số thứ nhất gần trùng 0.78 của bài. Con số thứ hai nằm cùng vùng với 0.41–0.64 của bài, hơi cao hơn và đo trên mẫu nhỏ hơn. Phần dự án có mà bài không có là phép thử trên hàm không ghép cặp (Debiased ROC 0.589).

### 6.2 Các bài probe liên quan

| Bài (mức đọc) | URL | Dữ liệu / giao thức | Kết quả | Kiểm soát lối tắt | Độ tin |
|---|---|---|---|---|---|
| Melo et al., "When Models Know but Can't Linearly Say: Relational Encoding Limits Linear Vulnerability Classification in Code LLMs", EMNLP Findings 2026 `[HTML]` | [2610.27257](https://arxiv.org/abs/2610.27257) | 8 mô hình 6.7B–15B; DeltaSecommits 1618 cặp, SVEN 423, PreciseBugs 4101; chỉ C; CV phân tầng theo cặp; logistic regression sau PCA-50 | Phân loại tuyệt đối lỗi / an toàn: AUROC đỉnh 0.648 (0.641–0.657 mỗi mô hình sau kiểm soát độ dài). Probe MLP 0.635–0.644. **Căn chỉnh theo cặp 87–88%** (70.19% ở tầng 27). 7B trung bình 85.85% so với 13–15B 85.58%. Loại CWE: AUROC trung vị 0.877 | Hồi quy bỏ số token. Không tf-idf, không nhãn xáo trộn; thừa nhận dấu vết bản vá chưa giải quyết. Không thử chéo bộ dữ liệu, không fine-tune. Gợi ý dùng mục tiêu theo cặp hoặc contrastive nhưng **không thử** | Vừa đến cao |
| "A Mixture of Linear Corrections Generates Secure Code", 2025 `[HTML]` | [2507.09508](https://arxiv.org/abs/2507.09508) | SVEN, 9 CWE, khoảng 50–150 điểm train mỗi CWE, probe trên token cuối | Accuracy probe Qwen2.5-Coder 3B / 7B / 14B: 69 / 79 / 82, so với prompting 51 / 49 / 40 | Không kiểm soát; probe riêng từng CWE; tập đánh giá rất nhỏ | Thấp |
| SAGE, ISSTA 2026 `[HTML, phần chính]` | [2604.19031](https://arxiv.org/abs/2604.19031) | LLM đóng băng + SAE JumpReLU theo nhiệm vụ + đầu tuyến tính. PrimeVul: train 9157 mẫu cân bằng, **test 24788 mẫu tỉ lệ 1:44**. RTX 3090, 2.6 giờ cho 7B | CodeLlama-7B trên PrimeVul: SAGE F1 23.04, BAcc 64.52, MCC 0.2375. Probe tuyến tính thường: F1 11.18, BAcc 72.67, MCC 0.1532. Fine-tune thường: MCC 0.1218. SAE không giám sát 0.1791. BigVul MCC 0.3878 → 0.7874. PreciseBugs −0.0058 → 0.1050 | **Không chỉ số cặp, không kiểm soát độ dài, không tf-idf.** Kết quả theo cỡ mô hình chỉ có trong hình | Vừa |
| "Are Sparse Autoencoders Useful for Java Function Bug Detection?", 2025 `[HTML]` | [2505.10375](https://arxiv.org/abs/2505.10375) | Đặc trưng SAE của GPT-2 Small / Gemma 2B + random forest trên cặp lỗi / vá; GitBug-Java 90 lỗi | F1 tới 0.89 | Chia ngẫu nhiên 80/20; không rõ có giữ hai nửa cặp cùng phía hay không | Thấp |
| LPASS, 2025 `[HTML]` | [2505.24451](https://arxiv.org/abs/2505.24451) | Probe dự đoán đặc trưng độ phức tạp mã trên BERT-large, Gemma-2B để chọn điểm cắt tầng | Không phải probe lỗ hổng | | Không liên quan trực tiếp |
| arXiv 2605.29737, 2608.30025 `[tìm kiếm]` | | Về sinh mã không an toàn | Chưa mở | | Chưa đọc |

Rút ra cho họ (e):

- Hai nhóm độc lập (2609.32890 và Melo et al.) thấy cùng một hình: thứ tự trong cặp đọc được tuyến tính ở mức 0.78–0.88, còn phân loại tuyệt đối chỉ 0.64–0.66. Đây cũng là hình mà dự án đo được.
- Cả hai không cho thấy tăng theo cỡ mô hình (1.5B–36B: 0.758–0.834; 7B so với 13–15B: 85.85 so với 85.58).
- Chưa ai chứng minh rằng tín hiệu trong cặp khác với "mã mà bản vá thêm vào". 2609.32890 nêu thẳng đây là hạn chế, và tập con "bản vá xoá mã" về mức ngẫu nhiên.
- SAGE là kết quả duy nhất cho thấy đặc trưng từ LLM đóng băng vượt fine-tune trên test PrimeVul mất cân bằng, và nó vừa với một GPU 24 GB. Nhưng nó thiếu đúng các đối chứng mà dự án quan tâm (độ dài, tf-idf, cặp).

## 7. (f) Dữ liệu tổng hợp

| Bài (mức đọc) | URL | Dữ liệu / giao thức | Baseline → kết quả | Kiểm soát lối tắt | Độ tin |
|---|---|---|---|---|---|
| VulScribeR, 2024–2025 `[HTML]` | [2408.04125](https://arxiv.org/abs/2408.04125) | Chèn lỗ hổng bằng LLM + RAG; đo trên test PrimeVul thật | Xem bảng 7.1. LineVul 23.06 → 22.42 (Injection) hoặc 23.22 (Extension). Trên test ReVeal / BigVul: LineVul 8.39 → 16.10 / 12.43 → 14.22 | Mẫu sinh đúng 72–90%. Có baseline random oversampling | Cao cho kết luận "≈ 0 với transformer" |
| AVIATOR, 2025–2026 `[HTML]` | [2508.20866](https://arxiv.org/abs/2508.20866) | Chèn bằng nhiều tác tử; train và test trên PrimeVul | F1: Devign 8.55 → 13.45; ReVeal 12.62 → 13.97; LineVul 23.06 → 23.18; CodeT5 22.07 → 22.01. Devign → BigVul +2.5 đến +4. GRPO cho bộ chèn không có lợi và mất khoảng 10 ngày so với 10 giờ SFT | | Cao cho kết luận "≈ 0 với transformer" |
| TitanVul / BenchVul, ICSE 2026 `[abstract]` | [2507.21817](https://arxiv.org/abs/2507.21817) | Làm sạch dữ liệu + sinh RVG; benchmark cân bằng do tác giả tuyển | Mô hình train trên BigVul: 0.703 trong phân phối, 0.493 trên BenchVul; train trên TitanVul 0.881; thêm dữ liệu RVG 0.932 | Không PrimeVul; benchmark cân bằng | Thấp đến vừa (chỉ abstract) |
| Yi, Nong, Li, Cai, ICSE 2026 `[abstract]` | [trang hội nghị](https://conf.researchr.org/details/icse-2026/icse-2026-research-track/134/Exploring-and-Improving-Real-World-Vulnerability-Data-Generation-via-Prompting-Large-) | Sinh dữ liệu lỗ hổng bằng prompt LLM | Chèn thành công tới 93% trên mã tổng hợp, 88% trên mã thật; accuracy mô hình hạ nguồn tới +36.2% | Abstract không nêu tập test. PDF không đọc được | Thấp (chỉ abstract) |
| VulnScout-C, 2026 `[HTML, 100k ký tự đầu]` | [2603.28309](https://arxiv.org/abs/2603.28309) | Mô hình 693M (353M hoạt động khi suy luận); train trên Juliet, FormAI-v2, 33565 mẫu tổng hợp có kiểm chứng ESBMC, SecVulEval, BenchVul | Chỉ test trên CASTLE: 250 micro-benchmark viết tay. F1 85.4%. Bỏ dữ liệu tổng hợp: F1 0.33 → 0.821 | **Không có test CVE thật, không PrimeVul.** Một seed | Thấp |
| GraftyVul, 2026 `[abstract]` | [2608.27928](https://arxiv.org/abs/2608.27928) | 212 chương trình có exploit kiểm chứng, bằng Python, TypeScript, Java, Go, C# | Abstract không có kết quả huấn luyện detector | Không phải C/C++ | Chỉ abstract |
| VISION (xem mục 4) | | Phản thực cho CWE-20 | Không có tập test thật độc lập | | Thấp |
| CyberForge, 2026 `[tìm kiếm]` | arXiv 2608.06471 | Chưa mở | | | Chưa đọc |

### 7.1 VulScribeR: F1 trên test PrimeVul theo detector

| Phương pháp | Devign (GNN) | ReVeal (GNN) | LineVul |
|---|---:|---:|---:|
| Không augment | 8.55 | 12.62 | 23.06 |
| VulGen | 9.11 | 9.72 | 22.99 |
| VGX | 10.15 | 9.82 | 23.06 |
| Random oversampling | 13.04 | 13.07 | 22.89 |
| Injection | 13.31 | 13.51 | 22.42 |
| Extension | 13.33 | 14.11 | 23.22 |

Rút ra cho họ (f):

- Câu "dữ liệu tổng hợp ≈ 0 trên PrimeVul" của khảo sát cũ **khớp** với LineVul và CodeT5.
- Cần thêm một sắc thái: detector GNN yếu có tăng +1.4 đến +4.9 F1, nhưng random oversampling đã lấy phần lớn mức tăng đó (Devign: 13.04 so với 13.31–13.33; ReVeal: 13.07 so với 13.51–14.11).
- Không tìm thấy bài nào cho thấy dữ liệu tổng hợp cải thiện chỉ số theo cặp trên PrimeVul.

## 8. (g) Cỡ mô hình và lượng dữ liệu

| Bài (mức đọc) | URL | Dữ liệu / giao thức | Kết quả theo cỡ | Kiểm soát lối tắt | Độ tin |
|---|---|---|---|---|---|
| Bài PrimeVul, 2024 `[HTML]` | [2403.18624](https://arxiv.org/abs/2403.18624) | Cùng một giao thức fine-tune trên PrimeVul | `P-C`: CodeT5 (60M) 1.06; CodeBERT 1.77; UniXcoder 1.60; StarCoder2-7B 2.30 (F1 18.05); CodeGen2.5-7B 3.01; GPT-3.5 fine-tune 1.24 | Chia theo thời gian, có chỉ số cặp | Cao |
| "Revisiting Pre-trained Language Models for Vulnerability Detection", 2025 `[HTML]` | [2507.16887](https://arxiv.org/abs/2507.16887) | 18 mô hình 125M–34B; mô hình nhỏ fine-tune đầy đủ, LLM dùng LoRA; split thời gian dựa trên PrimeVul; tập OOD 646 / 24890 hàm (CVE 10/2023–10/2024) | Balanced accuracy OOD: CodeBERT 67.02; UniXcoder 68.61; **PDBERT (125M) 71.27**; DeepSeek-Coder-6.7B 68.99; DeepSeek-Coder-33B 70.48; CodeLlama-34B 65.67; WizardCoder-33B 68.90; GPT-4 prompt 60.00 | Không chỉ số cặp, không phân tích độ dài | Cao cho câu "to hơn không tốt hơn" |
| Ouchebara & Dupont, 2025 `[HTML]` | [2512.09006](https://arxiv.org/abs/2512.09006) | Llama-3.1-8B QLoRA; BigVul và PrimeVul **cân bằng bằng under-sampling**; cách chọn benign không ghi | PrimeVul accuracy / F1: QLoRA sinh văn bản 0.573 / 0.55; QLoRA đầu phân loại 0.740 / 0.73; "double fine-tuning" 0.768 / 0.79; CodeBERT 0.761 / 0.74; UniXcoder 0.770 / 0.77 | Không phân biệt cặp và không cặp; một split, không khoảng tin cậy | Vừa |
| MiST (mục 2.2) | | | 8B và 32B kết thúc cùng `P-C` (16.3 so với 16.4) | | Vừa |
| R2Vul (mục 2) | | | 1.5B gần bằng 7B (81.03 so với 81.47) | | Thấp |
| CPRVul (mục 2) | | | 7B → 32B: +5.08 accuracy | | Thấp đến vừa |
| VulnLLM-R (mục 2) | | | F1 C/C++ 7B 0.601 → 32B 0.683 | Số cần kiểm lại | Thấp |
| Probe (mục 6) | | | Không tăng theo cỡ ở cả hai bài | | Vừa đến cao |
| White-Basilisk, 2025 `[HTML]` | [2507.08540](https://arxiv.org/abs/2507.08540) | Mô hình 200M, ngữ cảnh dài | PrimeVul F1 0.291; `P-C` 12.92, `P-V` 42.08, `P-B` 42.92, `P-R` 2.08. Theo độ dài ngữ cảnh: F1 0.142 ở 512 token → 0.235 ở 16K | Checkpoint được chọn trên tập test rồi báo trên tập validation. `P-C` dưới mức ngẫu nhiên | Thấp đến vừa |
| Shestov et al., 2024 `[HTML]` | [2401.17010](https://arxiv.org/abs/2401.17010) | WizardCoder-13B so với ContraBERT, Java | AUC +0.01 đến +0.03 | | Thấp |
| Jiang et al., 2024 `[HTML]` | [2412.18260](https://arxiv.org/abs/2412.18260) | LoRA trên LLM 7–8B; ReVeal, Devign, DiverseVul | LLM thua UniXcoder trên mẫu ngắn | | Vừa |
| Luận văn thạc sĩ Lund, 2026 `[abstract]` | [bản ghi](https://lup.lub.lu.se/student-papers/record/9229367) | Fine-tune mô hình chạy cục bộ | Tốt nhất: CodeLlama-7B F1 0.12 | Abstract không nêu bộ dữ liệu | Chỉ abstract |
| "From Lab to Reality", JSS `[abstract]` | [2512.10485](https://arxiv.org/abs/2512.10485) | | Chỉ đọc abstract | | Chỉ abstract |

Rút ra cho họ (g):

- Trong cùng giao thức trên PrimeVul, LLM 7B fine-tune chỉ hơn encoder 125M từ 0.5 đến 1.4 điểm `P-C` (2.30–3.01 so với 1.60–1.77), tất cả cách xa mức ngẫu nhiên 22.7. Về balanced accuracy OOD, LLM 6.7B–34B (65.7–70.5) không hơn encoder (67.0–71.3).
- Thứ tạo khác biệt là **cách** huấn luyện: mô hình 4B được huấn luyện đúng cách (21.08) vượt mô hình 235B zero-shot (16.26).
- Trên PrimeVul cân bằng không theo cặp, QLoRA sinh văn bản (0.573) kém xa QLoRA có đầu phân loại (0.740), và đầu phân loại trên 8B vẫn không hơn UniXcoder (0.770).
- **Không tìm thấy nghiên cứu đường cong học (learning curve) nào trên PrimeVul.** Điểm dữ liệu duy nhất về tăng lượng dữ liệu chưng cất là bản tái lập chưa bình duyệt ở mục 2 (212 → 1307 chuỗi: 20.0 → 14.2).

## 9. (h) Các kết quả âm, liệt kê tường minh

| Điều đã thử | Kết quả | Nguồn |
|---|---|---|
| Công thức R2Vul, ReVD, VulnLLM-R trên dữ liệu cặp chia theo thời gian | `P-C` 3.78–5.36, thấp hơn Qwen3-4B chưa train 7.45; ròng −10.18 đến +1.51 | OpenVul, VULPO |
| SFT chỉ nhãn trên PrimeVul | Qwen3-8B 2.2 → 2.8; GPT-3.5 fine-tune 1.24; StarCoder2-7B 2.30 | MiST, bài PrimeVul |
| Contrastive và trọng số lớp trên PrimeVul | `P-C` +0.17 đến +0.70; trọng số lớp làm `P-C` giảm 1.60 → 1.42 | bài PrimeVul |
| GRPO/DAPO sau chưng cất; DPO | Tỉ lệ bỏ sót tăng mạnh, bị bỏ; DPO giảm F1 ở cả ba ngôn ngữ | VulnLLM-R |
| Phần thưởng chỉ mức phát hiện; phần thưởng mức CWE | Thấp hơn điểm xuất phát SFT; reward hacking | OpenVul |
| Curriculum và lọc theo độ khó | Không lợi; lọc làm giảm (18.9 → 16–17) | OpenVul |
| SupCon với batch đủ cặp | Không cải thiện OOD | Ievtushenko et al. |
| Train theo cặp rồi test không cặp, và ngược lại | FPR 63–83% và 94–95% | TrapEval |
| Train trên VulnPatchPairs | 0.55–0.58 trên test chuẩn, so với 0.657 khi train chuẩn | Risse & Böhme |
| Thêm lời giải thích chưng cất vào LoRA 6.7–8B | V2N → V2N 75.4–81.6 giảm còn 61.9–68.4 | TrapEval |
| SFT lời giải thích so với đầu phân loại, riêng ngôn ngữ C | 71.87 so với 73.85 (7B) | R2Vul |
| Dữ liệu tổng hợp cho transformer trên PrimeVul | LineVul 23.06 → 22.42–23.22; CodeT5 22.07 → 22.01 | VulScribeR, AVIATOR |
| GRPO cho bộ chèn lỗ hổng | Không lợi, 10 ngày so với 10 giờ | AVIATOR |
| Chọn vùng mã học được (FocusVul) | Bài bị rút vì lỗi phương pháp | arXiv 2505.17460 |
| Fine-tune trên chuỗi lời giải thích ở 32B | Không giúp | LLMxCPG |
| Tăng 7 lần số chuỗi chưng cất | 20.0 → 14.2 | bản tái lập `[chưa bình duyệt]` |
| Đưa ngữ cảnh thô vào encoder | UniXcoder 56.65 → 54.22 | CPRVul |
| Probe MLP thay cho probe tuyến tính | 0.635–0.644 so với 0.648 | Melo et al. |
| Backbone lớn hơn trong cùng giao thức | Không lợi rõ (xem mục 8) | bài PrimeVul, Revisiting PLMs, MiST |

## 10. Đối chiếu với `khao_sat_tai_lieu.md`

Các số đã kiểm lại và **khớp**: VULPO-4B 22.6; VulAgentRL 37.8; MiST 8B 2.8 → 16.3; các số của 2609.32890 (87.5%, probe 0.78, tf-idf 0.64, luật độ dài 0.875–0.91); CA-CLR +0.7 `P-C`; 27% cặp trùng nhau sau khi cắt 512 token; PDBERT +4.3 trên OOD 2024 (71.27 so với 67.02); AVIATOR 23.1 → 23.2 và 22.1 → 22.0; CausalVul chỉ xét tên biến và tên API.

Các chỗ cần sửa hoặc thêm sắc thái:

1. **ReVD (dòng 116 và 138 của khảo sát cũ).** Bài gốc chỉ báo accuracy 58.05, F1 63.83, VP-S 16.09. Theo mục 1.3, accuracy và VP-S là cùng một thông tin. Từ ba số đó chỉ suy ra được recall khoảng 74.0% và FPR trên bản vá khoảng 58.0% (tự tính); `P-C` có thể nằm bất kỳ đâu trong khoảng 16.1–42.1. Hai số "~17.9 / ~2.3" vì vậy không phải số gốc và không suy ra được. Thêm nữa, bản cài lại công thức ReVD trên ContextVul cho ròng −10.18.
2. **SVulD (dòng 87).** Biến thể dùng patched twin làm negative (SimCL: 0.313 / 0.511) kém hai biến thể contrastive còn lại nhưng vẫn **trên** baseline không contrastive (0.303 / 0.462). Chữ "tệ hơn" chỉ đúng khi so với R-Drop.
3. **Dữ liệu tổng hợp (dòng 15, 151).** "PrimeVul 23.1 → 22.4" là biến thể Injection; biến thể Extension cho 23.22. Detector GNN có tăng, chủ yếu ngang random oversampling.
4. **Độ dài (dòng 14, 203).** "Chưa ai" đã lỗi thời một phần sau bài CMC 30/10/2026 và Melo et al. (xem mục 5).
5. **VulAgentRL.** Tập test có thể rất nhỏ (khoảng 56 cặp, tự tính), nên 37.8 có khoảng tin cậy rộng.
6. **PDBERT "78.3 so với 73.1" trên split thời gian (dòng 82).** Tôi không thấy cặp số này trong lần đọc "Revisiting PLMs"; chưa kiểm chứng.
7. **CausalVul "F1 tụt 11–41%" (dòng 201).** Tôi không trích được số này; chưa kiểm chứng.

Các bài không có trong khảo sát cũ, nay bổ sung: Melo et al. (2610.27257), Ievtushenko et al. (2610.14296), PatchCon (2611.06583), TrapEval (2601.22655), SAGE (2604.19031), VulnLLM-R (2512.07533), bài CMC về độ dài, SBVUL (2611.06135), việc FocusVul bị rút.

## 11. Hàm ý cho phương án QLoRA + pairwise loss + benign cân độ dài (phán đoán của người viết)

1. Tài liệu ủng hộ dự đoán rằng pairwise loss sẽ tăng xếp hạng trong cặp và `P-C` **trong phân phối**. Tài liệu không ủng hộ dự đoán rằng mức tăng đó sống sót khi lệch thời gian, hoặc chuyển sang hàm không ghép cặp.
2. Phần "benign cân độ dài trộn với cặp" là vùng chưa ai thử. Bằng chứng lân cận đều âm (TrapEval, Risse & Böhme, Ievtushenko). Nếu chạy, kết quả sẽ là điểm dữ liệu mới dù dương hay âm, nhưng xác suất tiên nghiệm đạt cổng là thấp.
3. Cổng Debiased ROC ≥ 0.65 nằm ngang mức tốt nhất mà probe tuyến tính đã công bố đạt được sau kiểm soát độ dài (0.641–0.657, Melo et al.). Bộ dữ liệu khác và bài toán hơi khác (lỗi so với bản vá, không phải lỗi so với hàm thường), nên chỉ so được về cỡ. Tôi không tìm thấy bài nào vượt rõ mức đó bằng đặc trưng đóng băng có kiểm soát độ dài.
4. Nếu vẫn chạy, bốn phép đo sau làm cho kết quả đọc được, và đều lấy từ các bài trên: tập con cùng độ dài và tập con "bản vá xoá mã" (2609.32890); bảng chéo V2P / V2N (TrapEval); tập CVE chưa thấy và tập sau mốc thời gian (PatchCon); baseline tf-idf dưới cùng kiểm soát.
5. Hướng duy nhất có mức tăng lặp lại và vừa một GPU 24 GB là riêng bước SFT trên lời giải thích do teacher mù nhãn sinh: ròng 3.69 → 11.98 trên Qwen3-4B. Nó vẫn dưới mức ngẫu nhiên về `P-C` và được đo khi có ngữ cảnh liên thủ tục.

## 12. Xếp hạng cuối

Tiêu chí: (i) chia theo thời gian hoặc theo dự án; (ii) có chỉ số theo cặp hoặc test mất cân bằng thực tế; (iii) được nhóm khác lặp lại; (iv) mô hình ≤ 10B; (v) có kiểm soát lối tắt.

| Hạng | Công thức | Bằng chứng mạnh nhất | Điểm yếu | Vừa một GPU 24 GB |
|---|---|---|---|---|
| 1 | SFT lời giải thích từ teacher mù nhãn (rejection sampling) → GRPO với phần thưởng nguyên nhân gốc hoặc bằng chứng | Qwen3-4B `P-C` 7.45 → 14.95 → 21.08 → 22.60, ròng 3.69 → 16.36, 985 cặp chia theo thời gian (OpenVul, VULPO). Qwen2.5-Coder-7B 6.6 → 37.8 có công cụ (VulAgentRL) | Hai bài đầu cùng nhóm; có ngữ cảnh ngoài hàm; không kiểm soát độ dài; không công cụ thì quanh mức ngẫu nhiên | Bước SFT: có. Bước GRPO với LLM chấm 120B: không |
| 1 | Mid-training theo miền trước SFT (MiST) | 8B: 2.8 → 16.3 trực tiếp, 13.5 → 19.2 CoT trên cặp PrimeVul; ablation rõ (2.9 so với 14.0) | Một bài; không khoảng tin cậy; dưới mức ngẫu nhiên; 8×B200 | Chưa rõ |
| 1 | Pretrain có mục tiêu cấu trúc cho encoder (PDBERT) | Balanced accuracy OOD 71.27 so với CodeBERT 67.02, hơn các LLM 6.7B–34B đã trích (65.67–70.48) | Không chỉ số cặp; không kiểm soát độ dài | Có nếu dùng checkpoint sẵn (chưa kiểm việc checkpoint có công khai) |
| 2 | Contrastive có trọng số với patched twin làm hard negative; sampler giữ cặp | PACC 4.86 → 32.64 trong phân phối; 24.03 CVE chưa thấy; 16.22 sau mốc thời gian (PatchCon). QLoRA 7B: 39.5 trong phân phối, 18.9–22.5 khi lệch (Ievtushenko) | Chỉ tăng chỉ số cặp; co lại dưới mức tung đồng xu khi lệch; chưa đo trên hàm không cặp; hai bài đo chuyển giao đều âm | Có |
| 2 | Đặc trưng LLM đóng băng + SAE theo nhiệm vụ (SAGE) | MCC 0.1218 (fine-tune) → 0.2375 trên test PrimeVul 1:44, CodeLlama-7B | Một bài; không chỉ số cặp; không kiểm soát độ dài hay tf-idf | Có (RTX 3090, 2.6 giờ) |
| 2 | Đa nhiệm với lời giải thích và định vị | MSIVD: PreciseBugs chia theo thời gian 0.31 → 0.48 | Không ablation tách định vị; không PrimeVul; mô hình 13B | Khó với 13B |
| 3 | SFT chỉ nhãn cho LLM | 2.2 → 2.8; 1.24; 2.30 | Kết quả âm lặp lại ở hai bài | |
| 3 | Chưng cất kiểu rationalization (R2Vul, ReVD, VulnLLM-R) | Chấm lại độc lập: dưới mô hình gốc | Kết quả dương chỉ có ở bài gốc, split ngẫu nhiên hoặc không ghi | |
| 3 | DPO hoặc RL chỉ thưởng phát hiện | DPO +2 `P-C` ở một bài, giảm F1 ở bài khác; thưởng phát hiện dưới điểm SFT | Không nhất quán | |
| 3 | Contrastive thường, trọng số lớp | +0.17 đến +0.70 `P-C` trên PrimeVul | | |
| 3 | Dữ liệu tổng hợp cho transformer | −0.64 đến +0.16 F1 trên PrimeVul | Hai bài độc lập cùng kết quả | |
| 3 | Khử đặc trưng giả kiểu CausalVul | Chéo bộ dữ liệu F1 vẫn 0.13–0.21 | Không đo trên dữ liệu thực tế; không xét độ dài | |
| 3 | Chỉ tăng cỡ backbone | 7B–34B không hơn đáng kể 125M trong cùng giao thức | | |
| Loại | FocusVul | Bài bị rút | | |

Ba dòng tóm tắt:

1. **Có bằng chứng tốt nhất**: SFT lời giải thích từ teacher mù nhãn rồi GRPO với phần thưởng chi tiết; mid-training theo miền; pretrain cấu trúc cho encoder. Tất cả vẫn ở quanh hoặc dưới mức ngẫu nhiên về `P-C` khi không có công cụ.
2. **Có bằng chứng một phần**: huấn luyện theo cặp với hard negative (chỉ tăng chỉ số cặp, không bền khi lệch phân phối, chưa đo trên hàm không cặp); SAE trên LLM đóng băng; đa nhiệm lời giải thích + định vị (chưa có ablation sạch).
3. **Không có bằng chứng hoặc bằng chứng âm**: SFT chỉ nhãn, chưng cất kiểu rationalization, DPO và RL thưởng phát hiện, contrastive thường, dữ liệu tổng hợp, khử đặc trưng giả không xét độ dài, backbone lớn hơn, FocusVul.

## 13. Chưa kiểm chứng được

Số nằm trong hình hoặc bản HTML thiếu:

- F1 chính của VulnLLM-R (chỉ có trong hình). Các số DPO và số theo cỡ của bài này có dấu hiệu bị trích lẫn giữa hai bảng.
- Nghiên cứu theo cỡ mô hình của SAGE (chỉ có trong hình).
- Các số theo mức chi tiết phần thưởng của OpenVul (chỉ có trong hình); hàng nào của bảng 2.1 thuộc bài OpenVul, hàng nào thuộc bài VULPO.
- Phần kết quả của VulGate (bản HTML hỏng từ Mục IV).
- 18000 ký tự cuối của VulnScout-C.

Chi tiết giao thức bài gốc không ghi:

- Số cặp test của VulAgentRL (con số 56 là tự tính).
- Cách chia, khử trùng và cỡ test của ReVD; `P-C` và `P-R` của ReVD.
- Cách chia của VulnLLM-R và CPRVul; test của CPRVul có phải tập cặp hay không.
- MARCO là công thức của bài nào.
- Cách chọn benign trong Ouchebara & Dupont.
- Vì sao bộ cặp test PrimeVul có hai con số 435 và 564.

Chỉ đọc abstract:

- Wang, Hu, Wei (CMC 2026) về độ dài: toàn văn, cách ghép độ dài, khoảng tin cậy.
- Yi et al. (ICSE 2026): tập test của con số +36.2%.
- TitanVul / BenchVul: chi tiết benchmark.
- GraftyVul; SBVUL; "From Lab to Reality"; luận văn Lund.

Chỉ thấy trong kết quả tìm kiếm: CyberForge (2608.06471); arXiv 2605.29737 và 2608.30025.

Số của khảo sát cũ chưa đối chiếu được: PDBERT "78.3 so với 73.1" trên split thời gian; CausalVul "F1 tụt 11–41%"; VulTriage 33.8 và AEGIS 28 (ngoài phạm vi nhánh này; abstract của SBVUL có nhắc 33.8% là mức tốt nhất trước đó).

Câu hỏi đã tìm mà không thấy bài nào trả lời:

- Có đường cong học nào trên PrimeVul hay không.
- Có bài nào huấn luyện với hàm benign cân độ dài, hoặc trộn cặp với hàm không ghép cặp, hay không.
- Có ablation sạch nào trên dữ liệu kiểu PrimeVul tách riêng tác dụng của giám sát định vị lên quyết định mức hàm hay không.
- Có bài nào đo mô hình train theo cặp trên test mất cân bằng thực tế rồi báo có lợi hay không.
- Có bài nào lặp lại chuỗi SFT → GRPO ở chế độ chỉ-một-hàm, hoặc trên backbone 7–8B không công cụ, hay không.

Lưu ý chung: mọi số trong file được trích qua công cụ đọc trang. Tôi đã kiểm tính nhất quán nội tại cho bảng 2.1 và các hàng ReVD; các bảng khác chưa có phép kiểm tương tự.
