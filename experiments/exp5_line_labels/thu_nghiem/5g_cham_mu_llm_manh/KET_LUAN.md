# Kết luận nghiên cứu 21–22/11/2026: có đột phá được ở mức hàm không, và bế tắc nằm ở đâu

> **Đọc trước:** file này là bản chốt **trước Chặng A** và được giữ nguyên làm hồ sơ. Chặng A (chấm lại, chỉ cặp sau mốc) cho số khác ở ba chỗ: nhân Linux sau mốc +20,0 thay vì +6,7; chênh "trước / sau mốc" nằm trong khoảng +56 đến +69 thay vì +68,9; tác dụng của ngữ cảnh cùng file +6,7 đến +11,1 với khoảng tin cậy chứa 0 thay vì +31,1. Số hiện hành ở [README.md](README.md); bước tiếp theo và cổng ở [docs/DINH_HUONG.md](../../../../docs/DINH_HUONG.md).

Tài liệu này tự đứng được. Chi tiết từng bước ở `NHAT_KY.md`; số liệu gốc ở các file `e*_out/`, `*.out.txt` cùng thư mục. Toàn bộ nghiên cứu tốn 0 CU Colab.

## 1. Trả lời ngắn

**Không phải "không", nhưng cũng không phải "có" theo nghĩa dự án đang theo đuổi.**

- Với hướng hiện tại (mô hình nhỏ, chỉ đọc thân hàm, huấn luyện bằng nhãn 0/1 hoặc nhãn dòng trên PrimeVul): tôi không thấy đường tới đột phá. Lý do ở mục 3.
- Mức hàm vẫn còn chỗ thật: một người đọc mạnh, trên các bản vá nó chưa thể thấy, tách được bản lỗi khỏi bản vá ở **Net +37,8** khi chỉ có thân hàm, với điều kiện lỗi thuộc loại "tại chỗ" (tràn bộ đệm, đọc ngoài biên, tràn số nguyên trong mã xử lý dữ liệu). Các mô hình của dự án đang ở Net +7 đến +9. Khoảng cách này là năng lực, không phải thiếu thông tin.
- Với loại lỗi còn lại (vòng đời đối tượng, khoá, rò tài nguyên, thiếu kiểm tra mà tính đúng sai phụ thuộc nơi gọi; điển hình là nhân Linux): chỉ thân hàm là ngõ cụt, kể cả với người đọc mạnh nhất (Net +6,7). Thêm khoảng 100 dòng mã cùng file thì lên +37,8.

Net = tỉ lệ báo lỗi ở bản lỗi trừ tỉ lệ báo lỗi ở bản vá, tính trên cặp (bản lỗi, bản vá) của cùng một hàm.

## 2. Bằng chứng chính

Người đọc mạnh ở đây là Fable 5.2 chấm mù: mỗi lô một phiên mới, hai bản của một cặp không bao giờ nằm chung lô, chỉ thấy mã trong đề. Mốc kiến thức của nó là 06/2026.

| Thử nghiệm | Dữ liệu | Đầu vào | Net [khoảng tin cậy 95%] | Báo nhầm bản vá |
|---|---|---|---|---|
| E2 | 120 cặp PrimeVul (CVE trước 2024) | thân hàm | +66,7 [+57,5; +75,8] | 20,0% |
| E5 trước mốc | 45 cặp nhân Linux, vá 12/2024–04/2025 | thân hàm | +75,6 [+62,2; +86,7] | 4,4% |
| E5 sau mốc | 45 cặp nhân Linux, vá 08–10/2026 | thân hàm | **+6,7** [−2,2; +15,6] | 2,2% |
| E6 | cùng 45 cặp nhân Linux sau mốc | thân hàm + ~100 dòng cùng file | **+37,8** | 0,0% |
| E7 | 45 cặp C/C++ ngoài nhân Linux (29 dự án), vá 08–11/2026 | thân hàm | **+37,8** [+24,4; +51,1] | 8,9% |

Ba điều rút ra:

1. **Ghi nhớ thổi phồng số liệu.** Cùng nguồn, cùng luật chọn, chỉ khác bản vá có trước hay sau mốc kiến thức: Net chênh +68,9 [+53,3; +84,4]. Mọi kết quả LLM mạnh trên cặp PrimeVul (kể cả E2 của tôi, và 42% P-C của Opus 5.5 trong SBVul, arXiv 2611.06135) không đo được năng lực đọc.
2. **Thân hàm đủ hay thiếu tuỳ loại lỗi.** E7 tách theo CWE: nhóm tràn/ngoài biên/số nguyên (n = 30) Net +46,7; nhóm còn lại (n = 15) Net +20,0. Ở E5 sau mốc, 41/45 bản vá nhân Linux thuộc loại vòng đời/khoá/rò/NULL, Net +7,3. Theo luật tôi ghi trước khi chấm, E7 **bác** việc khái quát E5 ra ngoài nhân Linux.
3. **Ngữ cảnh cùng file gỡ được một phần lớn ở nơi thân hàm bất lực.** E6 hơn E5 +31,1 [+17,8; +46,7] trên cùng 45 cặp, không báo nhầm bản vá nào.

