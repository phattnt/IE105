# 5k – Kiểm tra trần của hướng "phán tại chỗ" khi biết đúng chỗ sửa (bước D1 của lộ trình)

> Trạng thái: **đã đóng (25/11/2026)** – kích hoạt luật dừng trên `valid` (`D1_VALID_STOP`, không chấm `test`, bỏ `s1`, đóng hẳn giả thuyết H7) · Tổng chi phí: **3,18 CU** (L4, dưới trần 5,0 CU) · Kết quả: `results/`

Đây là bước **D1** trong lộ trình của [docs/DINH_HUONG.md](../../../../docs/DINH_HUONG.md) (mục 5), thử giả thuyết **H7** ở điều kiện trần (cửa sổ đặt quanh chỗ sửa lấy từ `diff`). Giải thích chỉ số dùng chung ở [docs/BO_DO.md](../../../../docs/BO_DO.md).

## Câu hỏi nghiên cứu

Khi đã cắt gọn đầu vào về đúng vùng chỗ sửa (vị trí lấy từ bản vá — **chỉ là phép thử trần**, không dùng lúc suy luận thật), một bộ kiểm nhỏ (`ModernBERT-base`) học từ cặp cửa sổ bản lỗi / bản vá cộng mẫu phản thực có tách được bản lỗi khỏi bản vá, vượt qua cả lối tắt độ dài, từ vựng bản vá (`TF-IDF`), ba luật kiểm guard của [5a](../5a_modernbert_dinh_vi_dong/README.md), phép thử chèn phép kiểm giả, và phép đo `"max nền"` trong cùng hàm không?

- Nếu có: H7 được ủng hộ ở mức trần; đáng để chuyển sang bước D2 (cả chuỗi không nhìn diff).
- Nếu không: dù biết đúng chỗ sửa mà bộ kiểm vẫn không hơn đếm từ hoặc luật guard, đóng hẳn hướng H7 theo đúng luật dừng.

## Cách làm (tóm tắt)

Thiết kế đặt trước dưới đây giải quyết hai điểm đã thấy sau D0 ([5j](../5j_phan_tai_cho/README.md)): (i) cửa sổ `W = 31` phủ trung vị `42,5%–49,2%` thân hàm ([d0_winfrac.md](../5j_phan_tai_cho/results/d0_audit/d0_winfrac.md)) nên dễ bị pha loãng như phán cả hàm, còn `W = 15` và `21` vẫn giữ `84%–90%` phép kiểm; (ii) cặp nhiều hunk phải xử lý đồng nhất giữa các cỡ cửa sổ.

- **Đơn vị, luật chọn `W ∈ {15, 21, 31}` trên `valid` và luật 2 hạt giống (không chọn gì trên `test`):**
  - Chạy **hạt giống 1 (`s0`)** cho cả ba cỡ cửa sổ `W ∈ {15, 21, 31}` trên `train`.
  - Trên `valid` (562 cặp), chỉ xét các mức `W` vượt **cả `TF-IDF` lẫn luật độ dài ký tự/token của chính cửa sổ** về `Net@med` (trên ước lượng điểm).
  - Trong các mức `W` đạt điều kiện đó, chọn **một `W` duy nhất** có `Net@med` mức cửa sổ cao nhất trên `valid` (báo kèm `d`, `d_z`, tương quan hai bản `ρ`, và `"max nền"` cho cả 3 mức `W` trên `valid` để tiện chẩn đoán).
  - **Nếu không `W` nào vượt cả hai đối chứng trên `valid` → dừng luôn trước `test`, đóng hẳn H7.** Không chấm `test`, báo người dùng.
  - Khi đã chọn được `W`, chấm **đúng một lần** trên `test` (564 cặp) với `W` đó của `s0`.
  - **Hạt giống thứ 2 (`s1`):** nếu `s0` qua toàn bộ cổng test, chạy lại đúng `W` và cấu hình đó với hạt giống 2 (`s1`, **không chọn lại `W`**); phải qua cổng ở **cả hai hạt giống (`s0` và `s1`)** mới kết luận dương. Nếu chạy thử `d1_smoke` cho thấy tốc độ chậm hơn dự kiến khiến tổng chi phí có nguy cơ sát/vượt trần `5,0 CU`, dừng lại hỏi người dùng trước khi chạy `s1`.
