# Tài liệu cũ (đóng băng)

Thư mục này giữ các kế hoạch, báo cáo và bàn giao viết trước ngày 22/11/2026. **Nội dung giữ nguyên, không còn cập nhật.** Dùng để tra lại lý do của một quyết định hoặc một con số gốc.

Lưu ý khi đọc:

- **Đường dẫn và liên kết trong các file này là đường dẫn cũ**, nhiều cái không còn mở được. Tra bảng "Đổi đường dẫn" bên dưới.
- **Một số kết luận đã bị thay.** Bản đang đúng là [README.md](../../README.md), [docs/THU_NGHIEM.md](../THU_NGHIEM.md) và README của từng thử nghiệm. Khi tài liệu ở đây lệch với file kết quả, tin file kết quả.
- Không sửa, không thêm file vào đây ([AGENTS.md](../../AGENTS.md), mục 3).

## Các file

| File | Là gì | Viết khi nào | Vị trí cũ | Nay xem ở |
|---|---|---|---|---|
| [README_goc_2026-11-21.md](README_goc_2026-11-21.md) | README gốc của repo | tới 21/11/2026 | `README.md` | [README.md](../../README.md) |
| [README_exp5_2026-11-21.md](README_exp5_2026-11-21.md) | README của exp5 (chủ yếu về ModernBERT) | tới 21/11/2026 | `experiments/exp5_line_labels/README.md` | [5a](../../experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/README.md) |
| [FINAL_REPORT.md](FINAL_REPORT.md) | Báo cáo tổng sau đợt 10/2026 | 10/2026 | `FINAL_REPORT.md` và `experiments/exp5_line_labels/FINAL_REPORT.md` (hai bản giống nhau, giữ một) | 5a, 5b, 5c |
| [TONG_KET_24-25_10.md](TONG_KET_24-25_10.md) | Tổng kết hai ngày 24–25/10 | 10/2026 | `experiments/exp5_line_labels/` | 5a, 5b |
| [ANALYSIS.md](ANALYSIS.md) | Phân tích kết quả ModernBERT | 10/2026 | `experiments/exp5_line_labels/` | 5a |
| [LABEL_NOISE.md](LABEL_NOISE.md) | Nhiễu nhãn dòng | 10/2026 | `experiments/exp5_line_labels/` | 5a |
| [HANDOFF.md](HANDOFF.md) | Ghi chú bàn giao giữa các phiên | 11/2026 | `HANDOFF.md` | [docs/THU_NGHIEM.md](../THU_NGHIEM.md) |
| [PLAN_V2_AUDIT_AND_DESIGN.md](PLAN_V2_AUDIT_AND_DESIGN.md) | Kế hoạch v2: kiểm toán và thiết kế prompt | 11/2026 | `experiments/exp5_line_labels/` | [5d](../../experiments/exp5_line_labels/thu_nghiem/5d_plan_v2_openvul_grpo/README.md) |
| [PLAN_V3_BREAKTHROUGH.md](PLAN_V3_BREAKTHROUGH.md) | Kế hoạch v3: đầu dò và LoRA; **chứa các cổng đặt trước** (mục 2) và sổ CU gốc (mục 6.2) | tới 21/11/2026 | `experiments/exp5_line_labels/` | [5e](../../experiments/exp5_line_labels/thu_nghiem/5e_qwen7b_tang1_probe/README.md), [5f](../../experiments/exp5_line_labels/thu_nghiem/5f_qwen7b_tang2_lora/README.md), [SO_CU.md](../SO_CU.md) |
| [repo_1_exp_digest.md](repo_1_exp_digest.md) | Tóm lược các thử nghiệm, viết khi rà soát 11/2026 | 21/11/2026 | `experiments/exp5_line_labels/research_2026-11/` | [docs/THU_NGHIEM.md](../THU_NGHIEM.md) |
| [repo_2_score_inventory.md](repo_2_score_inventory.md) | Kiểm kê các file điểm đã lưu | 21/11/2026 | `experiments/exp5_line_labels/research_2026-11/` | `paths.py` và README từng thử nghiệm |

## Đổi đường dẫn

| Đường dẫn cũ | Đường dẫn mới |
|---|---|
| `experiments/exp5_line_labels/results/<run>` | `experiments/exp5_line_labels/thu_nghiem/<thử nghiệm>/results/<run>`; thử nghiệm nào thì tra `experiments/exp5_line_labels/paths.py` |
| `experiments/exp5_line_labels/research_2026-11/` | `experiments/exp5_line_labels/thu_nghiem/5g_cham_mu_llm_manh/` |
| `research_2026-11/lit_*.md`, `experiments/exp5_line_labels/khao_sat_tai_lieu.md` | `docs/tai_lieu/` |
| `experiments/exp5_line_labels/TRANSFER_ANALYSIS.md` | `experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/TRANSFER_ANALYSIS.md` (file sinh tự động) |
| `experiments/exp5_line_labels/review/` | `experiments/exp5_line_labels/thu_nghiem/5a_modernbert_dinh_vi_dong/review/` (script dùng một lần, đường dẫn bên trong đã cũ) |
| `experiments/exp6_openvul_line_audit/` | đã xoá vì trùng: script là `experiments/exp5_line_labels/joint_rescore.py`, kết quả ở `thu_nghiem/5b_llm_audit_qwen35_9b/results/` |

Tên run sang thư mục thử nghiệm:

| Tên run bắt đầu bằng | Thử nghiệm |
|---|---|
| `slide_`, `eval_`, `pv1_`, `cmp_`, `nms_hunk_rescore`, `controls`, `leak_audit`, `pair_protocol`, ... | 5a |
| `llm_`, `b8k_`, `joint_rescore` | 5b |
| `openvul_`, `leak_audit_openvul` | 5c |
| `gd0_`, `gd1_` | 5d |
| `gd3_0_`, `gd3_1_`, `patch_taxonomy` | 5e |
| `gd3_2_` | 5f |
