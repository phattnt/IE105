# Định hướng dự án

File này là **la bàn** của dự án: đích đến, điều đã chắc, điều còn nghi, và bước tiếp theo kèm cổng. Trong lúc làm thử nghiệm, khi phải quyết định "chạy gì, dừng khi nào, kết quả này nghĩa là gì", dựa vào file này.

Ba nguyên tắc dùng:

1. **Tài liệu đi trước, thử nghiệm đi sau.** Một thử nghiệm chỉ được chạy khi nó là một mục trong "Lộ trình" bên dưới, có cổng và luật dừng bằng con số. Chưa có thì viết vào trước, người dùng duyệt, rồi mới chạy.
2. **Kết quả về thì sửa file này trước.** Qua hay trượt cổng đều phải cập nhật "Điều đã chắc", "Giả thuyết" và "Nhật ký quyết định" trước khi bắt đầu bước sau.
3. **Việc đang làm lệch với file này thì dừng lại.** Hoặc sửa việc, hoặc đề nghị người dùng sửa định hướng. Không âm thầm đi hướng khác.

Mục có nhãn **(đề xuất)** là chưa được người dùng duyệt; không được coi là quyết định.

## 1. Đích đến

Một mô hình chạy được trong ngân sách Colab của dự án, **chỉ nhìn mã nguồn**, làm được hai việc trên hàm C/C++:

| Việc | Thế nào là đạt | Hiện tại |
|---|---|---|
| Chỉ ra dòng lỗi | hơn cả hai đối chứng (dòng dài nhất, ngẫu nhiên) sau cùng một xử lý NMS | **đạt**: 56,3 so với 42,9 và 42,8 ở Hunk±2 Top-3 ([5a](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/README.md)) |
| Phán "hàm có lỗi không" | tách được bản lỗi với bản vá **mà không nhờ độ dài và không nhờ nhớ bản vá** (cổng ở dưới) | **chưa đạt**: mô hình tốt nhất không dính độ dài có Net +5 đến +7 ([5e](../experiments/exp5_line_labels/thu_nghiem/5e_qwen7b_tang1_probe/README.md)) |

**Cổng mức hàm đang có hiệu lực** (đặt trước khi chạy 5f, mục 2 của [PLAN_V3_BREAKTHROUGH.md](lich_su/PLAN_V3_BREAKTHROUGH.md); chưa mô hình nào qua đủ):

| Chỉ số | Ngưỡng |
|---|---:|
| Net trên 564 cặp test PrimeVul | ≥ +14 |
| PatchRemoves (cặp mà bản lỗi dài hơn bản vá) | ≥ 58% |
| Dự án chưa thấy khi huấn luyện | ≥ 65% |
| ROC khử độ dài trên toàn tập test | ≥ 0,65 |
| Spearman giữa điểm và độ dài (trị tuyệt đối) | < 0,25 |

**Bổ sung (đề xuất):** vì PrimeVul không tách được "đọc ra" với "nhớ ra" (điều đã chắc số 5), một kết quả dương mức hàm phải được lặp lại trên cặp sau mốc kiến thức mới được coi là đạt. Ngưỡng cụ thể cho bộ sau mốc nằm ở bước C của lộ trình.

Chỉ số được giải thích ở [BO_DO.md](BO_DO.md).

## 2. Điều đã chắc

Các dữ kiện đã có file kết quả đỡ lưng. Thiết kế thử nghiệm mới được phép dựa vào chúng. Nếu một kết quả mới mâu thuẫn với dòng nào, chuyển dòng đó xuống mục 4 và ghi vào nhật ký quyết định.

