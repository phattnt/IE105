# 5h – Đo các mô hình sẵn có trên cặp vá mới (bước B1 của lộ trình)

> Trạng thái: **đã đo xong** – luật dừng không kích hoạt (theo cách đọc tác tử đề xuất); một phương pháp tham khảo chạm +25 ở ngưỡng 0, chờ người dùng xem · Thời gian chạy: 22/11/2026 · Kết quả lưu ở: `results/`

Đây là bước **B1** trong lộ trình của [docs/DINH_HUONG.md](../../../../docs/DINH_HUONG.md) (mục 5). Người dùng duyệt ngày 22/11/2026.

## Câu hỏi nghiên cứu

Các mô hình dự án đã có đang ở đâu trên **148 cặp vá mới**, nơi mô hình không thể "nhớ" bản vá?

Câu hỏi này thử giả thuyết H1: khoảng cách giữa mô hình nhỏ và LLM mạnh ở lỗi tại chỗ là do **cách dạy**, không phải do thiếu thông tin. Trên 45 cặp sau mốc ngoài nhân Linux (`e7_post`), LLM mạnh đạt Net +37,8 đến +44,4 chỉ với thân hàm ([5g](../5g_cham_mu_llm_manh/README.md)). Nếu mọi mô hình của dự án đều thấp trên đúng 45 cặp đó thì H1 được thêm bằng chứng.

## Cách làm (tóm tắt)

- **Chỉ suy luận, không huấn luyện gì thêm.** Mỗi hàm được chấm một mình: mô hình chỉ thấy mã của hàm đó, không thấy bản còn lại, không thấy nhãn.
- **Chấm bằng nhãn, không dùng giám khảo LLM.** Người dùng đã bỏ bước B2 (chấm lặp lại bằng giám khảo).
- **Bộ đo:** `inputs/post_cutoff_148_pairs.jsonl`, 148 cặp, bốn nhóm:

| Nhóm | Số cặp | Là gì |
|---|---:|---|
| `e7_post` | 45 | dự án ngoài nhân Linux, vá sau mốc 06/2026. **Nhóm chính của bước này.** |
| `e5_post` | 45 | nhân Linux, vá sau mốc |
| `e7_pre` | 13 | ngoài nhân Linux, vá trước mốc (đối chứng) |
| `e5_pre` | 45 | nhân Linux, vá trước mốc (đối chứng) |

- **Mô hình được đo:**

| Tên trong bảng | Mô hình | Điểm của hàm | Có sẵn số chưa |
|---|---|---|---|
| `modernbert_5a` | ModernBERT `eval_pv1_best` ([5a](../5a_modernbert_dinh_vi_dong/README.md)) | điểm dòng cao nhất | chạy ở lượt `b1_modernbert_pv1` |
| `probe_len_orth_5e` | đầu dò `probe_len_orth` trên Qwen2.5-Coder-7B đóng băng ([5e](../5e_qwen7b_tang1_probe/README.md)) | đầu ra của đầu dò | chạy ở lượt `b1_probe_qwen25_7b` |
| `lora_5f`, `head_only_5f` | hai mô hình của [5f](../5f_qwen7b_tang2_lora/README.md) | đầu phân loại | có từ 5f, không chấm lại |
| `ref_probe_std_5e` | đầu dò `probe_std` của cùng lượt 5e (không khử độ dài). **Tham khảo, không phải nhánh đặt trước.** | đầu ra của đầu dò | cùng lượt `b1_probe_qwen25_7b` |

