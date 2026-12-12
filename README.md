# IE105 – Phát hiện lỗ hổng C/C++ chỉ từ mã nguồn

Dự án nghiên cứu hai việc trên hàm C/C++:

1. **Mức hàm:** hàm này có lỗ hổng không?
2. **Mức dòng:** nếu có, lỗi nằm ở dòng nào?

Điều kiện xuyên suốt: lúc suy luận mô hình **chỉ được nhìn mã nguồn**. Không dùng thông điệp commit, mô tả CVE, mã CWE hay bản vá. Bản vá chỉ dùng để dựng nhãn và chấm điểm.

Dữ liệu chính là PrimeVul (564 cặp test "bản lỗi / bản vá", toàn tập test 25.911 hàm) và SecVulEval (nhãn theo dòng).

## Hiện trạng (12/12/2026)

| Câu hỏi | Trả lời hiện có | Nguồn |
|---|---|---|
| Chỉ ra dòng lỗi được không? | **Được ở mức vừa phải.** ModernBERT học nhãn dòng: trong 3 gợi ý có một gợi ý cách dòng lỗi không quá 2 dòng ở 56,3% hàm, so với 42,9% của "dòng dài nhất" và 42,8% của ngẫu nhiên (cùng xử lý NMS). | [5a](experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/README.md) |
| Mô hình nhỏ, chỉ nhìn thân hàm, tách được bản lỗi với bản vá không? | **Chưa.** Mọi mô hình của dự án có Net từ +0 đến khoảng +11 trên 564 cặp (Net 0 = tung đồng xu), và các số cao nhất trong đó không qua được phép thử độ dài. Lượt LoRA trên Qwen2.5-Coder-7B đạt Net@med +1,1 so với cổng +14 và đã đóng. | [5b](experiments/exp5_line_labels/thu_nghiem/5b_llm_audit_qwen35_9b/README.md), [5c](experiments/exp5_line_labels/thu_nghiem/5c_openvul_4b/README.md), [5e](experiments/exp5_line_labels/thu_nghiem/5e_qwen7b_tang1_probe/README.md), [5f](experiments/exp5_line_labels/thu_nghiem/5f_qwen7b_tang2_lora/README.md) |
| Gợi ý dòng hay ngữ cảnh kho mã có giúp LLM nhỏ phán mức hàm không? | **Không hơn đối chứng.** Gợi ý thật so với gợi ý ngẫu nhiên: chênh Net 0,00 [−6,74; +6,91]. Ngữ cảnh thật so với ngữ cảnh giả: +2,08 [−2,93; +7,66], trượt luật đặt trước. | [5b](experiments/exp5_line_labels/thu_nghiem/5b_llm_audit_qwen35_9b/README.md) |
| Các chỉ số toàn tập test (ROC, VD-S, F1) có tin được không? | **Phải kèm mốc độ dài.** Một luật chỉ đếm ký tự đã đạt ROC 0,8121 và VD-S 94,10%, ngang hoặc hơn mọi mô hình của dự án. | [5g](experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/README.md), [bảng F1](experiments/exp5_line_labels/thu_nghiem/_so_sanh_chung/results/fulltest_f1.md) |
| Bài toán "chỉ thân hàm" còn chỗ để làm tốt hơn không? | **Còn, tuỳ loại lỗi.** Một LLM mạnh chấm mù trên các cặp vá *sau* mốc kiến thức của nó đạt Net +37,8 đến +44,4 ở dự án ngoài nhân Linux, nhưng chỉ +6,7 đến +20,0 ở nhân Linux. Trên cặp vá *trước* mốc nó đạt +75,6, tức điểm cao trên dữ liệu cũ phần lớn là do đã thấy bản vá. | [5g](experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/README.md) |
| Mô hình mở vừa máy 15–20 GB (Qwen3.8-27B 4-bit) thì sao? | **Có tín hiệu thật đầu tiên, chưa tới cổng.** Hỏi "có lỗ hổng không" về một hàm rời: không ổn định, +2,1 trên 145 cặp vá mới. Thấy cả hai bản thì chỉ đúng bản lỗi ở 92,9–95,8% cặp (luật độ dài 87,9%; 85,0–90,0% khi bản vá ngắn hơn). Yêu cầu "sửa lỗ hổng nếu có" rồi so: Net@med +11,7 [+4,8; +18,6] trên 145 cặp mới chưa từng xem, dưới cổng +14; tín hiệu đến từ việc mô hình có sửa hay không. Đổi tên biến, hàm và bỏ chú thích, chuỗi thì việc so hai bản tụt từ 92,9% còn 71,1%, ngang một luật đếm phép kiểm: khoảng một nửa khả năng nhận ra bản vá đi qua chữ. **Hướng này đã chốt dừng (12/12/2026).** | [5m](experiments/exp5_line_labels/thu_nghiem/5m_qwen38_27b_khong_huan_luyen/README.md), [5n](experiments/exp5_line_labels/thu_nghiem/5n_so_cap_canh_nhau/README.md), [5o](experiments/exp5_line_labels/thu_nghiem/5o_sua_thu_roi_so/README.md), [5p](experiments/exp5_line_labels/thu_nghiem/5p_doi_ten_dinh_danh/README.md) |