| # | Dữ kiện | Nguồn |
|---|---|---|
| 1 | **Độ dài là lối tắt lớn.** Bản vá dài hơn bản lỗi ở 86,97% cặp test. Luật chỉ đếm ký tự đạt ROC 0,8121 và VD-S 94,10% trên toàn tập test. | [primevul_audit.md](../experiments/exp5_line_labels/thu_nghiem/5e_qwen7b_tang1_probe/results/gd3_0_audit/primevul_audit.md), [e4](../experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/e4_fulltest_trivial.out.txt) |
| 2 | **Học nhãn từng dòng thì định vị được dòng**, hơn đối chứng cùng NMS khoảng 13 điểm. Điểm dòng **không** dùng để phán hàm được (xếp hạng cặp 47,6%). | [5a](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/README.md) |
| 3 | **Gợi ý dòng không giúp LLM nhỏ phán mức hàm.** Gợi ý thật trừ gợi ý ngẫu nhiên: 0,00 [−6,74; +6,91]. | [5b](../experiments/exp5_line_labels/thu_nghiem/5b_llm_audit_qwen35_9b/README.md) |
| 4 | **Mô hình 7B có tín hiệu đúng hướng trong cặp nhưng không đổi được phán quyết.** Đóng băng: xếp hạng khử độ dài 78,8%, Net +5 đến +7. Học thêm bằng LoRA với nhãn 0/1: Net@med +1,1, điểm hai bản tương quan 0,9857. | [5e](../experiments/exp5_line_labels/thu_nghiem/5e_qwen7b_tang1_probe/README.md), [5f](../experiments/exp5_line_labels/thu_nghiem/5f_qwen7b_tang2_lora/README.md) |
| 5 | **Điểm của LLM mạnh trên dữ liệu cũ phần lớn là do nhớ.** Cùng nguồn, cùng luật chọn: cặp vá trước mốc kiến thức +75,6; sau mốc +6,7 đến +20,0. | [5g](../experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/README.md) |
| 6 | **Chỉ thân hàm vẫn đủ cho một loại lỗi.** Trên cặp sau mốc ngoài nhân Linux, LLM mạnh đạt +37,8 đến +44,4. Với nhân Linux chỉ +6,7 đến +20,0. | [5g](../experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/README.md) |
| 7 | **Giám khảo LLM dao động lớn giữa các lần chấm.** Cùng 45 cặp, hai đợt lệch nhau 13 điểm Net. Một lần chấm 45 cặp không đủ để kết luận chênh lệch nhỏ hơn mức đó. | [5g](../experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/README.md) |
| 8 | **Hai mô hình của 5f cũng không tách được cặp vá mới.** Trên đúng 45 cặp sau mốc ngoài nhân Linux (`e7_post`, nơi LLM mạnh đạt +37,8 đến +44,4): LoRA Net@med +2,2, head_only +6,7. Trên 45 cặp nhân Linux sau mốc (`e5_post`): cả hai +0,0. Gộp 148 cặp: cả hai +1,4. Một lượt chạy, một hạt giống; báo cáo không kèm khoảng tin cậy cho các nhóm này. | [LoRA](../experiments/exp5_line_labels/thu_nghiem/5f_qwen7b_tang2_lora/results/gd3_2_lora_siamese_bf16/t2_report.md) và [head_only](../experiments/exp5_line_labels/thu_nghiem/5f_qwen7b_tang2_lora/results/gd3_2_head_only_mha_bf16/t2_report.md), mục 5 |

## 3. Ba nút thắt

Tách từ [KET_LUAN.md](../experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/KET_LUAN.md) (mục 3), cập nhật theo kết quả sau đó.

| Nút thắt | Nội dung | Tình trạng |
|---|---|---|
| **Thước đo** | PrimeVul lẫn "nhớ" với "đọc"; chỉ số toàn tập test lẫn với độ dài. | Đã gỡ một phần: có bộ 148 cặp vá mới (90 cặp sau mốc 06/2026 của giám khảo + 58 cặp trước mốc làm đối chứng, xem [BO_DO.md](BO_DO.md)) và các chỉ số chống độ dài. Còn thiếu: mới 90 cặp sau mốc (mục tiêu ban đầu ≥ 300), chưa đo dao động giám khảo. |
| **Thông tin** | Với lỗi kiểu nhân Linux, thân hàm không chứa đủ câu trả lời. | Còn mở. Thêm ngữ cảnh cùng file: đợt 1 thấy +31,1, đợt 2 thấy +6,7 đến +11,1 với khoảng tin cậy chứa 0. |
| **Cách dạy** | Với lỗi tại chỗ, thông tin đủ (LLM mạnh +38 đến +44) nhưng mô hình nhỏ học bằng nhãn 0/1 không đọc ra. | Đã xác nhận phía âm (5e, 5f). Chưa có cách dạy nào của dự án cho kết quả dương. |

## 4. Giả thuyết đang mở

Chưa phải dữ kiện. Không được viết như kết luận trong bất kỳ tài liệu nào.

