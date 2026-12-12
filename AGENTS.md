# Quy tắc làm việc của dự án IE105

File này là **nguồn duy nhất** về cách chúng ta nghiên cứu trong repo này. Mọi tác tử AI (Claude Code, Antigravity, ...) và người làm đều theo cùng một bộ quy tắc. Skill của Claude (`.claude/skills/ie105-research/`) và rule của Antigravity (`.agent/rules/ie105-research.md`) chỉ trỏ về đây; **sửa quy tắc thì sửa ở file này**, không sửa ở hai nơi kia.

## 1. Dự án trong một câu

Phát hiện lỗ hổng trong hàm C/C++ và chỉ ra dòng lỗi, với điều kiện **chỉ nhìn mã nguồn** lúc suy luận: không dùng thông điệp commit, mô tả CVE, hay bản vá. Mô tả đầy đủ ở [README.md](README.md).

## 2. Tài liệu là định hướng, không chỉ là mô tả

Tài liệu trong repo là thứ ta **dựa vào để quyết định** trong lúc làm thử nghiệm: chạy gì, dừng khi nào, kết quả nghĩa là gì. Vì vậy:

- **Tài liệu đi trước, thử nghiệm đi sau.** Việc sắp làm phải là một bước trong "Lộ trình" của [docs/DINH_HUONG.md](docs/DINH_HUONG.md), có cổng và luật dừng. Chưa có thì viết vào trước với nhãn (đề xuất), người dùng duyệt, rồi mới làm.
- **Kết quả về thì sửa tài liệu trước khi làm bước sau.** Tài liệu cũ hơn kết quả là tài liệu sai, và người (hoặc tác tử) đến sau sẽ quyết định sai theo nó.
- **Việc đang làm lệch với tài liệu thì dừng.** Hoặc sửa việc, hoặc đề nghị người dùng sửa định hướng. Không âm thầm đi hướng khác.
- **Chỉ người dùng đổi được đích đến, cổng và thứ tự lộ trình.** Tác tử được đề xuất, phải ghi rõ là đề xuất.
- **Tài liệu chỉ ghi điều có file kết quả đỡ lưng**, và tách dữ kiện khỏi giả thuyết. Một dòng sai trong tài liệu định hướng tệ hơn một dòng thiếu.

| Cần biết | Mở file |
|---|---|
| **Đích đến, điều đã chắc, giả thuyết, bước tiếp theo, nhật ký quyết định** | [docs/DINH_HUONG.md](docs/DINH_HUONG.md) |
| Dự án là gì, đang ở đâu | [README.md](README.md) |
| Đã thử những gì, kết quả ra sao | [docs/THU_NGHIEM.md](docs/THU_NGHIEM.md) |
| Chỉ số nghĩa là gì, báo cáo thế nào | [docs/BO_DO.md](docs/BO_DO.md) |
| Chi tiết một thử nghiệm | `README.md` và `PIPELINE.md` trong thư mục thử nghiệm đó |
| Mã dùng chung của exp5, công cụ Colab | [experiments/exp5_line_labels/README.md](experiments/exp5_line_labels/README.md) |
| Chạy lại hai kết quả cuối từ đầu (dữ liệu, lệnh, checkpoint, chỗ dễ vấp) | [docs/TRIEN_KHAI.md](docs/TRIEN_KHAI.md) |
| Ngân sách Colab đã tiêu | [docs/SO_CU.md](docs/SO_CU.md) |
| Bài báo liên quan | [docs/tai_lieu/](docs/tai_lieu/) |
| Tài liệu cũ (không còn cập nhật) | [docs/lich_su/](docs/lich_su/README.md) |

Trước khi đề xuất một hướng mới, đọc `docs/DINH_HUONG.md` (hướng đó phục vụ giả thuyết nào, nằm ở đâu trong lộ trình) và `docs/THU_NGHIEM.md` (để không lặp lại hướng đã đóng).

## 3. File nào để ở đâu

