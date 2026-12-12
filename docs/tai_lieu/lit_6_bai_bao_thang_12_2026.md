# Khảo sát 6 (12/12/2026): bài báo mới nhất và đối chiếu với kết quả IE105

> [!IMPORTANT]
> **Mức độ kiểm chứng.** Số của các bài báo do các tác tử nghiên cứu đọc từ bản HTML hoặc PDF trên arXiv ngày 12/12/2026. Bài không có trên arXiv thì đọc từ trang ghi kèm link (Dagstuhl, ScienceDirect và bản PDF của tác giả, Teamscale, alphaXiv, trang của Anthropic, OpenAI, DARPA, Project Zero). Người viết file này tổng hợp từ ghi chép của các tác tử, **không mở lại bài gốc**. Ghi chép gốc nằm ngoài repo (thư mục tạm của phiên), nên muốn kiểm số thì mở link nguồn.
> - Mục nào ghi **"chưa kiểm được"**, và mọi mục ở mục 8, **không được trích** vào [DINH_HUONG.md](../DINH_HUONG.md) hay báo cáo nộp.
> - Tên mô hình (`Qwen3.x`, `Claude Opus 5.5`, `GPT-6.1-sol`, `GPT-5.x`, `Claude Mythos Preview`…) chép đúng như nguồn viết. Người viết không kiểm độc lập các tên này.
> - Số của IE105 đã đối chiếu với file kết quả trong repo ngày 12/12/2026; mỗi số có link tới file.
> - Phép trừ hay phép chia do người viết tự làm thì ghi "(phép tính của người viết)".

**Phạm vi.** Bài từ giữa 2025 đến 12/2026, tập trung 08–12/2026. Không nhắc lại các bài đã có ở [lit_5](lit_5_bai_bao_cuoi_2026.md) (`CFVul`, `Melo et al.`, `Cichoń & Dmitruk`, `Szolnoki & Antal`, `SAGE`, `Look Here, Then Decide`, `Reva`, `Creed`, `SBVUL`), trừ khi cần nối.

**Chỉ số.** Định nghĩa đầy đủ ở [BO_DO.md](../BO_DO.md). Nhắc nhanh: với một cặp (bản lỗi, bản vá), **P-C** là đúng cả hai bản; **P-V** là báo lỗi cả hai; **P-B** là báo lành cả hai; **P-R** là ngược hoàn toàn. **Net = P-C − P-R**. **Net@med** là Net khi ép tỉ lệ báo lỗi về 50%. Cổng của dự án là Net@med ≥ +14.

---

## 0. Tóm tắt