- **Xử lý cặp nhiều hunk và 17 cặp tầm thường (Phương án A — áp giống hệt cho `W = 15, 21, 31`, cho mô hình và mọi đối chứng):**
  - Giữ đủ **564 cặp `test`** (và 562 cặp `valid`) khi chấm cổng để giữ nguyên cỡ mẫu so với `5a–5h`.
  - Với các cặp tầm thường (`17/564 = 3,0%` trên `test`; `14/562 = 2,5%` trên `valid`, [d0_report.md](../5j_phan_tai_cho/results/d0_audit/d0_report.md)) không có hunk thực chất: dùng **hunk diff thô đầu tiên** làm tâm cửa sổ (hai bản gần như giống hệt nên điểm xấp xỉ hoà, không thiên vị phương pháp nào), đồng thời **báo thêm bảng tách riêng 547 cặp không tầm thường (`non_trivial`)**. Trên `train`, loại 149 cặp tầm thường để không nhiễu nhãn.
  - Với mỗi cặp không tầm thường, các hunk có khoảng cách dòng `≤ W // 2` được gộp thành một vùng; mỗi vùng trích một cửa sổ `W` dòng đặt quanh tâm vùng. Điểm mức cửa sổ của một bản hàm là **`max`** qua các cửa sổ vùng đó (nên mọi cỡ `W` luôn đánh giá trên đủ 564 cặp `test` và 562 cặp `valid`).
  - **Báo riêng nhóm cặp chỉ có 1 hunk (`330/564 = 58,5%` trên `test`, [d0_report.md](../5j_phan_tai_cho/results/d0_audit/d0_report.md))** để kiểm tra xem phép lấy `max` qua nhiều vùng có kéo lệch `Net@med` hay không.
  - Lúc huấn luyện trên `train`: lấy cặp cửa sổ theo từng vùng hunk không tầm thường; nếu một cặp đã có vùng sửa logic/phép kiểm thì bỏ qua vùng chỉ thêm/sửa khai báo biến trần.
- **Mô hình và hàm mất mát:** `ModernBERT-base` (cùng họ với [5a](../5a_modernbert_dinh_vi_dong/README.md)), tinh chỉnh với mất mát theo cặp (`pairwise margin / logistic ranking` ép điểm cửa sổ lỗi > cửa sổ vá) cộng `BCE` theo nhãn 0/1; chọn checkpoint theo `valid`.
- **Dữ liệu huấn luyện phản thực và mẫu đối xứng nhãn 0 (sinh bằng cây cú pháp/regex AST trên CPU, không dùng LLM thầy; cân bằng tần suất biến đổi giữa nhãn 0 và nhãn 1):**
  1. *Cặp cửa sổ thật từ `train`* (loại 149 cặp tầm thường): cửa sổ bản lỗi = `1`, cùng vị trí ở bản vá = `0`.
  2. *Chèn phép kiểm trên biến không liên quan — đối xứng cả hai nhãn:*
     - Định nghĩa chặt "biến không liên quan": biến cục bộ hoặc tham số có sẵn trong hàm nhưng **không xuất hiện ở bất kỳ dòng nào của diff (cả hai bản)** và **không xuất hiện trong phạm vi ±3 dòng quanh mỗi hunk** (vì khoảng cách `guard → use` có trung vị 3 dòng).
     - Mẫu dùng lúc `train`: phép kiểm đơn so với `0`/`NULL` (`if (<var> == 0) <ret>;` hoặc `if (<var> < 0) <ret>;`), với `<ret>` khớp đúng kiểu trả về của hàm (`void` → `return;`, con trỏ `*` → `return NULL;`, số nguyên → `return -1;` / `return 0;`).
     - Chèn vào cửa sổ **bản lỗi → nhãn `1`**; chèn **chính phép kiểm đó** vào cửa sổ **bản vá → nhãn `0`** (tránh lối tắt "trông như mã chèn tự động = lỗi").
  3. *Phép kiểm thiếu vế → nhãn `1`:* rút gọn điều kiện ghép `&&` / `||` từ phép kiểm thật của bản vá (giữ một vế) để tạo mẫu vá thiếu.
  4. *Viết lại điều kiện tương đương — đối xứng cả hai nhãn:*
     - **Không** đảo thứ tự hai vế của `&&` / `||` (tránh phá đánh giá đoản mạch trong C, ví dụ `p != NULL && p->len > 0`).
     - Chỉ áp hai phép biến đổi an toàn có điều kiện: (a) đảo hai vế phép so sánh (`a < b` ↔ `b > a`, `a == NULL` ↔ `NULL == a`) **chỉ khi** cả hai vế không có lời gọi hàm, `++`/`--`, hay phép gán đơn `=`; (b) thay `a < b` ↔ `!(a >= b)` **chỉ với số nguyên hoặc con trỏ** (loại trừ biểu thức `float`/`double` để tránh sai khác khi gặp `NaN`).
     - Áp cùng các phép viết lại này lên cả điều kiện của **bản vá (nhãn `0`)** lẫn điều kiện có sẵn trong **cửa sổ bản lỗi (nhãn `1`)** với **tần suất ngang nhau** (tránh lối tắt "kiểu Yoda / `!(...)` = an toàn").
  5. *Cửa sổ nền hàm lành ngoài cặp trong `primevul_train.jsonl` → nhãn `0`:*
     - Không dùng điểm `5a` trên `train` (là điểm trong mẫu). Neo bằng **câu lệnh nguy hiểm trích từ cú pháp/AST** (`audit_d0_local.py`), tỉ lệ **tối đa 1 cửa sổ nền cho mỗi cặp `train`**, **ưu tiên chọn hàm lành cùng trường `project`** trong `primevul_train.jsonl` nếu có.
