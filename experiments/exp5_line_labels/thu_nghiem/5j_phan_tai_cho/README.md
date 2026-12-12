# 5j – Đo độ phủ và chọn đơn vị cho hướng "phán tại chỗ" (bước D0 của lộ trình)

> Trạng thái: **đã xong (D0, 0 CU, 25/11/2026) – luật dừng không kích hoạt**, chọn đơn vị `window_31` trên `train + valid`; chờ duyệt D1 · Kết quả lưu ở: `results/d0_audit/`

Đây là bước **D0** trong lộ trình của [docs/DINH_HUONG.md](../../../../docs/DINH_HUONG.md) (mục 5), đo độ phủ thực tế và điều kiện thiết kế cho giả thuyết **H7** ("phán tại chỗ, không phán cả hàm"). Giải thích chỉ số dùng chung ở [docs/BO_DO.md](../../../../docs/BO_DO.md).

## Câu hỏi nghiên cứu

Trước khi tiêu GPU để huấn luyện bộ kiểm tại chỗ ở D1:

1. Phân bố loại bản vá, số hunk, và khoảng cách từ phép kiểm mới thêm tới câu lệnh sử dụng biến của nó là bao nhiêu trên PrimeVul và 148 cặp vá mới?
2. Giữa **cửa sổ W dòng liên tiếp** và **lát cắt ngược (backward slice)** xuất phát từ một câu lệnh nguy hiểm, đơn vị nào giữ được phép kiểm ở xa tốt hơn trên `train` và `valid`? Bao nhiêu phần trăm cặp là "cặp cục bộ" theo đơn vị được chọn?
3. Có bao nhiêu phần trăm cặp mà phép kiểm mới thêm chỉ so sánh biến với hằng số hoặc kích thước/biến cục bộ nhìn thấy ngay trong hàm (phục vụ đánh giá tiềm năng nhánh Z3 sau này)?
4. Trên đủ 564 cặp test PrimeVul (gồm cả 207 cặp bản vá chỉ thêm dòng `add_only`) và 148 cặp mới, độ phủ và số neo trung bình K của từng nguồn neo (`eval_pv1_best`, `pv1_anch`, trích câu lệnh nguy hiểm từ cú pháp, và các đối chứng `longest_nms_r3`, `random_nms_r3`) là bao nhiêu?

## Cách làm (tóm tắt)

- Chạy thuần CPU, chỉ dùng thư viện chuẩn Python (`audit_d0_local.py`), **0 CU**, không chạy mô hình ngôn ngữ.
- **Dữ liệu đo:** PrimeVul `train` (4.354 cặp), `valid` (562 cặp), `test` (564 cặp) và 148 cặp vá mới (`inputs/post_cutoff_148_pairs.jsonl`, gồm `e7_post`, `e5_pre`, `e5_post` mỗi nhóm 45 cặp, `e7_pre` 13 cặp).
- **Điểm dòng sẵn có:** `eval_pv1_best` và `pv1_anch` ([5a](../5a_modernbert_dinh_vi_dong/README.md)) trên 564 cặp `test`; `b1_modernbert_pv1` trên 148 cặp mới. Toàn bộ 564/564 cặp test và 148/148 cặp mới khớp 100% ([d0_run.log](results/d0_audit/d0_run.log)).
- **Không chọn gì trên `test`:** việc chọn đơn vị (lát cắt ngược hay cửa sổ W), cỡ W và chốt định nghĩa "cặp cục bộ" chỉ thực hiện trên `train` và `valid`. Do `inputs/valid_pairs.jsonl` không có sẵn `line_scores` trên đĩa (0/1.124 dòng có điểm), D0 chỉ báo số đo nguồn neo trên `test` và 148 cặp mới, không chọn nguồn neo hay K trên `test`.
- Mọi nguồn neo qua cùng xử lý NMS `r=3` (`diverse_topk_order`), kể cả đối chứng `longest_nms_r3` và `random_nms_r3` (20 hạt giống).

## Luật dừng và quyết định theo từng kết cục

Chép từ bước D0 của [docs/DINH_HUONG.md](../../../../docs/DINH_HUONG.md) (mục 5). D0 **chỉ là phép đo, không có cổng qua**.

> Luật dừng: cặp cục bộ (theo đơn vị đã chọn) < 1/3 của 564 cặp test → báo người dùng trước khi sang D1 (ý này chỉ phủ thiểu số).

