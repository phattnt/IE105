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
| 148 cặp sau mốc | 45 + 45 cặp nhân Linux (trước / sau 06/2026), 13 + 45 cặp dự án khác | `inputs/post_cutoff_148_pairs.jsonl`, xem [5g](../experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/README.md) |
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
| **Đối chứng `length_only`** | mô hình chỉ có đặc trưng độ dài | **luôn in cùng bảng**. Trên toàn tập test nó đạt ROC 0,8121 và VD-S 94,10% ([nguồn](../experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/e4_fulltest_trivial.out.txt)) |

Script: `pair_protocol.py`, `debias_length.py`, phần chấm trong `probe_llm_t1.py` và `train_lora_t2.py`.

## Lớp 3 – Sau mốc kiến thức

LLM có thể đã thấy bản vá của một CVE cũ khi tiền huấn luyện. Để tách "đọc ra" khỏi "nhớ ra", chấm thêm trên các cặp được vá **sau** mốc kiến thức của mô hình, và so với nhóm trước mốc lấy từ cùng nguồn, cùng luật chọn. Báo Net@med và xếp hạng cho từng nhóm (`e5_pre`, `e5_post`, `e7_pre`, `e7_post`).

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
