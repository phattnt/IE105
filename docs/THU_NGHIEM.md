# Mục lục thử nghiệm

Mọi thứ dự án đã thử, mỗi thử nghiệm một dòng. File này trả lời "đã làm gì"; còn "sẽ làm gì và vì sao" nằm ở [DINH_HUONG.md](DINH_HUONG.md). Chi tiết nằm trong `README.md` và `PIPELINE.md` của từng thư mục. Giải thích chỉ số ở [BO_DO.md](BO_DO.md).

Khi một thử nghiệm xong hoặc đổi trạng thái, sửa `DINH_HUONG.md` trước rồi sửa dòng của nó ở đây (quy trình ở [AGENTS.md](../AGENTS.md), mục 4).

## Bảng tổng

| Mã | Câu hỏi | Kết quả chính | Trạng thái | Tài liệu |
|---|---|---|---|---|
| exp1 | LineVul gốc (CodeBERT, 512 token, huấn luyện trên Big-Vul) làm được gì trên PrimeVul? | Chỉ 43,4% dòng lỗi nằm trong 512 token đầu. Trên 564 cặp: đúng cả hai 7 cặp, ngược 6 cặp; ROC toàn tập test 0,73. | xong | [README](../experiments/exp1_linevul_on_primevul/README.md) · số: [RESULTS.md](../experiments/RESULTS.md) |
| exp2 | Đổi phần hàm đưa vào mô hình (đầu–đuôi, cửa sổ trượt, lọc dòng) có cứu được hàm dài không? | Cửa sổ trượt cho mô hình thấy 100% dòng lỗi và nâng Top-10 dòng từ 44,3 lên 50,7, nhưng xếp hạng cặp vẫn quanh 47–51%. | xong | [README](../experiments/exp2_context_strategies/README.md) · số: [RESULTS.md](../experiments/RESULTS.md) |
| exp3 | Huấn luyện lại trên PrimeVul thì sao? | ROC 0,83, nhưng đối chứng **chỉ nhìn độ dài** đã đạt 0,813 và F1 ngang (0,199 so với 0,193). Xếp hạng cặp 39–46%, dưới 50%. Đây là nơi phát hiện lối tắt độ dài. | xong | [README](../experiments/exp3_pilot_train/README.md) · số: [RESULTS.md](../experiments/RESULTS.md) |
| exp4 | SecVulEval dùng được tới đâu cho nhãn dòng? | 25.440 hàm, 10.024 cặp lỗi/vá, nhãn câu lệnh tìm lại được 100%. Trùng một phần với PrimeVul nên phải lọc trước khi huấn luyện chéo. | xong | [README](../experiments/exp4_secvuleval/README.md) |
| 5a | Học nhãn từng dòng thì chỉ đúng dòng lỗi không? Điểm dòng có dùng để phán hàm được không? | **Dòng: có.** Hunk±2 Top-3 sau NMS 56,3 so với 42,9 (dòng dài nhất) và 42,8 (ngẫu nhiên). **Hàm: không.** Xếp hạng cặp 47,6%, Net +0,5 [−0,2; +1,4]. | xong; là mốc định vị dòng | [README](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/README.md) · [PIPELINE](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/PIPELINE.md) |
| 5b | Qwen3.5-9B không huấn luyện thêm có tách được cặp không? Gợi ý dòng và ngữ cảnh kho mã có giúp không? | Net@t0 từ +4,43 đến +6,56. Gợi ý thật trừ gợi ý ngẫu nhiên: 0,00 [−6,74; +6,91]. Ngữ cảnh thật trừ ngữ cảnh giả: +2,08 [−2,93; +7,66], trượt luật đặt trước. | xong, kết quả âm | [README](../experiments/exp5_line_labels/thu_nghiem/5b_llm_audit_qwen35_9b/README.md) · [PIPELINE](../experiments/exp5_line_labels/thu_nghiem/5b_llm_audit_qwen35_9b/PIPELINE.md) |
| 5c | Mô hình công khai OpenVul-Qwen3-4B (SFT) đạt bao nhiêu theo giao thức của dự án? | `plain` Net@t0 +9,40 [+5,14; +13,83]; trên 408 cặp không rò rỉ +9,31. Prompt `audit` làm tệ hơn: −6,38 [−12,23; −0,53]. | xong; thiếu đối chứng gợi ý ngẫu nhiên | [README](../experiments/exp5_line_labels/thu_nghiem/5c_openvul_4b/README.md) · [PIPELINE](../experiments/exp5_line_labels/thu_nghiem/5c_openvul_4b/PIPELINE.md) |
| 5d | Plan v2: kiểm rò rỉ của OpenVul-GRPO và thử quy trình prompt mới (bỏ phiếu, tranh luận hai vai). | Rò rỉ 168/564 cặp, còn 396 cặp sạch. Chạy dở 25 cặp: Net +4,0 so với +16,0 của OpenVul-SFT trên cùng cặp. Câu hỏi chính (gợi ý NMS so với ngẫu nhiên) **chưa được trả lời**. | dừng sớm, bị thay bằng 5e/5f | [README](../experiments/exp5_line_labels/thu_nghiem/5d_plan_v2_openvul_grpo/README.md) · [PIPELINE](../experiments/exp5_line_labels/thu_nghiem/5d_plan_v2_openvul_grpo/PIPELINE.md) |
| 5e | Qwen2.5-Coder-7B đóng băng có sẵn tín hiệu tách cặp không, sau khi khử độ dài? | Có trong cặp: xếp hạng khử độ dài 78,8%, PatchRemoves 64,6%. Nhưng Net chỉ +5 đến +7, và trên toàn tập test ROC khử độ dài cao nhất 0,5888 (cổng 0,65). | xong; qua cổng cặp, trượt cổng toàn tập | [README](../experiments/exp5_line_labels/thu_nghiem/5e_qwen7b_tang1_probe/README.md) · [PIPELINE](../experiments/exp5_line_labels/thu_nghiem/5e_qwen7b_tang1_probe/PIPELINE.md) |
| 5f | Cho mô hình 7B học thêm (LoRA, mất mát theo cặp, chống lối tắt độ dài) thì phán đúng không? | Net@med +1,1 (cổng +14), PatchRemoves 53,1 (cổng 58). Qua 1/5 cổng. Trên 148 cặp sau mốc: Net@med +1,4. | **đã đóng** | [README](../experiments/exp5_line_labels/thu_nghiem/5f_qwen7b_tang2_lora/README.md) · [PIPELINE](../experiments/exp5_line_labels/thu_nghiem/5f_qwen7b_tang2_lora/PIPELINE.md) |
| 5g | Bài toán "chỉ thân hàm" còn chỗ không? Điểm cao của LLM mạnh là đọc ra hay nhớ ra? | LLM mạnh chấm mù: cặp vá trước mốc +75,6; sau mốc +6,7 đến +20,0 (nhân Linux) và +37,8 đến +44,4 (dự án khác). Luật đếm ký tự: ROC 0,8121 trên toàn tập test. | xong phần đo | [README](../experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/README.md) · [PIPELINE](../experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/PIPELINE.md) |
| 5h | Các mô hình sẵn có đang ở đâu trên 148 cặp vá mới? (bước B1 của lộ trình) | Trên 45 cặp `e7_post` (Net@med): ModernBERT 5a −2,2, đầu dò khử độ dài 5e +6,7, hai mô hình 5f +2,2 và +6,7; LLM mạnh trên cùng cặp +37,8 đến +44,4. Mốc độ dài: xếp đúng 92,2% cặp nhưng Net@med chỉ +2,2; cả bốn mô hình chưa phân biệt được với mốc này trên nhóm đó. Tham khảo, không đặt trước: đầu dò thường `probe_std` +20,0 (ngưỡng 0: +26,7). Luật dừng không kích hoạt. Tốn 3,61 CU. | **đã đo xong**; cách đọc luật dừng chờ người dùng | [README](../experiments/exp5_line_labels/thu_nghiem/5h_do_tren_cap_va_moi/README.md) · [PIPELINE](../experiments/exp5_line_labels/thu_nghiem/5h_do_tren_cap_va_moi/PIPELINE.md) |
| 5j | Ý "phán tại chỗ" (H7) phủ được bao nhiêu cặp, nên cắt theo đơn vị nào, neo ở đâu? (bước D0) | Phép kiểm thêm vào cách chỗ dùng biến trung vị 3,0 dòng. Chọn trên `train + valid`: `window_31` (giữ 94,1% / 92,9% phép kiểm so với 62,9% / 61,9% của lát cắt ngược). Cặp cục bộ trên test: 459/564 (81,4%), không kích hoạt luật dừng. Z3 nội hàm cả hai vế: 10,1% test (6,7% `e7_post`). `eval_pv1_best` + NMS r=3 Hunk±2 Top-3: 52,7% trên 564 cặp (`add_only` 46,4%). Tốn 0 CU. | **xong D0** (D1 đã đóng ở 5k) | [README](../experiments/exp5_line_labels/thu_nghiem/5j_phan_tai_cho/README.md) · [PIPELINE](../experiments/exp5_line_labels/thu_nghiem/5j_phan_tai_cho/PIPELINE.md) |
| 5k | Biết đúng chỗ sửa từ diff thì "phán tại chỗ" (H7) có tách được bản lỗi với bản vá không? (bước D1) | Trên `valid` (`562` cặp, `s0`): `ModernBERT-base` đạt Net@med `+16,19 / +15,66 / +13,88` ở `W = 15 / 21 / 31`, không hơn `TF-IDF LR` (`+17,44 / +16,01 / +15,66`) ở cỡ nào (khoảng tin cậy của hiệu chứa 0), đạt `−4,5` trên `patch_removes_code` (`n=67`), và `"max nền"` (`K_bg=3`) tụt còn `+5,52 / +4,98 / +3,56`. Tập `test` chưa chấm, bỏ `s1`. Tốn 3,18 CU. | **đã đóng** (dừng trên `valid`) | [README](../experiments/exp5_line_labels/thu_nghiem/5k_kiem_tai_cho_tran/README.md) · [PIPELINE](../experiments/exp5_line_labels/thu_nghiem/5k_kiem_tai_cho_tran/PIPELINE.md) |
| 5l | Cppcheck + Semgrep OSS có đặt cảnh báo gần chỗ sửa hơn ngẫu nhiên không? (bước E0, điều kiện của H9) | **Không.** Độ phủ vùng `W31` vượt ngẫu nhiên: −5,44 [−10,4; −0,8] trên 90 cặp sau mốc, −7,78 [−16,4; +0,3] trên `e7_post`. Báo bản vá ngang bản lỗi (57,8% so với 55,6% trên `e7_post`). Tốn ≤ 0,12 CU. | **đã đóng** (luật dừng; đóng H9, không chạy E2) | [README](../experiments/exp5_line_labels/thu_nghiem/5l_cong_cu_tinh_phu/README.md) · [PIPELINE](../experiments/exp5_line_labels/thu_nghiem/5l_cong_cu_tinh_phu/PIPELINE.md) |
| 5p | Khi thấy hai bản (E3), 27B nhận ra bản vá nhờ tên gọi hay nhờ cấu trúc mã? (bước E5) | **Khoảng một nửa nhờ chữ.** 190 cặp `e7_post`: mã gốc 92,9%; đổi tên do dự án đặt 83,4%; bỏ thêm chú thích, chuỗi 71,1%; đổi thêm tên thư viện chuẩn 70,5%. Khi chỉ còn cấu trúc: thua luật độ dài (85,8%), ngang luật đếm phép kiểm (74,2%). 3,35 CU. | xong 12/12/2026 | [README](../experiments/exp5_line_labels/thu_nghiem/5p_doi_ten_dinh_danh/README.md) |
| 5o | Mô hình tự viết bản sửa của **một** hàm rồi tự so thì có phán được hàm đó không? (bước E4, H10) | **Có tín hiệu, dưới cổng.** 145 cặp mới: Net@med +11,7 [+4,8; +18,6], hơn E1 (+2,1) và luật độ dài; 190 cặp: +17,4. Sửa 41,6% bản lỗi, 24,2% bản vá. Tốn 7,20 CU. | **xong, vùng giữa** | [README](../experiments/exp5_line_labels/thu_nghiem/5o_sua_thu_roi_so/README.md) · [PIPELINE](../experiments/exp5_line_labels/thu_nghiem/5o_sua_thu_roi_so/PIPELINE.md) |
| 5n | Khi thấy cả hai bản cạnh nhau, 27B có chỉ đúng bản lỗi không? (bước E3, trần của H10) | **Có.** 190 cặp `e7_post`: 92,9% (không suy nghĩ), 95,8% (có suy nghĩ); 20 cặp bản vá ngắn hơn: 85,0% / 90,0% (luật độ dài 0%). Tốn 4,97 CU. | **xong, qua cổng** (mở E4) | [README](../experiments/exp5_line_labels/thu_nghiem/5n_so_cap_canh_nhau/README.md) · [PIPELINE](../experiments/exp5_line_labels/thu_nghiem/5n_so_cap_canh_nhau/PIPELINE.md) |
| 5m | Qwen3.8-27B (4-bit, vừa 15–20 GB) không huấn luyện thêm, chỉ nhìn thân hàm, tách được cặp vá mới không? (bước E1, H8) | **Không ổn định.** Hỏi thẳng: +6,7 trên 45 cặp `e7_post`, +3,2 trên 190 cặp. Có suy nghĩ: +33,3 (hạt giống 0) / +15,6 (hạt giống 1) trên 45 cặp, nhưng +2,1 [−4,8; +9,0] trên 145 cặp mới. Tốn 15,84 CU. | **đã đóng** (không củng cố; đóng H8) | [README](../experiments/exp5_line_labels/thu_nghiem/5m_qwen38_27b_khong_huan_luyen/README.md) · [PIPELINE](../experiments/exp5_line_labels/thu_nghiem/5m_qwen38_27b_khong_huan_luyen/PIPELINE.md) |

