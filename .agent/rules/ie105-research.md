---
trigger: always_on
description: Quy tắc nghiên cứu của repo IE105 - trỏ về AGENTS.md
---

# Quy tắc nghiên cứu IE105

Quy tắc của dự án nằm ở **một nơi duy nhất**: [AGENTS.md](../../AGENTS.md) ở gốc repo. File này không chứa quy tắc, chỉ nói phải đọc gì. Nếu cần đổi quy tắc, sửa `AGENTS.md`, không sửa ở đây.

Trước khi làm bất cứ việc gì trong repo:

1. Đọc toàn bộ `AGENTS.md` và làm theo.
2. Đọc `docs/THU_NGHIEM.md` trước khi đề xuất một hướng, để không lặp lại hướng đã đóng.
3. Đọc `docs/BO_DO.md` trước khi báo hoặc diễn giải một con số.
4. Làm việc với thử nghiệm nào thì đọc `README.md` và `PIPELINE.md` trong thư mục của nó (`experiments/exp5_line_labels/thu_nghiem/<mã>/`).

Trước khi trả lời người dùng, tự kiểm: mỗi con số có file nguồn trong repo; bảng có đối chứng độ dài; không chọn gì trên test; kết quả đã lưu đúng thư mục qua `paths.py`; tài liệu của thử nghiệm và `docs/THU_NGHIEM.md` đã được cập nhật; việc tốn CU, xoá dữ liệu hay dừng một lượt chạy đã hỏi người dùng.