| Kết cục | Quyết định |
|---|---|
| Cặp cục bộ ≥ 1/3 của 564 cặp test (≥ 188/564) | Luật dừng không kích hoạt. Chốt đơn vị và định nghĩa "cặp cục bộ" trước khi thiết kế tiếp D1. |
| Cặp cục bộ < 1/3 của 564 cặp test (< 188/564) | Kích hoạt luật dừng: báo người dùng rằng H7 chỉ phủ thiểu số trước khi xin duyệt D1. |
| Bộ trích lát cắt ngược tự viết hỏng rõ rệt (rỗng > 30% cặp hoặc chiếm > 70% thân hàm) | Dừng trước khi kết luận; sửa lại bộ trích hoặc bàn lại thiết kế đơn vị cắt. |

**Kết quả kiểm luật dừng:** trên 564 cặp test, cặp cục bộ theo đơn vị đã chọn (`window_31`) đạt **459/564 (81,4%)** ([d0_report.md](results/d0_audit/d0_report.md)) → **không kích hoạt** (theo lát cắt ngược cũng là **365/564 = 64,7%**). Bộ trích lát cắt ngược có tỷ lệ rỗng **0,0%** và trung vị độ dài **7–9 dòng** ([d0_summary.json](results/d0_audit/d0_summary.json)).

## Chi phí ước lượng và chi phí thật

- **0 CU** (chạy script Python thuần thư viện chuẩn trên CPU máy cá nhân trong `925,1` giây, [d0_run.log](results/d0_audit/d0_run.log)).

## Kết quả chính

Nguồn của mọi con số dưới đây: [d0_report.md](results/d0_audit/d0_report.md) và [d0_summary.json](results/d0_audit/d0_summary.json) (nhật ký đầy đủ ở [d0_run.log](results/d0_audit/d0_run.log), ví dụ soát tay ở [d0_examples.md](results/d0_audit/d0_examples.md)).

### 1. Chọn đơn vị và cỡ cửa sổ trên `train` + `valid` (không nhìn `test`)

| Cỡ W | `train` gọn hunk (%) | `valid` gọn hunk (%) | `train` giữ guard (%) | `valid` giữ guard (%) | Nguồn |
|---:|---:|---:|---:|---:|---|
| 11 | 64,0 | 64,4 | 76,2 | 81,2 | [d0_report.md](results/d0_audit/d0_report.md) |
| 15 | 68,9 | 69,2 | 84,3 | 86,9 | [d0_report.md](results/d0_audit/d0_report.md) |
| 21 | 73,2 | 74,9 | 90,1 | 90,2 | [d0_report.md](results/d0_audit/d0_report.md) |
| **31 (chọn)** | **78,2** | **81,0** | **94,1** | **92,9** | [d0_report.md](results/d0_audit/d0_report.md) |
| 41 | 82,4 | 84,3 | 95,8 | 95,8 | [d0_report.md](results/d0_audit/d0_report.md) |
| Lát cắt ngược | – | – | 62,9 | 61,9 | [d0_report.md](results/d0_audit/d0_report.md) |

- Khoảng cách từ phép kiểm thêm vào đến câu lệnh dùng biến của nó (`guard → use`) nhỏ hơn giả định ban đầu: **trung vị 3,0 dòng** ở cả 4 tập, p75 **4–7 dòng**, p90 **9–11 dòng** ([d0_report.md](results/d0_audit/d0_report.md)).
- Theo luật chọn đặt trước trên `train + valid`, **`W = 31`** là ngưỡng nhỏ nhất đạt ≥ 75% `window_hunk_local` trên cả `train` (`78,2%`) và `valid` (`81,0%`); đồng thời cửa sổ `W = 31` giữ được phép kiểm ở **`94,1%` (train)** và **`92,9%` (valid)** so với **`62,9%` / `61,9%`** của lát cắt ngược thuần stdlib. Do đó đơn vị chọn là **`window_31`**, định nghĩa "cặp cục bộ" là `non_trivial AND all patch hunks span <= 31 lines` ([d0_run.log](results/d0_audit/d0_run.log)).

**Phần thân hàm lỗi mà cửa sổ W dòng phủ** ([d0_winfrac.md](results/d0_audit/d0_winfrac.md), [d0_winfrac.json](results/d0_audit/d0_winfrac.json); tỷ lệ phủ = `min(1, W / số_dòng_hàm_lỗi)`):

| Chỉ số | `train` (4.354) | `valid` (562) | `test` (564) | `post148` (148) | `e7_post` (45) |
|---|---:|---:|---:|---:|---:|
| Trung vị số dòng của hàm lỗi | 72,0 | 63,0 | 73,0 | 66,0 | 83 |
| Hàm ≤ 31 dòng (phủ trọn 100%) | 22,6% | 27,6% | 23,2% | 25,7% | 17,8% |
| Phần hàm W = 31 phủ (trung vị) | 43,1% | 49,2% | 42,5% | 47,0% | 37,3% |
| Phần hàm W = 21 phủ (trung vị) | 29,2% | 33,3% | 28,8% | 31,8% | 25,3% |
| Phần hàm W = 15 phủ (trung vị) | 20,8% | 23,8% | 20,5% | 22,7% | 18,1% |