Tóm lại: định vị dòng có kết quả dương đã qua đối chứng; phán quyết mức hàm bằng mô hình nhỏ và nhãn 0/1 đã thử nhiều cách và đều chưa vượt mốc; phép đo cho thấy bài toán vẫn còn chỗ, nhất là với lỗi "thấy tại chỗ".

**Đi tiếp thế nào:** đích đến, điều đã chắc, giả thuyết đang mở, lộ trình kèm cổng và nhật ký quyết định nằm ở [docs/DINH_HUONG.md](docs/DINH_HUONG.md). Đó là file để dựa vào khi quyết định chạy gì và dừng khi nào. Bước B1 (đo các mô hình sẵn có trên 148 cặp vá mới, thử nghiệm [5h](experiments/exp5_line_labels/thu_nghiem/5h_do_tren_cap_va_moi/README.md)) đã đo xong ngày 22/11/2026: trên 45 cặp vá mới ngoài nhân Linux, bốn mô hình đặt trước của dự án có Net@med từ −2,2 đến +6,7, so với +37,8 đến +44,4 của LLM mạnh. Bước B2 (chấm lặp lại bằng giám khảo LLM) và bước C (chưng cất lập luận) đã bỏ. Ngày 25/11/2026, hướng "phán tại chỗ" (H7) đã đo độ phủ ở D0 ([5j](experiments/exp5_line_labels/thu_nghiem/5j_phan_tai_cho/README.md), 0 CU) rồi kiểm trần trên `valid` ở D1 ([5k](experiments/exp5_line_labels/thu_nghiem/5k_kiem_tai_cho_tran/README.md), 3,18 CU): `ModernBERT-base` không hơn `TF-IDF` ở cỡ cửa sổ nào trong `W ∈ {15, 21, 31}` (khoảng tin cậy của hiệu chứa 0), kích hoạt luật dừng trước `test` và đóng hẳn H7 cùng D2. Ngày 11/12/2026 người dùng giao cho tác tử tự quyết hướng mức hàm (trần 30 CU do tác tử đặt): bước E0 ([5l](experiments/exp5_line_labels/thu_nghiem/5l_cong_cu_tinh_phu/README.md)) cho thấy Cppcheck và Semgrep OSS đặt cảnh báo trúng vùng sửa kém hơn đặt ngẫu nhiên, nên đóng hướng "công cụ tĩnh + mô hình xác minh" (H9); bước E1 ([5m](experiments/exp5_line_labels/thu_nghiem/5m_qwen38_27b_khong_huan_luyen/README.md), mô hình 27B 4-bit không huấn luyện thêm) cũng không ổn định: có suy nghĩ thì đạt +33,3 trên 45 cặp ở một lần chạy, nhưng +15,6 ở lần chạy thứ hai và +2,1 trên 145 cặp mới. Mức hàm với máy 15–20 GB và chỉ thân hàm hiện ghi là chưa giải được.

## Các thử nghiệm

Danh sách đầy đủ kèm trạng thái: [docs/THU_NGHIEM.md](docs/THU_NGHIEM.md).

| Mã | Làm gì | Trạng thái |
|---|---|---|
| exp1 | Chạy lại LineVul gốc (CodeBERT, 512 token) trên PrimeVul | xong |
| exp2 | Đổi cách đưa hàm dài vào mô hình (cắt đầu, đầu–đuôi, cửa sổ trượt, lọc dòng) | xong |
| exp3 | Huấn luyện thử trên PrimeVul; phát hiện lối tắt độ dài | xong |
| exp4 | Khảo sát SecVulEval cho nhãn dòng | xong |
| 5a | ModernBERT định vị dòng lỗi | xong, đang là mốc dòng |
| 5b | Qwen3.5-9B phán mức hàm, có gợi ý dòng và ngữ cảnh | xong, kết quả âm |
| 5c | Mô hình công khai OpenVul-4B trên 564 cặp | xong |
| 5d | Plan v2: kiểm rò rỉ và quy trình prompt mới trên OpenVul-GRPO | dừng sớm |
| 5e | Đầu dò trên Qwen2.5-Coder-7B đóng băng | xong, qua cổng cặp, trượt cổng toàn tập |
| 5f | LoRA theo cặp trên Qwen2.5-Coder-7B | đã đóng, trượt 4/5 cổng |
| 5g | LLM mạnh chấm mù và bộ cặp sau mốc kiến thức | xong phần đo |
| 5h | Đo các mô hình sẵn có trên 148 cặp vá mới (bước B1) | đã đo xong |
| 5i | Khử thành phần "đây là hàm nào" trên đặc trưng B1 (bước B3) | đã bỏ (25/11/2026) |
| 5j | Đo độ phủ hướng "phán tại chỗ" (bước D0) | xong D0 (D1 đã đóng ở 5k) |
| 5k | Kiểm trần "phán tại chỗ" quanh chỗ sửa (bước D1) | đã đóng, dừng trên `valid` |
| 5l | Công cụ tĩnh mã mở phủ chỗ sửa tới đâu (bước E0) | đã đóng, kém đặt ngẫu nhiên |
| 5m | Qwen3.8-27B 4-bit không huấn luyện thêm trên cặp vá mới (bước E1) | đã đóng, không ổn định |
| 5n | Trần so sánh cặp: 27B thấy cả hai bản (bước E3) | xong, 93–96% |
| 5o | Sửa thử rồi so (bước E4) | xong, +11,7 trên cặp mới, dưới cổng |
| 5p | Đổi tên định danh (bước E5) | xong, khoảng một nửa khả năng nhận ra bản vá đi qua chữ |