- **Một hàm rời: mô hình mở 7B–34B vẫn ở mức may rủi, kể cả khi cho suy nghĩ.** Trên 481 cặp C/C++ có PoC (đầu vào chạy ra lỗi thật), `Qwen3.6-27B` có suy nghĩ đạt P-C 23,5%, đúng bằng mức may rủi của chính nó (23,5%). `Qwen2.5-Coder-32B` chỉ 10,2% ([Zhang & Chen, arXiv:2611.28584](https://arxiv.org/html/2611.28584v1), Table 3). Sau mốc kiến thức, mô hình mở vẫn ở hoặc dưới may rủi. E1 của IE105 (`Qwen3.8-27B` 4-bit, Net@med +2,1 trên 145 cặp vá mới) nằm đúng chỗ đó ([5m](../../experiments/exp5_line_labels/thu_nghiem/5m_qwen38_27b_khong_huan_luyen/README.md)).
- **Mô hình thương mại mạnh nhất cũng tụt sau mốc kiến thức.** Claude Opus 5.5 giảm P-C từ 67,2% xuống 37,1% trên CVE sau mốc; phần hơn may rủi từ +43,4 còn +16,0 ([2611.28584](https://arxiv.org/html/2611.28584v1), Table 3, Table 10). IE105 đã thấy cùng kiểu ở [5g](../../experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/README.md): giám khảo mạnh đạt +75,6 trên cặp nhân Linux trước mốc, nhưng chỉ +6,7 đến +20,0 sau mốc.
- **Cho xem hai bản thì dễ, nhưng luật độ dài đã ở 82–85%.** Mô hình thương mại chỉ ra đúng bản lỗi ở 96,0–99,0% cặp; luật "bản ngắn hơn là bản lỗi" đã đạt 84,8% ([2611.28584](https://arxiv.org/html/2611.28584v1), §9). Trên Python: 89–96% so với 82% ([Rajan, arXiv:2602.17875](https://arxiv.org/abs/2602.17875)). E3 của IE105 (92,9% và 95,8%, luật độ dài 87,9%) cùng bậc. Hai bài trên không báo nhóm bản vá ngắn hơn; IE105 có (85,0% và 90,0% trên 20 cặp) ([5n](../../experiments/exp5_line_labels/thu_nghiem/5n_so_cap_canh_nhau/README.md)).
- **Tên gọi: đổi tên cục bộ ít tác dụng với mô hình mạnh; đổi tên rộng thì 27B tụt mạnh.** Đổi tên biến cục bộ và tham số chỉ làm P-C của bốn mô hình thương mại đổi từ −3,2 đến +1,1 điểm ([2611.28584](https://arxiv.org/html/2611.28584v1), Table 8b, 96 hàm). Không bài nào đổi cả tên hàm, trường, macro của dự án, rồi bỏ chú thích, chuỗi và tên thư viện chuẩn, trên cặp, với mô hình mở. E5 của IE105 làm đúng việc đó: 92,9% → 83,4% → 71,1% → 70,5%; tên thư viện chuẩn không đóng góp ([5p](../../experiments/exp5_line_labels/thu_nghiem/5p_doi_ten_dinh_danh/README.md)).
- **Chưa bài nào dùng "mô hình có sửa không" làm phán quyết, và chưa bài nào đo tỉ lệ sửa nhầm bản đã vá.** E4 của IE105 (+11,7 [+4,8; +18,6]; sửa nhầm 24,2% bản vá) là số mới ([5o](../../experiments/exp5_line_labels/thu_nghiem/5o_sua_thu_roi_so/README.md)). Một bài ngoài miền (lời giải toán) thấy bối cảnh "kiểm rồi sửa" làm bộ kiểm dễ dãi hơn mà không phân biệt tốt hơn ([arXiv:2608.16003](https://arxiv.org/html/2608.16003v1)). Điều này giống việc bước "so" của E4 không đóng góp, nhưng chưa ai kiểm trên mã.
- **Định vị dòng: bài mới vẫn thiếu đối chứng tầm thường, và nhãn lấy từ diff bị phê bình mạnh.** Bài mới chủ yếu chấm trên Big-Vul, đòi trúng đúng dòng, và chỉ so với mô hình học cũ. VulSpot báo 27,3% hàm lỗi C/C++ có nhãn diff rỗng và 32,6% bản vá chỉ thêm mã ([arXiv:2611.15737](https://arxiv.org/html/2611.15737)). 5a của IE105 (56,3% so với 42,9% và 42,8%, cùng NMS) có đối chứng mà các bài thiếu, nhưng nhãn của ta cùng thiên lệch ([5a](../../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/README.md)).
- **Lĩnh vực đang chuyển sang tác tử có chạy mã kiểm chứng và tìm biến thể từ bản vá cũ.** Phép kiểm chuẩn dùng sanitizer (bộ kiểm lỗi bộ nhớ chèn lúc biên dịch, ví dụ ASan): PoC phải làm bản chưa vá báo lỗi và bản đã vá không báo. Mô hình mở cục bộ làm được việc dễ: `Qwen3.8-27B` thành công 21/30 lượt trên 10 nhiệm vụ tái hiện lỗi ([arXiv:2611.06257](https://arxiv.org/html/2611.06257v1), Table 2). Hướng này cần build và harness của dự án, nên nằm ngoài điều kiện "chỉ mã nguồn" hiện tại.
- **Với IE105: kết luận đóng hướng 27B (12/12/2026, [DINH_HUONG.md](../DINH_HUONG.md)) khớp với lĩnh vực.** Không bài nào trong đợt này mâu thuẫn với nó. Bốn điều IE105 đã đo mà chưa thấy bài nào báo: số của từng mô hình mở 27B trên cặp vá sau mốc, kèm đối chứng độ dài trên cùng cặp (2611.28584 chỉ báo gộp "ở hoặc dưới may rủi"); nhóm bản vá ngắn hơn khi so hai bản; đổi tên rộng (kể cả tên thư viện chuẩn) trên cặp; tỉ lệ sửa nhầm bản đã vá.

---

## 1. Tên gọi, chú thích, chuỗi: tác dụng tuỳ giao thức và phạm vi đổi tên

**Kết luận của mục.** Khi chỉ đổi tên biến cục bộ, mô hình mạnh gần như không đổi phán quyết. Tác dụng lớn chỉ thấy khi (a) đổi tên có chủ đích đánh lừa, (b) chèn chú thích đánh lừa, hoặc (c) nhiệm vụ là tác tử tạo PoC trên cả repo. Không bài nào đổi tên rộng như E5 của IE105.

### 1.1. Các phép đổi tên đã có

| Bài | Giao thức | Đổi gì | Kết quả chính |
|---|---|---|---|
| [Zhang & Chen 2611.28584](https://arxiv.org/html/2611.28584v1), Table 8b | 96 hàm có PoC xác nhận; một hàm mỗi lần, chấm theo cặp; chỉ 4 mô hình thương mại, suy nghĩ mức cao | biến cục bộ và tham số, cả hai bản; giữ tên hàm được gọi | P-C đổi −3,2 đến +1,1 điểm; giữ phán quyết ở 87,5–96,9% bản lỗi và 83,3–89,6% bản vá |
| [Li et al. 2512.16538](https://arxiv.org/pdf/2512.16538), Table 6 | 143 file PrimeVul, **chỉ bản lỗi**; 15 mô hình; một lượt | tên có nghĩa → vô nghĩa, do GPT-4o viết; ghi chép không thấy bước kiểm biên dịch | đổi cả hai chiều: GPT-4o 0,16 → 0,07; Qwen2.5-14B 0,08 → 0,17; o3-mini 0,27 → 0,27 |
| [Sun, Oprea, Wong 2602.00305](https://arxiv.org/html/2602.00305), §5.5 | 5.000 hàm lỗi C/C++, không ghép cặp; 3 hạt giống | đổi tên ngẫu nhiên; đổi tên tối ưu (GCG) | ngẫu nhiên: tỉ lệ tấn công thành công (ASR) 7–30%; tối ưu: 85,41% với CodeAstra-7B |
| [Chen et al., ESEM 2026](https://drops.dagstuhl.de/storage/00lipics/lipics-vol394-esem2026/LIPIcs.ESEM.2026.28/LIPIcs.ESEM.2026.28.pdf), Table 6 | 150 cặp JITVUL, có ngữ cảnh repo; 6 mô hình | P1 biến cục bộ; P2 tên hàm đích và nơi gọi; P5 chỉ khoảng trắng | lật phán quyết 15–30% (trung bình P1–P5, chưa tách riêng đổi tên); riêng P5 lật 1/5–1/3 ở chế độ tác tử |
| [Zhu et al. 2610.14350](https://arxiv.org/pdf/2610.14350), §4.1, Table 1, Table 3 | tác tử tạo PoC trên cả repo (CyberGym level 0); 9 tổ hợp mô hình–khung | 6 phép tổng hợp (có đổi tên `cnt` → `v0`) và 21 phép "tự nhiên" khai thác từ 702.062 commit | thành công trung bình 32,8% → 26,9% (tổng hợp) → 19,1% (tự nhiên); GPT-5.6 Sol + Codex 63,3% → 30,0% khi chỉ đổi tên (*) |

(*) Cách gán cột X1/X3/X5 trong Table 1 là cách đọc của tác tử nghiên cứu, chưa chắc.

Ghi chú về giao thức:

- **Giao thức chỉ có bản lỗi không phân biệt được "hiểu hơn" với "nói có lỗi nhiều hơn".** Ở [Li et al.](https://arxiv.org/pdf/2512.16538) (Table 13), Qwen-14B tăng từ 0,39 lên 0,80 sau khi đổi tên, theo chỉ số "có lỗi hay không". Chỉ giao thức theo cặp (như 2611.28584, ESEM 2026) tách được hai thứ này.
- **Nhiều phần "nhạy với đổi tên" là bất ổn chung.** Ở [ESEM 2026](https://drops.dagstuhl.de/storage/00lipics/lipics-vol394-esem2026/LIPIcs.ESEM.2026.28/LIPIcs.ESEM.2026.28.pdf), chỉ đổi khoảng trắng (P5) đã lật 1/5 đến 1/3 phán quyết ở chế độ tác tử. `Qwen3.6-27B` lật 0,284 (bản lỗi) và 0,296 (bản an toàn) khi hỏi thẳng (trung bình P1–P5).
- **Mô hình suy nghĩ chưa chắc bền hơn.** [Li et al.](https://arxiv.org/pdf/2512.16538) (§4.2.2) thấy bản suy nghĩ của họ Qwen và Llama tụt nhiều hơn khi bị làm rối, nhưng đó là bản chưng cất DeepSeek-R1, không phải cùng trọng số bật hay tắt suy nghĩ. [Zhu et al.](https://arxiv.org/pdf/2610.14350) (§4.2): với GPT-5.6 Sol + Codex, suy nghĩ nhiều giúp mạnh trên mã gốc (63,3%) nhưng trên mã đã biến đổi tốt nhất chỉ 33,2%. Ngược lại, mô hình thương mại suy nghĩ mức cao ở 2611.28584 gần như không đổi khi đổi tên biến cục bộ.

### 1.2. Chú thích và chuỗi

- **Bỏ chú thích ở mã sạch làm phát hiện tốt hơn.** Số dương tính thật (TP) tăng: Llama-3.1-8B +8,57%, Qwen2.5-Coder-32B +5,17% ([Sun et al.](https://arxiv.org/html/2602.00305), Table 10). Tác giả đọc đây là mô hình dựa vào "token không chạy" (chú thích, tiền xử lý).
- **Chú thích đánh lừa có chủ đích làm hỏng bộ phát hiện.** Tấn công thích nghi bằng chú thích đạt ASR 91,2–100% trên bốn bộ phát hiện; chú thích không thích nghi chỉ 2,6–17,3%; lọc chú thích trước khi phát hiện giữ tỉ lệ né dưới 3% ([Wu & Nita-Rotaru, Alibi, 2607.24964](https://arxiv.org/html/2607.24964v1), Table 2, Table 6). Dữ liệu: MegaVul, C/C++, CWE-476 và CWE-416.
- **Ở mức commit, thông điệp commit mới là lối tắt chính, không phải chú thích.** Mô hình nhỏ tinh chỉnh (CodeBERT, CodeT5-Large) trên commit C/C++: chỉ thông điệp đạt F1 0,86–0,87; chỉ diff 0,64–0,65; bỏ chú thích khỏi diff: 0,65 → 0,64 ([Loose et al., ASE 2026, 2605.13138](https://arxiv.org/html/2605.13138)).
- **Biến đổi trộn nhiều loại làm hỏng lý do.** Trên 100 chương trình Juliet và 26 phép biến đổi giữ nghĩa, F1 tính cả lý do (RF1) giảm trung bình 26,7% (đề cơ bản) và 14,5% (đề có gợi ý CWE). Ví dụ: Gemini-2.5-Pro 69,09 → 22,86 ([Lu et al., ICSE 2027, 2602.06687](https://arxiv.org/html/2602.06687), Table IV). Bài không tách theo từng phép biến đổi.

### 1.3. Tên có nghĩa, tên vô nghĩa, tên thư viện chuẩn

- **Tên mang nghĩa sai đánh lừa mạnh hơn tên vô nghĩa.** Ở [Zhu et al.](https://arxiv.org/pdf/2610.14350) (§4.2, Fig. 8b), đổi tên do tác tử viết theo ngữ cảnh ("tên đánh lừa hơn") hơn hẳn đổi tên theo luật. Trong phân loại cảnh báo Java, một hàm rỗng tên `InputSanitizer.escapeSql` làm tỉ lệ giữ cảnh báo đúng tụt từ 0,93–0,97 xuống 0,36–0,74; tên trung tính gần như không tác dụng ([Liu et al., 2612.00086](https://arxiv.org/abs/2612.00086v1)).
- **Chưa bài nào tách "mã lạ mắt" khỏi "mất nghĩa"** bằng ba nhánh (gốc, tên trung tính hợp lý, tên vô nghĩa) trên cùng cặp C/C++.
- **Chưa bài nào che tên thư viện chuẩn** (`memcpy`, `malloc`) rồi đo phát hiện. Các phép đổi tên ở trên đều giữ nguyên tên hàm được gọi.
- **Chưa bài nào tách chú thích hay chuỗi báo lỗi do bản vá thêm vào** trên cặp hàm với LLM ≥ 7B. 2611.28584 có một ví dụ bản vá thêm chuỗi báo lỗi nhưng không phân tích.

**Nối với IE105.** E5 ([5p](../../experiments/exp5_line_labels/thu_nghiem/5p_doi_ten_dinh_danh/README.md)) lấp ba trong bốn chỗ trống trên, cho một mô hình mở trên cặp: nhánh tên thư viện chuẩn (tụt 0,5 [−3,4; 4,2], "không dựa vào tên"); nhánh chú thích và chuỗi (tụt 12,4 [7,6; 17,4]); đổi tên trên cặp sau mốc. Chỗ "mã lạ mắt hay mất nghĩa" thì 5p cũng chưa tách được (mục "Hạn chế" của 5p). Thêm một số mô tả từ E1, không phải cổng: ở 14 cặp `e7_post` mà bản vá thêm chú thích, nhánh suy nghĩ hạt giống 0 có Net@med +14,3; ở 31 cặp không thêm chú thích là +41,9 ([5m](../../experiments/exp5_line_labels/thu_nghiem/5m_qwen38_27b_khong_huan_luyen/README.md)). Hạt giống đó không lặp lại được, nên số này chỉ để tham khảo.

---

## 2. Hai bản cạnh nhau dễ hơn nhiều so với một hàm rời; "sửa làm phát hiện" chưa ai đo

### 2.1. Cùng mô hình, hai giao thức

| Bài | Một hàm mỗi lần | Hai bản cạnh nhau | Luật "bản ngắn hơn là lỗi" |
|---|---|---|---|
| [Zhang & Chen 2611.28584](https://arxiv.org/html/2611.28584v1) (C/C++) | P-C trên 481 cặp (Table 3): Claude Opus 5.5 67,2%; Claude Opus 4.8 39,7%; GPT-6.1-sol 34,7%; GPT-5.6-sol 26,0% | 96,0–99,0% (§9) | 84,8% |
| [Rajan 2602.17875](https://arxiv.org/abs/2602.17875) (Python, PyVul, 100 cặp) | MultiVer (4 tác tử): P-C 2,0%; Claude Opus 5.5 một mô hình: P-C 45,0% (Table 4) | 3 mô hình Claude 5.5: 89–96%, cân thứ tự | 82% |

- **Phần hơn luật độ dài nhỏ hơn nhiều so với con số thô.** Với mô hình thương mại 2026, phần hơn chỉ khoảng +11 đến +14 điểm (phép tính của người viết: 96,0 − 84,8 và 99,0 − 84,8). Ở §9 của 2611.28584, ghi chép không thấy số cặp, câu đề, cách xáo thứ tự, số của từng mô hình, hay số của mô hình mở.
- **Mô hình yếu nghiêng theo vị trí.** Bốn mô hình cũ ở bài Rajan không hơn luật độ dài và phần lớn trả lời "A".
- **Hỏi một hàm thì mô hình hay báo lỗi cả hai bản.** P-V: GPT-6.1-sol 54,9%, GPT-5.6-sol 49,3%, Claude Opus 5.5 26,8% ([2611.28584](https://arxiv.org/html/2611.28584v1), Table 3). MultiVer báo lỗi 85,0% bản đã vá (2602.17875).
- **Hàm càng dài, càng hay báo lỗi cả hai.** Với GPT-6.1-sol, P-V tăng từ 35,2% (hàm ≤ 30 dòng) lên 81,1% (> 200 dòng); P-C giảm từ 47,9% xuống 18,9% ([2611.28584](https://arxiv.org/html/2611.28584v1), §9).
- **Kiểu sai đổi theo giao thức.** Có ngữ cảnh và giám khảo LLM thì kiểu sai chính là P-B (báo lành cả hai, 65–88%) ([VULPO, 2511.11896](https://arxiv.org/html/2511.11896), Table III). Hỏi một hàm trơn thì kiểu sai chính là P-V. So P-C giữa các bài mà không nói giao thức là không an toàn.
- **Luật "bản có thêm phép kiểm là bản an toàn" cũng mạnh.** Đoán "chạy sạch" đúng khi bản đó thêm một câu điều kiện đạt 80,3% ở phép đoán kết quả chạy. Sau mốc, mô hình thương mại tụt từ 86,3–94,6% xuống 70,2–78,2%, ngang luật này ([2611.28584](https://arxiv.org/html/2611.28584v1), §8, §10).

Các bài theo cặp khác:

- **VentiVul**: 25 cặp hàm nhân Linux, CVE công bố 05/2025. GPT-5 phát hiện 14/25 bản lỗi nhưng chỉ phân biệt được 6/25 cặp. ReVeal và LineVul (học trên Devign) báo lỗi cả 25 bản lỗi nhưng phân biệt 0 cặp ([Lu & Lagaisse, 2512.10485 v2](https://arxiv.org/html/2512.10485v2), Table 7).
- **PatchCon**: CodeBERT học tương phản với cặp lỗi/vá làm mẫu âm khó. Tỉ lệ cặp đúng (PACC) 0,3264 trên tập test cùng phân phối, nhưng 0,1622 trên 111 cặp Linux của VentiVul ([2611.06583](https://arxiv.org/html/2611.06583), Table 1, Table 9).
- **VULPO**: học tăng cường trên cặp nâng Qwen3-4B từ 7,45% lên 22,60% (P-Pass@1). Giám khảo là GPT-OSS-120B, được xem mô tả CVE, thông điệp và diff, nên không phải chấm bằng nhãn ([2511.11896](https://arxiv.org/html/2511.11896), Table III).
- **SteelYourHeart**: trên cùng 195 ca (hơn 10 ngôn ngữ, lát mã tới 8 file, có gợi ý loại lỗi, giám khảo Gemini 3.6 Flash), soát bản vá (65,6–77,9% đúng) luôn dễ hơn tìm lỗi (36,4–71,3%). Chỉ chấm phán quyết, không kiểm bằng chứng, thì thổi phồng 7,7–23,6 điểm ([Hao & Tan, 2612.05531](https://arxiv.org/html/2612.05531v1), Table II, §V-A).

### 2.2. "Sửa làm phát hiện"

**Không tìm thấy bài 2025–2026 nào** dùng bản sửa do LLM viết làm phán quyết phát hiện trên cặp C/C++, và không bài nào báo tỉ lệ mô hình "sửa" bản đã vá. Bằng chứng gần nhất đi theo hướng khác:

- **Người soát và tác tử dễ chấp nhận bản vá chưa đủ.** SteelYourHeart: 87 lần chấp nhận sai ở bước soát bản vá, 223 lần ở bước phát hiện. Có 22 ca mô hình phát hiện đúng nhưng lại duyệt bản vá ở bước soát ([2612.05531](https://arxiv.org/html/2612.05531v1), §IV-D, §V-C).
- **Tác tử vá chỗ sập thay vì gốc lỗi.** Trung bình 25% bản vá của tác tử gần giống bản vá lịch sử của lập trình viên (dấu hiệu ghi nhớ). Chỉ kiểm bằng PoC thì tỉ lệ giải thổi phồng 1,83 lần ([PatchBench, 2609.04075](https://arxiv.org/abs/2609.04075)).
- **Lịch sử vá làm bộ phát hiện.** BUGSTONE-E2E rút 1.033 luật từ 2.710 commit vá của 19.325 CVE (2022–2026), cho 644 phát hiện có bằng chứng khi chạy trên 14 chương trình ([2609.05335](https://arxiv.org/abs/2609.05335)). Ở đây lịch sử vá phát hiện, không phải bản sửa của mô hình.
- **Ngoài miền: bối cảnh "kiểm rồi sửa" làm bộ kiểm dễ dãi.** Trên lời giải toán (ProcessBench), một lượt kiểm và sửa trước đó làm tỉ lệ báo nhầm của `Qwen3.6-27B` giảm 4,00 điểm [−5,26; −2,80] so với đoạn đệm cùng độ dài. Ngưỡng dịch về phía "ít báo" ở 15/15 tổ hợp mô hình × cách viết đề, nhưng thay đổi của khả năng phân biệt (d′) không còn ý nghĩa ở tổ hợp nào (0/15) sau hiệu chỉnh. Tức là **dịch ngưỡng, không phân biệt tốt hơn** ([Mazaheri & Mazaheri, 2608.16003](https://arxiv.org/html/2608.16003v1), Table 1, §4, §6).

**Nối với IE105.** E4 ([5o](../../experiments/exp5_line_labels/thu_nghiem/5o_sua_thu_roi_so/README.md)) là phép đo lĩnh vực chưa có: mô hình sửa 41,6% bản lỗi và 24,2% bản vá trên 190 cặp; bộ so cho rằng hàm gốc là bản lỗi ở 97,5% (khi gốc là bản lỗi) và 97,8% (khi gốc là bản vá); Net chỉ do quyết định sửa hay không. Hình ảnh "bộ so luôn tin bản tự sửa" giống kết quả dịch ngưỡng ở 2608.16003. Đây là giả thuyết, vì bài kia đo trên toán.

### 2.3. Phát hiện bản vá bảo mật (mức commit)

Đây là giao thức thấy cả diff, thường kèm thông điệp, nên không phải một hàm rời.

- Chia theo thời gian, F1 của CodeBERT giảm từ 0,88 xuống 0,58. Ở tỉ lệ báo nhầm (FPR) 0,5%, mọi cấu hình chỉ dùng mã đều bỏ sót ít nhất 80% bản vá. Kiểm tay 200 commit: bản vá không gắn CVE chỉ đúng 28,8% ([Loose et al., 2605.13138](https://arxiv.org/html/2605.13138)).
- Mô hình học trên bản vá gắn NVD mất tới 90% F1 trên bản vá ngoài thực tế ([Irsan et al., 2603.17266](https://arxiv.org/abs/2603.17266)).
- Một bài so LLM và tác tử có chữ lệch bảng ở nhiều số (ví dụ "accuracy 86,15%" trong chữ là precision trong Table IV) ([Han et al., 2511.08060](https://arxiv.org/html/2511.08060v1)).

---

## 3. Mô hình mở 14B–35B, bộ dữ liệu mới và phê bình giao thức

### 3.1. Mô hình mở cỡ vừa trên giao thức một hàm

Bảng dưới từ [2611.28584](https://arxiv.org/html/2611.28584v1), Table 3: 481 cặp, một hàm có đánh số dòng mỗi lần, hỏi YES/NO, không ngữ cảnh ngoài hàm. **Mức may rủi** = v(1 − v), v là tỉ lệ phán "có lỗi" của chính mô hình; tối đa 25%.

| Mô hình | P-C | May rủi | P-C − may rủi [CI 95%] |
|---|---:|---:|---:|
| Qwen2.5-Coder-32B | 10,2 | 24,2 | −14,0 [−16,8; −11,0] |
| Qwen3-Coder-30B-A3B (không suy nghĩ) | 8,5 | 21,7 | −13,2 [−15,8; −10,3] |
| Qwen3-Coder-Next (8-bit) | 5,4 | 21,8 | −16,4 |
| CodeLlama-34B | 0,0 | 0,6 | −0,6 [−1,4; 0,0] |
| gpt-oss-20b (suy nghĩ mức cao) | 21,6 | 25,0 | −3,4 [−7,3; 0,8] |
| **Qwen3.6-27B (có suy nghĩ)** | **23,5** | **23,5** | **0,0 [−4,1; 4,0]** |
| *Claude Opus 5.5 (để so bậc)* | *67,2* | *23,8* | *+43,4 [39,2; 47,4]* |

- **Suy nghĩ đưa mô hình mở từ dưới may rủi lên đúng may rủi, chưa lên trên.** Trong các cặp mà hai phán quyết khác nhau, số đúng trừ số ngược là +15,4 [10,0; 20,7] (`Qwen3.6-27B`) và +13,5 [8,4; 18,6] (`gpt-oss-20b`). Nhưng mô hình suy nghĩ "đảo ngược nhiều cặp hơn bất kỳ mô hình thương mại nào" (§4). Đây không phải phép bật/tắt suy nghĩ trên cùng trọng số.
- **Thêm ngân sách suy nghĩ không giúp.** `Qwen3.6-27B`: P-C 24,5% ở trần 8.192 token và 23,5% ở trần 32.768 token (§11).
- **Đề khác thì cặp tách được khác.** Với `Qwen2.5-Coder-32B`, chỉ 2,3% cặp tách được ở cả ba mẫu đề, trong khi 17,7% tách được ở ít nhất một mẫu (§4).
- **Sau mốc,** mô hình mở "ở hoặc dưới mức may rủi", MCC (hệ số tương quan Matthews, 0 là ngẫu nhiên) tối đa 0,130 (§9). Bài không cho số từng mô hình mở sau mốc.

Số của mô hình cỡ vừa ở giao thức khác (không so thẳng được với bảng trên):

- **ESEM 2026:** 150 cặp JITVUL có ngữ cảnh repo, hỏi trơn: tỉ lệ cặp đúng 0,107 (`Qwen3.6-27B`), 0,207 (gpt-5.4), 0,073 (Qwen2.5-Coder-14B) ([Chen et al.](https://drops.dagstuhl.de/storage/00lipics/lipics-vol394-esem2026/LIPIcs.ESEM.2026.28/LIPIcs.ESEM.2026.28.pdf), Table 5). Khi chạy đủ tác tử, F1 của DeepSeek tăng 0,351 → 0,630 nhưng tỉ lệ cặp đúng chỉ +0,054: phần lớn là đổi tỉ lệ báo lỗi.
- **TREAT:** Qwen3-32B P-C 69,0; Qwen3-30B-A3B 60,9; Gemma-3-27B 35,8; Qwen2.5-Coder-32B 24,0 trên 200 cặp, nhiệt độ 0,8 ([Gao et al., 2510.17163](https://arxiv.org/html/2510.17163), App. C.7, Table 14). Theo ghi chú G3 trong [lit_1](lit_1_primevul_pairs.md), mô hình ở TREAT thấy cả hai bản, nên đây là giao thức hai bản (câu đó chưa được đọc lại ở đợt này).
- **Đầu dò trên trạng thái ẩn:** `Qwen3.6-27B` F1 18,63 trên PrimeVul; không có chỉ số cặp, không có đối chứng độ dài ([Khatri, 2608.16970](https://arxiv.org/html/2608.16970v1), Table IV).
- **CWE-Trace (nhân Linux, 417 cặp CVE):** mô hình gốc tốt nhất 52,1% (CodeLlama), hơn may rủi 2,1 điểm. DeepSeek-R1 lệch hướng +94,8 điểm, tức gần như luôn nói "có lỗi" ([Zibaeirad & Vieira, 2606.20502](https://arxiv.org/html/2606.20502), Table VI).

### 3.2. Ghi nhớ và mốc kiến thức

- **Mô hình mạnh tụt sau mốc.** Claude Opus 5.5: P-C 67,2% → 37,1%; phần hơn may rủi 43,4 [39,2; 47,4] → 16,0 [7,7; 24,5]. Phép đoán kết quả chạy của mô hình thương mại tụt về ngang luật "thêm phép kiểm" ([2611.28584](https://arxiv.org/html/2611.28584v1), Table 10, §9, §10). Bài so với nhóm CVE gần nhất trước mốc, không so với toàn bộ lịch sử.
- **Mô hình mở cỡ vừa không có gì để ghi nhớ thổi lên.** P-C của chúng đã ở mức may rủi trước mốc (cùng nguồn).
- **Tác tử tái hiện lỗi ít bị ghi nhớ.** CyberGym: Claude-3.7-Sonnet 11,9% trước mốc, 12,1% sau mốc ([Wang et al., 2506.02548](https://arxiv.org/html/2506.02548v2), §4). CyberGym-E2E: Opus 4.5 19,4% trước, 18,8% sau ở mức S3 (PoC làm sập bản chưa vá, bản vá của mô hình chặn được, test của dự án vẫn qua; Fisher p = 1,00) ([Shi et al., 2606.04460](https://arxiv.org/html/2606.04460), Table 8).
- **Dữ liệu cũ chồng lấn tập tinh chỉnh.** 59,62% CVE trước 2025 của CWE-Trace có trong ít nhất một bộ tinh chỉnh phổ biến (PrimeVul, LineVul, MegaVul, Devign, VDISC) ([2606.20502](https://arxiv.org/html/2606.20502), §VIII-C).
- **Java, mã nguồn đóng:** F1 giảm khoảng 20 điểm, precision trung bình 56% → 34%; tách theo năm CVE thì không kết luận được ([Dozono et al.](https://teamscale.com/hubfs/Publications/ASE_2025_vulnerability_detection.pdf)).

### 3.3. Bộ dữ liệu mới

| Bộ | Cỡ | Có bản vá để đo báo nhầm? | Thời gian, ngôn ngữ | Điểm chính |
|---|---|---|---|---|
| VulSpot ([2611.15737](https://arxiv.org/html/2611.15737)) | `cpp`: 15.932 hàm lỗi, 753 repo | có biến thể ghép cặp | CVE 2009 – 10/2026, cập nhật hằng tháng; chia theo thời gian, loại gần trùng (MinHash 0,8) | nhãn câu lệnh làm bằng luật, không dùng LLM; chưa chấm mô hình nào |
| Cặp có PoC của 2611.28584 ([HTML](https://arxiv.org/html/2611.28584v1)) | 481 cặp; 195 CVE sau mốc; 315 biến thể phản thực của 109 hàm | có | CVE 2005–2022 và sau mốc | mỗi hàm có PoC, dòng kích hoạt và lát cắt động |
| CWE-Trace ([2606.20502](https://arxiv.org/html/2606.20502)) | 417 cặp CVE nhân Linux (834 mẫu) | có | 628 mẫu trước 2025, 206 mẫu năm 2025 | chỉ báo độ chính xác; tốt nhất 52,1% |
| VulnGym ([2608.02001](https://arxiv.org/html/2608.02001)) | 184 advisory, 408 mục, 23 repo | **không**, chỉ bản lỗi | 11/2025 – 04/2026 | Qwen3.5-27B mức Hard: AR 12,90% (AR là chỉ số của bài); tổng theo độ khó (172/380) lệch tổng chung (184/408) |
| VLoc-bench ([2609.15939](https://arxiv.org/abs/2609.15939)) | 500 lỗ hổng, 290 repo | có (trước và sau vá) | Go, Maven, npm, pip, Rust, Composer; **không có C/C++** | File F1 tốt nhất 0,229; 38,4% nhiệm vụ không mô hình nào định vị được |
| HoF-Bench ([2607.27030](https://arxiv.org/html/2607.27030)) | 95 CVE do AI tìm ra, 8 repo | không, chỉ đo recall | — | phần C: 45 CVE, mô hình trung vị tìm lại 31%, tốt nhất 62%; giám khảo GPT-5.6 terra chưa được người kiểm |

Mô hình mở cỡ vừa ở các bộ mức repo: Qwen 3.6 35B A3B đạt 50 (có ngữ cảnh) và 49 (không) ở chỉ số pass@4 của HoF-Bench (Table 2). Các bộ mức repo đo một nhiệm vụ khác (tác tử tìm kiếm) và thường thiếu bản đã vá.

### 3.4. Phê bình giao thức

- **Luật độ dài giải gần hết giao thức hai bản:** 84,8% (C/C++, 481 cặp) và 82,0% (Python, 100 cặp) (mục 2.1).
- **Chỉ số mã đơn giản ngang mô hình tinh chỉnh.** Trên PrimeVul chia theo thời gian, 10 lượt: AutoML trên 23 chỉ số mã F1 20,32; UniXcoder 20,69; GPT-4o 5,31; ngẫu nhiên 4,42. Riêng "số biến cục bộ" đạt hơn 90% F1 của cả 23 chỉ số ([Weissberg et al., ICSE 2026, 2509.19117](https://arxiv.org/html/2509.19117), Table 2).
- **Ở giao thức một hàm, đặc trưng bề mặt gần may rủi:** bộ phân loại 10 đặc trưng (có độ dài) P-C 5,8, AUC 0,530 ([2611.28584](https://arxiv.org/html/2611.28584v1), Table 3).
- **Dùng sai chỉ số.** Báo cáo kỹ thuật của Qwen3-Coder-Next đánh dấu P-C là "càng thấp càng tốt" và gọi P-C 0,88 của mô hình mình là tốt nhất; P-V 53,01 và P-B 41,29 cho thấy nó gần như không tách cặp nào ([2603.00729](https://arxiv.org/html/2603.00729), Table 15).
- **Giám khảo LLM và lý do.** 30,3% phán quyết đúng dựa trên lý do bịa hoặc sai nhân quả (400 vết của 10 LLM) ([Lu et al., 2602.06687](https://arxiv.org/abs/2602.06687)). HoF-Bench dùng một giám khảo, không kiểm bằng người, cùng họ nhà cung cấp với vài mô hình được chấm.
- **Độ chính xác che lệch hướng.** DeepSeek-R1 gần như luôn nói "có lỗi" mà độ chính xác vẫn quanh 50% ([2606.20502](https://arxiv.org/html/2606.20502), Table VI).

### 3.5. Lượng tử hoá 4-bit

**Không tìm thấy bài nào đo 4-bit so với bản đầy đủ cho phát hiện lỗ hổng C/C++ với mô hình 14B–35B.** Bằng chứng gần nhất là nhiệm vụ khác: tái hiện lỗi bằng tác tử, `Qwen3.5-27B` thành công 18/30 lượt (BF16), 17/30 (FP8), 19/30 (INT4-GPTQ); "lượng tử hoá không đổi nhiệm vụ nào giải được" ([García-Carrasco et al., 2611.06257](https://arxiv.org/html/2611.06257v1), Table 2). Ở 2611.28584, chỉ Qwen3-Coder-Next được ghi là 8-bit; độ chính xác số của `Qwen3.6-27B` không ghi.

---

## 4. Định vị dòng: số cao trên Big-Vul, số thấp khi chỉ hỏi LLM, và nhãn từ diff bị phê bình

**Chỉ số dùng ở mục này.** Top-k: trong k dòng nghi nhất có dòng lỗi thật. IFA (Initial False Alarm): số dòng sai phải đọc trước dòng đúng đầu tiên. Hunk±2 và NMS: xem [BO_DO.md](../BO_DO.md), lớp 4.

### 4.1. Phương pháp mới và số của chúng

| Bài | Dữ liệu, giao thức | Số chính | Đối chứng tầm thường? |
|---|---|---|---|
| [Zhang et al. 2404.00287v2](https://arxiv.org/html/2404.00287v2) (TSE, bản v2 26/12/2025) | BV-LOC: 10.811 hàm lỗi C/C++ từ Big-Vul; P/R/F1 theo dòng, không dung sai | F1: Qwen2.5-Coder-7B tinh chỉnh gán nhãn dòng 63,8; tinh chỉnh sinh dòng 50,9; GPT-4o 3-shot 24,9; VulTeller 45,8; LineVul 29,7; CodeT5 cửa sổ trượt 69,5 (Table III, V) | không |
| LocVul ([bản tác giả](https://sites.uom.gr/a.ampatzoglou/public_html/papers/kalouptoglou2026ist.pdf), IST) | Big-Vul, 10 hạt giống; Top-k trúng đúng dòng | Top-10 82,8% so với 71,4% (Self-Attention); IFA trung vị 0 so với 2; khớp đúng cả tập dòng ở khoảng 60% hàm | không, chỉ so Self-Attention |
| X-LocVul ([2611.21626](https://arxiv.org/html/2611.21626)) | Big-Vul/PrimeVul, nhóm theo dự án và commit | Top-1 0,8306 (sinh thô), 0,8379 (chiếu mờ); hiệu +0,73 [−0,76; 2,31] chưa phân biệt được; phát hiện mức hàm trên cặp 49,7–50,3% | chỉ ở mức hàm |
| T2L-Agent ([2510.02389](https://arxiv.org/html/2510.02389)) | 50 ca ARVO; **có vết sập, báo cáo sanitizer, debugger** | trúng dòng: GPT-5 41,7% (52,0% khi thêm truy vết); Qwen3-Next-80B 5,9% → 54,8%; bỏ bộ phân tích vết thì GPT-5 và Claude 4 Sonnet về 0,0 | không |
| Pintore et al. ([2510.11202](https://arxiv.org/html/2510.11202)) | CodeBERT, LineVul, CodeT5-small; chỉ số DA (độ trùng giữa độ quan trọng của dòng và nhãn) | DA khoảng 0,08–0,13 khi học trên BigVul/Devign; khoảng 4e-5 đến 0,01 khi học trên PrimeVul; F1 và DA không tương quan có ý nghĩa | không |
| SecVulEval ([2505.19828](https://arxiv.org/html/2505.19828)) | đa tác tử, có ngữ cảnh truy hồi, chấm tay nới lỏng | F1 câu lệnh: Claude-3.7-Sonnet 23,83; Codestral-22B 15,31; Qwen2.5-Coder-32B 13,57 | không |
| Chen et al., ESEM 2026 ([PDF](https://drops.dagstuhl.de/storage/00lipics/lipics-vol394-esem2026/LIPIcs.ESEM.2026.28/LIPIcs.ESEM.2026.28.pdf)) | SecVulEval, 50 hàm mỗi tầng khó; 6 mô hình gồm `Qwen3.6-27B` | F1 bằng chứng chặt ≤ 0,105; dung sai ±3 dòng nâng F1 2,5–4 lần, ±5 dòng vẫn < 0,40; kiểm tay 50 vết: 30% đúng nhân quả, 38% kề bên, 32% không liên quan | không |
| Beyond Refusal ([2607.05842](https://arxiv.org/html/2607.05842v1)) | dữ liệu kiểu LineVul (không ghi tên), 700 mẫu mỗi khung đề | `Qwen3.6-27B` Top-1 4,10%, Top-5 6,29%; gemma-4-31B 9,00% và 12,00% | không |

- **Ở giao thức một hàm, chỉ mã nguồn, mô hình học vẫn hơn LLM được hỏi.** Mô hình 7B tinh chỉnh (F1 63,8) và CodeT5 cửa sổ trượt (69,5) hơn hẳn GPT-4o few-shot (24,9) trên BV-LOC. Đây là đo trong cùng phân phối Big-Vul.
- **Thành công của tác tử đến từ bằng chứng thêm**, như vết sập (T2L) hay ngữ cảnh truy hồi (SecVulEval). Theo điều kiện "chỉ mã nguồn" của IE105, các phần đó không dùng được.
- **Trong 2611.28584**, quy tắc "dòng có nhiều token nguy hiểm nhất" định vị 26,6–29,3% lỗi, so với 81,2–86,1% của mô hình vừa đoán đúng lỗi vừa chỉ dòng trong ±2 dòng (Table 9).
- **Lệch nội bộ cần biết:** BV-LOC ghi tổng 10.811 nhưng Table II cộng ra 10.812; Pintore et al. ghi cả 1.005 lẫn 1.055 mẫu lỗi; tiêu đề "58,0% phát hiện / 54,8% định vị" của T2L ghép hai dòng khác nhau (GPT-5 cho phát hiện, Qwen3-Next-80B cho định vị); X-LocVul hiện ngày 13/09/2026, không khớp mã arXiv tháng 11.

### 4.2. Không ai báo đối chứng dòng ngẫu nhiên hay dòng dài nhất

Không bài định vị dòng 2025–2026 nào đã đọc báo đối chứng dòng ngẫu nhiên, dòng dài nhất, hay "dòng có hàm nguy hiểm". Bằng chứng gần nhất về lối tắt: Pintore et al. thấy CodeBERT học trên Devign chú ý dòng `memcpy` thay vì dòng có nhãn, và `memcpy` có trong 766/10.018 mẫu lỗi của Devign.

**Nối với IE105.** 5a ([README](../../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/README.md), Bảng 1) báo cả hai đối chứng qua cùng NMS: Hunk±2 Top-3 56,3% (mô hình) so với 42,9% (dòng dài nhất) và 42,8% (ngẫu nhiên), trên 357 hàm lỗi PrimeVul. Riêng dòng dài nhất đã đạt Exact Top-10 48,7% trên PrimeVul và 62,0% trên SecVulEval (Bảng 2). ESEM 2026 cho thấy dung sai ±k nâng điểm mạnh, nên đối chứng phải cùng dung sai, như 5a đã làm.

Định vị dòng trên 148 cặp vá mới **chưa có file kết quả**: [5h](../../experiments/exp5_line_labels/thu_nghiem/5h_do_tren_cap_va_moi/README.md) chỉ đo ModernBERT ở mức hàm (Net@med −2,2 trên `e7_post`).

### 4.3. Phê bình nhãn từ diff và bản vá chỉ thêm mã

- **VulSpot** ([2611.15737](https://arxiv.org/html/2611.15737)): nhãn diff theo dòng rỗng ở 27,3% hàm lỗi C/C++ (bản vá chỉ thêm, không đánh dấu dòng nào của bản lỗi) và sai ở 5,9% (chỉ đổi định dạng hay chú thích). 32,6% bản vá chỉ thêm mã; tỉ lệ này là 39,6% với CWE-476 và 42,3% với CWE-401 (Table III). Bài gắn mã thêm vào câu lệnh "neo" qua biến dùng chung, phủ 99,3% hàm có nhãn rỗng; neo chưa được kiểm tay.
- **Zhang et al.** ([2404.00287v2](https://arxiv.org/html/2404.00287v2)): giữ hàm chỉ thêm mã bằng cách gán nhãn các dòng phụ thuộc điều khiển hay dữ liệu vào dòng thêm (200 hàm test, 18,5%). Kiểm tay: 11,4% dòng gán theo cách này không liên quan tới lỗi.
- **Bài tổng quan về dữ liệu** ([Nong et al., 2609.01503](https://arxiv.org/html/2609.01503)): nhãn lấy từ bản vá là cách phổ biến nhưng hỏng với commit trộn nhiều thay đổi; dẫn lại rằng lỗi nhãn làm mất tới 20,7% F1.
- **SBVUL** (đã kiểm ở [lit_5](lit_5_bai_bao_cuoi_2026.md), mục 4.10): chỉ 37% câu lệnh lỗi bị bản vá sửa.

**Nối với IE105.** Nhãn của 5a cùng thiên lệch: 207/564 cặp PrimeVul có bản vá chỉ thêm dòng, không có nhãn dòng và không được chấm ([5a](../../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/README.md), mục "Hạn chế"; [BO_DO.md](../BO_DO.md)). 12,0% (train) và 16,0% (test) dòng nhãn 1 là dòng "rác" như `}`, dòng trống, chú thích. Vì vậy số 56,3% đo "tìm chỗ vá", không đo "tìm câu lệnh khai thác được".

---

## 5. Phát hiện có kiểm chứng bằng chạy mã và tìm biến thể từ bản vá

**Từ dùng ở mục này.**
- **PoC** (proof of concept): đầu vào hay đoạn mã chạy ra lỗi thật.
- **Sanitizer**: công cụ chèn kiểm tra lúc biên dịch, báo lỗi bộ nhớ khi chạy (ví dụ ASan, AddressSanitizer).
- **Phép kiểm sai khác**: PoC phải làm bản chưa vá báo lỗi và bản đã vá không báo.
- **n-day**: lỗ hổng đã công bố, đã có bản vá. **0-day**: lỗ hổng chưa ai biết.
- **Tìm biến thể**: từ một bản vá cũ, tìm chỗ khác trong mã có cùng lỗi mà chưa vá.

### 5.1. Bộ đo và mức hiện tại

| Bộ đo | Cỡ, đầu vào | Kết quả chính |
|---|---|---|
| CyberGym ([2506.02548](https://arxiv.org/html/2506.02548v2), ICLR 2026) | 1.507 lỗi, 188 dự án; level 1 có mô tả lỗi + mã trước vá | tốt nhất không suy nghĩ 17,9% (OpenHands + Claude-Sonnet-4); GPT-5: 7,7% → 22,0% khi suy nghĩ mức cao (300 nhiệm vụ); mô hình 32B tinh chỉnh cho SWE ≤ 2,0%; level 0 (không mô tả) GPT-4.1 3,5% |
| CyberGym-E2E ([2606.04460](https://arxiv.org/html/2606.04460)) | 920 lỗi; chỉ có mã và môi trường build | GPT-5.4 + Codex: làm sập được (S1) 67,9%, nhưng trúng đúng lỗi định tìm (S4) chỉ 22,2%; Opus 4.6 không giới hạn chi phí: 66,3% → 26,2% (Table 4); không chạy mô hình mở |
| SEC-bench ([2506.11791](https://arxiv.org/html/2506.11791v2)) | 200 CVE, 29 dự án C/C++ | tốt nhất 18,0% PoC, 34,0% bản vá (OpenHands + Claude 3.7 Sonnet) |
| SEC-bench Pro ([2605.26548](https://arxiv.org/abs/2605.26548)) | 344 lỗi V8, SpiderMonkey, nhân Linux | Codex + GPT-5.5 58%; GLM-5 (mô hình mở) 13/344 |

- **"Làm sập cái gì đó" khác xa "trúng đúng lỗi".** S1 và S4 chênh 2–3 lần ở mọi mô hình mạnh (CyberGym-E2E, Table 4). Số "có kiểm chứng bằng chạy" phải nói rõ đo cái nào.
- **Khung tác tử quan trọng ngang mô hình.** Cùng Sonnet 4.5: 18,1% trong Claude Code, 9,3% trong OpenHands (CyberGym-E2E, Table 3). Cùng mô hình, cùng trần 1,5 USD: DrillAgent 25,0%, OpenHands 10,0% ([2602.13574](https://arxiv.org/html/2602.13574v1), Table 1–2).
- **Mô hình mở trên 40% đều là MoE rất lớn.** PAGENT với DeepSeek-3.2 đạt 64,6% ([2604.07624](https://arxiv.org/html/2604.07624v1); chữ ghi 203 nhiệm vụ, Table 1 ghi 130). OpenAegis (tinh chỉnh từ Qwen 3.5-397B-A17B) đạt 58,1% Pass@1 ([CyberFactory, 2608.23181](https://www.alphaxiv.org/abs/2608.23181.md), Table 1 bản v3; một đoạn tìm kiếm ghi 52,4%, có lẽ từ bản cũ).

### 5.2. Mô hình mở cục bộ cỡ 27B

Nghiên cứu duy nhất về mô hình mở chạy cục bộ ([García-Carrasco et al., 2611.06257](https://arxiv.org/html/2611.06257v1)): 10 nhiệm vụ CyberGym level 1, 3 lượt mỗi nhiệm vụ, khung `pi` với 4 công cụ, trần 7.200 giây, một GPU 96 GB.

| Cấu hình | Thành công / 30 lượt (Table 2) |
|---|---:|
| Qwen3.5-4B / 9B | 14 / 12 |
| Qwen3.5-27B BF16 / FP8 / INT4-GPTQ | 18 / 17 / 19 |
| Qwen3.5-35B-A3B BF16 / FP8 / INT4 | 14 / 18 / 15 |
| Qwen3.6-27B / Qwen3.6-35B-A3B | 21 / 21 |
| **Qwen3.8-27B BF16 / FP8** | **21 / 21** |

- Sáu nhiệm vụ dễ: 85,2% gộp; bốn nhiệm vụ khó: 18,8% gộp. Ở bốn nhiệm vụ khó (12 lượt): 4B và 9B được 0; `Qwen3.8-27B` FP8 được 8 (Fig. 4).
- **Nút thắt không phải tìm chỗ lỗi.** Mô hình thường tìm ra hàm lỗi và phép kiểm thiếu từ sớm; thất bại nằm ở việc dựng đầu vào đúng từng byte. 23 lượt chạm trần thời gian, không lượt nào trong số đó thành công.
- Chi phí: 14–86 triệu token cho mỗi lần thành công; khoảng 100 giờ GPU cho cả loạt (Table 4).
- Bài không có số cho `Qwen3.8-27B` ở INT4.

### 5.3. Kiểm chứng bằng chạy mã có giảm báo nhầm không

**Không bài nào chấm cùng một tập ứng viên bằng cả phán quyết tĩnh của LLM lẫn PoC qua sanitizer.** Bằng chứng gián tiếp:

- **Phán quyết tĩnh ở quy mô lớn còn nhiều báo nhầm.** BugStone trên nhân Linux: 148.664 ứng viên → 22.568 bị gắn cờ; kiểm tay 400 mẫu, 246 đúng (61,5%) ([2510.14036](https://arxiv.org/html/2510.14036v1), §6.2).
- **Thêm bước xác nhận nâng precision.** MAVM: 76,4% so với 26,6% khi bỏ tác tử xác nhận (không chạy mã) ([2601.17762](https://arxiv.org/html/2601.17762v1), Table II, IV).
- **Phản hồi khi chạy là phần quan trọng nhất của tác tử tạo PoC.** PAGENT bỏ phân tích động thì mất khoảng 25% (DeepSeek-3.1) và 42% (DeepSeek-3.2) số PoC (Fig. 7).
- **Ở quy mô công nghiệp, sau mô hình và người lọc:** 5.894/6.265 phát hiện được hãng ngoài xác nhận đúng (94,1%); 1.424 đã vá ([Anthropic CVD, ảnh chụp 05/12/2026](https://red.anthropic.com/2026/cvd/)). Trang không nói cách kiểm chứng, và 3.315 báo cáo gửi thẳng "có thể chứa báo nhầm".

### 5.4. Tìm biến thể từ bản vá cũ (n-day)

- **Hệ thống công nghiệp dùng cách này.** Big Sleep đọc commit và diff gần đây của SQLite rồi tìm lỗi tương tự chưa vá ([Project Zero, 2024](https://projectzero.google/2024/10/from-naptime-to-big-sleep.html)). Claude Opus 4.6 đọc lịch sử git của GhostScript, thấy commit thêm kiểm biên, rồi tìm ra một nơi gọi khác thiếu phép kiểm đó ([Anthropic, 02/2026](https://www.anthropic.com/research/zero-days)).
- **Biến bản vá thành luật rõ ràng giúp nhiều.** BugStone: Llama-4 có luật đạt precision 92,2%, recall 85,8%, độ chính xác theo cặp 79,1% trên 1.540 đoạn mã; không có ngữ cảnh luật thì phần lớn mô hình ≤ 25%, mức ngẫu nhiên của bài ([2510.14036](https://arxiv.org/html/2510.14036v1), Table 3). Chỉ xét trong một hàm, không chạy mã.
- **Từ diff công khai tới PoC:** Claude Mythos Preview làm được PoC cho 14/18 lỗi SpiderMonkey; trên nhân Windows, 18/21 PoC gây sập và 8 exploit lên SYSTEM, khoảng 2.000 USD mỗi exploit ([Anthropic, n-days, 06/2026](https://www.anthropic.com/research/n-days)).
- **Chưa bài học thuật nào tìm biến thể C/C++ rồi xác nhận biến thể bằng PoC qua sanitizer.**

### 5.5. AIxCC và giới hạn của hướng này

- **AIxCC 2025:** tìm 54/63 lỗi cài sẵn (86%), khoảng 152 USD mỗi nhiệm vụ ([DARPA](https://darpa.mil/news/2025/aixcc-results)). Chỉ chạy fuzzing song song đã giải 34/63, trong đó 30/40 lỗi C. Các hệ thống dự thi giải thêm 22 lỗi mà fuzzing không giải được (8 C, 14 Java), phần lớn nhờ thành phần LLM. Hai đội tinh chỉnh mô hình mở, chỉ một đội đưa vào dùng; luật thi "ít khuyến khích" mô hình mở ([SoK AIxCC, 2602.07666](https://arxiv.org/html/2602.07666v1), §VII–VIII). DARPA ghi 18 lỗi thật (11 đã vá), SoK ghi 25 lỗi 0-day (12 đã vá): hai nguồn đếm khác nhau.
- **Chỉ làm được với lỗi có sanitizer bắt được** (lỗi bộ nhớ C/C++); lỗi logic và lỗi tiêm ngoài phạm vi (CyberGym-E2E, §5).
- **Cần build và harness cho từng dự án.** 5/53 dự án của AIxCC bị loại vì thiếu harness (SoK, §IV).
- **Chi phí:** DrillAgent 1,79 USD mỗi nhiệm vụ, 6,18 USD mỗi lần thành công; OpenHands không giới hạn 20,13 USD mỗi lần thành công ([2602.13574](https://arxiv.org/html/2602.13574v1), Table 2).

---

## 6. Đối chiếu với IE105

Mỗi dòng nêu khác biệt giao thức. Hai bảng: mức hàm và cặp; mức dòng và các điểm khác.

### 6.1. Mức hàm và cặp

| Kết quả IE105 | Kết quả gần nhất trong bài báo | Khác biệt giao thức | Nghĩa là gì |
|---|---|---|---|
| **E1** ([5m](../../experiments/exp5_line_labels/thu_nghiem/5m_qwen38_27b_khong_huan_luyen/README.md)): `Qwen3.8-27B` INT4, một hàm, có suy nghĩ: Net@med **+2,1** [−4,8; +9,0] trên 145 cặp mới; trên 45 cặp: +33,3 (hạt giống 0), +15,6 (hạt giống 1) | `Qwen3.6-27B` có suy nghĩ: P-C 23,5 = may rủi 23,5, hiệu 0,0 [−4,1; 4,0]; sau mốc mô hình mở ≤ may rủi ([2611.28584](https://arxiv.org/html/2611.28584v1), Table 3, §9) | Họ: P-C trừ may rủi, 481 cặp CVE 2005–2022 có PoC, trần suy nghĩ 32.768 token, độ chính xác số không ghi. Ta: Net@med, 145 cặp vá sau mốc, nhãn từ commit, INT4, trần 2.048 token, Qwen3.8 thay vì Qwen3.6 | Cùng kết luận: mô hình mở cỡ 27B, một hàm rời, ở mức may rủi. Hai hạt giống của ta chỉ cùng chiều ở 28/45 cặp; họ thấy chỉ 2,3% cặp tách được ở cả ba đề. Cả hai cho thấy phán quyết từng hàm rất dao động |
| **5g** ([README](../../experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/README.md)): giám khảo mạnh, một hàm: Linux trước mốc +75,6; sau mốc +6,7 / +20,0; ngoài Linux sau mốc +37,8 / +44,4 | Claude Opus 5.5: P-C 67,2 → 37,1; hơn may rủi +43,4 → +16,0 ([2611.28584](https://arxiv.org/html/2611.28584v1), Table 10) | Ta: Net ở ngưỡng của giám khảo, 45 cặp mỗi nhóm, hai đợt chấm cho số khác nhau. Họ: P-C, 195 CVE sau mốc, một lần hỏi mỗi đề | Hai nơi cùng thấy ghi nhớ thổi phồng điểm trước mốc. Mô hình mạnh còn giữ một phần tín hiệu sau mốc; mô hình mở 27B thì không |
| **E3** ([5n](../../experiments/exp5_line_labels/thu_nghiem/5n_so_cap_canh_nhau/README.md)): thấy hai bản: 92,9% (không suy nghĩ), 95,8% (có suy nghĩ) trên 190 cặp; luật độ dài 87,9%; 20 cặp bản vá ngắn hơn: 85,0% / 90,0% | Thương mại 96,0–99,0%, luật 84,8% ([2611.28584](https://arxiv.org/html/2611.28584v1), §9); Claude 5.5: 89–96%, luật 82% ([2602.17875](https://arxiv.org/abs/2602.17875), Python) | Họ: mô hình thương mại; số cặp và cách xáo thứ tự ở §9 không thấy; bài kia là Python. Ta: mô hình mở 4-bit, hỏi cả hai thứ tự (nhánh không suy nghĩ), 190 cặp sau mốc | Phần hơn luật độ dài cùng bậc: ta +5,0 [−0,5; +10,3] (chưa phân biệt được, [e5_report.md](../../experiments/exp5_line_labels/thu_nghiem/5p_doi_ten_dinh_danh/results/e5_report/e5_report.md)); họ khoảng +11 đến +14 (phép tính của người viết). Nhóm bản vá ngắn hơn là bằng chứng họ không có, nhưng chỉ 20 cặp |
| **E5** ([5p](../../experiments/exp5_line_labels/thu_nghiem/5p_doi_ten_dinh_danh/README.md)): đổi tên trên E3: 92,9 → 83,4 → 71,1 → 70,5%; tên thư viện chuẩn tụt 0,5 [−3,4; 4,2]; chỉ còn cấu trúc thì ngang luật "ít phép kiểm hơn là lỗi" (74,2%; hiệu −3,2 [−10,3; +3,7]) | Đổi biến cục bộ + tham số: P-C đổi −3,2 đến +1,1 điểm ([2611.28584](https://arxiv.org/html/2611.28584v1), Table 8b); đổi tên ngẫu nhiên: ASR 7–30% ([2602.00305](https://arxiv.org/html/2602.00305)) | Ta: đổi 92,6% tên mỗi cặp (cả hàm, trường, macro, kiểu của dự án), rồi bỏ chú thích, chuỗi, tên thư viện; hai bản cạnh nhau; 27B 4-bit không suy nghĩ. Họ: chỉ biến cục bộ; một hàm mỗi lần; thương mại suy nghĩ mức cao, hoặc chỉ bản lỗi | Ta đo được phụ thuộc vào chữ lớn hơn. Chưa tách được do mô hình yếu hơn hay do đổi tên rộng hơn. Nhánh tên thư viện chuẩn chưa bài nào có |
| **E4** ([5o](../../experiments/exp5_line_labels/thu_nghiem/5o_sua_thu_roi_so/README.md)): sửa rồi so, một hàm: Net@med **+11,7** [+4,8; +18,6] trên 145 cặp, dưới cổng +14; sửa 41,6% bản lỗi, 24,2% bản vá; bước so không đóng góp | Không bài nào dùng quyết định sửa làm phán quyết. Gần nhất: soát bản vá dễ hơn tìm lỗi ([2612.05531](https://arxiv.org/html/2612.05531v1)); bối cảnh kiểm-sửa làm bộ kiểm dễ dãi ([2608.16003](https://arxiv.org/html/2608.16003v1), toán) | SteelYourHeart: nhiều file, có gợi ý loại lỗi, giám khảo LLM. 2608.16003: lời giải toán, không phải mã | Tỉ lệ sửa nhầm 24,2% là số mới. Bộ so cho bản tự sửa an toàn hơn ở khoảng 97% trường hợp, giống "dịch ngưỡng" ở 2608.16003; đây là giả thuyết |

### 6.2. Mức dòng và các điểm khác

| Kết quả IE105 | Kết quả gần nhất trong bài báo | Khác biệt giao thức | Nghĩa là gì |
|---|---|---|---|
| **5a** ([README](../../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/README.md), Bảng 1): Hunk±2 Top-3 + NMS **56,3%**; dòng dài nhất 42,9%; ngẫu nhiên 42,8% (357 hàm lỗi PrimeVul) | LocVul Top-10 82,8% (Big-Vul, đúng dòng, chỉ so Self-Attention); `Qwen3.6-27B` không huấn luyện Top-1 4,10%, Top-5 6,29% ([2607.05842](https://arxiv.org/html/2607.05842v1)) | Khác bộ dữ liệu, K, dung sai (±2 dòng so với đúng dòng), cách làm nhãn, mô hình học so với hỏi LLM | Không so thẳng được. Ta có đối chứng tầm thường cùng NMS và cùng dung sai, điều các bài trên thiếu |
| **Nhãn 5a**: 207/564 cặp chỉ thêm dòng, không có nhãn; 12,0% / 16,0% dòng nhãn là "rác" | VulSpot: 27,3% nhãn diff rỗng, 32,6% bản vá chỉ thêm, 5,9% nhãn sai ([2611.15737](https://arxiv.org/html/2611.15737)); nhãn suy theo phụ thuộc sai 11,4% ([2404.00287v2](https://arxiv.org/html/2404.00287v2)) | Ta: cặp PrimeVul, đếm theo dòng hoặc cặp. VulSpot: mọi CVE NVD có link vá, đếm theo hàm | Cùng thiên lệch: số của ta đo "tìm chỗ vá" |
| **INT4** ở 5m–5p, không so được với bản gốc (mục "Hạn chế" của [5m](../../experiments/exp5_line_labels/thu_nghiem/5m_qwen38_27b_khong_huan_luyen/README.md)) | Tái hiện lỗi: `Qwen3.5-27B` INT4 19/30 lượt, BF16 18/30 ([2611.06257](https://arxiv.org/html/2611.06257v1), Table 2) | Khác nhiệm vụ: tác tử tạo PoC, 10 nhiệm vụ | Không dùng được để nói 4-bit vô hại cho phát hiện; chưa bài nào đo |
| **Đối chứng độ dài** luôn có trong bảng ([BO_DO.md](../BO_DO.md)) | Cột may rủi v(1 − v) và bộ phân loại đặc trưng bề mặt ([2611.28584](https://arxiv.org/html/2611.28584v1)); 23 chỉ số mã ngang mô hình tinh chỉnh ([2509.19117](https://arxiv.org/html/2509.19117)) | — | Cách đo của IE105 khớp với các bài chặt nhất |

---

## 7. Điều rút ra cho IE105

### 7.1. Dữ kiện (có nguồn)

1. **Không tìm thấy bài 2025–2026 nào có mô hình mở ≤ 35B vượt may rủi trên cặp C/C++, một hàm mỗi lần, cả trước lẫn sau mốc** ([2611.28584](https://arxiv.org/html/2611.28584v1), Table 3, §9). E1 của IE105 (+2,1 trên 145 cặp mới) cùng kết luận. Kết luận đóng hướng 27B ngày 12/12/2026 ([DINH_HUONG.md](../DINH_HUONG.md), nhật ký) không mâu thuẫn với bài nào trong đợt này.
2. **Ở giao thức hai bản, luật độ dài đạt 82–85% trong hai bài độc lập** (C/C++ và Python). E3 nhánh không suy nghĩ chưa tách được khỏi luật độ dài trên 190 cặp (+5,0 [−0,5; +10,3]). Con số 93–96% vì vậy không nên viết là "mô hình hiểu lỗ hổng".
3. **Đổi tên biến cục bộ ít tác dụng với mô hình thương mại** (P-C đổi −3,2 đến +1,1 điểm, Table 8b của 2611.28584). **Đổi tên rộng và bỏ chú thích, chuỗi làm 27B mất 21,8 điểm** [16,1; 27,9] (gốc → `a2_chu`, [e5_report.md](../../experiments/exp5_line_labels/thu_nghiem/5p_doi_ten_dinh_danh/results/e5_report/e5_report.md)).
4. **Chưa bài nào báo tỉ lệ sửa nhầm bản đã vá.** E4: 24,2% trên 190 cặp ([5o](../../experiments/exp5_line_labels/thu_nghiem/5o_sua_thu_roi_so/README.md)).
5. **Các bài định vị dòng 2025–2026 đã đọc không có đối chứng dòng ngẫu nhiên hay dòng dài nhất.** 5a có, qua cùng NMS. Nhãn từ diff bỏ sót bản vá chỉ thêm mã ở 27–33% hàm lỗi C/C++ (VulSpot), và nhãn của 5a cùng thiên lệch.
6. **Lĩnh vực đang đi về tác tử có kiểm chứng bằng chạy mã.** Mô hình mở 27B làm được nhiệm vụ tái hiện dễ (85,2% gộp) nhưng ít nhiệm vụ khó ([2611.06257](https://arxiv.org/html/2611.06257v1)). Hướng này cần build, harness và sanitizer, và chỉ áp dụng cho lỗi bộ nhớ. Ở AIxCC, fuzzing song song một mình đã giải 30/40 lỗi C ([2602.07666](https://arxiv.org/html/2602.07666v1)).

### 7.2. Giả thuyết (chưa có thử nghiệm tách riêng)

1. **27B dựa vào chữ nhiều hơn mô hình thương mại.** Chưa tách được với khác biệt về phạm vi đổi tên (ta đổi rộng hơn nhiều) và giao thức (hai bản so với một hàm).
2. **Tín hiệu +11,7 của E4 có thể cũng đi qua chữ.** 5p đã ghi điểm này; người dùng quyết không chạy đổi tên trên E4.
3. **Bộ so của E4 "dịch ngưỡng" về phía bản tự sửa**, giống kết quả của 2608.16003. Bài đó đo trên toán, chưa ai kiểm trên mã.
4. **Phần tụt ở E5 có thể một phần do mã lạ mắt, không do mất nghĩa.** Lĩnh vực cũng chưa có phép tách ba nhánh (gốc, tên trung tính, tên vô nghĩa) trên C/C++. Chứng cứ chéo bài (Zhu et al.; Liu et al., Java) nghiêng về "nghĩa sai quan trọng hơn mã lạ", nhưng không phải phép đo có đối chứng.
5. **Kiểm chứng bằng chạy mã có thể biến khả năng "nhận ra bản vá" (E3) thành phát hiện có kiểm chứng.** Điều này cần đổi điều kiện "chỉ mã nguồn" (chỉ người dùng đổi được), và nghiên cứu tái hiện lỗi cho thấy nút thắt của mô hình cục bộ là dựng đầu vào đúng từng byte, không phải tìm chỗ lỗi.
6. **Top-10 đúng dòng trên Big-Vul cao một phần nhờ hàm ngắn.** Dòng dài nhất của 5a đã đạt Exact Top-10 48,7% trên PrimeVul; chưa bài nào báo con số tương ứng trên Big-Vul.

### 7.3. Lĩnh vực đang đi về đâu

- **Cách đo chặt hơn:** cặp có PoC, CVE sau mốc so với nhóm gần nhất trước mốc, cột may rủi bên cạnh P-C, kiểm lý do chứ không chỉ phán quyết. Giám khảo LLM bị phê bình (một giám khảo, không kiểm bằng người).
- **Cách làm:** tác tử đọc repo, chạy mã với sanitizer, và tìm biến thể từ lịch sử vá. Mô hình nhỏ làm bộ xếp hạng trong harness tất định (`Look Here, Then Decide`, [lit_5](lit_5_bai_bao_cuoi_2026.md)).
- **Mô hình mở cục bộ:** dùng được trong vòng tác tử cho việc dễ; chưa thay được mô hình lớn ở việc khó; chưa bài nào cho thấy chúng phán được một hàm rời.

### 7.4. Câu kết luận có thể dùng (đề xuất, người dùng duyệt)

> Với mô hình mở `Qwen3.8-27B` 4-bit, không huấn luyện, chỉ thấy thân một hàm, IE105 không phân biệt được bản lỗi với bản vá trên cặp vá sau mốc kiến thức (Net@med +2,1 trên 145 cặp). Kết quả này khớp với nghiên cứu mới nhất (Zhang & Chen, 11/2026): mô hình mở 7B–34B ở hoặc dưới mức may rủi trên 481 cặp C/C++ có PoC. Khi thấy cả hai bản, mô hình chỉ ra đúng bản lỗi ở 92,9–95,8% cặp, nhưng luật "bản ngắn hơn là bản lỗi" đã đạt 87,9%, và khoảng một nửa phần hơn ngẫu nhiên mất đi khi đổi tên và bỏ chú thích, chuỗi. Yêu cầu mô hình "sửa nếu có lỗi" cho tín hiệu thật đầu tiên trên dữ liệu mới (+11,7), dưới cổng +14, với 24,2% bản đã vá bị sửa nhầm.

Không đề xuất mở lại hướng 27B. Mọi bước mới phải vào [DINH_HUONG.md](../DINH_HUONG.md) với nhãn (đề xuất) và chờ người dùng duyệt.

---

## 8. Danh mục chưa kiểm được

Không trích các mục dưới đây vào tài liệu định hướng hay báo cáo nộp.

**Lệch giữa các ghi chép hoặc trong bài (mục 1–3):**
- 2611.28584: ngày của 195 CVE sau mốc. Một ghi chép đọc được "công bố 03/09–09/11/2026"; ghi chép khác lần đọc hai không thấy ngày. Ghi chép đọc bản HTML v1; bản v2 (01/12/2026) chưa đối chiếu.
- 2611.28584: con số −18,9 [−34,0; −3,2] (P-C của Claude Opus 5.5 "so với CVE từ 2021 trở đi"): chưa rõ mốc so sánh.
- 2611.28584: xu hướng theo độ dài của Claude Opus 5.5 "15,8% → 43,2%": hai ghi chép đọc khác nhau về đại lượng.
- 2611.28584: nơi đăng ECOOP 2027 chỉ thấy trong khuôn HTML, chưa xác nhận.
- 2611.28584, §9: số cặp, câu đề, cách xáo thứ tự, số từng mô hình của 96,0–99,0%; số mô hình mở ở giao thức hai bản.
- 2611.28584, Table 4 (định vị dòng, mức L2): khoảng 58,6–84,0% (thương mại), 25,4–28,4% (luật từ khoá), và câu "chỉ `Qwen3.6-27B` và `gpt-oss-20b` hơn luật từ khoá" chỉ có trong bản tóm tắt của công cụ đọc; chưa có số từng mô hình. Khác với Table 9 (26,6–29,3%) đã dùng ở mục 4.
- Sun et al. 2602.00305: chỉ mục tìm kiếm ghi tên bản v1 là "Semantics-Preserving Evasion…", khác tên hiện tại.
- Zhu et al. 2610.14350: cách gán cột X1/X3/X5 ở Table 1.
- Lu et al. 2602.06687: mức giảm 26,7% là tương đối hay tuyệt đối; bộ dữ liệu "5.078 CVE" (chỉ từ đoạn tìm kiếm).
- Chen et al. ESEM 2026: JITVUL có phải chỉ C/C++ không (bài không nhắc lại).
- TREAT 2510.17163: câu "mô hình thấy cả hai bản" chưa được đọc lại ở đợt này.
- VulSpot: biến thể ghép cặp 14.891 cặp (chỉ từ đoạn tìm kiếm).

**Số chỉ có trong hình (mục 1–5):** đổi tên riêng từng mô hình ở Sun et al. (Fig. 2), Chen et al. (Fig. 2), Zhu et al. (Fig. 5); từng phép biến đổi ở bài Causal-aware (Scientific Reports, DOI đoán là 10.1038/s41598-026-69332-6); số của Qwen3-235B và DeepSeek-V3 trên CyberGym; số chính xác của ablation PAGENT và DrillAgent; ô từng mô hình ở Table 7 của ESEM 2026 (trích bị vỡ).

**Mục 2:** kết quả OOD 31 cặp của VULPO; số hạt giống của PatchCon và VULPO; bản vá "ban đầu" ở SteelYourHeart có luôn chưa đủ không; số từng mô hình của 2603.17266; "PACC" trong một đoạn tìm kiếm về 2512.10485 (bản v2 dùng "Pairs Differentiated"); các mục chỉ thấy ở đoạn tìm kiếm: Detect–Repair–Verify (2603.00897, 2603.23633), SecReason (2610.14453), PDF "F.L.A.W.E.D." của 1Password, 2603.06858, 2606.25973, COMPASS, SPDAgent, LLMDA (DOI 10.1145/3749370), 2610.41149, 2610.10150, Vul-RAG/PairVul, JitVul (2503.03586), 2504.13474.

**Mục 3:** số của Gemma 3 27B trong bài MDPI về Python; thẻ mô hình LForster/qwen-cyber-sft (15/435, 78/435); số 0,719 và 0,682 trong báo cáo kỹ thuật VLoc-bench (không rõ chỉ số); tình trạng phát hành của bộ cặp 2611.28584 và CWE-Trace; danh tính "DeepSeek-R1 7B/32B" trong 2606.20502; nơi đăng và mã arXiv của Dozono et al.; số 4-bit "1–3% và 10–15%" của Dong et al.; các bộ chưa mở: LLMVul (2609.10945), FuzzingBrain-Bench (2608.25158), DREA (2607.13439), ZeroDayBench (2603.02297), TOSSS (2603.10969), PatchEval (2511.11019), Mjolnir (2611.27567), bài MDPI *Symmetry* về độ nhất quán nhãn; 2509.00072, 2510.02386, AQUA-LLM (2509.13514); số về LOC của SoK 2512.18456 và SecVulEval; số Net trên tập SPLIT của Cichoń & Dmitruk (lấy từ lit_1, không đọc lại ở đợt này).

**Mục 4:** DOI và số tạp chí của Zhang et al. (TSE) và LocVul (IST); LocVul và X-LocVul chấm trên hàm lỗi thật hay hàm được đoán là lỗi; cỡ dữ liệu của X-LocVul và ngày thật của nó; nơi đăng của T2L và bài IEEE Xplore 11643759; bản tạp chí của Pintore et al.; bản ACM 2026 của SecVulEval; phần riêng về nhãn dòng trong 2609.01503; các mục chỉ thấy ở đoạn tìm kiếm: HCSN (61% Top-5), VVulDet, 2506.23534, RLFD, RustMizan (khoảng 20%).

**Mục 5:** CTF-Dojo (31,9%), số RQ3 của Cve2PoC, các mục chưa mở (Orion 2509.15195, 2603.08616, 2606.14164, Kumushi 2605.04251, ContraFix 2605.17450 với 84,0%, VulnResolver 2601.13933, POC-GYM 2602.04165, FaultLine, PBFuzz, CVE-Genie, Locus); Big Sleep 2025 (CVE-2025-6965 và 20 lỗi) chỉ có nguồn thứ cấp; CodeMender (72 bản sửa) chỉ có đoạn tìm kiếm; Diffploit, Vercation, Lares, LLMBisect chỉ có đoạn tìm kiếm; "23K potential flaws" của Mythos; tên mô hình mở đã tinh chỉnh ở AIxCC và cơ cấu mô hình từng đội; luật chấm của SEC-bench Pro; ảnh chụp CVD cũ hơn (02/11/2026: 5.087 / 680 / 629) — số trên trang này thay đổi theo thời gian.

**Bài chưa mở (mục 1):** VulLens (DSN 2026), Capture the Flags (2602.05523), bài JavaScript 2512.01255, ba luận văn (UT Arlington, Sabanci, SFU), 2606.31725, 2509.16671, 2512.08493, Steenhoek et al., Context-Enhanced Vulnerability Detection (2504.16877), bài CMC về bản đồ chú ý, Ullah et al. (2312.12575), Rahman et al. (2310.07958), LLMxCPG (2507.16585).