- **Đối chứng đi qua cùng tập cửa sổ và cùng phép gộp `max`:**
  1. *Độ dài cửa sổ (ký tự và số token):* `chars_shorter` và hồi quy `length_only` (khớp trên cửa sổ `train`).
  2. *Từ vựng bản vá (`TF-IDF`):* `word + char n-gram` + hồi quy logistic khớp trên cửa sổ `train`, chọn `C` trên `valid`.
  3. *Ba luật không học của `guard_audit.py` ([5a](../5a_modernbert_dinh_vi_dong/README.md)):* `neg_guard_count`, `guard_density`, `unguarded_max` tính trực tiếp trên chính các cửa sổ hunk.
  4. *Cửa sổ ở vị trí ngẫu nhiên:* chạy cùng bộ kiểm trên cửa sổ đặt ngẫu nhiên trong hàm (20 hạt giống).
- **Phép thử chèn phép kiểm giả trên `test` (chốt cứng 3 mẫu cố định, chạy cả 3 mẫu trên đủ 564 cặp và báo riêng từng mẫu):**
  - Dùng biến phụ không liên quan theo đúng định nghĩa chặt ở trên (không xuất hiện trong diff và trong phạm vi ±3 dòng quanh mỗi hunk), `<ret>` khớp kiểu trả về của hàm:
    1. *Mẫu 1:* `if (<var> > INT_MAX) { <ret>; }` (gần họ `train` dạng `if` so sánh rồi `return`, là phép thử mức nhẹ).
    2. *Mẫu 2:* `assert(<var> != 0);` (cú pháp `assert`, khác hẳn `if ... return`).
    3. *Mẫu 3:* `if (sizeof(<var>) == 0) { errno = EINVAL; <ret>; }` (không xảy ra trong C thật nhưng mang từ vựng hay gặp ở bản vá như `errno = EINVAL`, là phép thử gắt cho lối tắt từ vựng).
  - Chạy **cả 3 mẫu độc lập trên đủ 564 cặp `test`**, báo kết quả riêng cho từng mẫu; yêu cầu **cả 3 mẫu** đều làm `Net@med` giảm không quá một nửa.
- **Phép đo `"max nền"` (điều kiện cần cho D2):**
  - Chạy suy luận `eval_pv1_best` trên `1.124` hàm `valid` trong cùng lần mở máy L4 để có điểm neo đầy đủ cho cả `valid` và `test` (nhất quán cho D2).
  - Với mỗi hàm trong cặp, lấy `max` giữa điểm cửa sổ chỗ sửa và điểm của **`K_bg = 3` cửa sổ nền** trích quanh Top-3 neo không trùng vùng từ `eval_pv1_best + NMS r=3` (báo thêm `K_bg = 5` để tham khảo).