| # | Giả thuyết | Bằng chứng hiện có | Phép thử phân xử | Bước |
|---|---|---|---|---|
| H1 | Khoảng cách giữa mô hình nhỏ và LLM mạnh ở lỗi tại chỗ là do **cách dạy**, không phải do thiếu thông tin. | LLM mạnh +37,8 đến +44,4 trên 45 cặp sau mốc ngoài nhân Linux; trên đúng 45 cặp đó hai mô hình 5f đạt Net@med +2,2 (LoRA) và +6,7 (head_only) (dữ kiện 8). Chưa có số của 5a, 5e, 5c trên nhóm này. | Chấm các mô hình còn lại trên đúng nhóm cặp đó. | B1 |
| H2 | **Ngữ cảnh cùng file** giúp ở nơi thân hàm không đủ. | Hai đợt chấm cho kết quả trái nhau (xem nút thắt "Thông tin"). | Chấm lặp lại nhánh có ngữ cảnh, ngữ cảnh giả, không ngữ cảnh. | B2 |
| H3 | **Chưng cất lập luận** từ một LLM mạnh không nhìn nhãn dạy được mô hình nhỏ. | Chỉ có trong bài báo ([tai_lieu/](tai_lieu/)); chưa có số nào của dự án. | Thí điểm nhỏ có cổng. | C |
| H4 | Việc hàm lành ngoài cặp có điểm cao hơn hàm lỗi ở 5e là do "dấu vết cú pháp của bản vá". | Chưa có thử nghiệm tách riêng. | Chưa lên kế hoạch. | – |

## 5. Lộ trình

Theo thứ tự chi phí tăng dần. Kế hoạch đặt trước của Plan v3 ghi: nếu Tầng 2 trượt thì chuyển sang hướng **ngữ cảnh** (Tầng 3). Lộ trình dưới đây giữ hướng đó, và thêm hai bước đo rẻ ở trước vì dữ kiện 5–7 cho thấy thước đo cũ chưa đủ tin.

| Bước | Câu hỏi | Cách làm | Cổng qua | Luật dừng | Chi phí | Trạng thái |
|---|---|---|---|---|---|---|
| A | Có thước đo không dính ghi nhớ không? | Thu cặp vá sau mốc kiến thức, có nhóm đối chứng trước mốc. | có bộ cặp dùng được cho mô hình của dự án | – | 0 CU | **xong một phần**: 148 cặp, trong đó 90 cặp sau mốc 06/2026 ([5g](../experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/README.md)); mục tiêu ≥ 300 cặp chưa đạt |
| B1 | Các mô hình sẵn có đang ở đâu trên thước mới? (thử H1) | Chấm ModernBERT (5a) và đầu dò (5e) trên 148 cặp, báo riêng 4 nhóm `e5_pre`, `e5_post`, `e7_pre`, `e7_post`, kèm mốc độ dài. Hai mô hình 5f đã có số (dữ kiện 8), không chấm lại. | chỉ là phép đo, không có cổng qua | nếu một mô hình sẵn có đạt Net ≥ +25 ở nhóm ngoài nhân Linux thì H1 yếu đi, phải xem lại bước C trước khi làm | nhỏ, chỉ suy luận | **(đề xuất)** chờ duyệt |
| B2 | Dao động của giám khảo là bao nhiêu? Ngữ cảnh cùng file có giúp thật không? (thử H2) | Chấm lại ít nhất một lần nữa các nhánh của Chặng A trên cùng đề. | ngữ cảnh thật hơn cả không ngữ cảnh lẫn ngữ cảnh giả, khoảng tin cậy không chứa 0, ở cả hai lần chấm | hai lần chấm vẫn trái nhau hoặc khoảng tin cậy chứa 0 → ghi "chưa phân biệt được", không dựa bước C vào ngữ cảnh | 0 CU, tốn token giám khảo | **(đề xuất)** |
| C | Chưng cất lập luận có dạy được mô hình nhỏ không? (thử H3) | LLM mạnh không nhìn nhãn viết lập luận; chỉ giữ mẫu nó phán đúng cả hai bản; mô hình 4–7B học sinh lập luận rồi phán. Thí điểm nhỏ trước. | trên bộ sau mốc: Net tăng ít nhất +10 so với mốc đo ở B1, khoảng tin cậy của hiệu không chứa 0, P-R không tăng | không đạt sau một lượt thí điểm với ≥ 500 cặp dữ liệu thầy → dừng hướng chưng cất, báo cáo kết quả âm cùng thước đo mới | chưa ước lượng; phần lớn là token của thầy (khoảng 8 nghìn token mỗi hàm theo E7) | **(đề xuất)**; phải ước lượng chi phí trước khi xin duyệt |