## Bản đồ thư mục

```
README.md            file này: mô tả cả dự án
AGENTS.md            quy tắc làm việc cho người và tác tử AI
docs/
  DINH_HUONG.md      la bàn: đích đến, dữ kiện, giả thuyết, lộ trình, quyết định
  THU_NGHIEM.md      mục lục mọi thử nghiệm
  BO_DO.md           các chỉ số và cách báo cáo
  SO_CU.md           sổ ngân sách Colab
  TRIEN_KHAI.md      chạy lại hai kết quả cuối: dữ liệu, lệnh, checkpoint
  nop_bai/           báo cáo Word, slide và script dựng chúng
  tai_lieu/          khảo sát bài báo liên quan
  lich_su/           tài liệu cũ, không còn cập nhật
experiments/
  exp1_.. exp4_..    các thử nghiệm đầu, mỗi cái một README
  exp5_line_labels/  mã dùng chung + thu_nghiem/5a..5p (mỗi thử nghiệm: README, PIPELINE, results)
linevul/             mã LineVul gốc (bên thứ ba, dùng cho exp1–exp3)
data/                dữ liệu tải về, không commit
```

Mỗi thử nghiệm 5a–5p có `README.md` (câu hỏi, kết quả, kết luận, hạn chế) và `PIPELINE.md` (sơ đồ, các bước, cách chạy lại). Bản đồ mã dùng chung ở [experiments/exp5_line_labels/README.md](experiments/exp5_line_labels/README.md).

## Bắt đầu

- **Đọc theo thứ tự:** file này → [docs/DINH_HUONG.md](docs/DINH_HUONG.md) → [docs/THU_NGHIEM.md](docs/THU_NGHIEM.md) → [docs/BO_DO.md](docs/BO_DO.md) → README của thử nghiệm cần xem.
- **Chạy bộ test** (máy cá nhân, không cần GPU):
  ```
  python -m unittest discover -s experiments/exp5_line_labels -p "test_*.py"
  ```
- **Chấm lại từ điểm đã lưu** (0 CU): xem mục "Chạy lại" trong `PIPELINE.md` của từng thử nghiệm.
- **Huấn luyện và suy luận** chạy trên Colab bằng `experiments/exp5_line_labels/colab/colabctl.py`; hướng dẫn ở [colab/README.md](experiments/exp5_line_labels/colab/README.md).
- **Dữ liệu** (`data/`, `inputs/*.jsonl`) không nằm trong git; cách dựng lại ghi trong `PIPELINE.md` của thử nghiệm dùng nó.
- **Tải checkpoint và bộ cặp tự thu thập** (không nằm trong git, phát hành ở [GitHub Release `v1.0-nop-bai`](https://github.com/phattnt/IE105/releases/tag/v1.0-nop-bai) cùng báo cáo và slide): `python experiments/exp5_line_labels/tai_tai_nguyen.py`.
- **Chạy lại hai kết quả cuối từ đầu** (mô hình định vị dòng 5a và cách phán hàm “sửa thử” 5o): dữ liệu, lệnh theo thứ tự, checkpoint, mã nào dùng cho gì và chỗ dễ vấp ở [docs/TRIEN_KHAI.md](docs/TRIEN_KHAI.md). Thư viện: `experiments/exp5_line_labels/requirements.txt` (máy cá nhân) và `requirements-gpu.txt` (Colab).

## Quy tắc làm việc

Tài liệu của dự án là định hướng chứ không chỉ là mô tả: thử nghiệm chạy theo lộ trình đã ghi, và kết quả về thì sửa tài liệu trước. Cách đặt cổng trước khi chạy, cách đo, nơi lưu kết quả, cách dùng Colab và cách viết tài liệu nằm ở [AGENTS.md](AGENTS.md). Đó là nguồn duy nhất; skill của Claude và rule của Antigravity chỉ trỏ về đó.
