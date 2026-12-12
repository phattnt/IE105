# E3: trần so sánh cặp (Qwen3.8-27B INT4 thấy cả hai bản)

File sinh tự động bởi `score_e3.py`. Không sửa tay.

Độ chính xác = % cặp mô hình chỉ đúng bản lỗi (khoảng tin cậy 95%, bootstrap trên cặp). Cột cuối: luật "bản ngắn hơn là bản lỗi" trên cùng cặp.

| Nhánh | Bộ cặp | n | Độ chính xác [CI] | Luật độ dài |
|---|---|---:|---:|---:|
| `direct` | `e7_post_190` | 190 | 92.9 [88.9, 96.3] | 87.9 |
| `direct` | `e7_post_main45` | 45 | 87.8 [77.8, 96.7] | 92.2 |
| `direct` | `e7_post_ext145` | 145 | 94.5 [90.3, 97.9] | 86.6 |
| `direct` | `e7_post_fix_shorter` | 20 | 85.0 [70.0, 100.0] | 0.0 |
| `direct` | `e7_post_fix_longer` | 164 | 94.2 [90.5, 97.6] | 100.0 |
| `direct` | `e5_post_45` | 45 | 77.8 [64.4, 88.9] | 87.8 |
| `direct` | `all_post_fix_shorter` | 25 | 76.0 [60.0, 92.0] | 0.0 |
| `direct` | thiên vị vị trí (TB điểm thô) | | 0.7489 | |
| `direct` | `e7_post_190`, xếp hạng khử độ dài | | 92.37 | |
| `cot` | `e7_post_190` | 190 | 95.8 [92.6, 98.4] | 87.9 |
| `cot` | `e7_post_main45` | 45 | 93.3 [86.7, 100.0] | 92.2 |
| `cot` | `e7_post_ext145` | 145 | 96.6 [93.1, 99.3] | 86.6 |
| `cot` | `e7_post_fix_shorter` | 20 | 90.0 [75.0, 100.0] | 0.0 |
| `cot` | `e7_post_fix_longer` | 164 | 97.6 [95.1, 99.4] | 100.0 |
| `cot` | `all_post_fix_shorter` | 20 | 90.0 [75.0, 100.0] | 0.0 |
| `cot` | thiên vị vị trí (TB điểm thô) | | 0.8086 | |
| `cot` | `e7_post_190`, xếp hạng khử độ dài | | 95.79 | |

**Kiểm cổng: `PASS`** – {"direct": {"acc": 92.9, "ci_low": 88.9, "fix_shorter_acc": 85.0, "pass": true, "le_60": false}, "cot": {"acc": 95.8, "ci_low": 92.6, "fix_shorter_acc": 90.0, "pass": true, "le_60": false}}
