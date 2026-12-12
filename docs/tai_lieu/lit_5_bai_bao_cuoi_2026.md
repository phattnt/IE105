# Khảo sát 5 (22/11/2026): các bài báo mới nhất cuối 2026 về bế tắc mức hàm và hướng thoát không dùng chưng cất

Ngày viết: 22/11/2026. File này gom riêng loạt bài mới (chủ yếu 09–11/2026, cộng `SAGE` 04/2026) để đối chiếu sau khi bước B1 ([5h](../../experiments/exp5_line_labels/thu_nghiem/5h_do_tren_cap_va_moi/README.md)) hoàn tất, **phục vụ kiểm chứng lại bài gốc**.

> [!IMPORTANT]
> **Mức độ kiểm chứng:** phần lớn con số dưới đây gom từ [lit_1_primevul_pairs.md](lit_1_primevul_pairs.md), [lit_2_ill_posed.md](lit_2_ill_posed.md), [lit_3_training_recipes.md](lit_3_training_recipes.md), [lit_4_hybrid_context.md](lit_4_hybrid_context.md) (đã đọc bản HTML/PDF arXiv ngày 21/11/2026 qua công cụ trích xuất) và bổ sung chi tiết từ **tóm tắt tìm kiếm web ngày 22/11/2026** (gắn nhãn `[Search 22/11]`, **chưa mở trực tiếp PDF/HTML gốc**). Không đưa bất kỳ số nào gắn `[Search 22/11]` vào [DINH_HUONG.md](../DINH_HUONG.md) trước khi mở bài gốc đối chiếu.

## 0. Tóm tắt ngắn

1. **Chưa có bài nào tới 11/2026 tạo được đột phá sạch cho bài toán "mô hình nhỏ ≤ 10B + chỉ thân 1 hàm rời + phán 0/1 + chống độ dài & sau mốc kiến thức".** Bốn bài mới nhất (`CFVul`, `Melo et al.`, `Cichoń & Dmitruk`, `Szolnoki & Antal`) đều xác nhận cùng những nút thắt mà dự án IE105 đã đo được (độ dài, đảo chiều bản vá, mã hoá quan hệ, điểm hai bản dính nhau, nhãn 0/1 không tách được cặp).
2. **Các bài tiến được trong 2026 mà không dựa vào chưng cất lập luận từ thầy đều đổi ít nhất một trong ba thứ:**
   - **Cách giải mã không gian ẩn:** `SAGE` (JumpReLU SAE gỡ "Signal Submersion" trên 7B đóng băng), `Reva` (attention probe 0,57M tham số + ranking loss trên 27–30B kèm Semgrep và call-graph).
   - **Vai trò của mô hình nhỏ:** `Look Here, Then Decide` bỏ hẳn phán quyết 0/1 độc lập (chính mô hình 4B của họ chỉ đạt `AUC 0,564` trên cặp lỗi/vá), dùng nó để **xếp hạng ứng viên** sau bộ dò tất định rồi xác nhận bằng **ASan**.
   - **Đơn vị và câu hỏi bài toán:** `Creed` đổi từ nhãn 0/1 sang suy luận & kiểm tra **giả định của lập trình viên**; `SBVUL` đổi sang **mức câu lệnh + 2 agent đọc repo**.
3. **Mọi bài trong nhóm thoát bế tắc đều còn ít nhất một lỗ hổng so với tiêu chuẩn đo của IE105:** thiếu đối chứng độ dài (`SAGE`, `Reva`), thiếu chỉ số cặp (`SAGE`), chấm trên PrimeVul cũ dính ghi nhớ (`Reva`, `SBVUL`), hoặc dùng mô hình ≥ 27B / hạ tầng mức repo (`Reva`, `SBVUL`, `Creed`, `Look Here, Then Decide`).

---

## 1. Nhóm bài xác nhận bế tắc ở "một hàm rời → nhãn 0/1"