Ghi chú về độ rộng cửa sổ: `W = 31` phủ gần một nửa thân hàm (và phủ trọn khoảng một phần tư số hàm), nên ở bước D1 tiếp theo (`5k`) sẽ so `W ∈ {15, 21, 31}` trên `valid` thay vì giữ cứng `W = 31`.

### 2. Phân loại bản vá, lát cắt ngược và độ phủ Z3

| Chỉ số | `train` (4.354) | `valid` (562) | `test` (564) | 148 cặp mới | `e7_post` (45) | Nguồn |
|---|---:|---:|---:|---:|---:|---|
| Chỉ thêm dòng (`add_only`) | 32,6% | 33,5% | 36,3% | 35,1% | 28,9% | [d0_report.md](results/d0_audit/d0_report.md) |
| Chỉ thay / hỗn hợp (`modify` = replace + mixed) | 62,0% | 63,2% | 58,2% | 56,1% | 66,7% | [d0_summary.json](results/d0_audit/d0_summary.json) |
| Chỉ xoá dòng (`del_only`) | 2,0% | 0,9% | 2,5% | 2,0% | 0,0% | [d0_report.md](results/d0_audit/d0_report.md) |
| Tầm thường (`trivial`) | 3,4% | 2,5% | 3,0% | 6,8% | 4,4% | [d0_report.md](results/d0_audit/d0_report.md) |
| Bản vá 1 hunk | 54,6% | 52,7% | 58,5% | 68,2% | 60,0% | [d0_report.md](results/d0_audit/d0_report.md), [d0_summary.json](results/d0_audit/d0_summary.json) |
| Có thêm phép kiểm (`adds_guard`) | 62,0% | 63,5% | 63,8% | 61,5% | 64,4% | [d0_report.md](results/d0_audit/d0_report.md) |
| Khoảng cách `guard → use` (trung vị / p90) | 3,0 / 10,0 | 3,0 / 9,0 | 3,0 / 11,0 | 3,0 / 10,0 | 3,0 / 10,0 | [d0_report.md](results/d0_audit/d0_report.md), [d0_summary.json](results/d0_audit/d0_summary.json) |
| Cặp cục bộ (`window_31`) | 78,2% | 81,0% | **81,4%** | 83,8% | 80,0% | [d0_summary.json](results/d0_audit/d0_summary.json) |
| Lát cắt từ sink AST phủ chỗ sửa (`any_hunk`) | 67,1% | 67,4% | 64,7% | 70,9% | **80,0%** | [d0_report.md](results/d0_audit/d0_report.md) |
| Lát cắt giữ được phép kiểm (`slice_keeps_guard`) | 62,9% | 61,9% | 62,5% | 65,9% | **82,8%** | [d0_report.md](results/d0_audit/d0_report.md), [d0_summary.json](results/d0_audit/d0_summary.json) |
| Lát cắt bản vá nhiều ký tự hơn bản lỗi | 49,9% | 50,2% | 48,2% | 61,2% | 68,8% | [d0_report.md](results/d0_audit/d0_report.md), [d0_summary.json](results/d0_audit/d0_summary.json) |
| Z3: phép kiểm chỉ so hằng / kích thước cục bộ | 19,5% | 16,0% | 17,9% | 17,6% | 11,1% | [d0_report.md](results/d0_audit/d0_report.md) |
| Z3: cả hai vế nội hàm (`both_sides_local`) | 12,4% | 9,4% | **10,1%** | **10,8%** | **6,7%** | [d0_report.md](results/d0_audit/d0_report.md) |

- Nhóm nguyên nhân phổ biến nhất khiến phép kiểm không hợp Z3 nội hàm trên 360 cặp có `adds_guard` ở `test`: so sánh hai biến chưa biết (`compares_two_vars`: 219), dùng trường struct (`uses_field`: 159), gọi hàm ngoài trong điều kiện (`uses_callee`: 139), macro chưa biết (`uses_macro`: 87) ([d0_summary.json](results/d0_audit/d0_summary.json)).

### 3. Độ phủ nguồn neo (NMS r=3, không chọn gì trên `test`)