- **Đối chứng độ dài, đi qua cùng xử lý** (cùng cặp, cùng cách đặt ngưỡng): `chars_shorter` (bản ngắn hơn là bản lỗi) và `chars_longer` (ngược lại). Hai luật này chỉ đếm ký tự. Lượt đầu dò còn cho thêm `length_only` (hồi quy trên độ dài, học từ cặp PrimeVul).
- **Chỉ số:** Net@med (ngưỡng là trung vị điểm của nhóm), Net@t0, xếp hạng cặp thô và đã khử độ dài, khoảng tin cậy 95% bằng bootstrap trên cặp. Giải thích ở [docs/BO_DO.md](../../../../docs/BO_DO.md).
- **Không chọn gì trên 148 cặp.** Đầu dò được khớp và chọn tầng trên train/valid của PrimeVul, đúng như ở 5e; 148 cặp chỉ để chấm.

### Vì sao đầu dò phải chạy lại

Lượt 5e không lưu trọng số đầu dò. Vì vậy phải trích lại đặc trưng của Qwen2.5-Coder-7B rồi khớp lại đầu dò với đúng lệnh cũ (cùng tham số, cùng hạt giống 42). 148 cặp được trích trong một lượt riêng, sau lượt PrimeVul, để phần PrimeVul chạy y như cũ.

### Hai phép kiểm "đúng là mô hình cũ"

Ngưỡng đặt trước khi chạy, nằm trong `score_post148.py`: mọi hàm có ở cả hai file, và ít nhất 99% số hàm lệch không quá 0,1 logit.

| Mô hình | So cái gì với cái gì |
|---|---|
| ModernBERT | chấm lại 564 cặp test PrimeVul bằng điểm lưu đẩy lên, so với `primevul_pair_lines.jsonl` của `eval_pv1_best` |
| Đầu dò | `scores/probe_len_orth/primevul_test_scores.jsonl` của lượt mới so với lượt `gd3_1_probe_qwen25_7b` |

**Kết quả: cả hai đạt** ([post148_report.md](results/b1_post148_report/post148_report.md), mục 0).

| Mô hình | Ghép hàm theo | Số hàm (mới / cũ / chung) | Lệch lớn nhất | Trong ngưỡng |
|---|---|---:|---:|---:|
| `modernbert_5a` | nội dung hàm | 1128 / 1128 / 1128 | 0,084 | 100,0% |
| `probe_len_orth_5e` | `idx` | 1128 / 1128 / 1128 | 0,0 | 100,0% |
| `ref_probe_std_5e` | `idx` | 1128 / 1128 / 1128 | 0,0 | 100,0% |

**Một thay đổi sau khi thấy kết quả, cần biết:** lần chấm đầu, phép kiểm của ModernBERT báo **trượt** (1128 / 1126 / 0 hàm chung). Nguyên nhân: file cũ của 5a đánh số hàm theo `idx` của PrimeVul, còn `score_pairs_lines.py` bây giờ đánh số `v0`, `f0`, ... nên không hàm nào trùng `idx`. Tôi sửa `score_post148.py`: khi hai file không chung `idx` nào và đều có mã của hàm thì ghép theo nhãn + nội dung hàm. **Ngưỡng (99%, 0,1 logit) không đổi**; chỉ đổi khoá ghép. Có test cho trường hợp này trong `test_post148.py`. Nếu người dùng không chấp nhận cách ghép này thì số của `modernbert_5a` phải ghi là "chưa kiểm được là mô hình cũ".

## Luật dừng và quyết định theo từng kết cục

Chép từ lộ trình. B1 **là phép đo, không có cổng qua**.

> Luật dừng: nếu một mô hình sẵn có đạt Net ≥ +25 ở nhóm ngoài nhân Linux thì H1 yếu đi, phải xem lại bước C trước khi làm.

**Làm rõ của tác tử (đề xuất, viết trước khi có số, chờ người dùng duyệt):** "Net ở nhóm ngoài nhân Linux" đọc là **Net@med của nhóm `e7_post`**, trên ước lượng điểm; khoảng tin cậy báo kèm. Hai nhánh được xét cho luật dừng là `modernbert_5a` và `probe_len_orth_5e`. Các phương pháp khác của lượt đầu dò (`probe_std`, `mlp_len_orth`, `zero_shot_yesno`, ...) chỉ in để tham khảo.