Về phía mô hình của dự án (phân tích lại số liệu sẵn có, E1–E4):

- Đầu dò trên Qwen2.5-7B chỉ đúng hướng ở 91–100% số cặp nhưng đổi được phán quyết ở 6–12% số cặp. Hai bài độc lập ra cùng hiện tượng (arXiv 2609.32890: xếp hạng trong cặp 0,81 nhưng phán quyết 0,50–0,57; arXiv 2610.27257).
- Trên toàn bộ tập test PrimeVul, một luật chỉ dùng độ dài hàm đạt ROC 0,81 và VD-S 94,1%, ngang hoặc hơn các mô hình của dự án. Sau khi phân tầng theo độ dài, ROC của ModernBERT còn 0,68.
- Trong cặp, "bản ngắn hơn là bản lỗi" xếp hạng đúng 88–92% (PrimeVul, nhân Linux, và 41/45 cặp E7). Mọi điểm số xếp hạng trong cặp phải báo kèm mốc này.

## 3. Bế tắc nằm ở đâu

Tôi tách được ba bế tắc khác nhau, trước đây bị gộp làm một.

**Bế tắc 1: thước đo.** PrimeVul không phân biệt được "đọc ra" với "nhớ ra" cho bất kỳ mô hình tiền huấn luyện nào, và các chỉ số trên toàn tập test (ROC, VD-S) bị độ dài hàm chi phối. Chừng nào còn đo bằng thước này thì không biết một cải tiến là thật hay không. Đây là bế tắc phải gỡ trước, và gỡ được với 0 CU.

**Bế tắc 2: thông tin, chỉ ở một phần phân bố.** Với lỗi kiểu nhân Linux, thân hàm không chứa câu trả lời (người đọc mạnh nhất: +6,7). Không mô hình chỉ-thân-hàm nào vượt được trần này trừ khi học thuộc. Phần này của bài toán "mức hàm thuần" là bế tắc thật; lối ra là đổi đầu vào thành "hàm + ngữ cảnh cùng file", đầu ra vẫn là phán quyết cho từng hàm.

**Bế tắc 3: cách dạy mô hình nhỏ.** Với lỗi tại chỗ, thông tin có đủ (người đọc mạnh: +38 đến +47) mà mô hình của dự án chỉ +7 đến +9. Huấn luyện bằng nhãn 0/1 trên PrimeVul cho mô hình học tỉ lệ báo lỗi và độ dài, không học lập luận. Tài liệu nhất quán về điểm này: mô hình tinh chỉnh bằng nhãn trong bài PrimeVul đạt P-C 1–3%; GPT-3.5 tinh chỉnh 1,24%. Hướng duy nhất có số liệu dương là chưng cất lập luận từ một "thầy" không nhìn nhãn rồi tăng cường bằng thưởng theo nguyên nhân gốc (OpenVul, arXiv 2602.14012: Qwen3-4B từ 7,45 lên 14,95 rồi 21,08; lưu ý bài đó có ngữ cảnh trong đầu vào, chấm bằng LLM, và tôi mới đọc bảng qua bản tóm tắt).

Hệ quả cho kế hoạch đang treo: các lượt `--head_only` và QLoRA nhãn dòng (Plan v3, Tier 2) thuộc đúng nhóm "huấn luyện bằng nhãn" của bế tắc 3. Tôi không kỳ vọng chúng tạo đột phá ở mức hàm; nếu chạy thì nên coi là mốc so sánh. Ước tính chi phí tôi nói trước đây quá lạc quan: tính lại là khoảng 5,5 CU (bf16) hoặc 12,4 CU (NF4) cho head_only, và 11,5 hoặc 32 CU cho LoRA; đây vẫn là ước tính, chưa đo.

## 4. Phương án đề xuất

Thứ tự theo chi phí tăng dần; mỗi bước có điều kiện dừng.

**Bước A (0 CU): dựng thước đo không dính ghi nhớ.** Mở rộng `e5_collect.py` và `e7_collect.py` (bỏ giới hạn 45 cặp) thành một tập cặp sau mốc kiến thức của *backbone dự án dùng*, chia sẵn hai tầng: nhân Linux / ngoài nhân Linux, và lỗi biên-số nguyên / loại khác. Riêng cửa sổ 08–11/2026 đã có 1.256 ứng viên C/C++ ngoài nhân Linux; với backbone có mốc kiến thức sớm hơn thì cửa sổ dùng được dài hơn nhiều (phải tra mốc của Qwen2.5 trước khi chốt cửa sổ; tôi chưa tra). Mục tiêu ≥ 300 cặp. Báo kèm mốc độ dài cho mọi con số.

