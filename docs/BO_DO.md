# Bộ đo của dự án

Tài liệu này giải thích mọi chỉ số xuất hiện trong báo cáo của dự án, vì sao cần chúng, và script nào tính ra. Khi viết kết quả mới, dùng đúng tên ở đây.

## Vì sao cần nhiều lớp đo

PrimeVul có một lối tắt lớn: **bản vá thường dài hơn bản lỗi** (86,97% số cặp test, nguồn: [primevul_audit.md](../experiments/exp5_line_labels/thu_nghiem/5e_qwen7b_tang1_probe/results/gd3_0_audit/primevul_audit.md)), và hàm lỗi thường dài hơn hàm lành. Một mô hình chỉ cần "nhìn độ dài" đã có điểm đẹp ở nhiều chỉ số chuẩn. Vì vậy dự án đo theo 4 lớp; lớp sau kiểm lại lớp trước.

| Lớp | Trả lời câu hỏi | Dùng khi |
|---|---|---|
| 1. Chuẩn PrimeVul | So được với bài báo khác không? | luôn báo |
| 2. Chống lối tắt độ dài | Điểm đó có phải nhờ độ dài không? | luôn báo cùng lớp 1 |
| 3. Sau mốc kiến thức | Mô hình đọc ra hay nhớ ra? | mọi mô hình có tiền huấn luyện |
| 4. Định vị dòng | Mô hình chỉ đúng dòng lỗi không? | các mô hình có điểm theo dòng |

## Dữ liệu dùng để đo

| Tập | Kích thước | Ghi chú |
|---|---|---|
| Cặp test PrimeVul | 564 cặp (bản lỗi, bản vá) = 1.128 hàm | 357 cặp "changed" (bản vá sửa/xoá dòng), 207 cặp "add-only" (bản vá chỉ thêm dòng) |
| Toàn tập test PrimeVul | 25.911 hàm, 695 hàm lỗi (2,68%) | mô hình lớn chỉ chấm mẫu có trọng số: 1.126 hàm trong cặp + 131 hàm lỗi lẻ + 2.000 hàm lành lấy mẫu (trọng số 12,327), khai báo ở `inputs/fulltest_manifest.json` |
| 148 cặp vá mới (hay gọi "148 cặp sau mốc") | nhân Linux: 45 cặp `e5_pre` + 45 cặp `e5_post`; dự án khác: 13 cặp `e7_pre` + 45 cặp `e7_post` | "pre / post" tính theo mốc kiến thức 06/2026 của **giám khảo ở 5g**: 58 cặp trước mốc (đối chứng), **90 cặp sau mốc**. File `inputs/post_cutoff_148_pairs.jsonl`, xem [5g](../experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/README.md) và lớp 3 bên dưới |
| SecVulEval test | 1.037 hàm có nhãn dòng | chỉ dùng cho định vị dòng ở [5a](../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/README.md) |

## Lớp 1 – Chỉ số chuẩn của PrimeVul

Với mỗi cặp, mô hình phán từng bản "có lỗi" hay "không":

| Kết cục | Bản lỗi | Bản vá | Ý nghĩa |
|---|---|---|---|
| **P-C** | báo lỗi | báo lành | đúng cả hai |
| **P-V** | báo lỗi | báo lỗi | báo lỗi tất – không phân biệt |
| **P-B** | báo lành | báo lành | báo lành tất – không phân biệt |
| **P-R** | báo lành | báo lỗi | ngược hoàn toàn |

- **Net = P-C − P-R.** Một mô hình tung đồng xu có Net bằng 0 dù tỉ lệ báo lỗi là bao nhiêu. Đây là chỉ số chính của dự án.
- **@t0** là ngưỡng của chính mô hình (logit > 0). **@med** là ngưỡng trung vị của điểm trên 1.128 hàm, tức ép tỉ lệ báo lỗi về 50%. Báo cả hai, vì mô hình báo lỗi quá nhiều hoặc quá ít sẽ có Net@t0 gần 0 dù vẫn xếp hạng được.
- **VD-S** = tỉ lệ bỏ sót lỗi khi chỉ cho phép báo nhầm 0,5% hàm lành, trên toàn tập test. Càng thấp càng tốt; 100% nghĩa là không bắt được lỗi nào.
- **F1, ROC-AUC, AUPRC** trên toàn tập test.