```
README.md                      mô tả cả dự án (một file duy nhất)
AGENTS.md                      quy tắc làm việc (file này)
docs/
  DINH_HUONG.md                la bàn: đích đến, dữ kiện, giả thuyết, lộ trình, nhật ký quyết định
  THU_NGHIEM.md                mục lục mọi thử nghiệm + trạng thái
  BO_DO.md                     bộ đo
  SO_CU.md                     sổ ngân sách Colab
  TRIEN_KHAI.md                chạy lại hai kết quả cuối: dữ liệu, lệnh, checkpoint, mã nào dùng cho gì
  tai_lieu/                    khảo sát bài báo
  nop_bai/                     báo cáo Word, slide nộp môn và script dựng chúng (số chép từ file kết quả)
  lich_su/                     tài liệu cũ, đóng băng
experiments/
  exp1..exp4/                  các thử nghiệm đầu (mỗi cái có README riêng)
  exp5_line_labels/
    *.py, colab/, inputs/      mã dùng chung
    requirements*.txt          thư viện cho máy cá nhân và máy GPU
    paths.py                   bảng tra: tên run -> thư mục thử nghiệm
    thu_nghiem/
      5a_.../ ... 5o_.../      mỗi thử nghiệm: README.md, PIPELINE.md, results/
      _so_sanh_chung/          bảng so sánh nhiều thử nghiệm với nhau
      _chua_phan_loai/         run có tên chưa khớp luật nào (phải dọn ngay)
```

Quy tắc cứng:

1. **Kết quả chỉ được ghi vào `thu_nghiem/<thử nghiệm>/results/<run>`.** Trong mã, luôn lấy đường dẫn qua `paths.run_dir(<tên run>)` hoặc `paths.run_path(...)`. Không viết cứng chuỗi `results/...`.
2. **Mỗi thử nghiệm có đúng hai tài liệu:** `README.md` (câu hỏi, cách làm, kết quả, kết luận, hạn chế, danh sách run) và `PIPELINE.md` (sơ đồ, dữ liệu vào, các bước, kiểm chứng, cách chạy lại). Dùng đúng các đề mục của những thử nghiệm đã có. Mẫu để chép: `5f_qwen7b_tang2_lora`. **Ngoại lệ đã có:** `5g_cham_mu_llm_manh` để script và kết quả ngay trong thư mục của nó (không có `results/`, không có luật trong `paths.py`) và giữ thêm `KET_LUAN.md`, `NHAT_KY.md` làm hồ sơ gốc. Thử nghiệm mới không làm theo kiểu này.
3. **Không tạo file tài liệu rời** ở gốc repo hay gốc `exp5_line_labels` (kiểu `PLAN_*.md`, `REPORT_*.md`, `HANDOFF.md`). Kế hoạch và nhật ký của một thử nghiệm nằm trong thư mục của thử nghiệm đó.
4. **`docs/lich_su/` là đóng băng.** Không sửa nội dung, không thêm file mới. Cần dẫn lại thì liên kết tới.
5. **Mọi kết quả kiểm tra phải có file lưu trong repo.** Một con số chỉ nằm trong khung chat, trong thư mục tạm, hay trong log của một phiên AI thì coi như chưa có. Muốn dùng thì viết script tính lại và lưu đầu ra.
6. Không commit `data/`, `inputs/*.jsonl`, checkpoint, `colab/work/` (đã có trong `.gitignore`). Checkpoint và dữ liệu cần chia sẻ thì đưa lên GitHub Release và ghi vào `experiments/exp5_line_labels/tai_tai_nguyen.py` (kèm sha256).

## 4. Quy trình cho một thử nghiệm mới

Làm đúng thứ tự. Không nhảy bước.

0. **Tìm bước tương ứng trong lộ trình** ở `docs/DINH_HUONG.md` (mục 5). Không có thì thêm vào đó với nhãn (đề xuất): câu hỏi, giả thuyết nó thử, cổng qua, luật dừng, chi phí. Người dùng duyệt rồi mới sang bước 1.
1. **Viết câu hỏi và cổng trước.** Tạo thư mục `thu_nghiem/5x_<tên>/` với `README.md` có sẵn mục "Câu hỏi nghiên cứu", "Cách làm", và **cổng qua / luật dừng bằng con số** chép từ lộ trình (ví dụ: Net@med ≥ +14; nếu ≤ +10 thì dừng hướng này). Ghi cả đối chứng sẽ chạy cùng, và ghi sẵn **mỗi kết cục dẫn tới quyết định gì**.
2. **Thêm một luật vào `paths.py`** cho tiền tố tên run của thử nghiệm, rồi chạy bộ test.
3. **Ước lượng chi phí** (CU, thời gian, token) và ghi vào README. Hỏi người dùng trước khi tiêu CU đáng kể.
4. **Chạy thử nhỏ trên Colab** (vài chục mẫu, vài phút): kiểm không lỗi bộ nhớ, tốc độ, mất mát hợp lý, file đầu ra đúng chỗ.
5. **Chạy thật**, theo dõi bằng `mirror`. Không sửa cổng, ngưỡng, hay tập đánh giá giữa chừng.
6. **Kéo kết quả về, tắt máy ảo**, ghi một dòng vào `docs/SO_CU.md`.
7. **Viết kết quả:** điền README và PIPELINE của thử nghiệm; mỗi con số kèm liên kết tới file nguồn. Ghi rõ cổng nào qua, cổng nào trượt. Trượt thì ghi là trượt.
8. **Cập nhật định hướng trước, rồi mới tới mục lục.** Trong `docs/DINH_HUONG.md`: sửa "Điều đã chắc" (dữ kiện mới hoặc bị bác), "Giả thuyết đang mở", trạng thái của bước trong "Lộ trình", và thêm một dòng vào "Nhật ký quyết định". Sau đó sửa `docs/THU_NGHIEM.md` (một dòng: mục tiêu, kết quả chính, trạng thái) và mục "Hiện trạng" trong `README.md` gốc nếu kết luận của dự án thay đổi. Chưa xong bước này thì chưa được bắt đầu thử nghiệm kế tiếp.
9. **Commit riêng** cho thử nghiệm đó khi người dùng yêu cầu.

