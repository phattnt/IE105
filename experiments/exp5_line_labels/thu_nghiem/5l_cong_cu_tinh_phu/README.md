# 5l – Công cụ tĩnh mã nguồn mở phủ được bao nhiêu chỗ sửa (bước E0 của lộ trình)

> Trạng thái: **đã đóng (11/12/2026) – kích hoạt luật dừng, đóng H9** · tác tử duyệt và chạy theo ủy quyền của người dùng ([DINH_HUONG.md](../../../../docs/DINH_HUONG.md), nhật ký 11/12/2026) · Chi phí: ≤ 0,12 CU (máy CPU Colab, [SO_CU.md](../../../../docs/SO_CU.md)) · Kết quả: `results/`

Đây là bước **E0** trong lộ trình của [docs/DINH_HUONG.md](../../../../docs/DINH_HUONG.md) (mục 5), kiểm điều kiện sống còn của giả thuyết **H9** (phễu công cụ tĩnh + mô hình `27B` xác minh cảnh báo). Chỉ số giải thích ở [docs/BO_DO.md](../../../../docs/BO_DO.md).

## Câu hỏi nghiên cứu

Cppcheck và Semgrep OSS (gói luật mở `c/lang`) có đặt cảnh báo trúng vùng sửa của bản lỗi nhiều hơn hẳn một bộ đặt cảnh báo ngẫu nhiên cùng số lượng không? Nếu không, một mô hình xác minh cảnh báo (bước E2) không có gì để xác minh, và H9 đóng trước khi tiêu GPU.

Câu phụ: chỉ dùng công cụ tĩnh làm bộ phán mức hàm ("hàm có ≥ 1 cảnh báo thì có lỗi") thì Net là bao nhiêu, cạnh luật độ dài?

## Cách làm

Mọi định nghĩa dưới đây chốt **trước khi chạy công cụ lần nào**. Không chỉnh cờ, luật hay định nghĩa sau khi thấy số.

**Dữ liệu (hai nhóm, báo tách riêng, không gộp):**

| Nhóm | Số cặp | Công cụ thấy gì |
|---|---:|---|
| `all_post_90` = `e7_post` (45) + `e5_post` (45) | 90 | **nguyên file** từ `5g_cham_mu_llm_manh/cache_files/` (bản vá). Bản lỗi dựng bằng cách thay đúng chuỗi `func_f` bằng `func_v` trong file. Đuôi file lấy từ trường `path` của `inputs/post_cutoff_148_pairs.jsonl` (`.c`, `.cpp`, `.cc`), không dùng đuôi `.post.c`. |
| `primevul_test` | 564 | chỉ **thân hàm rời** (`inputs/pv_test_pairs.jsonl`), mỗi hàm một file. PrimeVul không ghi ngôn ngữ: đuôi `.cpp` nếu thân hàm có `::`, `template <`, `class ` hoặc `namespace `, còn lại `.c`. |

58 cặp trước mốc (`e5_pre`, `e7_pre`) không có file nguyên trong bộ nhớ đệm nên không dùng.

**Công cụ (cấu hình cố định):**

1. `Cppcheck` (bản `apt` của máy Colab, ghi phiên bản khi chạy): `--enable=warning,style,performance,portability --inconclusive --force --inline-suppr`, trần 300 giây mỗi file. Mức `strict` = severity `error` hoặc `warning`; mức `all` = mọi severity trừ `information` (thông báo của chính công cụ như thiếu include).
2. `Semgrep OSS` (bản `pip` mới nhất, ghi phiên bản), chạy `--metrics=off` không đăng nhập, gói luật `c/lang/` của `semgrep/semgrep-rules` ghim commit `8eb1ac1eaf0926a8b0434a68552f74edcda40db4` (05/12/2026). Mức `strict` = `ERROR` hoặc `WARNING`; mức `all` = thêm `INFO`. Luật `c/lang` chỉ khai báo ngôn ngữ C nên **không chạy trên file `.cpp`/`.cc`**: đây là giới hạn thật của Semgrep OSS, được báo chứ không lách.
3. Hợp hai công cụ (`union`).

Chỉ giữ cảnh báo có dòng nằm **trong thân hàm đích**. Báo tỉ lệ file mà công cụ báo lỗi phân tích (Cppcheck `syntaxError` / `internalAstError` / quá giờ; Semgrep mục `errors`) theo từng nhóm.

**Chỗ sửa trên bản lỗi:** lấy từ `_line_hunk_geometry` của [audit_d0_local.py](../../audit_d0_local.py) (cùng cách D0 và D1 dùng): mỗi hunk có dòng đầu và dòng cuối ở bản lỗi; hunk chỉ thêm dòng thì neo ở dòng bản lỗi tại chỗ chèn. Cặp không có hunk thực chất (tầm thường) vẫn được tính, luôn là "không trúng".