- **Chấm thêm 148 cặp vá mới:** lấy `296` cửa sổ quanh diff và báo Net@med, d, `d_z`, tương quan hai bản `ρ` tách riêng cho `e7_post`, `e5_post`, `e7_pre`, `e5_pre` (không đặt cổng trên 148 cặp ở bước này).

## Cổng qua, luật dừng và quyết định theo từng kết cục

Chép và chốt từ bước D1 trong [docs/DINH_HUONG.md](../../../../docs/DINH_HUONG.md) (mục 5); không sửa ngưỡng khi đã chạy. Cổng mức `test` chỉ áp cho **`W` đã chọn trên `valid` ở hạt giống 1 (`s0`)**, và phải **qua ở cả hai hạt giống (`s0` và `s1`)**.

| Kết cục | Quyết định |
|---|---|
| Trên `valid` (`s0`): không `W ∈ {15, 21, 31}` nào vượt cả `TF-IDF` và độ dài cửa sổ về `Net@med` | **Dừng trước `test`, đóng hẳn H7.** Không chấm `test`, không chạy `s1`, báo người dùng. |
| Trên 564 cặp `test` (mức cửa sổ, giữ đủ 564 cặp với hunk thô cho 17 cặp tầm thường; báo riêng 547 `non_trivial` và 330 cặp 1 hunk), đạt **ở cả `s0` và `s1`**: Net@med ≥ **+25** **và** PatchRemoves ≥ **58%** **và** hơn **cả luật độ dài cửa sổ (ký tự/token), `TF-IDF` lẫn cả ba luật `guard_audit.py`** (CI 95% của hiệu không chứa 0) **và** cả 3 mẫu phép kiểm giả đều làm Net@med giảm không quá một nửa **và** Net@med theo `"max nền"` ≥ **+14** | **Qua cổng D1.** Xin duyệt chuyển sang bước D2 (chạy cả chuỗi không nhìn diff). |
| Net@med mức cửa sổ từ **+14** đến dưới **+25**, hoặc `"max nền"` **< +14** (nhưng đã hơn luật độ dài, `TF-IDF` và luật guard), hoặc `s1` trượt cổng dù `s0` đạt | **Không qua cổng D1.** Không sang D2; báo người dùng kèm phân tích (hụt ở hạt giống nào, tương quan `ρ` hai bản theo từng `W`, bảng 547 `non_trivial` và 1 hunk). |
| Net@med mức cửa sổ **< +14**, hoặc không hơn luật độ dài cửa sổ / `TF-IDF` / ba luật `guard_audit.py` | **Luật dừng.** Đóng hẳn H7, không chạy D2. |

## Chi phí (ước lượng và thực tế trên Colab L4)

Căn cứ giá L4 `1,94 CU/giờ` và số dư trước khi chạy `233,60 CU` trong [docs/SO_CU.md](../../../../docs/SO_CU.md):

| Khoản việc | Máy | Ước lượng | Ghi chú / cơ sở |
|---|---|---:|---|
| Chuẩn bị cửa sổ, mẫu phản thực/đối xứng, đối chứng `TF-IDF` / độ dài / `guard_audit` | máy cá nhân (CPU) | **0 CU** | chạy nội bộ trước khi lên Colab |
| Chấm `eval_pv1_best` trên `1.124` hàm `valid` | Colab L4 | ~0,2–0,5 CU | **ước lượng** theo [5h](../5h_do_tren_cap_va_moi/README.md) (`~0,2 CU` khi ghép chung phiên; `~0,5 CU` nếu chạy lẻ tính cả khởi động máy và đẩy điểm lưu 299 MB — chưa phải số đo thực) |
| Chạy thử kỹ thuật (`d1_smoke`, 200 cặp, 1 epoch) | Colab L4 | ~0,3 CU | tải trọng số + kiểm loss / VRAM / tốc độ thực tế |
| Huấn luyện + chấm `s0` cho 3 mức `W ∈ {15, 21, 31}` (`bf16`) | Colab L4 | ~1,8–2,7 CU | đầu vào ngắn (15–31 dòng), chọn `W` trên `valid` rồi chấm `test` 1 lần |
| Chạy hạt giống thứ 2 (`s1`) với đúng `W` đã chọn (chỉ chạy nếu `s0` qua cổng) | Colab L4 | ~0,7–1,0 CU | không chọn lại `W`; **nếu tốc độ sau `d1_smoke` chậm hơn dự kiến thì dừng hỏi trước khi chạy `s1`** |
| **Tổng ước lượng** | **Colab L4** | **3,0–4,5 CU** | **trần đề xuất: 5,0 CU** (chạm trần hoặc tốc độ sau `d1_smoke` kém dự kiến thì dừng hỏi) |