| Kết cục | Quyết định |
|---|---|
| Cả hai nhánh có Net@med < +25 trên `e7_post` | H1 giữ nguyên là giả thuyết, thêm bằng chứng. Ghi số của cả bốn mô hình làm mốc cho bước C. Sang bước kế trong lộ trình. |
| Một nhánh có Net@med ≥ +25 trên `e7_post` | H1 yếu đi. **Dừng**, báo người dùng, xem lại bước C trước khi làm. Không tự kết luận dương: mới một lượt, một hạt giống, 45 cặp. |
| Một phương pháp tham khảo ≥ +25 nhưng hai nhánh chính thì không | Không kích hoạt luật dừng. Báo người dùng con số đó, ghi là "chưa đặt trước". |
| Phép kiểm "đúng mô hình cũ" trượt | Số của mô hình đó **không** được ghi là số của 5a / 5e. Dừng, báo người dùng. |
| Mô hình hơn `chars_shorter` nhưng khoảng tin cậy của hiệu chứa 0 | Ghi "chưa phân biệt được với mốc độ dài". |

## Chi phí ước lượng

| Việc | Máy | Ước lượng | Dựa vào |
|---|---|---:|---|
| Chạy thử (`b1_smoke`) | L4 | khoảng 0,3 CU | tải mô hình 7B một lần + vài trăm hàm |
| ModernBERT trên 148 cặp + 564 cặp PrimeVul | L4 | khoảng 0,2 CU | 1.424 hàm, chỉ suy luận |
| Đầu dò: trích đặc trưng + khớp lại + 148 cặp | L4 | khoảng 3,3 CU | lượt 5e cùng lệnh tốn 3,21 CU ([SO_CU.md](../../../../docs/SO_CU.md)); thêm 296 hàm |
| **Tổng** | L4 | **khoảng 4 CU** | giá L4 1,94 CU/giờ ([SO_CU.md](../../../../docs/SO_CU.md)) |
| Chấm và viết báo cáo | máy cá nhân | 0 CU | `score_post148.py` |

Trần đề xuất: **5 CU**. Vượt trần thì dừng và hỏi. Nếu chỉ chạy ModernBERT: khoảng 0,5 CU (tính cả khởi động máy và đẩy điểm lưu 299 MB).

**Chi phí thật: 3,61 CU** (số dư 237,22 → 233,61; phiên `exp5llm`, L4, 15:12–17:07 ngày 22/11/2026, gồm chạy thử và hai lượt thật), dưới trần 5 CU. Dòng tương ứng ở [SO_CU.md](../../../../docs/SO_CU.md). Lượt đầu dò chạy khoảng 80 phút (log ở `colab/work/logs/exp5llm_b1_probe_qwen25_7b.log`, không commit).

## Kết quả chính

Nguồn của mọi số trong mục này: [post148_report.md](results/b1_post148_report/post148_report.md) (sinh bởi `score_post148.py`), trừ khi ghi khác. Trong ngoặc là khoảng tin cậy 95%. Một lượt chạy, một hạt giống cho mỗi mô hình.

### Luật dừng

**Không kích hoạt**, theo cách đọc tác tử đề xuất (Net@med của hai nhánh đặt trước trên `e7_post`): `modernbert_5a` −2,2 và `probe_len_orth_5e` +6,7, đều dưới +25.

**Phải báo, "chưa đặt trước":** phương pháp tham khảo `probe_std` (đầu dò thường, không khử độ dài) trên `e7_post` đạt Net@med **+20,0 [+8,9; +33,3]** và Net ở ngưỡng 0 của nó **+26,7 [+13,3; +40,0]**. Theo bảng quyết định ở trên, con số này không kích hoạt luật dừng. Nhưng cách đọc luật dừng là đề xuất của tác tử, chưa được duyệt; nếu người dùng đọc luật là "bất kỳ phương pháp nào, Net ở ngưỡng của chính nó" thì `probe_std` chạm ngưỡng. Việc này để người dùng quyết.