Trên 564 cặp test (tách theo quy ước nhãn dòng của `5a`: `357` cặp `changed` có `flaw_lines` và `207` cặp không có `flaw_lines`; lưu ý `205` là số cặp `kind = add_only` theo phân loại bản vá `patch_taxonomy`, còn `207` gồm thêm các cặp tầm thường / không sửa dòng code trong bản lỗi) và 148 cặp mới (`94 changed + 54 add_only`):

| Tập | Nguồn neo (NMS r=3) | Hunk±2 Top-3 `all` | Hunk±2 Top-3 `changed` / `add_only` | `win_31` Top-3 `all` | `slice_hit_from_f` Top-3 `all` | Nguồn |
|---|---|---:|---|---:|---:|---|
| `test` (564) | `longest_nms_r3` (đối chứng) | 41,7 | 42,9 / 39,6 | 75,7 | 52,8 | [d0_report.md](results/d0_audit/d0_report.md), [d0_summary.json](results/d0_audit/d0_summary.json) |
| `test` (564) | `random_nms_r3_20seeds` (đối chứng) | 42,2 | 42,5 / 41,5 | 76,0 | 53,5 | [d0_report.md](results/d0_audit/d0_report.md), [d0_summary.json](results/d0_audit/d0_summary.json) |
| `test` (564) | `ast_sinks_all` (xếp thứ tự đầu hàm) | 44,1 | 42,3 / 47,3 | 67,9 | 36,3 | [d0_report.md](results/d0_audit/d0_report.md), [d0_summary.json](results/d0_audit/d0_summary.json) |
| `test` (564) | `eval_pv1_best_nms_r3` | **52,7** | **56,3** / 46,4 | **78,4** | 58,9 | [d0_report.md](results/d0_audit/d0_report.md), [d0_summary.json](results/d0_audit/d0_summary.json) |
| `test` (564) | `eval_pv1_best_ast_sinks_nms_r3` | 48,4 | 48,5 / 48,3 | 77,5 | 55,1 | [d0_report.md](results/d0_audit/d0_report.md), [d0_summary.json](results/d0_audit/d0_summary.json) |
| `test` (564) | `pv1_anch_nms_r3` | 50,5 | 54,3 / 44,0 | 75,4 | **61,7** | [d0_report.md](results/d0_audit/d0_report.md), [d0_summary.json](results/d0_audit/d0_summary.json) |
| `post148` (148) | `longest_nms_r3` (đối chứng) | 37,2 | 36,2 / 38,9 | 78,4 | 55,4 | [d0_report.md](results/d0_audit/d0_report.md), [d0_summary.json](results/d0_audit/d0_summary.json) |
| `post148` (148) | `random_nms_r3_20seeds` (đối chứng) | 40,8 | 39,7 / 42,8 | 80,6 | 54,1 | [d0_report.md](results/d0_audit/d0_report.md), [d0_summary.json](results/d0_audit/d0_summary.json) |
| `post148` (148) | `eval_pv1_best_nms_r3` | **52,0** | **52,1 / 51,9** | **83,8** | **68,9** | [d0_report.md](results/d0_audit/d0_report.md), [d0_summary.json](results/d0_audit/d0_summary.json) |

- Số câu lệnh nguy hiểm (sink AST) mỗi hàm có trung vị **11** (`p75 = 26`, `p90 = 53` trên test; `5,3%` hàm có 0 sink AST; [d0_report.md](results/d0_audit/d0_report.md), [d0_summary.json](results/d0_audit/d0_summary.json)). Nếu không giới hạn K và cắt lát từ toàn bộ sink AST, tỷ lệ phủ chỗ sửa đạt `64,7%` (`test`) và `70,9%` (`post148`).
- Trên `eval_pv1_best_nms_r3` Top-5, Hunk±2 đạt `66,8%` (`test`, gồm `64,3%` trên `add_only`) và `72,3%` (`post148`, gồm `66,7%` trên `add_only`) ([d0_report.md](results/d0_audit/d0_report.md)).

## Kết luận