Bảng so nhiều thử nghiệm với nhau: [F1 toàn tập test](../experiments/exp5_line_labels/thu_nghiem/_so_sanh_chung/results/fulltest_f1.md), [kiểm công thức giải thích mức hàm](../experiments/exp5_line_labels/thu_nghiem/_so_sanh_chung/results/so_sanh_kiem_cong_thuc/kiem_cong_thuc.md) (d, tương quan hai bản, hoà điểm, pha loãng; mọi nhánh trên 564 cặp, và các mô hình của B1 trên cặp vá mới).

## Hướng đã thử và đã đóng

Trước khi đề xuất một hướng, kiểm xem nó có nằm ở đây không. Muốn mở lại thì phải nêu được điều gì khác so với lần trước.

| Hướng | Vì sao đóng | Ở đâu |
|---|---|---|
| Lấy điểm dòng cao nhất làm điểm hàm | xếp hạng cặp 47,6%, Net +0,5; ROC toàn tập chủ yếu là độ dài | 5a |
| Thêm mất mát hinge "bản lỗi > bản vá" mạnh (λ = 1) vào mô hình dòng | làm định vị dòng tệ đi: Top-10 −5,9 [−8,5; −3,4] | 5a |
| Luật "câu lệnh nguy hiểm không có guard" trên điểm dòng (khớp tên biến, không học) | cơ chế chỉ khớp ở 12,6% trong 357 cặp có dòng bị sửa; `unguarded_max` xếp đúng cặp 52,0 và báo lỗi cả hai bản ở 98,6% cặp | 5a (`guard_audit_pv1`) |
| Chấm hàm bằng "chèn guard rồi đo điểm tụt" (`synth1`, học sơ bộ trên cặp tự tạo "rút guard") | ROC trên cặp 0,505–0,518 sau trừ độ dài | 5a (`counterfactual_synth1.json`) |
| Đưa gợi ý dòng cho LLM nhỏ để phán mức hàm | không hơn gợi ý ngẫu nhiên (hiệu 0,00, khoảng tin cậy chứa 0) | 5b |
| Thêm ngữ cảnh kho mã cho Qwen3.5-9B | không hơn ngữ cảnh giả cùng độ dài theo luật đặt trước | 5b |
| Tăng ngân sách suy nghĩ lên 8192 token | Net +3,45, không hơn bản thường | 5b |
| Prompt "kiểm toán guard" trên OpenVul-4B | tệ hơn câu hỏi thẳng một cách có ý nghĩa | 5c |
| Tranh luận hai vai bằng cùng một mô hình | bên bào chữa không bác bỏ lần nào (chỉ 4 hàm, mẫu rất nhỏ) | 5d |
| Đầu dò tuyến tính / MLP trên mô hình 7B đóng băng | đúng hướng trong cặp nhưng không đổi được phán quyết; trượt cổng toàn tập | 5e |
| LoRA theo cặp, nhãn 0/1, chỉ thân hàm, trên PrimeVul | trượt 4/5 cổng đặt trước | 5f |
| Trộn điểm dòng của ModernBERT với Qwen-7B | 54,9–55,7, không hơn ModernBERT một mình (56,3) | 5f |
| Phán tại chỗ trên cửa sổ `W ∈ {15, 21, 31}` quanh diff bằng `ModernBERT-base` + mẫu phản thực đối xứng (H7) | trên `valid` (`562` cặp, `s0`) không hơn `TF-IDF LR` ở `W` nào (`+16,19` vs `+17,44`; `+15,66` vs `+16,01`; `+13,88` vs `+15,66`; khoảng tin cậy của hiệu chứa 0), đạt `−4,5` ở `patch_removes_code` (`n=67`), và `"max nền"` (`K_bg=3`) tụt còn `+3,56..+5,52`; kích hoạt luật dừng `D1_VALID_STOP` trước `test` | 5k (`d1_s0_select`) |
| Hỏi mô hình mở 27B 4-bit (vừa 15–20 GB) về một hàm rời, có hoặc không suy nghĩ (H8) | hỏi thẳng ngang mô hình nhỏ; suy nghĩ cho +33,3 trên 45 cặp nhưng không lặp lại và +2,1 trên 145 cặp mới | 5m |
| Dùng tiếp mô hình mở 27B 4-bit không huấn luyện theo cách hỏi khác: so hai bản, sửa thử rồi so (H10), phán bằng quyết định sửa (H11) | người dùng chốt dừng 12/12/2026. Một hàm rời: tốt nhất +11,7 khi yêu cầu sửa, dưới cổng +14. So hai bản: 92,9–95,8% nhưng khoảng một nửa nhờ chữ, phần cấu trúc ngang luật đếm phép kiểm | 5n, 5o, 5p |
| Phễu công cụ tĩnh mã mở (Cppcheck + Semgrep OSS `c/lang`) rồi cho mô hình xác minh cảnh báo (H9) | công cụ đặt cảnh báo trúng vùng sửa ít hơn đặt ngẫu nhiên (`excess_coverage` −5,44 và −7,78), báo bản vá ngang bản lỗi; kích hoạt luật dừng ở E0 | 5l |