### Nhóm chính `e7_post` (45 cặp)

| Nhánh | Net@med | Net ở ngưỡng 0 | Xếp hạng cặp | Xếp hạng khử độ dài |
|---|---:|---:|---:|---:|
| `chars_shorter` (mốc độ dài) | +2,2 [+0,0; +6,7] | – | 92,2 [84,4; 98,9] | – |
| `chars_longer` | −2,2 [−6,7; +0,0] | – | 7,8 [1,1; 15,6] | – |
| `modernbert_5a` | −2,2 [−11,1; +4,4] | +0,0 | 43,3 [28,9; 57,8] | 50,0 |
| `probe_len_orth_5e` | +6,7 [+0,0; +15,6] | +6,7 [+0,0; +15,6] | 88,9 [80,0; 97,8] | 91,1 |
| `lora_5f` | +2,2 [+0,0; +6,7] | +0,0 | 61,1 [47,8; 73,3] | 61,1 |
| `head_only_5f` | +6,7 [+0,0; +15,6] | +2,2 [+0,0; +6,7] | 65,6 [50,0; 77,8] | 67,8 |
| `ref_probe_std_5e` (tham khảo) | +20,0 [+8,9; +33,3] | +26,7 [+13,3; +40,0] | 85,6 [74,4; 94,4] | 85,6 |

Để so bậc độ lớn: LLM mạnh trên đúng 45 cặp này đạt +37,8 đến +44,4 ([5g](../5g_cham_mu_llm_manh/README.md); khác giao thức, xem "Hạn chế").

### Các nhóm khác (Net@med)

| Nhánh | `e5_post` (45) | `e7_pre` (13) | `e5_pre` (45) | 90 cặp sau mốc | cả 148 cặp |
|---|---:|---:|---:|---:|---:|
| `chars_shorter` | +2,2 [+0,0; +6,7] | +7,7 [+0,0; +23,1] | +2,2 [+0,0; +6,7] | +0,0 [+0,0; +0,0] | +3,4 [+0,7; +6,8] |
| `modernbert_5a` | −2,2 [−11,1; +4,4] | −7,7 [−30,8; +15,4] | +2,2 [+0,0; +6,7] | +0,0 [−5,6; +5,6] | −4,0 [−8,1; −0,7] |
| `probe_len_orth_5e` | +6,7 [+0,0; +15,6] | +7,7 [+0,0; +23,1] | +2,2 [+0,0; +6,7] | +13,3 [+6,7; +20,0] | +10,8 [+6,1; +16,2] |
| `ref_probe_std_5e` (tham khảo) | +15,6 [+6,7; +26,7] | +7,7 [+0,0; +23,1] | +6,7 [−2,2; +15,6] | +20,0 [+12,2; +27,8] | +12,2 [+6,8; +18,2] |

### Mô hình trừ mốc độ dài `chars_shorter`, trên cùng cặp (hiệu Net@med)

| Nhánh | `e7_post` | `e5_post` | 90 cặp sau mốc | Đọc |
|---|---:|---:|---:|---|
| `modernbert_5a` | −4,4 [−13,3; +4,4] | −4,4 [−13,3; +4,4] | +0,0 [−6,7; +6,7] | chưa phân biệt được |
| `probe_len_orth_5e` | +4,4 [−4,4; +13,3] | +4,4 [−4,4; +13,3] | +13,3 [+6,7; +20,0] | từng nhóm 45 cặp: chưa phân biệt được; gộp 90 cặp: hơn |
| `ref_probe_std_5e` (tham khảo) | +17,8 [+6,7; +31,1] | +13,3 [+2,2; +24,4] | +20,0 [+12,2; +28,9] | hơn |
| `lora_5f` | +0,0 [−6,7; +6,7] | −2,2 [−11,1; +4,4] | +2,2 [+0,0; +5,6] | chưa phân biệt được |
| `head_only_5f` | +4,4 [−4,4; +13,3] | −2,2 [−8,9; +4,4] | +0,0 [−5,6; +5,6] | chưa phân biệt được |