Cổng và luật dừng của B1 và C chép từ mục 4 của [KET_LUAN.md](../experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/KET_LUAN.md), viết ngày 21–22/11/2026, trước khi có bất kỳ số nào của các bước này.

**Ghi chú của tác tử về lộ trình (đề xuất, chờ người dùng duyệt; chưa đổi cổng hay thứ tự nào):**

- **Bước C nên chờ bước A mở rộng.** Cổng của C đòi "khoảng tin cậy của hiệu không chứa 0". Bộ hiện có chỉ 90 cặp sau mốc. Ở n = 45, một hiệu Net +11,1 giữa hai nhánh trên cùng cặp có khoảng tin cậy [−6,7; +28,9] ([changa_report.txt](../experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/changa_report.txt)). Khoảng tin cậy cho n = 90 chưa được tính (chưa có file); nếu nó hẹp lại theo căn bậc hai của cỡ mẫu thì một cải thiện thật +10 vẫn dễ trượt cổng. Đề xuất: ghi "A đạt ≥ 300 cặp sau mốc" làm điều kiện trước của C.
- **B1 có thể chấm thêm OpenVul-4B (5c)**, mô hình có Net@t0 cao nhất trên PrimeVul (+9,40). Khác với 5a và 5e, việc này cần GPU để suy luận, nên phải ước lượng CU trước.
- **Cổng ở mục 1 áp cho bước C thế nào.** Năm cổng đó viết cho mô hình ra điểm liên tục, chấm được cả mẫu toàn tập test. Mô hình sinh lập luận ra nhãn rời, hay hoà điểm ở ngưỡng trung vị (5b, 5c) và chấm toàn tập thì tốn. Đề xuất: thí điểm C chỉ xét cổng trên bộ sau mốc; qua rồi mới chấm mẫu 3.257 hàm với đủ 5 cổng.

**Việc phụ, chỉ làm khi cần câu trả lời đó:**

- Đối chứng `head_only` khớp kiến trúc với LoRA (`gd3_2_head_only_siamese_bf16`): cần nếu muốn nói chính xác LoRA đóng góp bao nhiêu ở 5f.
- Đối chứng gợi ý ngẫu nhiên cho OpenVul-4B: cần nếu muốn nói gì về gợi ý dòng ở 5c.

**Không làm nữa** (chi tiết và lý do ở [THU_NGHIEM.md](THU_NGHIEM.md), mục "Hướng đã thử và đã đóng"):

- Thêm biến thể đầu dò, lớp gộp hay hàm mất mát trên "chỉ thân hàm + nhãn 0/1 của PrimeVul".
- Dùng ROC, VD-S hay F1 toàn tập test làm bằng chứng tiến bộ mà không kèm mốc độ dài.
- So với số của LLM mạnh trên cặp PrimeVul (dính ghi nhớ).
- Đưa gợi ý dòng cho LLM nhỏ để phán mức hàm.

## 6. Dùng file này khi làm thử nghiệm

| Lúc | Việc phải làm |
|---|---|
| Trước khi chạy | Tìm bước tương ứng trong mục 5. Chép cổng và luật dừng của nó vào README của thử nghiệm. Không có bước tương ứng thì thêm vào mục 5 với nhãn (đề xuất) và hỏi người dùng. |
| Trong khi chạy | Không sửa cổng. Gặp điều bất ngờ có thể làm cổng mất nghĩa (dữ liệu sai, rò rỉ, lỗi mã) thì dừng, ghi vào README của thử nghiệm, hỏi người dùng. |
| Có kết quả | Đối chiếu với cổng đã chép. Qua: sang bước kế trong lộ trình. Trượt: làm đúng luật dừng đã ghi, không thêm "một biến thể nữa". |
| Sau đó | Sửa mục 2 (dữ kiện mới hoặc dữ kiện bị bác), mục 4 (giả thuyết được xác nhận, bị bác, hay vẫn mở), trạng thái ở mục 5, và thêm một dòng vào mục 7. Rồi mới cập nhật [THU_NGHIEM.md](THU_NGHIEM.md) và README gốc. |
| Người dùng đổi hướng | Sửa mục 1 hoặc mục 5 theo lời người dùng, ghi một dòng vào mục 7 kèm lý do. |