| Bài & nguồn | Thời điểm | Kết quả chính đã ghi nhận | Điểm khớp / khác với IE105 | Mức đọc |
|---|---|---|---|---|
| **CFVul** — Yun Bian et al., *"Mitigating fix reversal: Counterfactual constraints for function-level vulnerability detection"* ([arXiv:2611.24489](https://arxiv.org/abs/2611.24489)) | 18/11/2026 | PrimeVul: bản vá dài hơn ở 81,1% cặp train, 475/564 cặp test (25 cặp bằng độ dài). Luật chỉ độ dài: `AUROC` toàn tập `0,813`, `Length-matched AUROC 0,502`, `PairRank 13,6%` (chiều dài = lỗi). Encoder chuẩn bị đảo chiều (`CodeBERT 41,9%`, `UniXcoder 42,7%`, `GraphCodeBERT 45,6%`, `CodeT5 42,3%`). `CFVul` (sliding-window + ràng buộc nội dung khi train + trung bình theo độ dài cố định lúc suy luận): `PairRank 59,4%`, `Length-matched AUROC 0,675`, `AUROC` toàn tập `0,806`; trên bản vá dài thêm >15%, CodeBERT tăng `25,8% → 48,4%`. | Khớp trực tiếp với dữ kiện 1 và 5a/5e của dự án. Hạn chế bài tự nêu: 1 lần train; chưa báo `Net` / `VD-S`; chưa kiểm với sửa đổi "giống bản vá" còn lỗi. | `[P]` trong [lit_2](lit_2_ill_posed.md) §3.1 + `[Search 22/11]` |
| **Melo et al.** — Rui Melo et al., *"When Models Know but Can't Linearly Say: Relational Encoding Limits Linear Vulnerability Classification in Code LLMs"* ([arXiv:2610.27257](https://arxiv.org/abs/2610.27257), EMNLP Findings 2026) | 10/2026 | 8 Code LLM (`6.7B–15B`) trên `DeltaSecommits` (1.618 cặp), `SVEN` (423), `PreciseBugs` (4.101), chỉ C. Probe tuyến tính sau PCA-50: phân loại tuyệt đối `AUROC` đỉnh `0,648` (`0,641–0,657` sau hồi quy bỏ số token); probe MLP `0,635–0,644`. Căn chỉnh theo cặp (`per-pair alignment`): **`87–88%`** (`70,19%` ở tầng 27), **không tăng theo cỡ** (`7B` trung bình `85,85%` vs. `13–15B` `85,58%`). Phân loại loại CWE: `AUROC` trung vị `0,877`. | Khớp Dữ kiện 4, 11 và 16 của [DINH_HUONG.md](../DINH_HUONG.md) (mã hoá quan hệ trong cặp nhưng không tạo biên phân loại tuyệt đối). Không dùng PrimeVul, không có đối chứng TF-IDF hay nhãn xáo trộn, tự thừa nhận chưa giải quyết dấu vết bản vá. | `[HTML]` trong [lit_3](lit_3_training_recipes.md) §6.2 + `[Search 22/11]` |
| **Protocol effects** — Maciej Cichoń & Bartłomiej Dmitruk, *"A Function-Level Vulnerability Score Measures Flag Rate More Than the Model: Protocol Effects on Paired Benchmarks"* ([arXiv:2609.32890](https://arxiv.org/abs/2609.32890), NeurIPS 2026 Workshop TAE) | 09–10/2026 | 68 mô hình (7 API + 61 mở `1.5B–36B`). Trên 200 cặp PrimeVul (1 prompt, đa số 3 lượt): `grok-4.3` Net `+0,14`, `deepseek-r1` `+0,14`, `gpt-5.2` `+0,07`, `qwen3-8b` `+0,06`, `opus-4.8` `+0,05`, `deepseek-v3.2` `−0,03`. `F1` tương quan `P-V` (`+0,86`), với `P-C` chỉ `+0,16`; `37/68` mô hình có CI Net chứa 0. Probe trên 1.000 cặp gộp: cặp cân độ dài (<5%, n=564) trung vị `0,78` (TF-IDF `0,64`), nhưng cặp **bản vá xoá code** (n=125) rơi về **`0,55`** (TF-IDF `0,45`); phán quyết sinh chữ `0,50–0,57`. | Khớp số đo 5e (`78,8%` khử độ dài, `probe_std` sụp ở `PatchRemoves 50,8%`) và cảnh báo lối tắt "mã bản vá thêm vào". Bài không thử hàm không ghép cặp; có lệch nội bộ `0,91` (Mục 5) vs. `0,875` (Phụ lục J). | `[HTML]` trong [lit_1](lit_1_primevul_pairs.md) §1.2b, [lit_2](lit_2_ill_posed.md) §3.1–3.2, [lit_3](lit_3_training_recipes.md) §6.1 |
| **Szolnoki & Antal** — *"Reassessing Dataset Quality and Fine-Tuning Practices for Vulnerability Detection on PrimeVul dataset"* ([arXiv:2611.06373](https://arxiv.org/abs/2611.06373), EASE 2026) | 11/2026 | 4.416 cặp PrimeVul có cosine TF-IDF char-n-gram trung vị **`0,992`** (`81,2%` cặp `> 0,95`). **770 lượt fine-tune** (`CodeBERT`, `GraphCodeBERT`, `UniXcoder` × 5 cách xử lý mất cân bằng × LR × độ dài × 3 seed): `VD-S 99,0–99,7%`, `ROC-AUC 0,498–0,544`, `MCC ≤ 0,035`. | Củng cố quyết định đóng nhánh fine-tune nhãn 0/1 trên PrimeVul. Hạn chế: bài không ghi rõ tập test chấm VD-S là full hay paired (`F1 ≈ 66,7%` gợi ý tập cân bằng). | `[H]` trong [lit_1](lit_1_primevul_pairs.md) §1.8, [lit_2](lit_2_ill_posed.md) §2.4 |

---

## 2. Nhóm bài tìm hướng thoát không dựa vào chưng cất lập luận từ thầy

### 2.1. `SAGE` — JumpReLU SAE gỡ "Signal Submersion" ([arXiv:2604.19031](https://arxiv.org/abs/2604.19031), ISSTA 2026)
- **Tác giả:** Zhengyang Shan et al. (*"SAGE: Signal-Amplified Guided Embeddings for LLM-based Vulnerability Detection"*).
- **Mức đọc:** `[HTML phần chính]` trong [lit_3](lit_3_training_recipes.md) §6.2 + `[Search 22/11]`.
- **Cơ chế:** Xác định hiện tượng **"Signal Submersion"** — đặc trưng lỗ hổng có kích hoạt trong các tầng giữa của LLM nhưng bị ngữ nghĩa chức năng của hàm dìm mất. Gắn **Task-Conditional JumpReLU Sparse Autoencoder (SAE)** lên trạng thái ẩn của LLM đóng băng để chiếu sang không gian thưa, rồi phân loại bằng đầu tuyến tính.
- **Số liệu ghi nhận (`CodeLlama-7B`, PrimeVul train 9.157 cân bằng, test 24.788 tỉ lệ 1:44, chạy 2,6 giờ trên 1 RTX 3090):**
  - `SAGE`: `F1 23,04`, `BAcc 64,52`, **`MCC 0,2375`**.
  - Probe tuyến tính thường: `F1 11,18`, **`BAcc 72,67`** (cao hơn SAGE), `MCC 0,1532`.
  - Fine-tune thường: `MCC 0,1218`. SAE không giám sát: `MCC 0,1791`.
  - BigVul `MCC 0,3878 → 0,7874`; PreciseBugs `−0,0058 → 0,1050`.
- **Hạn chế / chưa kiểm:** **không báo chỉ số cặp (`P-C`, `Net`, `PatchRemoves`), không có đối chứng độ dài hay TF-IDF**; `BAcc` thấp hơn probe tuyến tính thường; bảng theo cỡ mô hình nằm trong hình.
- **Liên hệ IE105 [Giả thuyết]:** nhắm trực diện vào giả thuyết H5 (tương quan hai bản cao lấn át `d_z`), chạy được trên 1 GPU 24 GB bằng đặc trưng đóng băng đã kéo về ở B1 (0 CU cho bước trích), nhưng vẫn thuộc nhánh đầu dò đang đóng và chưa có bằng chứng vượt bẫy "mã mới thêm".

### 2.2. `Look Here, Then Decide` — Mô hình 4B làm bộ xếp hạng trong harness tất định ([arXiv:2611.16565](https://arxiv.org/abs/2611.16565), 11/2026)
- **Tác giả:** Tim De Wachter, Kyryl Volkov, Myrto Eleftheria Gkogkou, Mathieu Huysman (*"Look Here, Then Decide: Small Decision Models in a Harness Find Memory-Safety Vulnerabilities at Scale on Commodity GPUs"*).
- **Mức đọc:** `[TV]` trong [lit_4](lit_4_hybrid_context.md) §3 & §6 + `[Search 22/11]`.
- **Cơ chế:** Không ép mô hình nhỏ phán 0/1 độc lập. Dùng bộ dò tất định (*incomplete-fix miner* tìm chỗ vá sót giữa các bản sao mã tương tự + *shape localizer*) khoanh ứng viên trên repo C/C++ → dùng **`Intern-Decision-4B`** (tinh chỉnh từ Qwen3.5-4B, **1 forward pass**, `9,8 quyết định/giây` trên RTX 4090) để **xếp hạng hàng đợi** → xác nhận bằng **ASan** + mô hình mạnh hơn + người.
- **Số liệu ghi nhận:**
  - Bản thân mô hình 4B: `AUC 0,731` (lỗi vs. lành) nhưng chỉ **`AUC 0,564` (CI `0,52–0,61`) trên cặp lỗi vs. bản vá của chính nó** (mô hình 1–8B khác `0,50–0,62`; hai tầng 4B+27B chỉ `0,57`). Ngưỡng `0,5`: recall `15%`, FPR `6%`.
  - Xếp hạng trên 75 CVE công khai: top-25 trúng `21%` (`1,4×` ngẫu nhiên). Trên hàng đợi thực tế của chiến dịch: top-10 chứa gấp `7,5×` phát hiện xác nhận so với ngẫu nhiên (`[Search 22/11]`, cần kiểm).
  - Quét `> 4.000` dự án C/C++ trên GPU phổ thông: xác nhận **`187` lỗ hổng memory-safety** (`86%` cao/nghiêm trọng theo `[Search 22/11]`, cần kiểm).
- **Hạn chế / liên hệ IE105:** xác nhận kết quả âm trên cặp lỗi/vá cho mô hình nhỏ; giải pháp thắng bằng cách **đổi bài toán sang quét mức repo + xác nhận động ASan**, không giữ giao thức 1 hàm rời PrimeVul.

### 2.3. `Reva` — Attention probe trên LLM 27–30B kèm ngữ cảnh tĩnh ([arXiv:2610.35829](https://arxiv.org/abs/2610.35829), 10/2026)
- **Tác giả:** Amine Lbath, Massih-Reza Amini (*"REVA: Real-Time Vulnerability Detection through Contextual Probing of Large Language Models"*).
- **Mức đọc:** `[TV]` trong [lit_4](lit_4_hybrid_context.md) §1b + `[Search 22/11]`.
- **Cơ chế:** Đưa vào **1 forward pass** của LLM `27–30B` một prompt gồm mã hàm + **threat model của module + cảnh báo Semgrep + call site & chữ ký callee + kiểu/macro**. Trích trạng thái ẩn các token mã ở nhiều tầng, chiếu về 1.024 chiều rồi gộp bằng **attention probe `0,57M` tham số** (8 đầu chú ý, theo `[Search 22/11]`), huấn luyện trên `3.789` cặp train PrimeVul với **classification loss + ranking loss theo cặp**.
- **Số liệu ghi nhận:**
  - Trên PrimeVul test: `Acc 58,9–60,0%` (`GLM-5.3-Flash` đạt `60,0%` theo `[Search 22/11]`), **`P-C 20,2–22,3%`, `P-R 2,3–3,0%`** (ensemble `23,2 / 1,8`), tốc độ ~1 giây/hàm. *(Lưu ý: `P-C − P-R` tự trừ nằm khoảng `+18` đến `+20`; bài không chắc có dùng tên "Net".)*
  - Ablation trong `lit_4`: bỏ ngữ cảnh repo mất `1,0` điểm, chỉ thân hàm mất `1,9` điểm (cả hai không có ý nghĩa thống kê).
  - Hỏi thẳng verdict trên cùng prompt kém hơn probe `7,4–8,7` điểm ở test theo `lit_4` (nhưng `[Search 22/11]` ghi `14–17%` — **lệch nguồn, cần kiểm**).
- **Hạn chế:** chỉ thử trên **27–30B** (chưa thử ≤ 14B); đầu vào có Semgrep và ngữ cảnh chứ không phải chỉ mã nguồn; **không có đối chứng độ dài**; chấm trên PrimeVul cũ (chưa tách ghi nhớ).

### 2.4. `Creed` — Suy luận & kiểm tra giả định của lập trình viên ([arXiv:2610.15729](https://arxiv.org/abs/2610.15729), 10/2026)
- **Tác giả:** Junming Liu, Marcel Böhme (*"LLM-based Code Auditing by Inferring and Evaluating Developer Assumptions"*).
- **Mức đọc:** `[H]` trong [lit_2](lit_2_ill_posed.md) §1.3 & §5 + `[Search 22/11]`.
- **Cơ chế:** Coi phân loại nhị phân 0/1 mức hàm là không hợp lệ vì phụ thuộc ngữ cảnh; thay bằng 3 bước: (1) suy ra giả định ngầm về an toàn của lập trình viên từ mã; (2) đánh giá tính hợp lý và rút điều kiện logic làm giả định bị vi phạm; (3) sinh giải thích nguyên nhân gốc + điều kiện khai thác.
- **Số liệu ghi nhận:** trên `60` hàm CVEfixes lấy mẫu, loại `10` (`17%`) chỉ là caller / hàm sửa kèm; trên `50` mẫu còn lại: `P-C 33/50` (theo `lit_2` §1.3); recall `0,78` (`39/50`), giảm gánh nặng kiểm tra từ `11,3 → 7,9` (theo `[Search 22/11]`).
- **Hạn chế:** mẫu nhỏ (`50` hàm CVEfixes, không phải PrimeVul), dùng LLM mạnh, chưa có đánh giá ở mô hình ≤ 10B.

### 2.5. `SBVUL` — Hai agent đọc repo ở mức câu lệnh ([arXiv:2611.06135](https://arxiv.org/abs/2611.06135), 11/2026)
- **Tác giả:** Martin Pinzger, Katharina Stengg, Christian Macho, Stefan Schöberl, Víctor Mayoral Vilches (*"SBVUL: Statement-Based Vulnerability Detection"*).
- **Mức đọc:** `[H]` trong [lit_1](lit_1_primevul_pairs.md) §1.5–1.6, [lit_2](lit_2_ill_posed.md) §3.2, [lit_4](lit_4_hybrid_context.md) §4–5 + `[Search 22/11]`.
- **Cơ chế:** Hai tác tử: (1) đọc/grep repo để đề cử câu lệnh nghi vấn; (2) phân tích luồng điều khiển và luồng dữ liệu để kết luận *confirm / rule out / uncertain*.
- **Số liệu ghi nhận (200 cặp PrimeVul có 380 câu lệnh khai thác kiểm tay):**
  - Thống kê nhãn: **`56%` (113/200)** bản vá giữ nguyên toàn bộ câu lệnh khai thác được; chỉ `37%` câu lệnh lỗi bị bản vá sửa.
  - Theo nhãn (`P-C / P-V / P-B / P-R`): `Opus 5.5 xhigh` `42,0 / 51,5 / 4,0 / 2,5` (`Net +39,5`, đúng lý do `36,5%`); `Qwen3.8-27B` `23,5 / 18,0 / 53,5 / 5,0` (`Net +18,5`, đúng lý do `17,5%`, ~5 phút/hàm).
- **Hạn chế:** chính bài thừa nhận dính ghi nhớ (CVE chủ yếu 2021–2022; Opus gọi tool trung bình chỉ `2,3` lần/hàm theo [NHAT_KY.md](../../experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/NHAT_KY.md)); bản vá vẫn bị xác nhận lỗi ở `23–61%` cặp; không có ablation hay ứng viên ngẫu nhiên.

---

## 3. Các mục nhờ Fable kiểm trực tiếp từ bài gốc

Đây là các chỗ có độ lệch hoặc mới lấy từ `[Search 22/11]` chưa mở nguyên văn PDF/HTML:

1. **`Reva` (`2610.35829`):**
   - Kiểm lại con số probe hơn hỏi thẳng LLM: `lit_4` ghi `7,4–8,7` điểm ở test, trong khi `[Search 22/11]` ghi `14–17%` (có thể một cái là Accuracy còn một cái là P-C, hoặc trên tập khác).
   - Kiểm chi tiết kiến trúc probe (`8` đầu chú ý, chiếu `1.024` chiều) và xem bài có báo `PatchRemoves` / bản vá xoá code hoặc kiểm soát độ dài ở phụ lục không.
   - Kiểm xem mục ablation "chỉ thân hàm mất `1,9` điểm" có giữ lại Semgrep hay bỏ hẳn Semgrep.
2. **`SAGE` (`2604.19031`):**
   - Kiểm xem trong toàn văn hoặc phụ lục có bất kỳ phép đo nào trên cặp lỗi/vá, độ dài hàm, hoặc baseline đếm từ/TF-IDF không.
   - Kiểm lại xem vì sao `BAcc` của SAGE (`64,52`) thấp hơn probe tuyến tính (`72,67`) trong khi `MCC` lại cao hơn (`0,2375` vs. `0,1532`) — do ngưỡng quyết định hay do bản chất phân phối điểm.
   - Kiểm mã nguồn / cách huấn luyện Task-Conditional JumpReLU SAE (hàm mất mát chính xác là gì, có huấn luyện được từ file đặc trưng đã trích sẵn `b1_qwen25_7b_feats.npz` không).
3. **`Look Here, Then Decide` (`2611.16565`):**
   - Kiểm lại số `7,5×` trong top-10 và `86%` critical/high (từ `[Search 22/11]`).
   - Kiểm xem *shape localizer* và *incomplete-fix miner* cụ thể tìm loại mẫu nào, có tách được ra để áp thử như bước lọc tất định trước mô hình nhỏ không.
4. **`Creed` (`2610.15729`):**
   - Kiểm rõ backbone LLM bài dùng, cách chấm `P-C 33/50` (`lit_2`) so với `recall 39/50` (`[Search 22/11]`), và bài có báo tỷ lệ báo nhầm trên bản vá (FPR / `P-R`) không.
5. **`CFVul` (`2611.24489`):**
   - Kiểm chính xác công thức suy luận "trung bình trên các độ dài cố định" (họ đệm hay cắt theo cách nào), và bài có báo `Net` / `VD-S` không.
6. **Ghi chú thêm cho IE105 (chưa có trong khảo sát, để Fable nhận xét nếu thấy cần):**
   - Nếu không đi hướng chưng cất (Bước C) và không mở lại đầu dò tuyến tính đơn thuần, liệu **phương án cắt lát cắt nội hàm bằng parser + hỏi kiểm tra điều kiện hẹp** (khác `5b` ở chỗ bỏ phần mã thừa để không dính `think_forced` và không để LLM nhỏ báo lỗi mặc định) có tiền lệ nào đáng tin trong tài liệu 2025–2026 không (ngoài FocusVul đã bị rút và LLMxCPG chạy lại chỉ `6,4%` P-C).

---

## 4. Kết quả đối chiếu bài gốc (Claude Code, 22/11/2026)

**Cách kiểm.** Mở trang arXiv của từng bài ngày 22/11/2026. Năm bài ở mục 3 đọc toàn văn (bản HTML của arXiv; riêng `CFVul` chưa có HTML nên đọc bản PDF đổi sang chữ bằng `pdftotext`). Lượt hai cùng ngày đọc toàn văn bản HTML của bốn bài còn lại (mục 4.7–4.10). Số trong bảng lấy từ chữ trích tự động, nên cột có thể lệch; chỗ nào quan trọng thì nên nhìn lại bảng trong PDF. Ký hiệu: ✓ = khớp bài gốc; ✗ = lệch; "không ghi" = bài gốc không nói; "chưa kiểm được" = nằm ở phần chưa đọc được nguyên văn.

**Chưa kiểm:** phụ lục của `SAGE` và mã nguồn của nó; phụ lục A của `Look Here`; nửa sau của `Melo` (từ khoảng giữa mục 5.2 trở đi, gồm mục 6 và phụ lục); phần sau đầu mục 6 của `Cichoń & Dmitruk` (gồm phụ lục D và J); mục 3.6 (tiền lệ cho hướng cắt lát + hỏi điều kiện hẹp) chưa tìm. Với hai bài `Melo` và `Cichoń & Dmitruk`, công cụ đọc chỉ trả nguyên văn phần đầu trang, phần còn lại là bản tóm tắt do máy viết; số nào chỉ có trong bản tóm tắt đó được ghi "chưa kiểm được".

### 4.1. Mã arXiv, tên bài, tác giả

Cả 9 mã arXiv đều tồn tại; tên bài và tác giả khớp. Ngày nộp: `SAGE` 21/04/2026, `Cichoń & Dmitruk` 26/09/2026, `Creed` 11/10/2026, `Melo` 19/10/2026, `Reva` 26/10/2026, `Szolnoki & Antal` và `SBVUL` 04/11/2026, `Look Here` 12/11/2026, `CFVul` 18/11/2026.

Lệch nhỏ: tên bài viết "Reva" chứ không phải "REVA", và trang arXiv của nó không ghi nơi đăng. `Melo` ghi "Accepted at EMNLP Findings", không ghi năm. `SBVUL` không ghi nơi đăng.

Các số `87–88%`, `0,648` (`Melo`), `0,992` (`Szolnoki & Antal`) và `56% (113/200)` (`SBVUL`) không có trong tóm tắt, nhưng **có trong thân bài** (kiểm ở lượt hai, mục 4.7–4.10). Chú ý: tóm tắt `SBVUL` có số "56–77%" nhưng đó là tỉ lệ tìm đúng câu lệnh ở pha 1, một chỉ số khác; đừng dùng nó để xác nhận số 56% ở mục 2.5.

### 4.2. `Reva` (mục 3.1)

| Điểm cần kiểm | Bài gốc |
|---|---|
| `7,4–8,7` điểm hay `14–17%` | **Cả hai đều có, cùng là độ chính xác.** `7,4–8,7` điểm nằm ở mục IV-D, trên tập test. `14–17%` chỉ có trong tóm tắt. Bài không giải thích. Phép tính của người kiểm: 60,0 / (60,0 − 7,4) ≈ 1,14 và 60,0 / (60,0 − 8,7) ≈ 1,17, tức một số là điểm tuyệt đối, một số là tương đối. |
| Kiến trúc đầu dò | ✓ 8 đầu chú ý, chiếu về 1.024 chiều, 0,57M tham số. Đọc 4 tầng cách đều từ 38% đến 85% độ sâu, chỉ lấy token mã của hàm. Mất mát: phân loại + xếp hạng trong cặp, bài không cho công thức. |
| Mô hình | Muse-Glimmer-30B, Qwen3.8-27B, GLM-5.3-Flash. Không thử mô hình ≤ 14B. |
| Số trên PrimeVul test (435 cặp) | ✓ Acc 58,9 / 59,5 / 60,0; P-C 20,2 / 22,1 / 22,3; P-R 2,5 / 3,0 / 2,3; gộp 60,7 / 23,2 / 1,8. Bảng không báo P-V, P-B; không có chỉ số tên "Net". |
| Đối chứng độ dài, bản vá xoá mã, TF-IDF, dữ liệu sau mốc | **Không có cái nào.** Dữ liệu sau mốc được ghi là việc tương lai. |
| "Chỉ thân hàm mất 1,9 điểm" có giữ Semgrep không | **Không ghi.** Hai phép bỏ bớt (−1,0 và −1,9, đều không có ý nghĩa thống kê) đo trên tập valid với Muse-Glimmer-30B, không phải tập test. |

Thêm một điều mục 2.3 chưa nêu: trong cùng bảng, phương pháp so sánh `VulTriage` chạy trên GLM-5.3-Flash đạt P-C 26,0 / P-R 7,6, tức P-C cao hơn `Reva`; lấy P-C − P-R thì `Reva` +20,0 và `VulTriage` +18,4.

### 4.3. `SAGE` (mục 3.2)

| Điểm cần kiểm | Bài gốc |
|---|---|
| Số ở mục 2.1 | ✓ tất cả (Bảng 4 và 5). Lệch nhỏ: bài viết "RTX 3090 GPUs" (số nhiều), không nói "1 GPU". |
| `0,3878 → 0,7874` và `−0,0058 → 0,1050` | Số đầu của mỗi cặp là **dòng đầu dò tuyến tính** ở Bảng 5. Bài tự so với mốc khác (ReVD 0,3572 trên BigVul; Claude Opus 4.5 trên PreciseBugs). |
| Cặp lỗi/vá, độ dài, TF-IDF | **Không có cái nào** trong phần đã đọc. Bảng 3 chỉ thống kê số dòng và số token. |
| Dữ liệu sau mốc | Chỉ PreciseBugs được chia theo thời gian (mốc 01/2023). Đây là cách chia train/test; bài không chứng minh nó nằm sau mốc kiến thức của LLM. |
| Vì sao BAcc thấp hơn mà MCC cao hơn | **Bài không giải thích, và không ghi ngưỡng quyết định.** Từ số trong bảng: đầu dò tuyến tính recall 69,76, precision 6,08; SAGE recall 32,42, precision 17,87. Tính ra độ đặc hiệu khoảng 75,6 so với 96,6 (phép tính của người kiểm). Tức hai phương pháp đứng ở hai điểm vận hành khác nhau; với tỉ lệ lớp 1:44, MCC thưởng cho precision. Bảng này vì vậy **chưa cho thấy SAGE tách hai lớp tốt hơn** đầu dò tuyến tính ở cùng một điểm vận hành. |
| Cách huấn luyện SAE | Tổng mất mát = tái tạo + λ·thưa (xấp xỉ L0 bằng sigmoid) + γ·entropy chéo có trọng số lớp trên đầu tuyến tính đặt lên mã thưa. λ = 0,5; γ = 1,0; hệ số mở rộng 16×; 10 vòng, lô 256, tốc độ học 1e-4. Đọc **token cuối**. LLM đóng băng; SAE huấn luyện trên trạng thái ẩn đã lưu, từng tầng một. Mã: `github.com/BDS-SDU/SAGE` (chưa mở). |
| Dùng được file `b1_qwen25_7b_feats.npz` không | Về dạng dữ liệu thì được: file có véc-tơ token cuối theo từng tầng. Nhưng bài nói tín hiệu đỉnh ở **tầng 4–8** (CodeLlama-7B, BigVul), còn file B1 chỉ lưu tầng 13, 19, 23, 27 của Qwen2.5-Coder-7B. Muốn làm đúng bài thì phải trích lại đặc trưng trên GPU. *(Nhận định của người kiểm, chưa thử.)* |

### 4.4. `Look Here, Then Decide` (mục 3.3)

- ✓ `7,5×`: 24 phát hiện trong top-10 so với 3,2 kỳ vọng ngẫu nhiên, khoảng tin cậy 4,3–14,1. Nhưng đo trên **51 hàng đợi được chọn vì đã có phát hiện xác nhận**; chính bài gọi đây là cận trên bị thiên lệch chọn mẫu. Nó không đo trên 75 CVE.
- ✓ `86%` = 160/187 (12 nghiêm trọng, 148 cao). ✓ 4.245 dự án. ✓ AUC 0,731 và 0,564 (71 cặp + 200 hàm lành), recall 15%, FPR 6%.
- Lệch nhỏ: mục 2.1 của bài ghi mô hình 4,5B (tóm tắt ghi 4B). Khoảng `0,50–0,62` là của 6 mô hình cụ thể (Granite Guardian 2B/5B/8B, Phi-4-mini, xLAM-2 1B/3B). Số `0,57` của hai tầng 4B+27B đo trên 91 cặp, khác tập 71 cặp.
- *Incomplete-fix miner*: **cần toàn bộ lịch sử Git**. Tìm commit thêm phép kiểm quanh một thao tác không an toàn, rồi tìm chỗ tương tự chưa có phép kiểm đó.
- *Shape localizer*: bộ dò cú pháp rẻ, mỗi cái cho một dạng lỗi (bộ đệm cỡ cố định bị ghi với độ dài lấy từ đầu vào; phép tính trên độ dài có thể tràn trước khi sao chép; kích thước không tin cậy đi tới thao tác bộ nhớ). Chạy được trên một hàm rời hay không: **không ghi**.
- **Không phát hành mã**: bài chỉ công bố thiết kế, giữ lại kho dữ liệu, danh sách và harness. Không có đối chứng độ dài; không chấm trên PrimeVul.

### 4.5. `Creed` (mục 3.4)

- Mô hình: **Claude Sonnet 4.6**; giám khảo GPT-5.4. Không thử mô hình ≤ 10B.
- ✓ 60 hàm lấy mẫu, bỏ 10 (17%), còn 50. Tên bộ dữ liệu ("CVEfixes") chưa kiểm được.
- `33/50` và `39/50` **đều có trong bài, đo hai thứ khác nhau.** Recall 39/50: chỉ trên bản lỗi, có ít nhất một phát hiện khớp lỗi đã biết. P-C 33/50: trên cặp, có phát hiện khớp ở bản lỗi và không có ở bản vá.
- Bảng 2: P-C 33, P-V 6, P-B 11, **P-R 0**. Bài không báo tỉ lệ báo nhầm; đếm ra thì 6/50 bản vá vẫn bị báo đúng lỗi cũ. Precision@1 = 0,74 (chấm tay).
- `11,3 → 7,9` là "overhead" = số phát hiện phải xem chia cho số lỗi khớp (384/34 so với 310/39).
- Đầu vào chỉ có mã của hàm (prompt chỉ chứa hàm). Bài nói lấy CVE công bố sau mốc huấn luyện của mô hình (09/2025–03/2026). Không có đối chứng độ dài.
- So với IE105: P-C − P-R = 33/50 là +66 điểm, cao hơn mức +37,8 đến +44,4 của LLM mạnh ở [5g](../../experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/README.md). **Khác giao thức**: ở đây "trúng" do GPT-5.4 chấm phát hiện có khớp lỗi đã biết không (giám khảo được xem mô tả CVE và bản vá), mẫu 50 cặp, một mô hình. Chỉ so được bậc độ lớn.

### 4.6. `CFVul` (mục 3.5)

- ✓ 81,1% cặp train có bản vá dài hơn; ✓ 475/564 cặp test. ✓ Luật độ dài: PairRank 13,6, AUROC khớp độ dài 0,502, AUROC 0,813. ✓ CodeBERT 41,9; UniXcoder 42,7; GraphCodeBERT 45,6; CodeT5 42,3. ✓ `CFVul` 59,4 / 0,675 / 0,806. ✓ Bản vá dài thêm > 15% (91 cặp): 25,8 → 48,4. Số "25 cặp bằng độ dài" không tìm thấy trong chữ trích, nhưng khớp phép tính (64 + 12,5)/564 = 13,6%.
- **Công thức suy luận: không đệm, không cắt.** Mô hình có một đầu vào riêng là độ dài hàm. Lúc suy luận, đầu vào đó được thay bằng 32 độ dài tham chiếu (lấy mẫu một lần từ phân bố độ dài của tập train), rồi lấy trung bình 32 xác suất; phần biểu diễn nội dung giữ nguyên. Hàm được đọc bằng cửa sổ trượt 128 token, bước tối đa 64.
- Cùng một điểm lưu, nếu đưa độ dài thật vào thì PairRank chỉ **39,4** (AUROC khớp độ dài 0,674). Tức gần như toàn bộ mức tăng 39,4 → 59,4 đến từ việc thay đầu vào độ dài; khả năng tách theo nội dung (0,674 và 0,675) không đổi, và xấp xỉ CodeBERT thường (0,670).
- PairRank = tỉ lệ cặp mà bản lỗi có xác suất cao hơn, hoà tính nửa. Đây là "xếp hạng cặp" của IE105.
- Bài **không báo** P-C, P-R, Net hay VD-S. Có dòng TF-IDF + hồi quy logistic: PairRank 36,3; AUROC khớp độ dài 0,647; AUROC 0,848.
- **Một lượt huấn luyện, hạt giống 13.** Bài tự nêu: chưa so bản vá thật với sửa đổi "giống bản vá" mà còn lỗi.

### 4.7. `Melo et al.` (dòng 2 của mục 1)

Đọc nguyên văn khoảng nửa đầu bài (tới giữa mục 5.2). Nửa sau chưa kiểm được.

| Điều mục 1 ghi | Bài gốc |
|---|---|
| 8 mô hình 6,7B–15B; `DeltaSecommits` 1.618, `SVEN` 423, `PreciseBugs` 4.101 cặp; chỉ C | ✓ (tóm tắt và mục 3). |
| Đầu dò tuyến tính sau PCA-50, AUROC đỉnh `0,648` | ✓ (mục 4.1, 5.2; gộp trung bình các token). |
| `0,641–0,657` sau khi hồi quy bỏ số token | ✗ về cách ghi: bài viết "0,64–0,66 trên cả 8 mô hình" (mục 5.2). Bảng 1 bị cắt nên chưa kiểm được hai đầu `0,641` và `0,657`. Bài tự mâu thuẫn về biến bị hồi quy: phần cách làm nói "số token", câu kết quả nói "log số ký tự". |
| Đầu dò MLP `0,635–0,644` | Chưa kiểm được (mục 6, phần chưa đọc được nguyên văn). |
| Căn chỉnh theo cặp `87–88%`, `70,19%` ở tầng 27, không tăng theo cỡ (`85,85%` so với `85,58%`) | ✓ (mục 5.1, Hình 2). `87–88%` là ở tầng 3–23. |
| Phân loại loại CWE, AUROC trung vị `0,877` | ✓ (mục 4.1). |
| Không dùng PrimeVul, không TF-IDF, không nhãn xáo trộn | Không thấy trong nửa đầu. Nửa sau chưa kiểm được. |
| "Tự thừa nhận chưa giải quyết dấu vết bản vá" | Chưa kiểm được (nếu có thì nằm ở mục hạn chế, phần chưa đọc được nguyên văn). |

**Định nghĩa "căn chỉnh theo cặp" (mục 3).** Lấy hướng `d̂` = hiệu trung bình kích hoạt của bản lỗi và bản vá trên tập train, trên kích hoạt thô (không PCA). Chỉ số là tỉ lệ cặp test có (kích hoạt bản lỗi − kích hoạt bản vá)·`d̂` > 0. Mốc ngẫu nhiên 50%. Như vậy đây chính là **xếp hạng cặp** của IE105, cho một hướng hiệu trung bình.

**Về độ dài.** Mục 1 không nhắc, nhưng bài có bàn (mục 5.2, "Ruling out length artifacts"): trên `DeltaSecommits` bản lỗi dài hơn trung bình 20%. Bài hồi quy bỏ độ dài rồi kết luận tín hiệu "không hoàn toàn do độ dài". Phép kiểm này áp cho AUROC phân loại tuyệt đối. Trong phần đã đọc, **không thấy phép kiểm độ dài nào cho con số `87–88%`**.

*Nhận định của người kiểm, chưa thử:* vì `87–88%` là xếp hạng cặp chưa khử độ dài, nó không so thẳng được với `78,8%` đã khử độ dài của 5e.

### 4.8. `Cichoń & Dmitruk` (dòng 3 của mục 1)

Đọc nguyên văn từ tóm tắt tới đầu mục 6 (mục 1–5, Bảng 1–3). Phụ lục chưa kiểm được.

| Điều mục 1 ghi | Bài gốc |
|---|---|
| 68 mô hình (7 API + 61 mở, 1,5B–36B) | ✓ (mục 3; số 68 ở tóm tắt). |
| Net trên 200 cặp PrimeVul: `grok-4.3` +0,14, `deepseek-r1` +0,14, `gpt-5.2` +0,07, `qwen3-8b` +0,06, `opus-4.8` +0,05, `deepseek-v3.2` −0,03 | **Chưa kiểm được.** Các số này nằm ở Bảng 6 phụ lục D, chưa đọc được nguyên văn. Đừng lẫn với Bảng 2 (1.000 cặp gộp, ví dụ `grok-4.3` 0,217) hay trung bình sáu bộ dữ liệu ở mục 4.1 (`grok-4.3` 0,114): ba bảng đo ba thứ khác nhau. |
| Định nghĩa Net | ✓ Net = P-C − P-R (mục 3). |
| "1 prompt, đa số 3 lượt" | Một prompt ✓. ✗ "đa số 3 lượt": **mọi** lượt đều lấy K = 3 mẫu cho mỗi bản rồi lấy phán quyết đa số (mục 3). |
| F1 tương quan P-V `+0,86`, với P-C `+0,16` | ✓ Hệ số Spearman trên 42 tổ hợp; khoảng tin cậy +0,74 đến +0,92 và −0,16 đến +0,46 (mục 4.1). |
| `37/68` mô hình có khoảng tin cậy của Net chứa 0 | ✓ (mục 4.1). |
| Đầu dò trên 1.000 cặp: cặp cân độ dài (< 5%, n = 564) `0,78`, TF-IDF `0,64`; cặp bản vá xoá mã (n = 125) `0,55`, TF-IDF `0,45`; phán quyết sinh chữ `0,50–0,57` | ✓ (mục 5). `0,78` là **trung vị trên 67 điểm lưu** (khoảng 0,72–0,83), không phải một đầu dò. `0,55` có khoảng 0,41–0,64. |
| Không thử hàm không ghép cặp | ✓ Không thấy trong phần đã đọc. |

**Đầu dò và chỉ số (mục 5).** Hồi quy logistic trên kích hoạt gộp trung bình từng tầng, chia fold không trùng dự án. Đầu dò được huấn luyện trên mọi cặp, không riêng cặp cân độ dài. Chỉ số là tỉ lệ cặp có bản lỗi được điểm cao hơn bản vá của nó, hoà tính nửa. Tức đây là **xếp hạng cặp** của IE105, không phải Net.

**Chỗ "lệch nội bộ `0,91` và `0,875`".** Mục 5 viết: luật "bản ngắn hơn là bản lỗi" đạt 0,91, vì bản vá dài hơn ở 87,5% cặp. Hai số này là hai đại lượng khác nhau: 0,91 là điểm xếp hạng cặp của luật, 87,5% là tỉ lệ cặp có bản vá dài hơn. Bài không giải thích vì sao chúng khác nhau. *Phép tính của người kiểm:* nếu cặp bằng độ dài được tính nửa (đúng quy ước của bài), thì 0,875 + ½·t = 0,91 khi khoảng t ≈ 7% cặp bằng độ dài. Như vậy chưa chắc là lỗi; muốn chắc phải đọc phụ lục J (chưa kiểm được).

### 4.9. `Szolnoki & Antal` (dòng 4 của mục 1)

Đọc nguyên văn toàn bài.

| Điều mục 1 ghi | Bài gốc |
|---|---|
| 4.416 cặp, cosine TF-IDF n-gram ký tự trung vị `0,992`, `81,2%` cặp > 0,95 | ✓ (mục 4.10). Khoảng tứ phân vị 0,967–0,999; 89,4% cặp > 0,90. |
| 770 lượt fine-tune; 3 mô hình × 5 cách xử lý mất cân bằng × LR × độ dài × 3 hạt giống | ✓ 770 (tóm tắt, mục 4.10, 5, 7.3, 8). Lưới còn có **cỡ lô {8, 16}** mà mục 1 bỏ sót. Nhân đủ lưới ở mục 4.5 ra 3 × 3 × 2 × 3 × 5 × 3 = **810**, không phải 770; bài không giải thích. Bài tự gọi đây là "lưới nhỏ", chưa tìm siêu tham số tốt nhất. |
| `VD-S 99,0–99,7%` | ✓ Bảng 1: 0,990–0,997. Chú ý: đây là 15 dòng cấu hình tốt nhất (trung bình 3 hạt giống), không phải cả 770 lượt. VD-S ở đây là tỉ lệ bỏ sót ở FPR ≤ 0,5%, càng thấp càng tốt. |
| `ROC-AUC 0,498–0,544` | ✓ Bảng 1. Lệch nội bộ: chữ ở mục 5.1 ghi UniXcoder "tới 0,549". |
| `MCC ≤ 0,035` | ✓. Giá trị thấp nhất là −0,005. |
| Tập test của VD-S là full hay paired | Bài ghi tập test (mục 4.8, 4.2), **không mô tả tập con ghép cặp nào, không ghi cỡ tập test**. F1 0,664–0,667 cũng trên tập test, ngưỡng chọn trên valid. |
| Không có chỉ số cặp, không kiểm độ dài | ✓ Không có. Cặp chỉ dùng cho phép đo độ giống ở mục 4.10; học theo cặp là việc tương lai. |

*Phép tính của người kiểm:* F1 = 0,667 đúng bằng F1 của luật "báo lỗi mọi hàm" trên tập cân bằng 50/50 (precision 0,5, recall 1). Trên tập test đầy đủ của PrimeVul (rất lệch lớp), luật đó cho F1 rất thấp. Vì vậy nhiều khả năng bài chấm trên một tập cân bằng, tức gần với tập ghép cặp. Bài không nói điều này.

### 4.10. `SBVUL` (mục 2.5)

Đọc nguyên văn toàn thân bài, Bảng I–VI và kết luận.

| Điều mục 2.5 ghi | Bài gốc |
|---|---|
| Hai tác tử: một đề cử câu lệnh, một phân tích luồng để kết luận | ✓ (mục III). Công cụ là liệt kê thư mục, tìm file theo tên, tìm nội dung, đọc khoảng dòng. Hai tác tử cùng system prompt, không chung lịch sử. Phán quyết cuối của hàm theo luật cố định, không phải tác tử thứ ba. |
| 200 cặp PrimeVul, 380 câu lệnh khai thác kiểm tay | ✓ 200 cặp lấy ngẫu nhiên từ 414 cặp chạy được trong 435 cặp test ghép cặp (mục IV-A). 380 câu lệnh trên 460 dòng (mục IV-B, Bảng II). Nhãn do Opus 5.5 soạn trước, rồi cả hai tác giả kiểm từng hàm. |
| `56%` (113/200) bản vá giữ nguyên mọi câu lệnh khai thác | ✓ (mục IV-B). Đơn vị là hàm lỗi, không phải cặp (số đếm như nhau). |
| Chỉ `37%` câu lệnh lỗi bị bản vá sửa | ✓ (mục IV-B). Thêm: 58 bản vá chỉ chèn mã. |
| Opus 5.5 xhigh `42,0 / 51,5 / 4,0 / 2,5`, đúng lý do `36,5%` | ✓ Bảng V (84 / 103 / 8 / 5 trên 200); đúng lý do 73 cặp (mục VI-C). |
| `Net +39,5` và `+18,5` | **Không ghi.** Chỉ là P-C − P-R tự trừ. |
| Qwen3.8-27B `23,5 / 18,0 / 53,5 / 5,0`, đúng lý do `17,5%` | ✓ số. ✗ cấu hình: dòng này ở Bảng V là mức suy luận **"medium"**. |
| "~5 phút/hàm" | **Không ghi.** Bài chỉ cho thời gian từng pha: pha 1 Qwen mức "none" 103 giây (Bảng III), pha 2 Qwen "medium" 188 giây (Bảng IV); cộng ra khoảng 4,9 phút nhưng là hai cấu hình khác nhau. Pha 1 Qwen "medium" là 399 giây (mục VI-A). |
| Bài thừa nhận nguy cơ ghi nhớ (CVE chủ yếu 2021–2022) | ✓ (mục VII-B). 134/200 CVE thuộc 2021–2022 (Bảng I). |
| Opus gọi công cụ trung bình `2,3` lần/hàm | ✓ nhưng **chỉ ở pha 1, mức "medium"** (Bảng III; bản lỗi 1,8, bản vá 2,7). Ở pha 2, Opus gọi 4,7 lần (medium) và **13,8 lần (xhigh)** (Bảng IV). Cấu hình xhigh chính là cấu hình cho số `42,0` ở trên. |
| Bản vá vẫn bị xác nhận lỗi ở `23–61%` cặp | ✓ số (Bảng IV, mục VI-B): Qwen 23%, Sonnet 37%, Opus medium 52%, Opus xhigh 54%, DeepSeek 61%. Đơn vị là **hàm đã vá có ít nhất một dòng bị xác nhận**, không phải cặp. |
| Không có ablation hay ứng viên ngẫu nhiên | ✓ Không có. Có so pha 1 với pha 2 (pha 2 tăng precision 1,7–2,9 lần, giảm recall 0,05–0,21), so mức suy luận trên 49 cặp, và so LangChain với Claude Code ở pha 1 trên 97 cặp (67% so với 65%). |

Hai điều mục 2.5 chưa nêu: nhãn câu lệnh do **chính Opus 5.5 soạn trước** rồi người kiểm, mà Opus 5.5 lại là mô hình được chấm (bài tự nêu đây là rủi ro); giám khảo là Sonnet 5.5.

**Hệ quả cho repo.** [NHAT_KY.md](../../experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/NHAT_KY.md) của 5g (dòng 345 và 428) dùng số "2,3 lần gọi mỗi hàm" làm dấu hiệu Opus "nhớ" hơn là "tra". Số 2,3 là của pha 1 mức medium, còn kết quả P-C 42% là của cấu hình xhigh, mà ở pha 2 Opus xhigh gọi 13,8 lần. Lập luận "nhớ hơn tra" vì vậy không dựa được vào số 2,3. Nguy cơ ghi nhớ thì vẫn còn, vì bài tự thừa nhận. Nhật ký là hồ sơ gốc nên không sửa; mục 2.5 ở trên cũng đang trích lại cách đọc này.

### 4.11. Điều rút ra cho IE105 (nhận định, chưa phải dữ kiện của dự án)

1. Không điểm nào ở mục 3 làm đổi kết luận của mục 0. Chỗ lệch là về cách đọc số, không phải số sai.
2. Hai số "nghe mạnh" cần đọc kèm điều kiện: `7,5×` của `Look Here` là cận trên có thiên lệch chọn mẫu; MCC của `SAGE` cao hơn đầu dò tuyến tính ở một điểm vận hành khác, bài không cho ngưỡng.
3. `CFVul` đạt xếp hạng cặp 59,4% chủ yếu nhờ trung hoà đầu vào độ dài. Dự án đã có số cùng loại và cao hơn: đầu dò khử độ dài của 5e xếp đúng 78,8% (đã khử độ dài) trên cùng 564 cặp, mà Net vẫn chỉ +6,7 ([5e](../../experiments/exp5_line_labels/thu_nghiem/5e_qwen7b_tang1_probe/README.md)). Nên `CFVul` không mở lối cho chỉ số Net.
4. Hai thành phần tất định của `Look Here` không dùng lại được ngay: một cái cần lịch sử Git (trái điều kiện "chỉ mã nguồn" nếu coi lịch sử vá là thông tin ngoài), cái kia không có mã phát hành.
5. Bốn bài kiểm ở lượt hai cũng không đổi mục 0. Các số chính đều có trong bài. Những chỗ cần sửa khi trích: `Net +39,5`, `+18,5` và "~5 phút/hàm" của `SBVUL` là số tự tính, không phải số của bài; "2,3 lần gọi công cụ" chỉ đúng cho pha 1; sáu số Net PrimeVul của `Cichoń & Dmitruk` chưa kiểm được; lưới 770 lượt của `Szolnoki & Antal` không khớp phép nhân 810.
6. Cả `Melo` (87–88%) lẫn `Cichoń & Dmitruk` (0,78) đều đo **xếp hạng cặp**, không đo Net. Chúng cùng phía với dữ kiện của dự án: xếp hạng cặp cao không kéo theo Net cao. Riêng `Cichoń & Dmitruk` cho thấy cùng mẫu với 5e: trên cặp bản vá xoá mã, đầu dò rơi về gần đoán mò (0,55).