**Bước B (ít hoặc 0 CU): đo các mô hình hiện có trên thước mới.** Chạy suy luận các checkpoint sẵn có (ModernBERT, đầu dò Qwen) trên tập ở bước A. Đây là phép đo quyết định rẻ nhất: nó cho biết khoảng cách thật tới người đọc mạnh ở từng tầng. Nếu mô hình hiện có đã đạt Net ≥ +25 ở tầng "ngoài nhân Linux, lỗi biên" thì bế tắc 3 nhỏ hơn tôi nghĩ và phải xem lại bước C.

**Bước C (thí điểm): chưng cất lập luận có ngữ cảnh.** Thầy là một LLM mạnh đọc "hàm + ngữ cảnh cùng file" (định dạng của `e6_make_batches.py`), không thấy nhãn; chỉ giữ mẫu mà thầy phán đúng cả hai bản của cặp. Trò là mô hình 4–7B tinh chỉnh QLoRA để sinh lập luận rồi phán quyết. Chi phí chính không phải CU mà là token của thầy: ở E7 một hàm tốn khoảng 8 nghìn token; 500 cặp là khoảng 8 triệu token. Cần chọn thầy rẻ hơn hoặc chấp nhận tập thí điểm nhỏ. Chi phí huấn luyện trò trên Colab tôi chưa ước lượng được một cách có căn cứ.

- Điều kiện thành công của thí điểm: trên tập bước A, Net tăng ít nhất +10 so với mốc ở bước B, khoảng tin cậy của hiệu không chứa 0, P-R không tăng.
- Điều kiện dừng: không đạt sau một lượt thí điểm với ≥ 500 cặp dữ liệu thầy → kết luận ngân sách hiện tại không đủ cho hướng chưng cất, quay về báo cáo kết quả âm cùng với thước đo mới (tự nó là đóng góp).

**Nên dừng:** thêm biến thể đầu dò / lớp gộp / hàm mất mát trên "chỉ thân hàm + nhãn PrimeVul"; dùng ROC hay VD-S toàn tập test làm bằng chứng tiến bộ; so với số LLM mạnh trên cặp PrimeVul.

## 5. Điều chưa chắc

1. Mỗi thử nghiệm giám khảo chỉ có một giám khảo, một lần chạy, 45 cặp. Chưa đo dao động giữa các lần chạy. Khoảng tin cậy ở trên chỉ phản ánh chọn mẫu cặp.
2. E7 chạy giám khảo ở effort `medium` (thấp hơn E5/E6) theo yêu cầu tiết kiệm hạn mức. Điều này nếu có ảnh hưởng thì theo hướng làm E7 thấp đi, nên không giải thích được việc E7 cao hơn E5; nhưng số tuyệt đối của hai bên không hoàn toàn cùng điều kiện.
3. E7 chưa chạy nhánh kèm ngữ cảnh (đề đã dựng sẵn, 11 lô). Vì vậy chưa biết ngữ cảnh cùng file có giúp thêm ở ngoài nhân Linux không. Nhóm đối chứng "trước mốc" của E7 (13 cặp) cũng bị bỏ.
4. CVE ngoài nhân Linux có commit GitHub gắn kèm thiên về lỗi do fuzzing tìm ra trong bộ phân tích cú pháp, tức loại dễ thấy tại chỗ nhất. PrimeVul nằm đâu giữa hai thái cực (E5 và E7) tôi chưa đo.
5. Ở E7, chỉ 12/21 bản lỗi bị báo có dòng nghi ngờ nằm trong vùng vá ±2 dòng; tôi chưa đọc tay để biết 9 ca còn lại là đúng lý do nhưng chỉ dòng khác, hay đúng do may. Ở E6 tôi ước lượng thô 15/17 ca đúng lý do, cũng chưa đối chiếu diff.
6. Ở nhóm sau mốc của E5, bản lỗi vốn là mã mainline có từ trước mốc; chỉ 2/45 lỗi được đưa vào sau mốc. Không tách được yếu tố "mã quen nên cho là an toàn".
7. Con số AEGIS trong `lit_1_primevul_pairs.md` chưa kiểm được; bảng cặp của OpenVul chưa đối chiếu nguyên văn. Tôi chưa đọc kỹ `lit_1`, `lit_2`, `lit_4`, `repo_1`, `repo_2` do tác tử viết.
8. Chưa có thử nghiệm nào trong nghiên cứu này cho thấy mô hình nhỏ học được từ chưng cất lập luận; bước C dựa trên tài liệu, không dựa trên số của dự án.