**Hai định nghĩa "trúng" (trên bản lỗi):**

- `W31` (**chỉ số chính**): có một dòng cảnh báo cách một hunk không quá 15 dòng (từ `start − 15` tới `end + 15`).
- `Hunk±2`: có một dòng cảnh báo cách một hunk không quá 2 dòng.

**Độ phủ và đối chứng ngẫu nhiên:** độ phủ = tỉ lệ cặp có "trúng". Với mỗi hàm lỗi có `k` dòng bị cảnh báo (khác nhau), đối chứng đặt `k` dòng ngẫu nhiên, không lặp, vào các dòng mã của hàm (bỏ dòng trống, dòng chỉ chú thích và dòng chỉ có dấu ngoặc theo `label_noise.line_kinds`), 20 hạt giống. `excess_coverage = độ phủ công cụ − trung bình độ phủ ngẫu nhiên`, khoảng tin cậy 95% bằng bootstrap 2.000 lần trên cặp.

**Công cụ làm bộ phán mức hàm:** điểm của một hàm = số dòng bị cảnh báo. Báo `P-C / P-V / P-B / P-R` và Net ở ngưỡng "≥ 1 cảnh báo" (`Net@t0`), và `Net@med` (ngưỡng trung vị), qua `compute_pair_eval` như mọi thử nghiệm từ 5e. Đối chứng độ dài trên cùng cặp: `chars_longer`, `chars_shorter`. (`length_only` là hồi quy đơn điệu theo độ dài, nên trên cặp nó cho đúng số của một trong hai luật này; không báo riêng.)

**File kiểm chứng lưu kèm:** kiểm khớp `90/90` file đệm (tìm thấy đúng một lần `func_f` trong file), bảng ngày commit của 148 cặp so với ngày phát hành `Qwen3.8-27B` (14/08/2026), phiên bản công cụ, dòng lệnh, thời gian chạy.

## Cổng qua, luật dừng và quyết định theo từng kết cục

Chép từ bước E0 ở [DINH_HUONG.md](../../../../docs/DINH_HUONG.md) mục 5. Điều tác tử chốt thêm theo ủy quyền (11/12/2026, trước khi chạy): chỉ số chính đo ở **mức `all`** (H9 dùng mô hình lọc báo nhầm, nên độ phủ quan trọng hơn độ chính xác của công cụ), trên `union`, vùng `W31`, ước lượng điểm.

| Kết cục (chỉ số chính, trên `all_post_90` **hoặc** `e7_post`) | Quyết định |
|---|---|
| `excess_coverage ≥ 30%` ở ít nhất một nhóm | **Qua.** Mở E2 (công cụ + `27B` xác minh) sau E1, kèm A2 (thêm cặp sau mốc) trước khi chốt cổng so sánh. |
| `excess_coverage < 20%` ở **cả hai** nhóm | **Luật dừng.** Đóng hẳn H9, không làm E2. E1 vẫn chạy (H8 không phụ thuộc E0), rút gọn còn nhánh rẻ nếu cần. |
| Từ 20% tới dưới 30% | Trước đây "báo người dùng". Theo ủy quyền: tác tử ghi số và lý do vào DINH_HUONG.md, mặc định **không** mở E2 cho tới khi E1 có số (E2 phải hơn E1, nên E1 là mốc bắt buộc). |

`primevul_test` chỉ để báo, không đặt cổng (thân hàm rời, công cụ thiếu ngữ cảnh file).

## Chi phí

| Việc | Máy | Ước lượng |
|---|---|---:|
| Dựng file đầu vào, kiểm khớp, bảng ngày commit | máy cá nhân | 0 CU |
| Cài Cppcheck + Semgrep, chạy hai công cụ trên 180 file nguyên + 1.128 hàm rời | máy CPU Colab (`exp5cpu`) | 0,01–0,05 CU (dưới 1 giờ) |
| Chấm điểm, đối chứng ngẫu nhiên, bootstrap | máy cá nhân | 0 CU |

## Kết quả chính

**Luật dừng kích hoạt.** Chỉ số chính (hợp hai công cụ, mức `all`, vùng `W31`) là **âm**: công cụ đặt cảnh báo trúng vùng sửa *ít hơn* một bộ đặt ngẫu nhiên cùng số cảnh báo ([e0_report.md](results/e0_report/e0_report.md), mục 1).

| Nhóm | Độ phủ công cụ | Độ phủ ngẫu nhiên | `excess_coverage` [CI 95%] | Cổng |
|---|---:|---:|---:|---|
| `all_post_90` (90 cặp) | 17,8% | 23,2% | **−5,44** [−10,4; −0,8] | < 20 |
| `e7_post` (45 cặp) | 28,9% | 36,7% | **−7,78** [−16,4; +0,3] | < 20 |
| `primevul_test` (564 cặp, chỉ báo) | 26,2% | 31,0% | −4,8 [−7,3; −2,4] | – |

