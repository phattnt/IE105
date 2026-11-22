# Mục lục thử nghiệm

Mọi thứ dự án đã thử, mỗi thử nghiệm một dòng. Chi tiết nằm trong `README.md` và `PIPELINE.md` của từng thư mục. Giải thích chỉ số ở [BO_DO.md](BO_DO.md).

Khi một thử nghiệm xong hoặc đổi trạng thái, sửa dòng của nó ở đây (quy trình ở [AGENTS.md](../AGENTS.md), mục 4).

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

Bảng so nhiều thử nghiệm với nhau: [F1 toàn tập test](../experiments/exp5_line_labels/thu_nghiem/_so_sanh_chung/results/fulltest_f1.md).

## Hướng đã thử và đã đóng

Trước khi đề xuất một hướng, kiểm xem nó có nằm ở đây không. Muốn mở lại thì phải nêu được điều gì khác so với lần trước.

| Hướng | Vì sao đóng | Ở đâu |
|---|---|---|
| Lấy điểm dòng cao nhất làm điểm hàm | xếp hạng cặp 47,6%, Net +0,5; ROC toàn tập chủ yếu là độ dài | 5a |
| Thêm mất mát hinge "bản lỗi > bản vá" mạnh (λ = 1) vào mô hình dòng | làm định vị dòng tệ đi: Top-10 −5,9 [−8,5; −3,4] | 5a |
| Đưa gợi ý dòng cho LLM nhỏ để phán mức hàm | không hơn gợi ý ngẫu nhiên (hiệu 0,00, khoảng tin cậy chứa 0) | 5b |
| Thêm ngữ cảnh kho mã cho Qwen3.5-9B | không hơn ngữ cảnh giả cùng độ dài theo luật đặt trước | 5b |
| Tăng ngân sách suy nghĩ lên 8192 token | Net +3,45, không hơn bản thường | 5b |
| Prompt "kiểm toán guard" trên OpenVul-4B | tệ hơn câu hỏi thẳng một cách có ý nghĩa | 5c |
| Tranh luận hai vai bằng cùng một mô hình | bên bào chữa không bác bỏ lần nào (chỉ 4 hàm, mẫu rất nhỏ) | 5d |
| Đầu dò tuyến tính / MLP trên mô hình 7B đóng băng | đúng hướng trong cặp nhưng không đổi được phán quyết; trượt cổng toàn tập | 5e |
| LoRA theo cặp, nhãn 0/1, chỉ thân hàm, trên PrimeVul | trượt 4/5 cổng đặt trước | 5f |
| Trộn điểm dòng của ModernBERT với Qwen-7B | 54,9–55,7, không hơn ModernBERT một mình (56,3) | 5f |

## Việc còn mở

| Việc | Tình trạng | Chi phí ước lượng |
|---|---|---|
| Chấm ModernBERT (5a) và đầu dò (5e) trên 148 cặp sau mốc kiến thức | chờ người dùng quyết định | nhỏ (chỉ suy luận) |
| Chưng cất lập luận từ LLM mạnh ("Bước C" trong [KET_LUAN.md](../experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/KET_LUAN.md)) | mới là đề xuất, chưa có số của dự án ủng hộ | chưa ước lượng |
| Chấm lặp lại giám khảo mạnh để biết dao động giữa các lần chấm | hai đợt trên cùng 45 cặp đã lệch 13 điểm Net | token của giám khảo |
| Tác dụng của ngữ cảnh cùng file với giám khảo mạnh | đợt 1 thấy +31,1; đợt 2 thấy +6,7 đến +11,1 với khoảng tin cậy chứa 0 | token của giám khảo |
| Đối chứng `head_only` khớp kiến trúc với LoRA (`gd3_2_head_only_siamese_bf16`) | có preset, chưa chạy; chỉ cần nếu muốn biết chính xác phần đóng góp của LoRA | một lượt A100 |
| Đối chứng gợi ý ngẫu nhiên cho OpenVul-4B | chưa chạy; thiếu nó thì không nói được gì về gợi ý dòng ở 5c | một lượt suy luận |

## Dòng thời gian

| Thời gian | Việc |
|---|---|
| trước 10/2026 | exp1–exp4: chạy lại LineVul, thử cách đưa hàm dài, phát hiện lối tắt độ dài, khảo sát SecVulEval |
| 10/2026 | 5a (ModernBERT định vị dòng), 5b (Qwen3.5-9B), 5c (OpenVul-4B) |
| 20/11/2026 | 5d (Plan v2, dừng sớm), 5e (đầu dò, Plan v3 Tầng 1) |
| 20–22/11/2026 | 5f (LoRA, Plan v3 Tầng 2), 5g (giám khảo mù, cặp sau mốc) |
| 22/11/2026 | sắp xếp lại tài liệu và thư mục; bỏ Notion |

Tài liệu của các giai đoạn trước (kế hoạch, báo cáo, bàn giao) nằm ở [lich_su/](lich_su/README.md) và không còn được cập nhật.