Về xếp hạng cặp thô, **không mô hình nào hơn luật độ dài** ở bất kỳ nhóm nào. Gần nhất là đầu dò trên `e7_post`: −3,3 [−13,4; +6,7].

### Trong cặp và giữa các hàm (`d`, tương quan, `d_z`)

Nguồn: [kiem_cong_thuc.md](../_so_sanh_chung/results/so_sanh_kiem_cong_thuc/kiem_cong_thuc.md), mục 2 (sinh bởi `check_pair_math.py`). `d_z` = cỡ hiệu ứng trong cặp; tương quan = điểm bản lỗi với điểm bản vá; d = d_z·√(2(1 − tương quan)).

| Nhánh trên `e7_post` | d | Tương quan | d_z | Net@med |
|---|---:|---:|---:|---:|
| LLM mạnh (`e7_post_code`) | +1,124 | 0,228 | +0,90 | +42,2 |
| `probe_std_5e` (tham khảo) | +0,372 | 0,912 | +0,89 | +20,0 |
| `probe_len_orth_5e` | +0,230 | 0,968 | +0,90 | +6,7 |
| `length_only_5e` (hồi quy trên độ dài) | +0,068 | 0,995 | +0,70 | +2,2 |
| `head_only_5f` | +0,066 | 0,955 | +0,20 | +6,7 |
| `lora_5f` | +0,055 | 0,989 | +0,37 | +2,2 |
| `modernbert_5a` | −0,049 | 0,934 | −0,13 | −2,2 |

Những điều đọc được:

1. **ModernBERT của 5a không có tín hiệu mức hàm trên cặp vá mới.** Net@med quanh 0 ở mọi nhóm, xếp hạng khử độ dài 50,0. Khớp với kết luận cũ của 5a: điểm dòng không dùng để phán hàm.
2. **Đầu dò khử độ dài xếp đúng hướng trong cặp nhưng gần như không đổi phán quyết.** Trên `e7_post`: xếp hạng 88,9, xếp hạng khử độ dài 91,1, nhưng Net@med chỉ +6,7 và khoảng tin cậy chạm 0. Cùng kiểu với kết quả trên PrimeVul (xếp hạng khử độ dài 78,8, Net +6,7).
3. **Trên bộ này, xếp hạng cao chưa chứng minh được gì.** Luật độ dài một mình xếp đúng 92,2% cặp `e7_post`, và một hồi quy chỉ trên độ dài cũng có d_z +0,70. Đầu dò khử độ dài có Spearman −0,323 với độ dài trên nhóm này.
4. **Cỡ hiệu ứng trong cặp của đầu dò ngang LLM mạnh; khác biệt nằm ở tương quan giữa hai bản.** d_z +0,89 đến +0,90 so với +0,90; tương quan 0,91 đến 0,97 so với 0,23. Đây là dữ kiện đo được. Còn "vì sao" (xem "Hạn chế") thì chưa tách được.
5. **Đầu dò thường (`probe_std`) cao hơn hẳn mốc độ dài về Net@med**, ở cả `e7_post` lẫn `e5_post`. Nhưng trên PrimeVul chính đầu dò này chỉ xếp đúng **50,8%** nhóm PatchRemoves (65 cặp mà bản vá ngắn hơn; [t1_report.md](results/b1_probe_qwen25_7b/t1_report.md), mục 1), tức bằng may rủi ở nơi bản vá không thêm mã. Ở `e7_post` chỉ 3/45 cặp có bản vá ngắn hơn, nên **không tách được** "đọc ra lỗi" với "nhận ra dấu vết mã được thêm vào".