**Chi phí thực tế đã tiêu** ([docs/SO_CU.md](../../../../docs/SO_CU.md)):

| Lượt trên `exp5d1` (L4, 25/11/2026) | Việc | Số dư (CU) | Đã tiêu |
|---|---|---:|---:|
| Lần 1 (07:54–08:01) | `d1_smoke` v1 (phát hiện cảnh báo VRAM ở batch cố định, sửa token-bucketing trước khi chạy lại) | 233,60 → 233,41 | **0,19 CU** |
| Lần 2 (08:05–09:26) | `d1_smoke` v2 + `d1_valid_5a_lines` (`1.124` hàm `valid`) + `d1_s0` (`W ∈ {15, 21, 31}`, dừng trên `valid`, tắt VM sạch) | 233,41 → 230,42 | **2,99 CU** |
| **Tổng thực tế D1** | **0 máy ảo còn mở; `s1` và `test` không chạy** | **còn 230,42 CU** | **3,18 CU** |

## Kết quả chính

**Luật dừng đặt trước trên `valid` đã kích hoạt (`D1_VALID_STOP`)** ([selection_result.json](results/d1_s0_select/selection_result.json), [d1_report.md](results/d1_s0_select/d1_report.md)). Trong ba cỡ cửa sổ `W ∈ {15, 21, 31}` ở hạt giống 1 (`s0`), không mức `W` nào vượt **cả `TF-IDF` lẫn độ dài cửa sổ** về `Net@med` trên `valid` (`562` cặp). Tập `test` (`564` cặp) và `148` cặp mới **không bị chấm**, hạt giống 2 (`s1`) **bị bỏ**, và hướng **H7 đóng hẳn**.

### 1. Dữ liệu huấn luyện phản thực và điểm dòng `valid`

- Dữ liệu CPU ([d1_data_audit.json](results/d1_cpu_baselines/d1_data_audit.json)): từ `4.354` cặp `train`, giữ `4.200` cặp và loại `154` cặp tầm thường (`149` theo `patch_taxonomy`, `5` cặp `0` hunk). Tập `valid` có `562` cặp (`14` tầm thường); `test` có `564` cặp (`17` tầm thường, `330` cặp 1 hunk).
- Số mẫu huấn luyện cho `W = 15 / 21 / 31`: `real_pair` `6.458 / 5.882 / 5.418`; `sym_unrelated_guard` `4.595 / 4.265 / 3.984`; `partial_guard` `677 / 669 / 666`; `rewrite_each` (cân bằng `1:1` theo từng kiểu con giữa nhãn `0` và `1`) `7.407 / 8.094 / 9.690`; `benign_bg` `4.200` (`4.139 = 98,5%` cùng `project`).
- Chấm điểm dòng `eval_pv1_best` trên `valid` ([valid_5a_summary.json](results/d1_valid_5a_lines/valid_5a_summary.json)): khớp đủ `562` cặp / `1.124` hàm.

### 2. So sánh với đối chứng và `"max nền"` trên `valid` (`n = 562`, `s0`)

Số từ [selection_result.json](results/d1_s0_select/selection_result.json), [valid_diagnostics.md](results/d1_s0_select/valid_diagnostics.md) (`unguarded_max` dùng điểm `eval_pv1_best` thật trên `valid`; khác với bảng CPU cũ [d1_cpu_baselines.md](results/d1_cpu_baselines/d1_cpu_baselines.md) vốn đặt placeholder `0` trước khi có điểm `valid`), và từng file `valid_scores.json` ([W=15](results/d1_w15_modernbert_s0/valid_scores.json), [W=21](results/d1_w21_modernbert_s0/valid_scores.json), [W=31](results/d1_w31_modernbert_s0/valid_scores.json)):