Script: `pair_protocol.py` (cặp), `fulltest_metrics.py` và `fulltest_f1.py` (toàn tập test).

## Lớp 2 – Chống lối tắt độ dài

| Chỉ số | Cách tính | Cách đọc |
|---|---|---|
| **Xếp hạng cặp (thô)** | tỉ lệ cặp mà bản lỗi có điểm cao hơn bản vá; hoà tính nửa | luật "bản ngắn hơn là bản lỗi" đã đạt khoảng 76–87% tuỳ cách tính, nên số thô cao chưa nói lên gì |
| **Xếp hạng khử độ dài** | như trên, sau khi trừ phần điểm giải thích được bằng độ dài (khớp bậc ba theo log số ký tự, không dùng nhãn) | 50% là không còn tín hiệu ngoài độ dài |
| **Hoà** | tỉ lệ cặp hai bản có điểm bằng nhau | cao nghĩa là mô hình không nhìn thấy chỗ khác nhau |
| **Xếp hạng cân bằng** | hai nhóm "bản vá dài hơn" và "bản vá ngắn hơn" có trọng số ngang nhau | chặn việc nhóm đông lấn át |
| **LenMatched5%** | chỉ tính các cặp hai bản dài chênh dưới 5% | độ dài gần như không giúp được |
| **PatchRemoves** | chỉ tính các cặp bản lỗi **dài hơn** bản vá (65 cặp test) | phép thử mạnh nhất: luật độ dài chỉ đúng 20% ở đây. Dưới 52% nghĩa là mô hình thắng giả nhờ độ dài |
| **Seen / Unseen** | tách theo dự án có / không có trong train (455 / 109 cặp) | chênh lớn nghĩa là học thuộc dự án |
| **Spearman với độ dài** | tương quan hạng giữa điểm và log số ký tự | trị tuyệt đối trên 0,25 là điểm dính độ dài |
| **ROC khử độ dài, Strat20 ROC** | ROC toàn tập test sau khi khử độ dài, hoặc tính trong 20 tầng độ dài rồi lấy trung bình | cổng của dự án: ≥ 0,65 |
| **Đối chứng `length_only`** (học trên cặp) | hồi quy chỉ có đặc trưng độ dài, huấn luyện trên cặp nên học "**ngắn hơn = lỗi**" | mốc cho mọi bảng **theo cặp**: Net@med +1,4, xếp hạng thô 76,4, PatchRemoves 20,0. Đem sang toàn tập test thì **ngược chiều**: ROC 0,1952, VD-S 100,00% ([t1_report.md](../experiments/exp5_line_labels/thu_nghiem/5e_qwen7b_tang1_probe/results/gd3_1_probe_qwen25_7b/t1_report.md)) |
| **Đối chứng `chars`** (luật đếm ký tự) | xếp hàm theo số ký tự, "**dài hơn = lỗi**", không huấn luyện | mốc cho mọi bảng **toàn tập test**: ROC 0,8121, VD-S 94,10% ([e4](../experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/e4_fulltest_trivial.out.txt)); F1 ở mức báo nhầm 0,5% là 9,5 ([fulltest_f1.md](../experiments/exp5_line_labels/thu_nghiem/_so_sanh_chung/results/fulltest_f1.md)) |

**Độ dài đổi dấu giữa hai tập.** Trong cặp, bản vá dài hơn bản lỗi (86,97% cặp test) nên "ngắn hơn = lỗi". Trên toàn tập test, hàm lỗi dài hơn hàm lành (trung vị 2.398 so với 471 ký tự, nguồn e4) nên "dài hơn = lỗi". Vì vậy có **hai** đối chứng độ dài, mỗi cái cho một loại bảng; đừng lấy số của cái này đặt cạnh bảng của cái kia. Một mô hình có Spearman với độ dài âm thường đẹp ở cặp và xấu ở toàn tập, và ngược lại.

