# Báo cáo và slide nộp môn

File `.docx` và `.pptx` ở đây **do script sinh ra**. Không sửa tay: sửa script rồi dựng lại. Mọi số chép từ file kết quả trong repo; nguồn ghi ở chú thích bảng, hình và trong [DINH_HUONG.md](../DINH_HUONG.md).

| File | Là gì |
|---|---|
| `IE105_bao_cao.docx` | báo cáo Word (sinh bởi `tao_bao_cao.js`) |
| `IE105_trinh_bay.pptx` | slide trình bày, có ghi chú cho người nói (sinh bởi `tao_slide.js`) |
| `ve_bieu_do.py` | vẽ hình cho báo cáo vào `hinh/` |
| `kiem_bo_cuc_slide.py` | soát bố cục slide khi máy không có PowerPoint/LibreOffice |
| `dong_goi.py` | đóng gói mã nguồn và bộ cặp vá tự thu vào `data/nop_bai/` để nộp |

## Trình bày báo cáo

Theo bố cục báo cáo đồ án môn học thường dùng ở UIT và quy chuẩn trình bày văn bản tiếng Việt. Không tìm thấy quy định định dạng chính thức của UIT cho đồ án môn học, nên lề lấy trong khoảng của Nghị định 30/2020/NĐ-CP. Nếu khoa hoặc giảng viên có mẫu riêng, sửa các hằng `SZ`, `LINE`, `MARGIN` ở đầu `tao_bao_cao.js`.

| Mục | Quy cách |
|---|---|
| Khổ giấy, lề | A4; trên 2 cm, dưới 2 cm, trái 3 cm, phải 2 cm |
| Chữ | Times New Roman 13; giãn dòng 1,5; cách đoạn 6 pt; căn đều, thụt đầu dòng 1 cm |
| Tiêu đề | Chương: 14 đậm, in hoa, căn giữa, sang trang mới; mục 1.1: 13 đậm; mục 1.1.1: 13 đậm nghiêng |
| Bảng, hình | Chữ trong bảng 12; tên bảng ở trên, tên hình ở dưới, đánh số theo chương (Bảng 2.1, Hình 3.1) |
| Số trang | Bìa không đánh số; phần đầu i, ii, …; nội dung 1, 2, … ở giữa chân trang |
| Thứ tự | Bìa → Lời cảm ơn → Nhận xét của giảng viên → Mục lục → Danh mục hình → Danh mục bảng → Danh mục từ viết tắt → Bảng thuật ngữ → Tóm tắt → Chương 1–5 → Tài liệu tham khảo → Phụ lục A–C |

**Thông tin bìa** (khoa, tên môn, lớp IE105.R12, giảng viên, bốn thành viên và MSSV) nằm trong biến `INFO` ở đầu `tao_bao_cao.js`; slide tiêu đề ghi cùng thông tin trong `tao_slide.js`. Nếu thêm chỗ nào ghi `«…»`, chỗ đó được tô vàng trong file Word để dễ thấy. Logo trường chưa có trong repo; chèn tay vào bìa nếu cần.

Mục lục, danh mục hình và danh mục bảng là trường tự động: mở file trong Word, chọn Update Field (hoặc Ctrl+A rồi F9) để điền số trang.

## Thuật ngữ trong báo cáo

Báo cáo và slide dùng thuật ngữ tiếng Việt thống nhất với bảng thuật ngữ ở phần đầu báo cáo. Tài liệu nội bộ của dự án (`docs/DINH_HUONG.md`, README các thử nghiệm) dùng tên ngắn hơn; khi chép nội dung sang báo cáo, đổi theo bảng dưới.

| Tài liệu nội bộ | Báo cáo, slide |
|---|---|
| bản vá (khi nói về phiên bản hàm sau khi vá) | bản đã vá; “bản vá” chỉ dùng cho phần thay đổi (patch) |
| phán hàm, phán mức hàm | phát hiện ở mức hàm, phân loại hàm |
| phán tại chỗ | phán đoán cục bộ (tránh “đánh giá”, vốn dùng cho việc chấm điểm) |
| cổng, luật dừng, vùng giữa | ngưỡng đạt, điều kiện dừng, vùng chưa kết luận |
| hạt giống | seed |
| đầu dò | probe |
| hỏi thẳng, có suy nghĩ | hỏi trực tiếp, có suy luận |
| mốc kiến thức | mốc giới hạn kiến thức |
| cặp vá mới, cặp sau mốc | cặp mới (vá sau mốc); bộ 148 cặp gồm cả 58 cặp vá trước mốc nên gọi là “148 cặp tự thu thập” |
| trần | giới hạn trên |
| luật độ dài | quy tắc độ dài |
| khử độ dài, xếp hạng cặp | khử ảnh hưởng độ dài, tỉ lệ xếp đúng cặp |
| chấm mù; đọc ra, nhớ ra | đánh giá mù; tự phát hiện, nhớ lại |
| sửa thử rồi so; so hai bản | tự sửa rồi so sánh; so sánh hai phiên bản |
| thí điểm, lượt đủ | chạy thử, lượt chạy đầy đủ |
| đi qua cùng xử lý | được xử lý theo cùng quy trình với mô hình |
| chưa từng xem (bộ ext) | giữ riêng để kiểm tra; phép kiểm tra độc lập |
| giữ được trên dữ liệu mới | duy trì trên dữ liệu mới / dữ liệu chưa dùng để huấn luyện |
| ROC (một con số) | ROC-AUC |
| train, valid, test | tập huấn luyện, tập kiểm định, tập kiểm thử |
| nén 4-bit | lượng tử hoá 4-bit |