| W | Nhánh | Net@med [CI 95%] | Hiệu Model − Ctrl | Rank (%) | PR (n=67) | d | rho |
|---:|---|---:|---:|---:|---:|---:|---:|
| 15 | **`ModernBERT-base (s0)`** (ep 1.5) | **+16,19** [+11,9; +20,3] | – | 68,1 | 55,2 | +0,416 | +0,667 |
| 15 | `TF-IDF LR (C=3.0)` | **+17,44** [+13,7; +21,4] | −1,25 [−6,4; +3,7] | 70,2 | 38,1 | +0,411 | +0,687 |
| 15 | `length_only` (cửa sổ) | +3,56 [+1,1; +6,2] | +12,63 [+8,0; +17,4] | 64,8 | 44,8 | +0,089 | +0,947 |
| 15 | `chars_shorter` / `tokens_shorter` | +2,67 / −0,53 | +13,52 / +16,73 | 62,6 / 58,5 | 31,3 / 35,8 | +0,094 / +0,048 | +0,898 / +0,915 |
| 15 | `neg_guard` / `guard_dens` / `unguarded_max` | +3,9 / +2,5 / +0,5 | +12,28 / +13,70 / +15,66 | 54,1 / 53,1 / 51,0 | 48,5 / 51,5 / 59,7 | +0,054 / +0,055 / +0,014 | +0,865 / +0,855 / +0,783 |
| 15 | **`"max nền"` (`bg3` / `bg5`)** | **+5,52** / +3,91 | – | – | – | +0,113 / +0,090 | +0,874 / +0,889 |
| 21 | **`ModernBERT-base (s0)`** (ep 2.0) | **+15,66** [+11,7; +19,8] | – | 69,0 | 58,2 | +0,384 | +0,672 |
| 21 | `TF-IDF LR (C=1.0)` | **+16,01** [+12,5; +19,6] | −0,36 [−4,8; +4,1] | 73,4 | 50,0 | +0,410 | +0,739 |
| 21 | `length_only` (cửa sổ) | +3,56 [+1,4; +5,9] | +12,10 [+7,7; +16,6] | 62,8 | 37,3 | +0,083 | +0,956 |
| 21 | `chars_shorter` / `tokens_shorter` | +3,56 / +1,42 | +12,10 / +14,23 | 64,4 / 59,3 | 29,9 / 35,8 | +0,090 / +0,061 | +0,924 / +0,924 |
| 21 | `neg_guard` / `guard_dens` / `unguarded_max` | +1,1 / +1,6 / −0,4 | +14,59 / +14,06 / +16,01 | 54,3 / 53,6 / 50,4 | 46,3 / 48,5 / 59,7 | +0,046 / +0,043 / +0,011 | +0,902 / +0,899 / +0,793 |
| 21 | **`"max nền"` (`bg3` / `bg5`)** | **+4,98** / +3,91 | – | – | – | +0,132 / +0,100 | +0,872 / +0,892 |
| 31 | **`ModernBERT-base (s0)`** (ep 2.0) | **+13,88** [+10,3; +17,8] | – | 66,5 | 53,0 | +0,262 | +0,703 |
| 31 | `TF-IDF LR (C=1.0)` | **+15,66** [+12,1; +19,0] | −1,78 [−6,2; +2,5] | 71,3 | 45,5 | +0,375 | +0,789 |
| 31 | `chars_shorter` (dài cửa sổ cao nhất) | +4,80 [+2,7; +7,1] | +9,07 [+5,0; +13,3] | 67,7 | 29,9 | +0,085 | +0,950 |
| 31 | `length_only` / `tokens_shorter` | +3,91 / +3,02 | +9,96 / +10,85 | 66,8 / 63,2 | 31,3 / 35,1 | +0,085 / +0,076 | +0,964 / +0,951 |
| 31 | `neg_guard` / `guard_dens` / `unguarded_max` | +2,1 / +3,9 / −0,7 | +11,74 / +9,96 / +14,59 | 56,1 / 53,8 / 52,9 | 44,0 / 50,8 / 62,7 | +0,054 / +0,040 / +0,013 | +0,926 / +0,924 / +0,773 |
| 31 | **`"max nền"` (`bg3` / `bg5`)** | **+3,56** / +3,91 | – | – | – | +0,159 / +0,155 | +0,712 / +0,713 |