Số của hai mô hình 5f ở đây trùng với mục 5 của [báo cáo LoRA](../5f_qwen7b_tang2_lora/results/gd3_2_lora_siamese_bf16/t2_report.md) và [báo cáo head_only](../5f_qwen7b_tang2_lora/results/gd3_2_head_only_mha_bf16/t2_report.md). Số của `probe_len_orth_5e` và `ref_probe_std_5e` trùng với mục 5 của [t1_report.md](results/b1_probe_qwen25_7b/t1_report.md); phần mới là khoảng tin cậy và mốc độ dài.

### Tách theo loại bản vá (bước B1b của lộ trình)

Bước B1b: chấm lại điểm đã lưu, tách theo "bản vá dài hơn bản lỗi" và "bản vá ngắn hơn bản lỗi" (đếm ký tự). Không chạy mô hình, 0 CU. Người dùng duyệt ngày 22/11/2026. Nguồn: [post148_report.md](results/b1_post148_report/post148_report.md), mục 4. Cách đọc đặt trước: ở nhóm bản vá ngắn hơn, khoảng tin cậy của xếp hạng cặp chứa 50% thì ghi "chưa phân biệt được với đoán mò".

Cả 148 cặp có 129 cặp bản vá dài hơn, 15 cặp ngắn hơn, 4 cặp bằng nhau (không vào nhóm nào).

| Nhánh (xếp hạng cặp, cả 148 cặp) | Bản vá dài hơn (129 cặp) | Bản vá ngắn hơn (15 cặp) | Đọc ở nhóm ngắn hơn |
|---|---:|---:|---|
| `chars_shorter` (mốc độ dài) | 100,0 | 0,0 | – |
| `ref_probe_std_5e` (tham khảo) | 81,8 [75,2; 88,4] | 26,7 [6,7; 53,3] | chưa phân biệt được với đoán mò |
| `probe_len_orth_5e` | 81,4 [74,4; 87,6] | 33,3 [13,3; 60,0] | chưa phân biệt được với đoán mò |
| `lora_5f` | 58,9 [50,4; 67,0] | 40,0 [20,0; 63,3] | chưa phân biệt được với đoán mò |
| `head_only_5f` | 55,0 [46,9; 63,6] | 53,3 [26,7; 80,0] | chưa phân biệt được với đoán mò |
| `modernbert_5a` | 50,4 [41,9; 59,3] | 46,7 [20,0; 73,3] | chưa phân biệt được với đoán mò |

Net@med của `ref_probe_std_5e` (trung vị của chính nhóm con): +14,7 [+8,5; +20,9] ở nhóm dài hơn, −6,7 [−26,7; +13,3] ở nhóm ngắn hơn. Của `probe_len_orth_5e`: +11,6 [+6,2; +17,8] và +6,7 [+0,0; +20,0].

Riêng 90 cặp sau mốc: 80 cặp bản vá dài hơn, 8 cặp ngắn hơn. `ref_probe_std_5e` xếp đúng 83,1 [74,4; 90,6] và 25,0 [0,0; 62,5]; `probe_len_orth_5e` 83,8 [75,0; 91,2] và 25,0 [0,0; 50,3]. Nhóm `e7_post` chỉ có 3 cặp ngắn hơn, không đọc được gì.

Đọc:

1. **Hai đầu dò Qwen chỉ xếp đúng ở nơi bản vá thêm mã.** Khoảng 82% ở nhóm dài hơn; 27% đến 33% ở nhóm ngắn hơn, ước lượng điểm nằm dưới 50%.
2. **Theo cách đọc đặt trước, ở nhóm ngắn hơn cả năm mô hình đều "chưa phân biệt được với đoán mò".** 15 cặp là quá ít để nói đầu dò *tệ hơn* đoán mò: khoảng tin cậy của `ref_probe_std_5e` là [6,7; 53,3], còn chứa 50.
3. **Số dương của `probe_std` trên cặp vá mới (Net@med +20,0 ở `e7_post`) đến từ nhóm bản vá dài hơn.** Ở đó nó đạt +26,8 [+14,6; +41,5] trên 41 cặp. Kết quả này khớp với hướng "đầu dò nhận ra mã được thêm vào" và với số 50,8% trên nhóm PatchRemoves của PrimeVul. Nó **chưa chứng minh** hướng đó: muốn chắc phải có thêm cặp bản vá không thêm mã (bước A2).
4. Ba mô hình còn lại (ModernBERT, hai mô hình 5f) quanh 50% ở cả hai nhóm, trừ `lora_5f` ở nhóm dài hơn (58,9, khoảng tin cậy vừa chạm 50,4).

## Kết luận

- **Tách theo loại bản vá (B1b):** hai đầu dò Qwen xếp đúng khoảng 82% cặp có bản vá dài hơn và 27% đến 33% cặp có bản vá ngắn hơn (15 cặp, khoảng tin cậy chứa 50). Chưa có bằng chứng nào cho thấy chúng phân biệt được bản lỗi khi bản vá không thêm mã.
- **Câu hỏi chính:** trên 45 cặp vá mới ngoài nhân Linux, hai mô hình được chỉ định trước đều thấp: ModernBERT −2,2, đầu dò khử độ dài +6,7 (Net@med). Cùng hai mô hình 5f (+2,2 và +6,7), cả bốn mô hình của dự án nằm trong khoảng −2 đến +7, so với +37,8 đến +44,4 của LLM mạnh. Theo bảng quyết định: **H1 vẫn là giả thuyết, có thêm bằng chứng; bốn con số này là mốc cho bước C.**
- **Điều chưa đặt trước nhưng phải nói:** đầu dò thường `probe_std` đạt +20,0 (ngưỡng trung vị) và +26,7 (ngưỡng 0) trên `e7_post`, hơn mốc độ dài với khoảng tin cậy không chứa 0. Đây **chưa** phải kết quả dương: một lượt, 45 cặp, không phải nhánh đặt trước, và đầu dò này bằng may rủi trên nhóm PatchRemoves của PrimeVul.
- **Về thước đo:** trên 148 cặp, xếp hạng cặp thô không dùng được (độ dài một mình đạt khoảng 90%); Net@med thì độ dài không kéo lên được.

## Việc B1 gợi ra (người dùng đã duyệt ngày 22/11/2026)

Ba việc dưới đây do tác tử đề xuất sau B1, người dùng duyệt ("rẻ thì thử hết đi"). Cả ba đã có trong lộ trình của [DINH_HUONG.md](../../../../docs/DINH_HUONG.md), mục 5.

| Bước | Việc | Ghi ở đâu |
|---|---|---|
| B1b | Tách điểm B1 theo loại bản vá. **Xong.** | mục "Tách theo loại bản vá" ở trên |
| B3 | Khử phần "đây là hàm nào" trên đặc trưng đã lưu của B1 (`colab/work/tmp_emb/b1_qwen25_7b_feats.npz` và `..._extra.npz`, không commit). Không rút lại đặc trưng nên không cần GPU; việc khớp chạy trên máy CPU của Colab, tốn rất ít CU chứ không phải 0. Nhánh đầu dò được mở lại cho đúng một phép thử này. **Người dùng cho dừng ngày 22/11/2026, chưa chạy.** | [5i](../5i_khu_thanh_phan_ham/README.md) |
| A2 | Thu thêm cặp sau mốc mà bản vá không thêm mã (148 cặp hiện có chỉ 15 cặp bản vá ngắn hơn). **Người dùng cho dừng ngày 22/11/2026 khi đang thu; file thu dở chưa được kiểm.** | lộ trình, bước A2 |

## Hạn chế và điều chưa kiểm

