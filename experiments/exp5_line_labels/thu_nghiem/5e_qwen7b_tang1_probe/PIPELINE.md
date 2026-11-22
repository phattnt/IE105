# Pipeline 5e – Đầu dò trên Qwen2.5-Coder-7B đóng băng

Mọi lệnh chạy từ `experiments/exp5_line_labels/`. Việc cần GPU chạy trên Colab qua `colab/colabctl.py`, không chạy trên CPU máy cá nhân.

## Sơ đồ

```
PrimeVul (train / valid / test, bản gốc)
   │
   ├─► [1] audit_gd3_cpu.py ──► results/gd3_0_audit/         (cặp sạch, độ dài, rò rỉ)
   │
   ├─► [2] patch_taxonomy.py ─► results/patch_taxonomy/      (loại bản vá từng cặp)
   │
   └─► [3] probe_llm_t1.py
          ├─ trích trạng thái ẩn Qwen2.5-Coder-7B (tầng 13/19/23/27, last + mean)
          ├─ huấn luyện 9 đầu dò / đối chứng, chọn cấu hình trên valid
          └─ ghi điểm từng hàm ──► results/gd3_1_probe_qwen25_7b/scores/<phương pháp>/
                 │
                 ├─► [4] pair_protocol.py ──► pair_protocol_t1.json   (564 cặp)
                 └─► t1_report.md, t1_results.json                    (cặp + toàn tập test)
```

## Dữ liệu vào

| Dữ liệu | Ở đâu | Ghi chú |
|---|---|---|
| PrimeVul bản gốc | `data/primevul/` (không commit) | `primevul_{train,valid,test}.jsonl` và bản `_paired` |
| Danh sách lấy mẫu toàn tập test | `inputs/fulltest_manifest.json` | 1.126 hàm trong cặp + 131 hàm lỗi lẻ + 2.000 hàm lành lấy mẫu, trọng số 12,327 |
| 40 cặp gán tay | `results/patch_taxonomy/manual_labels_test40.json` | dùng để tách lỗi "tại chỗ" / "ngoài hàm" |

## Các bước

1. **Kiểm toán dữ liệu.** Loại cặp train trùng commit hoặc trùng nội dung với test, đo lệch độ dài, đếm dự án.
   - Script: `audit_gd3_cpu.py` · Preset Colab: `gd3_0_audit` (CPU)
   - Đầu ra: `thu_nghiem/5e_qwen7b_tang1_probe/results/gd3_0_audit/primevul_audit.{json,md}`
2. **Phân loại bản vá.** Gắn nhãn thêm/bớt mã và nhóm PatchRemoves.
   - Lệnh: `python patch_taxonomy.py --primevul ../../data/primevul --out thu_nghiem/5e_qwen7b_tang1_probe/results/patch_taxonomy`
3. **Trích đặc trưng và huấn luyện đầu dò.**
   - Script: `probe_llm_t1.py` · Preset Colab: `gd3_1_probe_qwen25_7b` (GPU L4, khoảng 57 phút trích đặc trưng)
   - Lệnh: `python colab/colabctl.py start gd3_1_probe_qwen25_7b` rồi `python colab/colabctl.py mirror gd3_1_probe_qwen25_7b`
   - Đầu ra trên máy ảo: `/content/exp5/gd3_1_probe_qwen25_7b/`; `mirror` kéo về `thu_nghiem/5e_qwen7b_tang1_probe/results/gd3_1_probe_qwen25_7b/` (do `paths.py` quyết định).
4. **Chấm theo cặp.** `pair_protocol.py` đọc `scores/<phương pháp>/primevul_test_scores.jsonl` và ghi `pair_protocol_t1.json`. Bước này nằm sẵn trong preset.

## Kiểm chứng bắt buộc

| Kiểm chứng | Xem ở đâu | Đọc số nào |
|---|---|---|
| Đối chứng chỉ độ dài | dòng `length_only` trong `t1_report.md` | xếp hạng thô 76,4% là mốc mà mọi phương pháp phải vượt một cách không nhờ độ dài |
| Khử độ dài | cột "Debias" và "LenMatched5%" | xếp hạng sau khi trừ ảnh hưởng độ dài |
| Nhóm PatchRemoves | cột "PatchRemoves" | dưới 52% nghĩa là thắng giả nhờ độ dài |
| Dự án chưa thấy | cột "Seen / Unseen" | chênh lớn nghĩa là học thuộc dự án |
| Toàn tập test | bảng 2 của `t1_report.md` | ROC khử độ dài (cổng ≥ 0,65), VD-S |

Cổng qua/dừng được đặt trước khi chạy, ghi ở mục 2 của [PLAN_V3_BREAKTHROUGH.md](../../../../docs/lich_su/PLAN_V3_BREAKTHROUGH.md).

## Chạy lại từ đầu

> `python` trong các lệnh dưới là bản Python 3.12 có đủ thư viện. Trong PowerShell gọi bằng đường dẫn đầy đủ; lệnh `python` trần trong shell là bản msys, thiếu thư viện ([AGENTS.md](../../../../AGENTS.md), mục 7).

```
python colab/colabctl.py new --gpu L4          # mở máy ảo
python colab/colabctl.py sync                  # đẩy mã
python colab/colabctl.py start gd3_0_audit
python colab/colabctl.py mirror gd3_0_audit            # đợi lượt kiểm toán (CPU, ngắn) xong; `start` chạy nền, đừng phóng hai job liền nhau
python colab/colabctl.py start gd3_1_probe_qwen25_7b
python colab/colabctl.py mirror gd3_1_probe_qwen25_7b --down   # kéo kết quả rồi tắt máy
```

Kiểm tra tên lệnh con bằng `python colab/colabctl.py --help` trước khi chạy; hướng dẫn đầy đủ ở [colab/README.md](../../colab/README.md).

## File code liên quan

| File | Vai trò |
|---|---|
| `audit_gd3_cpu.py` | kiểm toán dữ liệu GĐ 3.0 |
| `patch_taxonomy.py` | phân loại bản vá |
| `probe_llm_t1.py` | trích đặc trưng, huấn luyện đầu dò, viết báo cáo Tầng 1 |
| `pair_protocol.py` | chấm theo cặp (P-C / P-V / P-B / P-R, xếp hạng, khử độ dài) |
| `fulltest_metrics.py` | chỉ số toàn tập test có trọng số |
| `test_plan_v3_t1.py` | kiểm thử đơn vị cho Tầng 1 |
| `colab/presets.py` | định nghĩa preset `gd3_0_audit`, `gd3_1_probe_qwen25_7b` |
