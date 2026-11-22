---
name: ie105-research
description: Cách nghiên cứu trong repo IE105 (phát hiện lỗ hổng C/C++ chỉ từ mã nguồn). Dùng mỗi khi làm việc trong repo này - đề xuất hoặc chạy thử nghiệm, chấm điểm, đọc hay viết kết quả, viết README/PIPELINE, chạy Colab bằng colabctl, kiểm báo cáo của một AI khác, hoặc khi người dùng hỏi "đã thử gì", "kết quả ra sao", "bước tiếp theo".
---

# Nghiên cứu trong repo IE105

Quy tắc của dự án nằm ở **một nơi duy nhất**: `AGENTS.md` ở gốc repo. File skill này không chứa quy tắc, chỉ nói phải đọc gì. Nếu cần đổi quy tắc, sửa `AGENTS.md`, không sửa ở đây.

## Việc phải làm trước

1. Đọc `AGENTS.md` (toàn bộ, khoảng 130 dòng) nếu nó chưa có trong ngữ cảnh.
2. Đọc `docs/THU_NGHIEM.md` trước khi đề xuất bất kỳ hướng nào, để không lặp lại hướng đã đóng.
3. Đọc `docs/BO_DO.md` trước khi báo hoặc diễn giải một con số.
4. Làm việc với thử nghiệm nào thì đọc `README.md` và `PIPELINE.md` trong thư mục của nó (`experiments/exp5_line_labels/thu_nghiem/<mã>/`).

## Tự kiểm trước khi trả lời người dùng

- Mỗi con số tôi nêu có file trong repo chứa nó không? Không có thì nói rõ "chưa kiểm được".
- Bảng có dòng đối chứng độ dài và đối chứng cùng xử lý chưa?
- Có gì được chọn trên test không? Cổng có bị đổi sau khi thấy kết quả không?
- Kết quả mới đã nằm trong `thu_nghiem/<mã>/results/` (lấy đường dẫn qua `paths.py`) chưa?
- Đã cập nhật README của thử nghiệm và một dòng trong `docs/THU_NGHIEM.md` chưa? Có tiêu CU thì đã ghi `docs/SO_CU.md` chưa?
- Việc sắp làm có tốn CU, xoá dữ liệu hay dừng một lượt đang chạy không? Có thì hỏi người dùng trước.

Viết cho người dùng bằng tiếng Việt đơn giản, câu ngắn, kết luận trước.
