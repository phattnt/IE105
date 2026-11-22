# Khảo sát bài báo liên quan

Các file ở đây là ghi chú đọc tài liệu, không phải kết quả của dự án. Số trong đó là số **của bài báo khác**, phần lớn do tác tử AI tổng hợp.

| File | Viết ngày | Nội dung | Độ dài |
|---|---|---|---:|
| [khao_sat_tai_lieu.md](khao_sat_tai_lieu.md) | 23/10/2026 | Khảo sát chung khoảng 90 bài (2021–2026) về phát hiện lỗ hổng C/C++ mức hàm và mức dòng. Bản nền; bốn file dưới bổ sung và sửa nó. | 262 dòng |
| [lit_1_primevul_pairs.md](lit_1_primevul_pairs.md) | 21/11/2026 | Kết quả của các bài khác trên cặp PrimeVul và VD-S toàn tập test. Dùng khi cần so số. | 427 dòng |
| [lit_2_ill_posed.md](lit_2_ill_posed.md) | 21/11/2026 | Bài toán "một hàm, một nhãn" có đặt đúng không; trần của mô hình chỉ thấy một hàm. | 456 dòng |
| [lit_3_training_recipes.md](lit_3_training_recipes.md) | 21/11/2026 | Công thức huấn luyện nào có tác dụng cho mô hình nhỏ (≤ 10 tỉ tham số). Nguồn của hướng "chưng cất lập luận". | 422 dòng |
| [lit_4_hybrid_context.md](lit_4_hybrid_context.md) | 21/11/2026 | Hướng lai: ngữ cảnh, truy hồi, phân tích tĩnh + LLM, đa tác tử, định vị rồi quyết định. | 292 dòng |

## Trước khi trích một con số từ đây

- **Chưa ai trong dự án đối chiếu hết với bài gốc.** Theo mục 5 của [KET_LUAN.md](../../experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/KET_LUAN.md): con số AEGIS trong `lit_1` chưa kiểm được, bảng cặp của OpenVul chưa đối chiếu nguyên văn, và `lit_1`, `lit_2`, `lit_4` chưa được người viết kết luận đọc kỹ.
- Muốn đưa một con số vào README hay [DINH_HUONG.md](../DINH_HUONG.md) thì mở bài gốc kiểm lại, và ghi rõ khác biệt giao thức (số cặp, có ngữ cảnh ngoài hàm không, chấm bằng nhãn hay bằng LLM) theo [BO_DO.md](../BO_DO.md).
- Ý tưởng lấy từ đây là **giả thuyết** cho tới khi có thử nghiệm của dự án; ghi vào mục "Giả thuyết đang mở" của `DINH_HUONG.md`, không ghi vào "Điều đã chắc".