*(Phép đo CPU cho `TF-IDF` trên `test` đã chạy từ trước bước chọn trên `valid` ([d1_cpu_baselines.md](results/d1_cpu_baselines/d1_cpu_baselines.md)), không dùng mô hình học nào: `Net@med` `+13,5 / +9,9 / +11,0`.)*

### 3. Phân rã theo nhóm của `ModernBERT-base (s0)` trên `valid`

Nguồn: [valid_diagnostics.md](results/d1_s0_select/valid_diagnostics.md).

| W | Nhóm | n | Net@med [CI 95%] | Rank (%) | Debiased Rank | d | d_z | rho |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 15 | `non_trivial` | 548 | +16,6 [+12,0; +21,0] | 68,0 | 67,2 | +0,424 | +0,512 | +0,661 |
| 15 | `single_hunk` / `multi_hunk` | 296 / 262 | +17,6 / +17,6 | 70,1 / 66,0 | 69,1 / 65,7 | +0,449 / +0,422 | +0,529 / +0,485 | +0,644 / +0,626 |
| 15 | `patch_removes_code` / `patch_adds_code` | 67 / 474 | **−4,5** [−16,4; +7,5] / +19,8 | 55,2 / 70,9 | 55,2 / 70,5 | −0,085 / +0,501 | −0,113 / +0,611 | +0,724 / +0,669 |
| 21 | `non_trivial` | 548 | +16,8 [+12,8; +20,8] | 69,7 | 69,7 | +0,395 | +0,479 | +0,663 |
| 21 | `single_hunk` / `multi_hunk` | 296 / 262 | +12,8 / +16,0 | 67,4 / 71,2 | 67,1 / 70,8 | +0,365 / +0,441 | +0,454 / +0,496 | +0,679 / +0,608 |
| 21 | `patch_removes_code` / `patch_adds_code` | 67 / 474 | **−4,5** [−16,5; +9,0] / +18,1 | 58,2 / 71,1 | 56,7 / 71,3 | −0,046 / +0,454 | −0,052 / +0,569 | +0,620 / +0,682 |
| 31 | `non_trivial` | 548 | +14,2 [+10,6; +18,1] | 67,2 | 64,0 | +0,266 | +0,335 | +0,702 |
| 31 | `single_hunk` / `multi_hunk` | 296 / 262 | +15,5 / +12,2 | 70,3 / 63,4 | 67,2 / 60,7 | +0,275 / +0,257 | +0,352 / +0,309 | +0,709 / +0,680 |
| 31 | `patch_removes_code` / `patch_adds_code` | 67 / 474 | **−4,5** [−14,9; +7,5] / +17,3 | 53,0 / 69,6 | 51,5 / 66,0 | +0,042 / +0,301 | +0,054 / +0,378 | +0,715 / +0,703 |

## Kết luận

- **Trượt cổng chọn trên `valid` → kích hoạt luật dừng, đóng hẳn giả thuyết H7.** Dù cắt cửa sổ tại đúng vị trí `diff` giúp giảm tương quan hai bản (`ρ` xuống `0,667–0,703`) và vượt rõ các đối chứng độ dài cửa sổ (`≤ +4,80`) cùng ba luật `guard_audit` (`≤ +3,9`), `ModernBERT-base` vẫn không hơn `TF-IDF` ở cỡ cửa sổ nào. Hiệu Net@med từng cặp là `−1,25 [−6,4; +3,7]`, `−0,36 [−4,8; +4,1]`, `−1,78 [−6,2; +2,5]`: khoảng tin cậy đều chứa 0, nên chưa phân biệt được hai bên. Ước lượng Rank thấp hơn `TF-IDF` `2,1` đến `4,7` điểm. Luật chọn đặt trước đòi mô hình **vượt** `TF-IDF` trên ước lượng điểm, nên luật dừng vẫn kích hoạt.
- **Lệch nặng theo hướng bản vá thêm mã và sụp đổ khi thêm nền an toàn.** Trên nhóm `patch_removes_code` (`67` cặp `valid`), `ModernBERT-base` đạt `Net@med −4,5` ở cả ba cỡ `W` (so với `+17,3` đến `+19,8` ở `patch_adds_code`). Khi trộn `max` với chỉ `K_bg = 3` cửa sổ nền từ `eval_pv1_best` ngay trên `valid`, `Net@med` rơi xuống **`+5,52` (`W=15`) / `+4,98` (`W=21`) / `+3,56` (`W=31`)**, đồng thời tương quan hai bản bật lại `0,712–0,874`, cho thấy bộ kiểm vẫn chấm điểm cao cho các vùng nền an toàn trong cùng hàm.