## Mạch chuyện

Đề tài LineVul → chạy lại và tìm ra bảy vấn đề → vì sao tách hai bài toán (dòng, hàm) → mức dòng: kết quả dương → mức hàm: các hướng đã đóng → nút thắt và cách hỏi “sửa nếu có lỗi” → kết quả cuối → hạn chế, hướng tiếp. Hai file dùng cùng mạch; báo cáo có thêm phụ lục nhật ký, chi phí, mã nguồn.

## Dựng lại (PowerShell, từ gốc repo)

```powershell
$py = 'C:\Users\kakushi\AppData\Local\Programs\Python\Python312\python.exe'
& $py docs/nop_bai/ve_bieu_do.py
```

Cần Node.js và hai gói `docx` 9.x, `pptxgenjs` 4.x, cài vào một thư mục ngoài repo (ví dụ `npm install docx@9.16.2 pptxgenjs@4.0.1` trong thư mục đó):

```powershell
$env:NODE_PATH = '<thư mục đã cài>\node_modules'
node docs/nop_bai/tao_bao_cao.js
node docs/nop_bai/tao_slide.js
```

`tao_slide.js` đọc thêm biến `SKILL` (thư mục skill pptx có `scripts/apply_theme.js`) để ghi màu theme; thiếu thì vẫn ra file, chỉ khác màu theme mặc định.

**Phong cách slide:** tối giản, nền trắng, chỉ dùng font Calibri. Mỗi slide một ý, số liệu lớn, chi tiết và nguồn đầy đủ nằm trong ghi chú người nói. Màu có nghĩa cố định: xanh ngọc là mức dòng hoặc kết quả đạt, hổ phách là mức hàm hoặc điểm cần chú ý, xám là đối chứng. Slide không dùng bảng hay biểu đồ của PowerPoint, vì hàng bảng tự giãn và nhãn biểu đồ tự xếp lại khi mở, dễ đè lên chữ khác (lỗi của bản trước). So sánh được vẽ bằng thanh hình học có kích thước cố định (hàm `hbars`). Số và đơn vị (`13 điểm`, `145 cặp`) được nối bằng dấu cách không ngắt để không bị tách dòng.

Soát bố cục slide sau mỗi lần dựng. Script ngắt dòng bằng đúng font Calibri và cỡ chữ, tính cả khoảng cách đoạn và thụt đầu dòng, rồi báo chữ tràn hộp, chữ đè chữ, chữ cắt ngang hình hay đường kẻ, chữ sát nhau, chữ sát lề hay chân trang. Trả mã thoát 1 nếu có cảnh báo; ảnh dựng gần đúng lưu vào thư mục chỉ định:

```powershell
& $py docs/nop_bai/kiem_bo_cuc_slide.py docs/nop_bai/IE105_trinh_bay.pptx $env:TEMP\ie105_slide
```

## Phát hành

Báo cáo, slide, checkpoint mô hình định vị dòng và bộ cặp tự thu thập được đính kèm ở [GitHub Release `v1.0-nop-bai`](https://github.com/phattnt/IE105/releases/tag/v1.0-nop-bai). Checkpoint và bộ cặp tải bằng `python experiments/exp5_line_labels/tai_tai_nguyen.py` (xem [docs/TRIEN_KHAI.md](../TRIEN_KHAI.md), mục 0).

## Khi có kết quả mới

Bản ngày 12/12/2026 đã gồm thử nghiệm cuối cùng (5p) và quyết định chốt hướng dùng mô hình 27B. Nếu sau này có kết quả mới: cập nhật [DINH_HUONG.md](../DINH_HUONG.md) và README của thử nghiệm trước, rồi sửa `tao_bao_cao.js` (Bảng 3.3, chương 4, chương 5) và `tao_slide.js`, dựng lại và tạo bản phát hành mới.