- **Mẫu nhỏ.** Mỗi nhóm 45 cặp (`e7_pre` chỉ 13). Khoảng tin cậy của Net@med rộng 7–16 điểm. Hiệu nhỏ giữa hai mô hình sẽ không phân biệt được.
- **Một lượt, một hạt giống** cho mỗi mô hình. Không đủ cho một kết luận dương.
- **"Trước / sau mốc" tính theo mốc 06/2026 của giám khảo ở 5g**, không phải theo từng mô hình ở đây. Theo trường `commit_date` của file cặp: hai nhóm "sau mốc" vá từ 08/2026 đến 11/2026, hai nhóm "trước mốc" vá từ 11/2024 đến 04/2025. Mốc kiến thức của ModernBERT và Qwen2.5-Coder-7B **chưa được ghi trong repo**, nên với hai mô hình này chưa nói được nhóm "trước mốc" có nằm trong dữ liệu tiền huấn luyện hay không. Chỉ nhóm "sau mốc" mới dùng để nói về "đọc ra".
- **Đầu dò là bản khớp lại**, không phải đúng bộ trọng số của lượt 5e. Phép kiểm ở trên cho thấy nó cho đúng cùng điểm trên 1128 hàm PrimeVul (lệch 0,0).
- **Không tách được "đọc ra lỗi" với "dấu vết mã được thêm vào".** Bản vá dài hơn ở 41/45 cặp `e7_post`. Mọi số dương của đầu dò ở đây có thể đến từ việc nhận ra mã kiểm tra mới thêm. Câu "d_z của đầu dò ngang LLM mạnh" là số đo; nó **không** có nghĩa đầu dò đọc được cùng thứ LLM mạnh đọc.
- **`ref_probe_std_5e` và các phương pháp khác của lượt đầu dò không được đặt trước.** Lượt này in 9 phương pháp; nhìn nhiều dòng rồi chọn dòng cao nhất là chọn trên bộ đo. Số của chúng chỉ để tham khảo.
- **Khoá ghép của phép kiểm ModernBERT đã đổi sau khi thấy phép kiểm trượt** (từ `idx` sang nội dung hàm; ngưỡng giữ nguyên). Xem mục "Hai phép kiểm".
- **d, tương quan, d_z trên 45 cặp chưa có khoảng tin cậy** trong `kiem_cong_thuc.md`.
- **Net@med của mô hình có nhiều cặp hoà điểm** (LoRA: 15,6% ở `e7_post`) bị kéo về 0. Đó là tính chất của mô hình, không sửa ở đây.
- **So với LLM mạnh là khác giao thức:** số +37,8 đến +44,4 là Net ở ngưỡng của chính giám khảo, chấm bằng câu trả lời; ở đây là Net@med trên điểm liên tục. Chỉ so được bậc độ lớn.
- **Chưa đo OpenVul-4B (5c)** trên bộ này; đó là một đề xuất riêng trong lộ trình, chưa được duyệt.

## Các lần chạy

| Run | Là gì | Trạng thái |
|---|---|---|
| `b1_post148_report` | bảng tổng: mốc độ dài + mọi mô hình, sinh bởi `score_post148.py` | xong (4 nhánh + 1 nhánh tham khảo) |
| `b1_modernbert_pv1` | ModernBERT trên 148 cặp + chấm lại 564 cặp PrimeVul | xong, 22/11/2026 |
| `b1_probe_qwen25_7b` | đầu dò khớp lại + 148 cặp; 9 phương pháp, mỗi phương pháp một thư mục trong `scores/` | xong, 22/11/2026 |

Kết quả chạy thử (`b1_smoke`) về `colab/work/smoke/smoke_b1/`, không nằm trong `results/`.

## Đọc thêm

- Cách chạy lại: [PIPELINE.md](PIPELINE.md).
- Bộ 148 cặp được dựng thế nào: [5g](../5g_cham_mu_llm_manh/README.md).
- Giả thuyết H1 và lộ trình: [docs/DINH_HUONG.md](../../../../docs/DINH_HUONG.md).