Script: `pair_protocol.py`, `debias_length.py`, phần chấm trong `probe_llm_t1.py` và `train_lora_t2.py`.

## Lớp 3 – Sau mốc kiến thức

LLM có thể đã thấy bản vá của một CVE cũ khi tiền huấn luyện. Để tách "đọc ra" khỏi "nhớ ra", chấm thêm trên các cặp được vá **sau** mốc kiến thức của mô hình, và so với nhóm trước mốc lấy từ cùng nguồn, cùng luật chọn. Báo Net@med và xếp hạng cho **từng nhóm** (`e5_pre`, `e5_post`, `e7_pre`, `e7_post`), không chỉ số gộp.

- **Mốc là của từng mô hình.** Nhãn pre / post trong bộ 148 cặp tính theo mốc 06/2026 của giám khảo ở 5g. Bộ này gồm các bản vá từ 11/2024 đến 11/2026 (tiêu đề mục 5 của `t2_report.md` ở 5f). Mốc kiến thức của các mô hình nhỏ mà dự án dùng (Qwen2.5-Coder-7B, Qwen3.5-9B, OpenVul-Qwen3-4B) **chưa được ghi trong repo**; khi báo số của một mô hình trên bộ này, ghi mốc của mô hình đó kèm nguồn, hoặc ghi "chưa kiểm được".
- **So cùng nhóm, cùng số cặp.** Số gộp `all_148` hay `all_post_90` của mô hình nhỏ không so được với số 45 cặp của giám khảo; so `e7_post` với `e7_post`, `e5_post` với `e5_post`.

Script: `train_lora_t2.py --extra_pair_eval inputs/post_cutoff_148_pairs.jsonl`; với giám khảo LLM xem [5g/PIPELINE.md](../experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/PIPELINE.md).

## Lớp 4 – Định vị dòng

Mô hình xếp hạng các dòng mã của một hàm lỗi theo mức nghi ngờ. Dòng lỗi thật là các dòng bị bản vá sửa hoặc xoá.

| Chỉ số | Ý nghĩa |
|---|---|
| **Exact Top-K** | trong K dòng nghi nhất có ít nhất một dòng lỗi thật |
| **Hunk±2 Top-K** | trong K dòng nghi nhất có dòng cách dòng lỗi thật không quá 2 dòng (người đọc nhìn vào đó là thấy) |
| **NMS r=3** | sau khi chọn một dòng thì bỏ qua các dòng cách nó trong 3 dòng, để K gợi ý rải ra nhiều chỗ |
| **IFA** | số gợi ý sai phải đọc trước khi gặp gợi ý đúng đầu tiên |
| Đối chứng **`longest_nms_r3`** | xếp theo độ dài dòng, qua cùng NMS |
| Đối chứng **`random_nms_r3`** | xếp ngẫu nhiên, qua cùng NMS, trung bình 20 hạt giống |

NMS tự nó cộng điểm cho mọi cách xếp hạng, kể cả ngẫu nhiên. Vì vậy **mô hình và đối chứng phải đi qua cùng một NMS** rồi mới so.

Script: `audit_gd0_cpu.py`, `eval_qwen_line_occlusion.py`, phần dòng của `pair_protocol.py`.

## Quy tắc báo cáo

1. Không báo Net, ROC, VD-S hay F1 mà thiếu dòng đối chứng độ dài bên cạnh.
2. Không báo số xếp hạng thô một mình; kèm số khử độ dài và PatchRemoves.
3. Mọi con số kèm kích thước mẫu; so hai nhánh thì dùng hiệu trên cùng cặp với khoảng tin cậy bootstrap.
4. Ngưỡng, tầng, hệ số trộn được chọn trên valid. Nếu một bảng in nhiều cấu hình trên test, ghi rõ là không được chọn từ đó.
5. So với bài báo khác thì ghi rõ khác biệt giao thức: số cặp, có ngữ cảnh ngoài hàm không, chấm bằng nhãn hay bằng LLM.

Số của các bài báo khác trên PrimeVul nằm ở [docs/tai_lieu/lit_1_primevul_pairs.md](tai_lieu/lit_1_primevul_pairs.md).