Không cách đo nào cứu được: ở `Hunk±2`, và ở mức `strict` của từng công cụ, mọi `excess_coverage` trên `e7_post` và `all_post_90` nằm trong −9,4 tới +3,1 điểm, khoảng tin cậy đều chứa 0 hoặc nằm dưới 0 ([e0_report.md](results/e0_report/e0_report.md), mục 2).

**Công cụ không phân biệt bản lỗi với bản vá.** Trên `e7_post`, hợp hai công cụ báo 55,6% hàm lỗi và 57,8% hàm vá; không cặp nào chỉ bản lỗi bị báo (`P-C` = 0,0). Net@t0 là −2,2 [−6,7; +0,0] trên `e7_post` và −1,1 [−2,7; +0,3] trên 564 cặp PrimeVul; luật `chars_shorter` cùng cặp đạt Net@med +2,2 và +1,8 ([e0_report.md](results/e0_report/e0_report.md), mục 3).

**Vì sao (dữ kiện mô tả, chưa có thử nghiệm tách riêng):** trên 90 cặp sau mốc, cảnh báo trong thân hàm đích chủ yếu là luật phong cách: `variableScope` 46, `insecure-use-memset` 30 (Semgrep báo mọi `memset`), `ignoredReturnValue` 16, `unreadVariable` 15 trong tổng 170 cảnh báo (`warnings.jsonl` của [e0_tools](results/e0_tools/)). Mức `strict` (lỗi thật theo công cụ) gần như không bắn: Cppcheck `strict` báo 4,4% hàm `e7_post`, 0% hàm `e5_post`.

**Độ phủ phân tích** ([e0_report.md](results/e0_report/e0_report.md), mục 4): không file nào quá 300 giây. Cppcheck báo lỗi phân tích ở 44/90 file `e5_post` (macro của nhân Linux) và 12/90 file `e7_post`. Semgrep không quét 26/180 file nguyên và 286/1.128 hàm PrimeVul vì là C++.

## Kết luận

- **Đóng H9 theo đúng luật dừng đặt trước.** Phễu "công cụ tĩnh mã mở → mô hình xác minh" không có chỗ dựa trên dữ liệu của dự án: với cấu hình đã chốt, Cppcheck và Semgrep OSS không đặt cảnh báo gần chỗ sửa hơn ngẫu nhiên, nên bước xác minh (E2) không có gì để xác minh. Không chạy E2, chưa tiêu CU GPU nào cho H9.
- Kết quả này chỉ nói về hai công cụ mở với cấu hình mặc định nói trên. Nó không nói gì về công cụ thương mại, CodeQL, hay luật viết riêng cho từng loại lỗi.

## Hạn chế và điều chưa kiểm

- Chỉ 90 cặp sau mốc có file nguyên; `e7_post` chỉ 45 cặp. Khoảng tin cậy của `e7_post` chạm 0 ở cận trên, nhưng cách xa ngưỡng dừng 20 điểm.
- File nguyên không kèm header của dự án: Cppcheck thiếu định nghĩa macro (rõ nhất ở nhân Linux), Semgrep phân tích một phần (`PartialParsing`) ở 120/180 file.
- Không thử CodeQL (cần build được dự án) hay gói luật Semgrep Pro.
- Đuôi file của PrimeVul là đoán; Semgrep không chạy trên 143 cặp đoán là C++.

## Các lần chạy

| Run | Là gì | Trạng thái |
|---|---|---|
| `e0_inputs` | file đầu vào, kiểm khớp file đệm (90/90), bảng ngày commit (máy cá nhân) | xong ([match_check.json](results/e0_inputs/match_check.json), [commit_dates.md](results/e0_inputs/commit_dates.md)) |
| `e0_tools` | đầu ra thô và đã chuẩn hoá của Cppcheck 2.13.0, Semgrep 1.189.0 (máy CPU Colab, 632 giây) | xong ([tool_meta.json](results/e0_tools/tool_meta.json)) |
| `e0_report` | độ phủ, đối chứng ngẫu nhiên, Net, kiểm cổng (máy cá nhân) | xong ([e0_report.md](results/e0_report/e0_report.md)) |
| `smoke_e0` | chạy thử 5 cặp mỗi nhóm (2 lượt; lượt 1 hỏng vì máy không có `ensurepip`) | lưu tạm ở `colab/work/smoke/`, không nằm trong `results/` |

## Đọc thêm

- Lộ trình và cổng: [docs/DINH_HUONG.md](../../../../docs/DINH_HUONG.md), mục 5 (E0–E2) và giả thuyết H9.
- Bằng chứng ngoài dự án cho họ phương pháp này: [lit_4](../../../../docs/tai_lieu/lit_4_hybrid_context.md) mục 3.
- Quy trình: [PIPELINE.md](PIPELINE.md).