1. **H7 có độ phủ rộng, không kích hoạt luật dừng:** trên PrimeVul test, **81,4%** (`459/564`) cặp gói gọn mọi hunk trong `window_31` (và **64,7%** nằm trong lát cắt ngược của một sink AST).
2. **Phần lớn phép kiểm thêm vào nằm rất gần câu lệnh dùng biến:** trung vị `3,0` dòng, p90 `9–11` dòng. Vì vậy trên `train + valid`, cửa sổ `W = 31` giữ được **92,9–94,1%** phép kiểm (hơn mức **61,9–62,9%** của lát cắt ngược thuần regex/stdlib hiện tại).
3. **Nhánh Z3 nội hàm chỉ phủ thiểu số hẹp:** chỉ **10,1%** cặp test (`6,7% = 3/45` ở `e7_post`) có cả phép kiểm lẫn vế còn lại hoàn toàn nội hàm — củng cố quyết định chưa đưa Z3 vào lộ trình.
4. **Bộ định vị `eval_pv1_best` phủ cả nhóm `add_only` tốt hơn đối chứng ở Hunk±2 (`46,4%` so với `39,6–41,5%` ở Top-3 test; `51,9%` so với `38,9–42,8%` trên `post148`)**, dù vẫn thấp hơn nhóm `changed` (`56,3%`). Riêng ở `add_only` của test, luật không học `ast_sinks_all` (sink AST xếp theo thứ tự trong hàm) đạt `47,3%`, nhỉnh hơn bộ định vị (`46,4%`); trên `post148` thì bộ định vị cao hơn (`51,9%` so với `44,4%`, [d0_report.md](results/d0_audit/d0_report.md) mục 5). Chưa có khoảng tin cậy cho hai hiệu này. Lọc điểm `5a` xuống chỉ giữ sink AST làm giảm độ phủ Hunk±2 (`48,4%` so với `52,7%`).
5. **Chú ý cho D1–D2:** với cửa sổ `W = 31`, 3 cửa sổ mỗi hàm phủ rộng tới ~93 dòng nên đối chứng ngẫu nhiên / dòng dài nhất cũng đạt `75,7–76,0%` (`win_31` Top-3). Vì vậy ở D1 cần cân nhắc giữa cửa sổ gọn hơn (`W = 15` hoặc `21`, vẫn giữ `84–90%` phép kiểm) hoặc sửa các trường hợp lát cắt ngược bị hụt (macro thoát sớm, `switch/case`), và D2 bắt buộc giữ đối chứng `K` vị trí ngẫu nhiên.

## Hạn chế và điều chưa kiểm

- **Lát cắt ngược thuần stdlib là heuristic regex, không phải bộ phân tích AST/PDG đầy đủ:** trên `d0_examples.md`, lát cắt hụt phép kiểm ở một số mẫu có macro thoát sớm (`DBUG_RETURN(1)`), `goto`, nhánh `switch/case` khác độ sâu ngoặc, hoặc hàm dài chạm trần `32` dòng thân hàm. Vì vậy con số `61,9–62,9%` đo *bộ cắt hiện tại*, chưa phải trần của lát cắt ngược nói chung.
- **Chưa có điểm dòng `eval_pv1_best` và `pv1_anch` trên tập `valid`** (`inputs/valid_pairs.jsonl` lưu `line_scores: []`), nên D0 chưa thể chọn nguồn neo hay số neo `K` trên `valid`; việc chọn này để thực hiện trên `valid` trước D2.
- **Cách tính đối xứng ở lát cắt (`48,2%` lát cắt bản vá dài hơn bản lỗi về ký tự trên test)** một phần do giới hạn ngân sách `32` dòng hoặc chọn dòng bao bọc khác nhau; riêng trên `post148` tỷ lệ này vẫn là `61,2%` (`68,8%` trên `e7_post`), tức D1 vẫn bắt buộc phải có đối chứng độ dài của chính đơn vị cắt/cửa sổ.
- **Phân loại Z3 là heuristic từ biểu thức điều kiện và khai báo mảng cục bộ:** chưa phân tích con trỏ bí danh (aliasing) hay theo dõi định nghĩa hằng `#define` trong file ngoài hàm.
- **D0 không tiêu GPU và không huấn luyện bộ kiểm.** Bộ kiểm được huấn luyện sau đó ở bước D1 ([5k](../5k_kiem_tai_cho_tran/README.md)); D1 dừng trên `valid` và D2 đã đóng.

## Các lần chạy

| Thư mục trong `results/` | Là gì | File nên mở trước |
|---|---|---|
| `d0_audit/` | Toàn bộ phép đo D0 (0 CU, CPU máy cá nhân, 25/11/2026) | `d0_report.md`, `d0_winfrac.md`, `d0_summary.json`, `d0_run.log`, `d0_examples.md` |

Chi tiết từng cặp lưu ở [d0_pairs_test.jsonl](results/d0_audit/d0_pairs_test.jsonl) và [d0_pairs_post148.jsonl](results/d0_audit/d0_pairs_post148.jsonl).

## Đọc thêm

- Lộ trình và giả thuyết H7: [docs/DINH_HUONG.md](../../../../docs/DINH_HUONG.md).
- Quy trình chạy và tái lập: [PIPELINE.md](PIPELINE.md).