## Hạn chế và điều chưa kiểm

- D1 cắt cửa sổ dựa vào vị trí sửa của bản vá (`diff`), nên toàn bộ con số trên chỉ là **trần khi biết đúng chỗ**; nhánh chạy thật không có diff (D2) đã bị đóng theo luật dừng.
- Chỉ mới chạy **1 hạt giống (`s0`)** và **1 kiến trúc nhỏ (`ModernBERT-base`, 149M)** trên từng cửa sổ `W` dòng độc lập; chưa kiểm trên mô hình lớn hơn hay với phân tích luồng dữ liệu thực sự (chứ không cắt cửa sổ theo dòng + mẫu regex).
- Theo đúng luật dừng trên `valid`, các phép đo trên `test` (`564` cặp), 3 mẫu phép kiểm giả (`fg1_intmax`, `fg2_assert`, `fg3_errno`), 20 hạt giống vị trí ngẫu nhiên, và `148` cặp vá mới **chưa từng được chấm** bởi mô hình học D1.
- Mục đích của mẫu nền `benign_bg` là hàm lành ngoài cặp (dù `98,5%` cùng `project`), nhưng hiệu quả tách riêng của từng loại mẫu phản thực chưa được mổ xẻ vì nhánh đã đóng.

## Các lần chạy

| Run | Là gì | Trạng thái |
|---|---|---|
| `d1_cpu_baselines` | Dựng dữ liệu cửa sổ `W ∈ {15,21,31}`, mẫu phản thực đối xứng và đối chứng CPU (0 CU) | xong ([d1_cpu_baselines.md](results/d1_cpu_baselines/d1_cpu_baselines.md)) |
| `d1_valid_5a_lines` | Chấm `eval_pv1_best` trên `1.124` hàm `valid` trên L4 | xong ([valid_5a_summary.json](results/d1_valid_5a_lines/valid_5a_summary.json)) |
| `d1_w{15,21,31}_modernbert_s0` | Hạt giống 1: train `ModernBERT-base` (`bf16`) và chấm `valid` + `"max nền"` cho 3 cỡ `W` | xong (`valid` only: [W=15](results/d1_w15_modernbert_s0/valid_scores.json), [W=21](results/d1_w21_modernbert_s0/valid_scores.json), [W=31](results/d1_w31_modernbert_s0/valid_scores.json)) |
| `d1_s0_select` | Xét luật chọn `W` trên `valid` (`D1_VALID_STOP`) + bảng chẩn đoán CPU | xong ([selection_result.json](results/d1_s0_select/selection_result.json), [valid_diagnostics.md](results/d1_s0_select/valid_diagnostics.md)) |
| `d1_smoke` | Chạy thử kỹ thuật 200 cặp trên L4 (2 lượt: lượt 1 phát hiện cảnh báo VRAM, lượt 2 ổn với `7,5 GB` VRAM) | xong (lưu tạm ở `colab/work/`, không nằm trong `results/`) |
| `d1_w{W}_modernbert_s1` | Hạt giống 2: chạy lại đúng `W` đã chọn | **bỏ qua** (dừng sớm trên `valid`) |

## Đọc thêm

- Bước đo độ phủ trước đó: [5j (D0)](../5j_phan_tai_cho/README.md).
- Lộ trình và cổng của D1–D2: [docs/DINH_HUONG.md](../../../../docs/DINH_HUONG.md).
- Quy trình dự kiến: [PIPELINE.md](PIPELINE.md).