## 5. Quy tắc đo và diễn giải

Chi tiết ở [docs/BO_DO.md](docs/BO_DO.md). Tóm tắt những điều không được vi phạm:

- **Luôn có đối chứng độ dài.** Mọi bảng Net / xếp hạng / ROC / VD-S / F1 phải có dòng `length_only` hoặc luật độ dài tương đương. Trên PrimeVul một luật đếm ký tự đã đạt ROC 0,81.
- **Luôn báo số đã khử độ dài và nhóm PatchRemoves** bên cạnh số thô.
- **Đối chứng phải đi qua cùng xử lý với mô hình** (cùng NMS, cùng ngưỡng, cùng tập con). Gợi ý dòng thì so với gợi ý ngẫu nhiên; ngữ cảnh thật thì so với ngữ cảnh giả cùng độ dài.
- **Không chọn gì trên test.** Ngưỡng, tầng, hệ số trộn, điểm lưu đều chọn trên valid. Bảng in nhiều cấu hình trên test chỉ để tham khảo.
- **Cổng đặt trước thì giữ nguyên.** Không nới ngưỡng, không đổi chỉ số chính sau khi thấy kết quả.
- **Mô hình có tiền huấn luyện phải được kiểm trên dữ liệu sau mốc kiến thức** (148 cặp) trước khi nói nó "đọc ra" lỗi.
- **Một lượt chạy, một hạt giống là chưa đủ để kết luận dương.** Ghi rõ số hạt giống. Với giám khảo LLM, chấm lặp lại ít nhất hai lần.
- **Mẫu nhỏ thì kèm khoảng tin cậy.** So hai nhánh bằng hiệu trên cùng cặp. Khoảng tin cậy chứa 0 thì viết "chưa phân biệt được".
- **Tách bạch dữ kiện và giả thuyết.** Câu giải thích "vì sao" mà chưa có thử nghiệm tách riêng thì ghi là giả thuyết.
- **So với bài báo khác phải nêu khác biệt giao thức** (số cặp, có ngữ cảnh không, chấm bằng nhãn hay bằng LLM).

## 6. Điều kiện "chỉ mã nguồn"

Lúc suy luận và lúc đánh giá, mô hình chỉ được thấy mã của hàm (và mã khác trong repo nếu thử nghiệm ghi rõ là có ngữ cảnh). Không đưa: thông điệp commit, mô tả CVE, mã CWE, tên file vá, bản còn lại của cặp, nhãn. Khi dựng đề cho giám khảo LLM: hai bản của một cặp không chung lô, mỗi lô một phiên mới, file đáp án (`*_key.json`) không bao giờ nằm trong ngữ cảnh của giám khảo.

## 7. Chạy trên Colab

Công cụ duy nhất là `experiments/exp5_line_labels/colab/colabctl.py`; hướng dẫn ở [colab/README.md](experiments/exp5_line_labels/colab/README.md).