## Việc còn mở

Bước tiếp theo, cổng và luật dừng của từng bước nằm ở **một chỗ duy nhất**: mục "Lộ trình" của [DINH_HUONG.md](DINH_HUONG.md). File này chỉ ghi lại việc đã làm.

## Dòng thời gian

| Thời gian | Việc |
|---|---|
| trước 10/2026 | exp1–exp4: chạy lại LineVul, thử cách đưa hàm dài, phát hiện lối tắt độ dài, khảo sát SecVulEval |
| 10/2026 | 5a (ModernBERT định vị dòng), 5b (Qwen3.5-9B), 5c (OpenVul-4B) |
| 20/11/2026 | 5d (Plan v2, dừng sớm), 5e (đầu dò, Plan v3 Tầng 1) |
| 20–22/11/2026 | 5f (LoRA, Plan v3 Tầng 2), 5g (giám khảo mù, cặp sau mốc) |
| 22/11/2026 | sắp xếp lại tài liệu và thư mục; bỏ Notion |
| 22/11/2026 | 5h (bước B1): mốc độ dài trên 148 cặp; bỏ bước B2 |
| 22/11/2026 | 5h (bước B1): chạy ModernBERT và đầu dò Qwen-7B trên 148 cặp, chấm xong |
| 25/11/2026 | 5j (bước D0): đo độ phủ hướng "phán tại chỗ" trên PrimeVul và 148 cặp mới (0 CU) |
| 25/11/2026 | 5k (bước D1): kiểm trần H7 trên L4 (3,18 CU); dừng sớm trên `valid` (`D1_VALID_STOP`), đóng hẳn H7 và bỏ D2, không chấm `test` |
| 11/12/2026 | người dùng giao quyền tự quyết hướng mức hàm; 5l (bước E0, ≤ 0,12 CU) kích hoạt luật dừng, đóng H9; 5m (bước E1, 15,84 CU): không ổn định, đóng H8 |
| 11–12/12/2026 | phân tích toán 0 CU (dữ kiện 22); 5n (bước E3, 4,97 CU): trần so sánh cặp 93–96%, mở E4; 5o (bước E4, 7,20 CU): +11,7 trên 145 cặp mới, vùng giữa |
| 12/12/2026 | 5p (bước E5, 3,35 CU): đổi tên định danh; khoảng một nửa khả năng nhận ra bản vá của 27B đi qua chữ |

Tài liệu của các giai đoạn trước (kế hoạch, báo cáo, bàn giao) nằm ở [lich_su/](lich_su/README.md) và không còn được cập nhật.