## 7. Nhật ký quyết định

Mỗi quyết định đổi hướng một dòng. Dòng mới thêm ở cuối.

| Ngày | Quyết định | Lý do | Nguồn |
|---|---|---|---|
| 10/2026 | Không dùng điểm dòng để phán mức hàm; giữ ModernBERT `eval_pv1_best` làm mốc định vị dòng. | Xếp hạng cặp 47,6%, Net +0,5; ROC toàn tập dưới mốc độ dài. | [5a](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/README.md) |
| 10/2026 | Không theo hướng "gợi ý dòng cho LLM" ở mức hàm. | Không hơn gợi ý ngẫu nhiên. | [5b](../experiments/exp5_line_labels/thu_nghiem/5b_llm_audit_qwen35_9b/README.md) |
| 20/11/2026 | Dừng Plan v2 giữa chừng, chuyển sang Plan v3 (đầu dò rồi LoRA). | Lượt chạy dở: 35,29% câu trả lời bị cắt suy nghĩ (cổng ≤ 25%), Net +4,0 so với +16,0 của mô hình SFT trên cùng 25 cặp. | [5d](../experiments/exp5_line_labels/thu_nghiem/5d_plan_v2_openvul_grpo/README.md) |
| 20/11/2026 | Bỏ Tầng 1B, đi thẳng Tầng 2 (LoRA). | Đầu dò qua cổng cặp nhưng trượt cổng toàn tập test (ROC khử độ dài 0,5888 < 0,65). | [5e](../experiments/exp5_line_labels/thu_nghiem/5e_qwen7b_tang1_probe/README.md) |
| 22/11/2026 | Đóng 5f và cả nhánh "mô hình nhỏ + chỉ thân hàm + nhãn 0/1 trên PrimeVul". | Trượt 4/5 cổng đặt trước; Net@med +1,1 so với cổng +14. | [5f](../experiments/exp5_line_labels/thu_nghiem/5f_qwen7b_tang2_lora/README.md) |
| 22/11/2026 | Mọi kết quả mức hàm của mô hình có tiền huấn luyện phải kèm số trên cặp sau mốc kiến thức; chỉ số toàn tập test phải kèm mốc độ dài. | Dữ kiện 1 và 5. | [5g](../experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/README.md), [AGENTS.md](../AGENTS.md) mục 5 |
| 22/11/2026 | Sắp xếp lại tài liệu; bỏ Notion; `AGENTS.md` là nguồn quy tắc duy nhất. | Tài liệu cũ rời rạc, khó đồng bộ. | commit `5ad50dd` |
| 22/11/2026 | Tài liệu là định hướng của dự án, không chỉ là mô tả; lập file này làm chỗ dựa khi làm thử nghiệm. | Yêu cầu của người dùng. | file này |
| 22/11/2026 | Sửa dữ kiện 8 và H1: số của 5f trên 148 cặp **đã** tách theo nhóm (bản trước ghi nhầm là chưa). Không đổi cổng, không đổi lộ trình; ba đề xuất mới nằm ở ghi chú mục 5. | Một lượt rà soát của AI khác chỉ ra; đã đối chiếu từng số với file. | [LoRA](../experiments/exp5_line_labels/thu_nghiem/5f_qwen7b_tang2_lora/results/gd3_2_lora_siamese_bf16/t2_report.md), [head_only](../experiments/exp5_line_labels/thu_nghiem/5f_qwen7b_tang2_lora/results/gd3_2_head_only_mha_bf16/t2_report.md) |

**Đang chờ người dùng quyết định:** làm B1 trước (đề nghị của tác tử, vì rẻ và quyết định được có cần xem lại C không), hay đi thẳng C. Nếu đi thẳng C, xem ghi chú ở mục 5 về cỡ mẫu của bộ sau mốc. Ba đề xuất trong ghi chú đó cũng chờ duyệt.