- **Gọi bằng đường dẫn Python đầy đủ** trong PowerShell: `& 'C:\Users\kakushi\AppData\Local\Programs\Python\Python312\python.exe' -u colabctl.py ...`. Lệnh `python` trần trong shell là bản msys, thiếu thư viện. Không bọc trong file `.cmd`.
- **Trình tự:** `new --gpu <loại>` → `start <preset>` → `mirror <preset> --down` (theo dõi, kéo kết quả, tắt máy khi xong). Việc mới thì thêm preset vào `colab/presets.py`, không gõ lệnh dài bằng tay trên máy ảo.
- **Thử nghiệm huấn luyện chạy trên Colab, không chạy trên CPU máy cá nhân**, kể cả chạy thử. Máy cá nhân chỉ dùng cho script chấm điểm thuần CPU và bộ test.
- **Lệnh chạy lâu gõ vào một tab terminal đang mở** để người dùng thấy log trực tiếp, và đọc lại tab đó thường xuyên. Mở tab trước, đợi dấu nhắc, rồi mới gõ lệnh (bảng terminal hay gửi Ctrl+C ngay sau khi gõ). Không giấu đầu ra sau `| tail`, không chỉ ghi ra file.
- **Không viết script theo dõi tạm.** Xem log của `mirror` hoặc `colabctl logs <job> -n 20` rồi tự đánh giá con số.
- **Lệnh dừng / kill đứng một mình.** Không nối `kill` với lệnh khác trong cùng một dòng, và hỏi người dùng trước khi dừng một lượt đang chạy. Nếu một lệnh bị từ chối hoặc bị ngắt, **kiểm tra trạng thái trên máy ảo** (tiến trình, log có còn tăng không) trước khi nói "chưa có gì xảy ra".
- **Máy ảo đang tính tiền phải có thứ giữ kết nối** (`mirror` hoặc `keep --down`) và phải được tắt khi việc xong. Không để máy chạy không.
- Trong Git Bash, đặt `MSYS_NO_PATHCONV=1` khi dùng `push` / `pull` với đường dẫn `/content/...`.

## 8. Viết tài liệu

- **Tiếng Việt đơn giản, câu ngắn, bảng ngắn.** Giải thích mỗi chữ viết tắt ở lần đầu xuất hiện, hoặc liên kết tới `docs/BO_DO.md`. Tên biến, tên file, tên run giữ nguyên tiếng Anh.
- **Mỗi con số đi kèm liên kết tới file trong repo chứa nó.** Không làm tròn khác nguồn. Hai nguồn lệch nhau thì nêu cả hai.
- Viết kết luận trước, chi tiết sau. Có mục "Hạn chế và điều chưa kiểm" thật, không viết cho có.
- Không dùng từ thổi phồng ("đột phá", "vượt trội") cho kết quả chưa qua cổng.
- Tài liệu sinh tự động (ví dụ `TRANSFER_ANALYSIS.md`, `fulltest_f1.md`) không sửa tay; sửa script rồi chạy lại.

## 9. Khi nhận báo cáo từ một AI khác hoặc từ phiên trước

1. Đối chiếu từng con số với file trong repo trước khi dùng. Số không tìm thấy file nguồn thì đánh dấu "chưa kiểm được" và không đưa vào tài liệu.
2. Kiểm xem con số có được chọn trên test không, đối chứng có đi qua cùng xử lý không, có trộn hai dòng khác nhau của bảng không.
3. Đánh giá **giải pháp và kết quả đã ghi**, không đánh giá cách trình bày.
4. Nếu báo cáo đề xuất bước tiếp theo, kiểm xem nó có bằng chứng trong repo hay mới là giả thuyết, rồi nói rõ điều đó với người dùng.

## 10. Mã nguồn và git

- Chạy bộ test trước khi commit: `python -m unittest discover -s experiments/exp5_line_labels -p "test_*.py"` (hiện 123 test; 2 test cần `torch` sẽ tự bỏ qua trên máy không có). `test_paths.py` kiểm luôn bố cục: run nằm đúng thư mục theo `paths.py`, không có gì trong `_chua_phan_loai`, mỗi thử nghiệm đủ README + PIPELINE, liên kết trong tài liệu chính không hỏng.
- Script chấm điểm chỉ dùng thư viện chuẩn khi có thể, để chạy được trên máy cá nhân.
- Làm việc trên nhánh, không commit thẳng vào `main`. Chỉ commit hoặc push khi người dùng yêu cầu.
- Việc nào tốn CU, xoá dữ liệu, hay dừng một lượt đang chạy đều hỏi người dùng trước.

## 11. Không còn dùng

- **Notion** (theo dõi việc bằng ticket) đã bỏ từ 22/11/2026. Trạng thái công việc nằm trong `docs/THU_NGHIEM.md` và README của từng thử nghiệm.
- Thư mục `experiments/exp5_line_labels/results/` và `experiments/exp6_openvul_line_audit/` đã bỏ; xem bảng chuyển đổi đường dẫn ở [docs/lich_su/README.md](docs/lich_su/README.md).
