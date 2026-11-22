# R2 — Kiểm kê file điểm, văn bản hàm, nhãn tay, ngữ cảnh

Nhánh R2 của đợt nghiên cứu 2026-11 (xem `NHAT_KY.md`). Kiểm kê ngày 2026-11-21 trên máy cục bộ, chỉ đọc. File này là file duy nhất được tạo; không file nào khác bị sửa.

**Cách lấy số liệu.** Mọi con số dưới đây đến từ việc đọc file thật bằng Python thư viện chuẩn (`json`, đọc từng dòng), không suy từ tên file. Chỗ nào chưa mở file thì ghi rõ "chưa mở". Số thập phân viết với dấu chấm như trong file; số đếm viết liền, không dấu phân cách.

**Quy ước đường dẫn.** Đường dẫn bắt đầu bằng `data/` hoặc `experiments/` tính từ gốc repo `C:\Users\kakushi\Documents\GitHub\IE105`. Các đường dẫn còn lại (`inputs/…`, `results/…`, `colab/…`) tính từ `experiments/exp5_line_labels/`.

## 0. Kết luận nhanh

- **Văn bản hàm có đủ trên máy.** Cả sáu file PrimeVul gốc nằm ở `data/primevul/` (train, valid, test, và ba file `*_paired`). 564 cặp test nằm ở `data/primevul/primevul_test_paired.jsonl`; bản rút gọn dùng cho LLM là `inputs/pv_test_pairs.jsonl`. Không có trường CVE ở bất kỳ file nào; `cwe` rất thưa.
- **Khóa cặp bằng idx của hàm lỗ hổng (`v_idx`) hoặc vị trí cặp, không khóa bằng idx của hàm đã vá.** File test có 1128 dòng nhưng chỉ 1126 `idx` khác nhau: hai hàm đã vá (`idx` 349259 và 439495) mỗi hàm thuộc hai cặp. Chi tiết ở mục 0.1.
- **Nhãn:** `results/patch_taxonomy/manual_labels_test40.json` (40 cặp, gán tay một lượt) và `results/patch_taxonomy/{test,valid,train}_pairs.jsonl` (phân loại tự động, 564 / 562 / 4354 cặp).
- **Điểm theo hàm cho đủ 564 cặp:** 13 mô hình dòng (phủ cả 25911 hàm của full test), 9 phương pháp Tier 1 (phủ thêm 131 + 2000 hàm ngoài cặp), 11 nhánh LLM (chỉ phủ hàm trong cặp), 11 file `prob` của exp1–exp3 (phủ cả full test). Trường điểm là `logit`, riêng exp1–exp3 là `prob`.
- **Điểm theo dòng có cho cả hàm đã vá:** 8 file, mỗi file 1128 dòng (564 lỗ hổng + 564 đã vá), xem mục 4.
- **Ngữ cảnh cho cặp test có:** `inputs/ctx_test_pairs.jsonl`, 531/564 cặp có ngữ cảnh thật, 514/564 có ngữ cảnh giả đối chứng.
- **Thiếu đáng kể nhất:** không có điểm LLM cho các hàm ngoài cặp (nên không ước lượng được full test cho nhánh LLM), không có điểm LLM cho cặp valid, không có đặc trưng ẩn Tier 1 (`qwen25_7b_feats.npz`), Tier 2 chưa có điểm test nào. Xem mục 7.

### 0.1 Cách khóa một cặp

Mọi script trong repo (`pair_protocol.py`, `compare_arms.py`, `patch_taxonomy.py`, `build_context.py`) dựng cặp theo cùng một cách: hai dòng liên tiếp `(2k, 2k+1)` của `primevul_<split>_paired.jsonl` có cùng `commit_id` và `target` là `{0, 1}`; hàm lỗ hổng là dòng có `target == 1`. Trong file test hàm lỗ hổng luôn đứng trước; với valid và train hãy xác định bằng `target` như các script vẫn làm.

```python
rows = [json.loads(l) for l in open("data/primevul/primevul_test_paired.jsonl", encoding="utf-8")]
pairs = []                                   # vị trí cặp = k // 2, từ 0 đến 563
for k in range(0, len(rows) - 1, 2):
    x, y = rows[k], rows[k + 1]
    if x["commit_id"] == y["commit_id"] and {x["target"], y["target"]} == {0, 1}:
        v, f = (x, y) if x["target"] == 1 else (y, x)
        pairs.append((v["idx"], f["idx"]))   # (v_idx, f_idx)
logit = {r["idx"]: r["logit"] for r in map(json.loads, open(".../primevul_test_scores.jsonl", encoding="utf-8"))}
pv, pf = logit[v_idx], logit[f_idx]          # nối điểm theo (v_idx, f_idx)
```

Những điều phải nhớ khi nối:

1. **Hai `f_idx` bị dùng chung.** `idx` 349259 là hàm đã vá của cặp #310 và #311 (`v_idx` 204016, 204017; squashfs-tools, commit `e0485802ec…`). `idx` 439495 là hàm đã vá của cặp #432 và #433 (`v_idx` 210700, 210701; squashfs-tools, commit `79b5a55505…`). Văn bản hai bản sao giống hệt nhau. Vì vậy có 564 `v_idx` khác nhau nhưng chỉ 562 `f_idx` khác nhau. File điểm một-dòng-mỗi-idx (1126 dòng) dùng chung một điểm của hàm đã vá cho cả hai cặp.
2. **File thô của LLM có 1128 dòng, hai dòng cho mỗi idx dùng chung**, phân biệt bằng `pair_idx` (= `v_idx` của cặp). Hai lần gọi có khi cho phán quyết khác nhau: `results/llm_full_a100/audit_rand.jsonl` idx 349259 (một lần `vulnerable` True / `probability` 95, một lần False / 0), `results/llm_ctx_test/audit.jsonl` idx 349259 (True / 95 và False / 0), `results/llm_ctx_test/audit_ctxfake.jsonl` idx 439495 (True / 90 và False / 0). Lệnh `llm_audit.py score` ghi đè theo `idx` (`recs[x["idx"]] = x`), tức là file điểm giữ dòng xuất hiện sau cùng trong file thô. Muốn chính xác cho 4 cặp này thì nối file thô theo `(idx, pair_idx)`.
3. **Thứ tự dòng trong file thô của LLM là thứ tự hoàn thành, không phải thứ tự file cặp.** Luôn nối theo `idx`, không theo số dòng.
4. **Một số file dòng dùng idx dạng chuỗi** `v{k}` / `f{k}` với `k` chẵn từ 0 đến 1126; vị trí cặp là `k // 2`, và `func` trùng với dòng `k` / `k+1` của file cặp ở cả 1128 dòng. Xem mục 4.
5. **`patch_taxonomy` và `manual40` khóa theo cặp, không theo hàm:** taxonomy dùng `idx` = `v_idx`; manual40 dùng vị trí cặp sau một phép xáo cố định (mục 2.1).
6. Ở `inputs/*.jsonl`, `pair_idx` của mỗi dòng là `idx` của hàm bên kia trong cặp (đối xứng).

## 1. Văn bản hàm

### 1.1 PrimeVul gốc — `data/primevul/` (492 MB, bản phát hành 2024-03-28)

| File | Kích thước (B) | Số dòng | Ghi chú |
|---|---|---|---|
| `data/primevul/primevul_test_paired.jsonl` | 7172787 | 1128 | 564 cặp, 0 cặp lệch hàng; 1126 `idx` khác nhau; 550 commit (12 commit có hơn một cặp, nhiều nhất 3); 200 dự án |
| `data/primevul/primevul_test.jsonl` | 54720055 | 25911 | full test; 25911 `idx` khác nhau; 695 hàm lỗ hổng; chứa đủ 1126 `idx` của các cặp với `func` và `target` giống hệt |
| `data/primevul/primevul_valid_paired.jsonl` | 5867872 | 1124 | 562 cặp; 1120 `idx` khác nhau (`idx` 482955 là hàm đã vá của 5 cặp #500–#504, `v_idx` 215059–215063, linux, commit `055e547478…`); 541 commit; 197 dự án |
| `data/primevul/primevul_valid.jsonl` | 52185805 | 25430 | 25430 `idx` khác nhau; 699 hàm lỗ hổng |
| `data/primevul/primevul_train_paired.jsonl` | 52076348 | 8708 | 4354 cặp; 8703 `idx` khác nhau (5 hàm đã vá dùng chung: 158438, 79346, 359059, 476012, 491434); 4074 commit; 592 dự án |
| `data/primevul/primevul_train.jsonl` | 343487568 | 184427 | 184427 `idx` khác nhau; 5574 hàm lỗ hổng |

Trường của các file này: `func, project, hash, size, commit_id, message, target, dataset, idx, cwe, big_vul_idx`. Đối chiếu với yêu cầu:

- `idx` (số nguyên), `func` (toàn văn hàm), `target` (1 = lỗ hổng, 0 = đã vá / lành), `commit_id` (commit vá), `project`: có ở mọi dòng của file cặp test.
- **CVE: không có trường nào.** Muốn có CVE phải tra ngoài theo `commit_id`.
- `cwe`: thưa và lẫn kiểu. Trong file cặp test, 1034 dòng là `None`, 70 dòng là list, 24 dòng là chuỗi; chỉ 58 dòng (29 cặp) có giá trị khác rỗng: CWE-20 ×5 cặp, CWE-476 ×3, CWE-125 ×3, CWE-189 ×2, CWE-119 ×2, CWE-416 ×2, CWE-617 ×2, còn lại mỗi loại một cặp (CWE-310, 362, 770, 327, 835…). Ở full test `cwe` có giá trị ở 3056 dòng. Valid: 45 cặp có `cwe` khác rỗng; train: 2176 cặp.
- `size`, `message` có giá trị ở 1104 dòng của file cặp test, `dataset` ở 1114 dòng (giá trị "other"), `big_vul_idx` ở 14 dòng.

Phân bố dự án trong 564 cặp test: linux 75, tensorflow 72, vim 38, gpac 19, php-src 15, radare2 13, ImageMagick 10, pjproject 9, qemu 9, server 9, còn lại rải trên 190 dự án. `v_idx` nằm trong khoảng 4681–217551, `f_idx` trong khoảng 161819–522438.

Ngoài các cặp, full test còn 131 hàm lỗ hổng và 24654 hàm lành.

**Train và full test đều có trên máy**, không phải chỉ ở Colab/Drive. Thứ chỉ có ở Colab là các thư mục dữ liệu dẫn xuất nêu ở mục 7.

### 1.2 Bản rút gọn làm đầu vào — `inputs/`

Toàn bộ nội dung thư mục `inputs/`:

| File | Kích thước (B) | Số dòng | Trường | Ghi chú |
|---|---|---|---|---|
| `inputs/pv_test_pairs.jsonl` | 6629877 | 1128 | `idx, target, func, pair_idx, flaw_lines, line_scores, chars` | cùng thứ tự, `idx`, `func` với file cặp gốc; `flaw_lines` (đánh số từ 0) khác rỗng ở 357/564 hàm lỗ hổng, luôn rỗng ở hàm đã vá; **`line_scores` rỗng ở mọi dòng** |
| `inputs/valid_pairs.jsonl` | 5332258 | 1124 | như trên | `flaw_lines` và `line_scores` đều rỗng |
| `inputs/fulltest_rest.jsonl` | 3377457 | 2131 | như trên | 131 hàm lỗ hổng + 2000 hàm lành ngoài cặp; `pair_idx` là `null`; không trùng `idx` nào với các cặp |
| `inputs/fulltest_manifest.json` | 23810 | — | `n_full, n_full_vulnerable, strata, seed, sampled_benign_idx, rest_vulnerable_idx` | xem dưới |
| `inputs/ctx_test_pairs.jsonl` | 11549919 | 1128 | thêm `project, commit_id, context, context_fake, ctx` | mục 5 |
| `inputs/ctx_valid_pairs.jsonl` | 9992148 | 1124 | như trên | mục 5 |
| `inputs/ctx_test_summary.json`, `inputs/ctx_valid_summary.json` | 357, 355 | — | mục 5 | |
| `inputs/openvul_grpo_plain_templates.json` | 1666 | — | `system, plain, plain_hint, hint_plain_neutral` | mẫu prompt của OpenVul-GRPO |

`inputs/fulltest_manifest.json` mô tả ước lượng phân tầng cho full test: `n_full` 25911, `n_full_vulnerable` 695, `seed` 0, và `strata` gồm `P` (`n` 1126, `sampled` 1126, `weight` 1.0, `note` "test pairs, scored in the pair run"), `V` (`n` 131, `sampled` 131, `weight` 1.0), `B` (`n` 24654, `sampled` 2000, `weight` 12.327). Hai danh sách `rest_vulnerable_idx` (131) và `sampled_benign_idx` (2000) là đúng các hàm trong `inputs/fulltest_rest.jsonl`.

Độ dài hàm (ký tự, trường `chars`), theo min / q25 / trung vị / q75 / q90 / max:

- `inputs/pv_test_pairs.jsonl`: 94 / 1006 / 2313 / 5182 / 11370 / 137677; số dòng mã 4 / 36 / 74 / 162 / 360 / 3978. Có 49 hàm dài hơn 24000 ký tự: đây chính là 49 hàm bị cắt (`cut`) trong mọi lượt chạy LLM (`MAX_CHARS = 24000` trong `llm_audit.py`).
- `inputs/valid_pairs.jsonl`: 32 hàm dài hơn 24000 ký tự.
- `inputs/fulltest_rest.jsonl`: 36 / 224 / 491 / 1222 / 2918 / 77881. Hàm ngoài cặp ngắn hơn hẳn hàm trong cặp.

Không script nào trong repo sinh ra file tên `pv_test_pairs.jsonl`; `build_llm_inputs.py` và `build_context.py` sinh các file còn lại.

### 1.3 Các bản khác có `func`

- `data/primevul_lines/test.jsonl` (6793276 B, 1128 dòng): trường `idx, target, func, n_lines, flaw_lines, pair_idx, project, commit_id, cwe, split, in_primevul_train, in_primevul_test`. `idx` là idx PrimeVul dạng số. Đây là file cặp test duy nhất vừa có `flaw_lines` vừa có `project` / `commit_id` / `cwe` trong cùng một dòng. Cùng thư mục: `train.jsonl` (161669673 B), `valid.jsonl` (9570782 B), `prepare_stats.json`, `prepare.log`.
- `data/secvul_lines/{train,valid,test}.jsonl` (65687653 / 9869768 / 13259102 B): SecVulEval, không phải PrimeVul. `test.jsonl` có 2606 dòng, trường `idx, project, commit_id, cwe, target, func, n_lines, flaw_lines, pair_idx, split, in_primevul_train, in_primevul_test`.
- `data/synth_guards/{train,valid,test}.jsonl` (207386492 / 6904720 / 13259102 B): `test.jsonl` cùng kích thước và cùng dòng đầu với `data/secvul_lines/test.jsonl`.
- Tám file điểm dòng ở mục 4 cũng mang toàn văn `func` của cả hai thành viên cặp.

## 2. Nhãn

### 2.1 Nhãn tay `manual40`

- **Đường dẫn:** `results/patch_taxonomy/manual_labels_test40.json` (5613 B).
- **Lược đồ:** ba khóa `about`, `labels`, `summary`. `labels` là 40 phần tử `{s, project, a_to_b, outside, why}`.
- **Nguồn nhãn (nguyên văn trong `about`):** "Labelled by Claude on 2026-10-25, one pass, no second annotator." Tức là một người gán, một lượt, không có người thứ hai.
- **Định nghĩa (theo `about`):** `a_to_b` = bản vá thêm một điều kiện hoặc hành động an toàn còn thiếu cho một thao tác đã có sẵn trong hàm lỗ hổng. `outside` = để biết cần B phải có thông tin không nằm trong thân hàm (hợp đồng của hàm được gọi, bảo đảm của hàm gọi, cách giá trị được dùng ở nơi khác, ngữ nghĩa phần cứng / giao thức).
- **Đếm (`summary`):** `n` 40, `a_to_b` 29, `a_to_b_outside` 12, `a_to_b_outside_ambiguous_or_field` 2, `a_to_b_local` 15, `not_a_to_b` 11, `not_a_to_b_outside` 3.
- **Giá trị của `outside`:** `false` ×23, `true` ×15, chuỗi `"field"` ×1 (`s` = 1), chuỗi `"ambiguous"` ×1 (`s` = 23). Bảng chéo `(a_to_b, outside)`: (True, False) 15; (True, True) 12; (True, "field") 1; (True, "ambiguous") 1; (False, False) 8; (False, True) 3.
- **Khóa:** `s` là thứ hạng trong phép xáo `random.Random(1).sample(range(564), 564)[:40]` trên 564 cặp theo thứ tự file. Phần tử thứ `s` của phép xáo là vị trí cặp. Đã kiểm lại: cả 40 `project` khớp.
- **Ba mặt nạ đang dùng trong mã** (`train_lora_t2.py`, hàm `build_manual40_and_taxonomy_masks`): `manual40_local` = `a_to_b is True and outside is False` (15 cặp); `manual40_outside` = `a_to_b is True and outside is not False` (14 cặp, trong đó 12 cặp `outside` đúng bằng True); `manual40_not_a_to_b` = `a_to_b is False` (11 cặp).
- **Cảnh báo:** `probe_llm_t1.py` dòng 732 lấy mẫu bằng `random.Random(1).sample(range(len(test_pairs)), min(len(test_pairs), len(labels40)))`, tức `sample(range(564), 40)`. Phép này không tái lập mẫu đã gán nhãn (tôi tính lại: chỉ 29/40 `project` khớp), nên script bỏ qua phần `manual40` và `results/gd3_1_probe_qwen25_7b/t1_results.json` không có khóa `manual40_*`. Muốn có số Tier 1 theo `manual40` phải tự tính lại từ file điểm.

Bảng ánh xạ đã kiểm (cột `tax.*` lấy từ `results/patch_taxonomy/test_pairs.jsonl`, nối theo `v_idx`):

| s | cặp # | v_idx | f_idx | project | a_to_b | outside | tax.kind | tax.a_to_b | tax.outside | tax.needs_outside |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 137 | 196993 | 249510 | libjxl | True | False | add_only | True | callee | True |
| 1 | 64 | 195409 | 226029 | gpac | True | field | modify | True | field | False |
| 2 | 261 | 200163 | 299976 | linux | True | False | add_only | False | — | False |
| 3 | 120 | 196792 | 245154 | percona-xtrabackup | False | False | add_only | True | callee, param | True |
| 4 | 507 | 214336 | 477803 | linux | True | True | add_only | False | — | False |
| 5 | 460 | 211567 | 449321 | clamav-devel | True | False | modify | False | — | False |
| 6 | 483 | 212818 | 462278 | pjproject | True | False | add_only | True | field | False |
| 7 | 388 | 208505 | 411896 | tor | False | True | modify | False | — | False |
| 8 | 214 | 198161 | 269941 | ImageMagick | True | False | add_only | False | — | False |
| 9 | 96 | 195984 | 236125 | gpac | False | False | modify | True | field | False |
| 10 | 499 | 213885 | 473855 | Onigmo | False | True | modify | True | callee, param | True |
| 11 | 29 | 195082 | 221413 | linux | True | True | add_only | False | — | False |
| 12 | 399 | 208987 | 417093 | MilkyTracker | True | False | modify | True | callee, local | True |
| 13 | 443 | 210944 | 443298 | vim | True | False | modify | True | callee, field, local | True |
| 14 | 2 | 5095 | 162224 | Chrome | False | False | trivial | False | — | False |
| 15 | 456 | 211473 | 448584 | gdk-pixbuf | True | False | modify | True | callee, local, param | True |
| 16 | 272 | 200957 | 313567 | linux | True | True | modify | False | — | False |
| 17 | 234 | 198545 | 276921 | u-boot | False | False | modify | False | — | False |
| 18 | 104 | 196587 | 240595 | tensorflow | True | True | add_only | True | callee, local, param | True |
| 19 | 325 | 204425 | 359365 | frr | False | False | modify | True | callee, local, macro, param | True |
| 20 | 31 | 195091 | 221631 | tensorflow | True | False | add_only | True | callee | True |
| 21 | 22 | 195055 | 220804 | tensorflow | False | False | modify | True | callee, local, param | True |
| 22 | 26 | 195069 | 221079 | gpac | True | True | modify | True | callee | True |
| 23 | 9 | 194994 | 218852 | tensorflow | True | ambiguous | add_only | False | — | False |
| 24 | 390 | 208522 | 412117 | unbound | True | False | add_only | True | callee, param | True |
| 25 | 221 | 198317 | 272369 | pesign | True | True | modify | True | param | True |
| 26 | 432 | 210700 | 439495 | squashfs-tools | True | True | add_only | True | callee, field | True |
| 27 | 552 | 216902 | 508782 | server | False | True | modify | True | param | True |
| 28 | 227 | 198437 | 274762 | ntfs-3g | True | False | modify | True | callee, local, param | True |
| 29 | 448 | 211110 | 446058 | libtiff | True | False | modify | True | local | False |
| 30 | 559 | 217176 | 517437 | monit | True | True | modify | False | — | False |
| 31 | 238 | 198576 | 277667 | libjpeg-turbo | True | True | modify | False | — | False |
| 32 | 353 | 206670 | 384677 | nbdkit | True | True | add_only | False | — | False |
| 33 | 236 | 198556 | 276993 | mruby | False | False | modify | True | param | True |
| 34 | 224 | 198399 | 273880 | uftpd | True | False | modify | False | — | False |
| 35 | 470 | 211877 | 453109 | libexpat | True | True | add_only | True | local, param | True |
| 36 | 296 | 202688 | 336807 | ghostpdl | True | False | modify | True | callee, field, local, param | True |
| 37 | 542 | 216637 | 503867 | guile | False | False | modify | True | callee, param | True |
| 38 | 426 | 210570 | 437671 | radare2 | True | False | modify | True | callee | True |
| 39 | 102 | 196328 | 238803 | vim | True | True | modify | False | — | False |

Lưu ý: `s` = 26 là cặp #432, có `f_idx` 439495 dùng chung với cặp #433.

**Nhãn tay và nhãn tự động lệch nhau nhiều.** Quy cả hai về ba lớp (local / outside / not_a_to_b, dùng đúng các mặt nạ trong mã), bảng chéo (tay, tự động) là: (local, outside) 9; (local, not_a_to_b) 4; (local, local) 2; (outside, not_a_to_b) 8; (outside, outside) 5; (outside, local) 1; (not_a_to_b, outside) 7; (not_a_to_b, not_a_to_b) 3; (not_a_to_b, local) 1. Chỉ 10/40 cặp trùng lớp. Không nên coi taxonomy tự động là thay thế cho nhãn tay.

### 2.2 Phân loại tự động `patch_taxonomy`

- **Đường dẫn:** `results/patch_taxonomy/test_pairs.jsonl` (179443 B, 564 dòng), `valid_pairs.jsonl` (179737 B, 562 dòng), `train_pairs.jsonl` (1392076 B, 4354 dòng), tóm tắt `patch_taxonomy.json` (4345 B), ví dụ `patch_taxonomy_examples.md` (17912 B).
- **Lược đồ mỗi dòng:** `n_added, n_deleted, kind, b_types, n_checks, a_to_b, outside, needs_outside, checks, idx, project, commit_id, cwe`. `idx` là `v_idx`, không trùng nhau, và thứ tự dòng trùng thứ tự cặp.
- **Cách tính (theo `patch_taxonomy.py`):** so hai hàm trên các dòng khác rỗng đã bỏ chú thích và chuẩn hóa khoảng trắng, bằng `difflib.SequenceMatcher(..., autojunk=False)`. `trivial_norm` bỏ chú thích, `const`, khoảng trắng và thay mọi định danh bằng `x`. `B_TYPES` là bảy biểu thức chính quy: `null_check, bounds_check, overflow, init, release, error_path, lifetime`.

Điều kiện như đang cài:

```python
if trivial_norm(v) == trivial_norm(f) or (not added and not deleted):
    r["kind"] = "trivial"
else:
    r["kind"] = "add_only" if added and not deleted else "del_only" if deleted and not added else "modify"
r["b_types"] = sorted(k for k, rx in B_TYPES.items() if rx.search(new_text) and
                      len(rx.findall(new_text)) > len(rx.findall(old_text))) if r["kind"] != "trivial" else []
if r["kind"] != "trivial" and not r["b_types"]:
    r["b_types"] = ["other"]
checks = [l for l in added if CHECK.search(l) and l not in old_lines]
same_ids = {i for l in same for i in ID.findall(l)} - KEYWORDS
pv, called = params(v), call_assigned(a_keep)
tested = [t for l in checks for t in condition_ids(l)]
tested_a = [t for t in tested if t[0] in same_ids or t[2]]
r["n_checks"] = len(checks)
r["a_to_b"] = bool(tested_a)
for name, field, call in tested_a:
    if call or name in called: src.add("callee")
    elif name in pv: src.add("param")
    elif field: src.add("field")
    elif name.isupper() and len(name) > 1: src.add("macro")
    else: src.add("local")
r["outside"] = sorted(src)
r["needs_outside"] = bool(src & {"callee", "param"})
r["checks"] = checks[:4]
```

Diễn giải: `a_to_b` đúng khi bản vá thêm ít nhất một dòng kiểm tra mới mà điều kiện của nó thử một định danh đã có ở phần không đổi của hàm, hoặc thử kết quả một lời gọi. `outside` là tập nguồn gốc của các định danh đó. `needs_outside` đúng khi có nguồn `callee` hoặc `param`.

Ba mặt nạ taxonomy trong `train_lora_t2.py` (nối bằng `tax_by_vidx[p["v_idx"]]`): `tax_local_ab` = `a_to_b` và không `needs_outside`; `tax_out_ab` = `a_to_b` và `needs_outside`; `tax_not_a_to_b` = không `a_to_b`.

**Đếm trên 564 cặp test:**

| Đại lượng | Giá trị |
|---|---|
| `kind` | modify 328, add_only 205, trivial 17, del_only 14 |
| `b_types` (đa nhãn) | other 256, bounds_check 121, null_check 95, error_path 92, init 50, overflow 43, release 38, lifetime 4 |
| `a_to_b` | True 354, False 210 |
| `needs_outside` | True 296, False 268 |
| `outside` trong các cặp `a_to_b` | callee 238, param 151, local 142, field 46, macro 35 |
| `outside == ["local"]` | 33 |
| chỉ field / macro | 25 |
| `tax_local_ab` / `tax_out_ab` / `tax_not_a_to_b` | 58 / 296 / 210 |
| `kind` × `a_to_b` | (modify, F) 115, (modify, T) 213, (add_only, F) 67, (add_only, T) 138, (trivial, F) 14, (trivial, T) 3, (del_only, F) 14 |
| `n_checks > 0` | 371 |
| `cwe` khác rỗng | 29 |

Valid (562): add_only 188, modify 355, trivial 14, del_only 5; `a_to_b` 341 / 221; `needs_outside` 304; chỉ local 21; chỉ field / macro 16; `tax_local_ab` 37. Train (4354): modify 2698, add_only 1419, trivial 149, del_only 88; `a_to_b` 2633 / 1721; `needs_outside` 2161; chỉ local 257; chỉ field / macro 215; `tax_local_ab` 472.

`patch_taxonomy.json["test"]` chứa cùng thông tin dạng phần trăm: `kind_pct` (modify 58.2, add_only 36.3, trivial 3.0, del_only 2.5), `a_to_b_pct` 62.8, `a_to_b_local_only_pct` 5.9, `a_to_b_needs_outside_pct` 52.5, `a_to_b_field_or_macro_only_pct` 4.4, `outside_source_pct_of_a_to_b` (callee 67.2, param 42.7, local 40.1, field 13.0, macro 9.9), `by_project` (other 344, linux 75, tensorflow 72, vim 38, php-src 15, ImageMagick 10, Chrome 7, FFmpeg 3).

**Đừng nhầm hai định nghĩa `add_only`.** Taxonomy `kind == "add_only"` là 205 cặp. Tập con `add_only` của `compare_arms.py` là "hàm lỗ hổng không có `flaw_lines`", 207 cặp (và `changed` là 357 cặp).

## 3. File điểm theo hàm cho 564 cặp test

Quy ước chung của repo: `<run>/primevul_test_scores.jsonl`, mỗi dòng `{"idx", "target", "logit"}`, `idx` là số nguyên PrimeVul, "bị gắn cờ" nghĩa là `logit > 0`. `target` trong mọi file điểm khớp với PrimeVul. Riêng exp1–exp3 dùng trường `prob`.

Cột "ngoài cặp" trả lời câu hỏi: file có điểm cho các hàm full test không thuộc cặp hay không.

### 3.1 Mô hình dòng (ModernBERT / UniXcoder cửa sổ trượt, `train_lines.py`)

Điểm hàm là `logit` = giá trị lớn nhất của các điểm dòng trong hàm. Mỗi file `results/<run>/primevul_test_scores.jsonl` có 25911 dòng, 25911 `idx` khác nhau, trường `idx, target, logit`, có đủ cả hai thành viên của 564/564 cặp, và **phủ toàn bộ full test** (24785 hàm ngoài cặp, gồm đủ 131 hàm tầng `V` và 2000 hàm mẫu tầng `B`).

| `<run>` | Mô hình, dữ liệu huấn luyện | `logit > 0` trên 25911 hàm | Cặp hòa /564 |
|---|---|---|---|
| `eval_pv1_best` | ModernBERT-base, slide 2048, huấn luyện trên PrimeVul (checkpoint pv1 tốt nhất; `ckpt_info.json`: score 120.4, epoch 1, step 7246). File có thêm trường `chars`. `logit` từ −7.3125 đến 2.6719 | 0.4% (98 hàm) | 63 |
| `slide_ModernBERT-base_2048_s0_pv1` | cùng lượt huấn luyện pv1; chỉ 8 dòng khác `eval_pv1_best`, lệch tối đa 0.0781 | 0.4% | 63 |
| `slide_ModernBERT-base_2048_s0` | ModernBERT-base, SecVulEval | 92.5% | 24 |
| `slide_ModernBERT-base_2048_s0_base2` | như trên, biến thể `base2` | 94.9% | 32 |
| `slide_ModernBERT-base_2048_s1_base2` | `base2`, seed 1 | 95.1% | 33 |
| `slide_ModernBERT-base_2048_s0_conv` | biến thể `conv` | 89.7% | 39 |
| `slide_ModernBERT-base_2048_s0_contrast_conv` | `contrast_conv` | 74.5% | 29 |
| `slide_ModernBERT-base_2048_s0_contrast03_conv` | `contrast03_conv` | 80.8% | 24 |
| `slide_ModernBERT-base_2048_s0_lw` | `lw` | 95.8% | 25 |
| `slide_ModernBERT-base_2048_s0_s13_conv` | `s13_conv` | 83.1% | 35 |
| `slide_ModernBERT-base_2048_s0_s13bal_conv` | `s13bal_conv` | 94.3% | 21 |
| `slide_ModernBERT-base_2048_s0_synth1` | `synth1` | 80.2% | 42 |
| `slide_unixcoder-base_1024_s0_conv` | UniXcoder-base, slide 1024, `conv` | 94.8% | 52 |

Mọi lượt trừ hai lượt pv1 đều ghi `"trained_on": "SecVulEval (exp5)"` trong `primevul_results.json`. Ý nghĩa từng biến thể (`conv`, `contrast`, `s13`, `synth1`, `lw`, `base2`) được ghi ở `results/transfer_analysis.json` (`runs[].label`, `runs[].kind`) và README; tôi không diễn giải lại ở đây.

Hai lượt chỉ có điểm hàm cho 1128 hàm trong cặp, nằm trong file dòng (trường `logit` của `primevul_pair_lines.jsonl`, mục 4): `results/pv1_rescore/` và `results/slide_ModernBERT-base_2048_s0_pv1_anch/`. Lượt `results/slide_ModernBERT-base_2048_s0_contrast/` không có file điểm nào.

Bản sao ở `data/colab_ckpt/`: các file `primevul_test_scores.jsonl`, `test_scores.jsonl`, `results.json` của `_s0_contrast03_conv`, `_s0_s13_conv`, `_s0_synth1` và `test_scores.jsonl` của UniXcoder giống từng byte với bản ở `results/`. **Riêng `_s0_s13bal_conv` thì khác** (md5 `ff701713d080…` so với `4d01ac00e89a…` ở `results/`; `test_scores.jsonl` và `results.json` cũng khác). Chưa rõ bản nào là bản đã báo cáo.

`data/colab_ckpt/` còn giữ checkpoint (`ckpt_best.pt` / `ckpt_last.pt`, khoảng 299 MB mỗi file) của `_s0_{base2, contrast03_conv, lw, pv1, pv1_anch, s13_conv, s13bal_conv, synth1}`, `_s1_base2` (chỉ `ckpt_best.pt`) và UniXcoder (252 MB). Máy này không có torch nên không chấm lại được tại chỗ.

### 3.2 Tier 1 — thăm dò trên Qwen2.5-Coder-7B đóng băng

Thư mục `results/gd3_1_probe_qwen25_7b/scores/<m>/`. Mô hình `Qwen/Qwen2.5-Coder-7B-Instruct`, `max_len` 2048, các tầng 13 / 19 / 23 / 27. Mỗi phương pháp có hai file, cùng trường `idx, target, logit`:

- `primevul_test_scores.jsonl`: 1128 dòng (1126 `idx` khác nhau, dòng lỗ hổng rồi dòng đã vá), đủ 564/564 cặp, không có hàm ngoài cặp.
- `fulltest_scores.jsonl`: 3257 dòng = 1126 hàm trong cặp + 131 hàm tầng `V` + 2000 hàm mẫu tầng `B`. **Đây là các file duy nhất ngoài mô hình dòng và exp1–exp3 có điểm cho hàm ngoài cặp.**

| `<m>` | Điểm là gì (cấu hình trong `t1_results.json`) | `logit > 0` (file cặp) | Cặp hòa /564 |
|---|---|---|---|
| `length_only` | hồi quy tuyến tính trên `log_chars, log_tokens, log_lines` | 46.2% | 14 |
| `tfidf_word` | TF-IDF theo từ, C 1.0 | 42.3% | 23 |
| `zero_shot_yesno` | log P(Yes) − log P(No) của mô hình gốc; từ −3.9998 đến 0.8752 | 11.5% | 55 |
| `probe_std` | thăm dò tuyến tính, pool mean, tầng 13, C 0.001 | 54.6% | 32 |
| `probe_pair_margin` | pool mean, tầng 19, C 0.01 | 45.7% | 32 |
| `probe_len_balanced` | pool mean, tầng 13, C 0.01 | 46.0% | 32 |
| `probe_len_orth` | pool mean, tầng 13, C 0.01, trực giao với độ dài | 44.6% | 1 |
| `probe_mixed_benign` | pool mean, tầng 13, C 0.01, `extra_benign` 2000 | 26.8% | 32 |
| `mlp_len_orth` | MLP, pool mean, tầng 13, 3 seed | 51.3% | 1 |

### 3.3 Các nhánh LLM có đủ 564 cặp

Công thức điểm (`llm_audit.py score`): `logit = (+1 nếu vulnerable, −1 nếu không) + (probability − 50) / 100`; không phân tích được câu trả lời thì `logit = 0.0`. Ví dụ `vulnerable` True / `probability` 85 cho 1.35; False / 0 cho −1.5. Lượt nhiều mẫu dùng `(2 × vote_rate − 1) + 0.1 × (p − 50) / 100`.

Mọi file điểm dưới đây: trường `idx, target, logit`, 1126 dòng, 1126 `idx` khác nhau, đủ cả hai thành viên của 564/564 cặp, **không có hàm ngoài cặp nào**. Mọi file thô tương ứng (`results/<run>/<arm>.jsonl`): 1128 dòng, 1126 `idx` khác nhau (xem mục 0.1 điểm 2), 49 hàm bị cắt.

| File điểm | Mô hình / nhánh | `logit > 0` | Cặp hòa /564 | `status` trong file thô (ok / unparsed, trên 1128 dòng) |
|---|---|---|---|---|
| `results/llm_full_a100/scores/plain/primevul_test_scores.jsonl` | Qwen/Qwen3.5-9B (vLLM FP8), hỏi thẳng | 73.4% | 138 | 1124 / 4 |
| `results/llm_full_a100/scores/audit/primevul_test_scores.jsonl` | Qwen3.5-9B, kiểm toán sink–guard | 76.1% | 192 | 1122 / 6 |
| `results/llm_full_a100/scores/audit_hint/primevul_test_scores.jsonl` | kiểm toán + 5 dòng gợi ý từ mô hình dòng pv1 | 62.6% | 225 | 1115 / 13 |
| `results/llm_full_a100/scores/audit_rand/primevul_test_scores.jsonl` | kiểm toán + 5 dòng gợi ý ngẫu nhiên (đối chứng) | 56.5% | 214 | 1119 / 9 |
| `results/llm_full_a100/scores/audit_hint_nt/primevul_test_scores.jsonl` | như `audit_hint` nhưng tắt suy luận (`no_think`) | 75.1% | 281 | 1068 / 60 |
| `results/llm_ctx_test/scores/audit/primevul_test_scores.jsonl` | Qwen3.5-9B, `--max_model_len 20480`, không ngữ cảnh | 85.3% | 197 | 1128 / 0 |
| `results/llm_ctx_test/scores/audit_ctx/primevul_test_scores.jsonl` | kiểm toán + ngữ cảnh thật (`context`) | 80.2% | 175 | 1128 / 0 |
| `results/llm_ctx_test/scores/audit_ctxfake/primevul_test_scores.jsonl` | kiểm toán + ngữ cảnh giả (`context_fake`) | 82.3% | 163 | 1128 / 0 |
| `results/openvul_test/scores/plain/primevul_test_scores.jsonl` | Leopo1d/OpenVul-Qwen3-4B-SFT-ep3, hỏi thẳng | 66.0% | 196 | 1128 / 0 |
| `results/openvul_test/scores/audit/primevul_test_scores.jsonl` | OpenVul-SFT, kiểm toán | 76.5% | 173 | 1124 / 4 |
| `results/openvul_test/scores/audit_hint/primevul_test_scores.jsonl` | OpenVul-SFT, kiểm toán + 3 dòng gợi ý (`--k 3 --hint_style neutral`) | 67.8% | 185 | 1127 / 1 |

Trường của file thô:

- `results/llm_full_a100/*.jsonl` (1.9–4.0 MB mỗi file): `idx, arm, cut, n_lines, [hint_lines], mode, calls, secs, reasoning_head, target, pair_idx, status, parsed, raw`. **Chỉ giữ `reasoning_head` (600 ký tự đầu), không có toàn văn suy luận và không có khóa `parse`.** `mode` (đếm trên 1126 `idx`): `audit` có think_forced 1058 / think_complete 68; `plain` 752 / 374; `audit_hint_nt` toàn `no_think`.
- `results/llm_ctx_test/*.jsonl` (11.3–11.6 MB): `idx, arm, cut, n_lines, [ctx_chars], mode, calls, secs, reasoning, [first_answer], target, pair_idx, status, parse, parsed, raw`. Có **toàn văn `reasoning`** (trung vị khoảng 7500 ký tự). `first_answer` vắng ở 82 / 68 / 54 dòng của ba nhánh (`audit` / `audit_ctx` / `audit_ctxfake`), có ở các dòng còn lại. `ctx_chars` là độ dài khối ngữ cảnh thực sự đưa vào prompt; khi ngữ cảnh rỗng, `llm_audit.py` chèn chuỗi `/* nothing found */` nên `ctx_chars` = 19 (66 dòng ở `audit_ctx`, 100 dòng ở `audit_ctxfake`). Vì vậy `ctx_chars > 0` không có nghĩa là có ngữ cảnh.
- `results/openvul_test/*.jsonl` (9.2–11.3 MB): như `llm_ctx_test`, có toàn văn `reasoning` (trung vị khoảng 7700–8450 ký tự) và `parse`; `first_answer` có ở 468 dòng của `plain`, vắng ở 254 dòng của `audit` và 382 dòng của `audit_hint`.
- `parsed` ở mọi nhánh có `vulnerable` và `probability`; ở các nhánh kiểm toán có thêm `sinks[]` (mục 4).

Nguồn đầu vào của `llm_ctx_test` theo hai script còn lưu: `colab/work/job_llm_audit.sh` chạy nhánh `audit` từ `upload/pv_test_pairs.jsonl`; `colab/work/job_llm_ctx_test.sh` chạy `--arms audit audit_ctx audit_ctxfake` từ `upload/ctx_test_pairs.jsonl` vào cùng thư mục, cả hai với `--max_model_len 20480`. File thô không ghi dòng `audit` nào đến từ lần chạy nào.

**exp6 không có gì mới.** `experiments/exp6_openvul_line_audit/results/openvul_test/*` giống từng byte với `results/openvul_test/*` (cả 9 file), và `joint_rescore_summary.json/.md`, `leak_audit_openvul.json`, `openvul_rescore_summary.json/.md` cũng giống bản ở `results/`. File duy nhất chỉ có ở exp6 là `experiments/exp6_openvul_line_audit/results/openvul_test_summary.json` (1886 B, cùng cấu trúc với `scores/summary.json`).

### 3.4 Lượt LLM chưa đủ cặp hoặc chỉ là thử

| Đường dẫn | Mô hình / nhánh | Số dòng | Số cặp đủ hai thành viên |
|---|---|---|---|
| `results/b8k_testpairs/audit.jsonl` (28014785 B) và `scores/audit/primevul_test_scores.jsonl` | Qwen3.5-9B `audit`, `--think_budget 8192`; toàn văn `reasoning` trung vị 24849 ký tự | thô 1110 (1108 `idx`), điểm 1108 | **550/564**; thêm 7 cặp chỉ có hàm lỗ hổng, 3 cặp chỉ có hàm đã vá; `audit.errors.jsonl` 1664 B |
| `results/gd1_sanity/{plain,debate_nms}.jsonl` + `scores/` | Leopo1d/OpenVul-Qwen3-4B-GRPO; có `seed`, `stage1`, `stage2` | 4 | 2 (`v_idx` 4681, 4706) |
| `results/gd1_smoke50a_partial/plain.jsonl` + `scores/plain/` | OpenVul-GRPO `plain`, `n_samples` = 3; `parsed` có `vote_rate, n_valid, n_samples` | 51 | 25, thêm 1 cặp chỉ có hàm lỗ hổng |
| `results/llm_smoke_a100/{audit_hint,audit_hint_nt}.jsonl` + `scores/` | Qwen3.5-9B | 40 | 20 |
| `results/llm_smoke/audit_hint.jsonl` | lược đồ cũ (`finish, retry, usage`); không có file điểm | 6 | 2 |
| `results/llm_smoke8k/smoke8k.jsonl` | `audit`, ngân sách 8k; không có file điểm | 8 | 4 |
| `results/llm_smoke8k/smoke8k_rest.jsonl` | 3 trong 131 hàm lỗ hổng ngoài cặp | 3 | 0 — **đầu ra LLM duy nhất trên hàm ngoài cặp** |

### 3.5 Kiểm toán guard theo luật trên điểm dòng pv1

`results/guard_audit_pv1/audit.json` (582593 B) là một từ điển khóa theo `idx` (chuỗi), 1126 khóa, đủ 564/564 cặp. Mỗi giá trị: `{n_code, n_guards, sinks: [{line, p, logit, n_ident, guarded}]}`, 5 sink mỗi hàm (3 hàm có 4). Bảy biến thể điểm (`max_logit`, `topk_mean_p`, `unguarded_max`, `unguarded_sum`, `unguarded_count`, `guard_density`, `neg_guard_count`) **không được lưu thành file điểm**, nhưng tính lại được từ `audit.json` theo công thức trong chú thích đầu `guard_audit.py` (ví dụ `guard_density` = −`n_guards` / `n_code`, `unguarded_max` = max của `p × (1 − guarded)`). Chỉ số đã tính sẵn nằm ở `results/guard_audit_pv1/pair_protocol.json`.

### 3.6 Thí nghiệm cũ exp1–exp3 (trường `prob`)

Mỗi file có trường `idx, target, prob`, 25911 dòng, đủ 564/564 cặp, phủ cả full test.

| Đường dẫn | Mô hình | Cặp hòa /564 | Xếp đúng cặp |
|---|---|---|---|
| `experiments/exp1_linevul_on_primevul/results/full_test_predictions.jsonl` | LineVul (`data/ckpt/12heads_linevul_model.bin`, huấn luyện trên Big-Vul); `prob > 0.5` ở 6.9% | 209 | 47.3 |
| `experiments/exp2_context_strategies/results/full_test_{head,headtail,slice,slide_max,slide_mean}.jsonl` | cùng checkpoint LineVul, năm cách cắt ngữ cảnh | 209 / 212 / 209 / 105 / 9 | 47.3 / 49.6 / 49.4 / 45.3 / 46.0 |
| `experiments/exp3_pilot_train/results/{head,head_codebert-c,head_unixcoder-base,slice,slide}/full_test.jsonl` | huấn luyện thử trên PrimeVul: microsoft/codebert-base, neulab/codebert-c, unixcoder-base | — | 42.5 / 44.1 / 40.2 / 44.0 / 42.8 |

Kèm theo: `experiments/exp1_linevul_on_primevul/results/pair_predictions.jsonl` (564 dòng, `commit_id, idx_vuln, idx_fixed, prob_vuln, prob_fixed`) và `localization_records.jsonl` (564 dòng, chỉ hàm lỗ hổng; 357 dòng có `ifa`, `top1`, `top5`, `top10`); exp2 có `localization_*.jsonl`, `ranking_check.json`, `results.json`; mỗi thư mục exp3 có `pair_predictions.jsonl` (`idx_vuln, idx_fixed, prob_vuln, prob_fixed`), `localization.jsonl`, `results.json`, `valid_curve.json`. `experiments/exp4_secvuleval/results/` không có điểm.

### 3.7 Đầu ra thử không dùng được

`exp5_out/smoke/` ở gốc repo (`primevul_test_scores.jsonl` 100 dòng, 0 cặp đủ), `experiments/exp5_line_labels/exp5_out/smoke/pv/`, `colab/work/smoke/` (`smoke_lw/primevul_test_scores.jsonl` 400 dòng, 0 cặp đủ), `results/smoke/{head_results.json, slide_results.json}`. Tất cả là chạy khói, không phải kết quả.

### 3.8 Danh sách gọn: nhánh nào dùng được ngay cho cả 564 cặp

- **Trường `logit`, phủ cả full test (25911 hàm):** 13 lượt mô hình dòng ở 3.1.
- **Trường `logit`, phủ cặp + 131 + 2000 hàm ngoài cặp:** 9 phương pháp Tier 1 (`fulltest_scores.jsonl`).
- **Trường `logit`, chỉ hàm trong cặp:** `llm_full_a100` (`plain, audit, audit_hint, audit_rand, audit_hint_nt`), `llm_ctx_test` (`audit, audit_ctx, audit_ctxfake`), `openvul_test` (`plain, audit, audit_hint`); thêm `logit` hàm trong `pv1_rescore` và `_s0_pv1_anch`.
- **Trường `prob`, phủ cả full test:** 1 file exp1, 5 file exp2, 5 file exp3.
- **Tính lại được từ `audit.json`:** 7 biến thể guard audit.
- **Không đủ:** `b8k_testpairs` (550 cặp) và mọi lượt thử ở 3.4.

## 4. File điểm theo dòng

### 4.1 Điểm dòng của mô hình dòng trên cặp PrimeVul — có cho cả hàm đã vá

Lược đồ: `idx, target, pair_idx, chars, func, flaw_lines, logit, line_scores`. Đã kiểm ở mọi dòng: `len(line_scores)` bằng số dòng của `func`, và `logit == max(line_scores)`. Giá trị canh `-1000000000.0` xuất hiện ở 17852 trên 192876 giá trị dòng, chỉ ở dòng trống (1355 dòng trống khác vẫn có điểm thật); khi lấy top-k phải loại giá trị này. `flaw_lines` đánh số từ 0, khác rỗng ở 357 hàm lỗ hổng (tổng 1301 dòng, nhiều nhất 53 dòng một hàm), luôn rỗng ở hàm đã vá, và trùng với `flaw_lines` trong `inputs/pv_test_pairs.jsonl`.

**Cả tám file dưới đây đều có 564 dòng lỗ hổng + 564 dòng đã vá, `line_scores` khác rỗng ở mọi dòng.**

| File | Kích thước (B) | Mô hình | Kiểu `idx` |
|---|---|---|---|
| `results/eval_pv1_best/test_scores.jsonl` | 8420299 | pv1 (PrimeVul) | số nguyên PrimeVul; thứ tự dòng = file cặp |
| `results/eval_pv1_best/primevul_pair_lines.jsonl` | 8421427 | bản sao cùng giá trị, chỉ khác ký tự xuống dòng CRLF | số nguyên |
| `results/slide_ModernBERT-base_2048_s0_pv1/test_scores.jsonl` | 8420307 | pv1; khác `eval_pv1_best` ở 1 dòng `logit` và 66 giá trị dòng trong 13 hàm, lệch tối đa 0.0626 | số nguyên |
| `results/pv1_rescore/primevul_pair_lines.jsonl` | 8469364 | cùng checkpoint pv1, chấm lại bằng `score_pairs_lines.py`; 1040 dòng `logit` lệch tối đa 0.084, giá trị dòng lệch tối đa 0.4258 | chuỗi `v{k}` / `f{k}` |
| `results/slide_ModernBERT-base_2048_s0_pv1_anch/primevul_pair_lines.jsonl` | 8469258 | mô hình khác: pv1 huấn luyện với nhãn neo | chuỗi |
| `results/slide_ModernBERT-base_2048_s0_contrast03_conv/primevul_pair_lines.jsonl` | 8460025 | SecVulEval | chuỗi |
| `results/slide_ModernBERT-base_2048_s0_s13_conv/primevul_pair_lines.jsonl` | 8466979 | SecVulEval | chuỗi |
| `results/slide_ModernBERT-base_2048_s0_synth1/primevul_pair_lines.jsonl` | 8496998 | SecVulEval | chuỗi |

Với file `idx` chuỗi: `pair_idx` là chuỗi của hàm bên kia, và `func` trùng với dòng `k` / `k+1` của file cặp ở 1128/1128 dòng, nên có thể quy về `(v_idx, f_idx)` qua vị trí `k // 2`.

Tức là có điểm dòng cho hàm đã vá từ **năm mô hình khác nhau**: pv1, pv1 neo nhãn, và ba mô hình SecVulEval.

### 4.2 Điểm dòng trên SecVulEval test (không phải PrimeVul)

`results/<run>/test_scores.jsonl` của 11 lượt SecVulEval, mỗi file 2606 dòng (1061 lỗ hổng / 1545 không lỗ hổng, `flaw_lines` ở 1037 hàm). Tám lượt (`_s0`, `_s0_conv`, `_s0_contrast_conv`, `_s0_contrast03_conv`, `_s0_s13_conv`, `_s0_s13bal_conv`, `_s0_synth1`, UniXcoder) chỉ có `idx, target, pair_idx, flaw_lines, line_scores` (3.5–3.7 MB). Ba lượt (`_s0_base2`, `_s1_base2`, `_s0_lw`) có đủ khóa kể cả `func`, `logit` (khoảng 16.4 MB). **Cẩn thận tên file:** `test_scores.jsonl` trong thư mục pv1 là cặp PrimeVul, còn trong thư mục các lượt SecVulEval là SecVulEval test.

### 4.3 Đầu ra cấp dòng của LLM — cũng có cho hàm đã vá

- `parsed.sinks[]` trong file thô của mọi nhánh kiểm toán: mỗi phần tử `{line (đánh số từ 1), operation, operands, guards, verdict, reason}`, với `verdict` nhận các giá trị như `missing` / `sufficient`. Có ở cả hai thành viên: khác rỗng ở khoảng 555 hàm mỗi `target` trong `llm_full_a100` và `llm_ctx_test`; `openvul_test/audit` 486 hàm lỗ hổng / 471 hàm đã vá; `openvul_test/audit_hint` 470 / 442; `b8k_testpairs` 547 / 546.
- `hint_lines` (đánh số từ 1) trong các nhánh `audit_hint`, `audit_hint_nt`, `audit_rand`: 5 dòng với Qwen, 3 dòng với OpenVul, cho cả hai thành viên.

**Nguồn gợi ý đã kiểm.** `hint_lines` của `llm_full_a100/{audit_hint, audit_hint_nt}` (k = 5), `openvul_test/audit_hint` (k = 3) và `llm_smoke_a100/audit_hint` tái lập đúng ở 1077/1077 hàm không bị cắt (38/38 với lượt thử) khi lấy top-k dòng mã theo `line_scores` của `results/eval_pv1_best/test_scores.jsonl`; `results/slide_ModernBERT-base_2048_s0_pv1/test_scores.jsonl` cũng cho cùng kết quả. Vậy `upload/test_scores.jsonl` trong preset chính là file này. Nhánh `audit_rand` lấy `random.Random(f"{r['idx']}").sample(code, k)`, cũng tái lập được. Nhánh `debate_nms` của `gd1_sanity` dùng `diverse_topk_order` bán kính 3 nên không trùng top-k thô (0/4), đúng như thiết kế.

## 5. File ngữ cảnh

### 5.1 Lược đồ

`inputs/ctx_test_pairs.jsonl` (1128 dòng) và `inputs/ctx_valid_pairs.jsonl` (1124 dòng) có cùng trường: `idx, target, func, pair_idx, flaw_lines, line_scores, chars, project, commit_id, context, context_fake, ctx`.

- `context` và `context_fake` là chuỗi văn bản, **giống hệt nhau cho hai thành viên của một cặp** (đã kiểm 564/564), vì ngữ cảnh được dựng một lần cho mỗi cặp từ kho mã ở commit cha của commit vá.
- `ctx` là thống kê độ phủ: `commit_ok, files, own_found, callees, callees_resolved, callee_defs_shown, callers_shown, chars, fake_chars, diff_line_in_context`.
- `line_scores` luôn là `[]`; `flaw_lines` chỉ có ở hàm lỗ hổng.

### 5.2 Mỗi dòng mang ngữ cảnh gì (`build_context.py`)

Ngữ cảnh thật gồm hai phần, ngân sách `--budget` 8000 ký tự:

1. Định nghĩa, nguyên mẫu hoặc macro của các hàm mà hàm lỗ hổng gọi (`render_defs`, 70% ngân sách, tối đa 30 dòng mỗi định nghĩa), tiêu đề dạng `// def|macro|proto NAME (path)`.
2. Các chỗ gọi chính hàm đang xét (`render_calls`, k = 3, ±4 dòng), tiêu đề dạng `// call site in <caller> (path:line)`.

Tập file được tìm: các file C/C++ mà commit đụng tới, các header chúng include, và header cùng thư mục (`MAX_FILES` 30, `MAX_FILE_BYTES` 600000). Bộ đệm nằm ở `data/ctx/` (377 MB): `repos.json`, `commits/` (1071 file json), `files/<parent_sha>/…` (22198 file trong 1062 thư mục). Phía LLM, `llm_audit.py` cắt ngữ cảnh ở `MAX_CTX_CHARS = 9000`; không ngữ cảnh nào trong file test dài hơn mức đó.

### 5.3 Đối chứng "giả" được dựng thế nào

Nguyên văn trong `build_pair`:

```python
# control: same files, same budget, functions the vulnerable version does not call, random call sites of others
others = [n for n, ds in idx.defs.items() if n not in set(called) and n != own and any(d[0] == "def" for d in ds)]
rng.shuffle(others)
fake_defs, used_f, _ = render_defs(idx, others, max(used_d, 1), max_lines=30) if used_d else ([], 0, 0)
other_sites = [s for n, ss in idx.calls.items() if n != own for s in ss]
rng.shuffle(other_sites)
fake_calls, _ = render_calls(idx, other_sites, max(len(real) - used_f, 0) if real_calls else 0, own_def,
                             k=len(real_calls)) if real_calls else ([], 0)
fake = "\n\n".join(fake_defs + fake_calls)
```

với `rng = random.Random(int(v["idx"]))`. Diễn giải: lấy từ **cùng tập file**, với **cùng ngân sách ký tự** mà phần thật đã dùng, định nghĩa của những hàm mà hàm lỗ hổng **không gọi**, cộng với chỗ gọi của những hàm khác (số lượng bằng số chỗ gọi thật). Định nghĩa giả chỉ được sinh khi phần thật có định nghĩa; chỗ gọi giả chỉ được sinh khi phần thật có chỗ gọi. Mục đích: phần hơn của ngữ cảnh thật so với giả không thể quy cho "nhiều chữ hơn".

Kiểm rò rỉ: `diff_line_in_context` đúng khi một dòng khác nhau giữa hai phiên bản (dài hơn 12 ký tự sau khi bỏ khoảng trắng) xuất hiện trong ngữ cảnh thật hoặc giả.

### 5.4 Độ phủ trên cặp test

| Đại lượng | Test (564 cặp) | Valid (562 cặp) |
|---|---|---|
| Có ngữ cảnh thật khác rỗng | **531** | 523 |
| Có ngữ cảnh giả khác rỗng | **514** | 490 |
| Có thật nhưng không có giả | 17 | 33 |
| Có giả nhưng không có thật | 0 | 0 |
| `commit_ok` | 552 | 547 |
| `own_found` | 499 | 482 |
| Có định nghĩa hàm được gọi | 478 | 454 |
| Có chỗ gọi | 340 | 370 |
| Có cả hai | 287 | 301 |
| `diff_line_in_context` đúng | 18 | 28 |

Test, 33 cặp không có ngữ cảnh thật gồm 12 cặp lấy commit thất bại (`v_idx` 195095 e2guardian, 197197 systemd-stable, 197850 zsh, 206043 gimp, 208489 at-spi2-core, 210963 php-src, 212339 icecast-server, 212934 cyrus-imapd, 213998 libtpms, 215264 perl5, 216654 core, 216767 core) và 21 cặp lấy được commit nhưng ngữ cảnh rỗng. 53 cặp chỉ có chỗ gọi mà không có định nghĩa.

Độ dài ngữ cảnh thật (các cặp khác rỗng, min / q25 / trung vị / q75 / q90 / max): 103 / 803 / 1570 / 2956 / 5241 / 6777, trung bình 2134. Ngữ cảnh giả: 110 / 726 / 1417 / 2884 / 5073 / 6577, trung bình 2015. `callee_defs_shown`: 0 / 1 / 4 / 8 / 12 / 36. `callers_shown`: 0 / 0 / 1 / 2 / 3 / 3.

Tóm tắt có sẵn: `inputs/ctx_test_summary.json` = `{commit_ok 0.979, files 20.491, own_found 0.885, callees 16.479, callees_resolved 6.278, callee_defs_shown 5.082, callers_shown 1.145, chars 2009.484, fake_chars 1836.564, diff_line_in_context 0.032, pairs 564, pairs_with_context 531, pairs_with_callee_def 478, pairs_with_caller 340}`; `inputs/ctx_valid_summary.json` = `{commit_ok 0.973, files 19.829, own_found 0.858, callees 14.02, callees_resolved 5.909, callee_defs_shown 5.007, callers_shown 1.253, chars 1931.343, fake_chars 1711.785, diff_line_in_context 0.05, pairs 562, pairs_with_context 523, pairs_with_callee_def 454, pairs_with_caller 370}`.

Hệ quả cho phân tích: khi so `audit_ctx` với `audit_ctxfake`, 33 cặp không có ngữ cảnh thật và 50 cặp không có ngữ cảnh giả nhận chuỗi `/* nothing found */`; nên lọc theo `context` khác rỗng trong `inputs/ctx_test_pairs.jsonl`, không theo `ctx_chars`.

## 6. File chỉ số đã tính sẵn

Lưu ý chung: `pair_protocol.py`, `compare_arms.py`, `fulltest_metrics.py` cần numpy (và sklearn); Python trên máy này không có, nên không chạy lại được tại chỗ. Các file dưới đây là kết quả đã tính trên Colab.

### 6.1 `pair_protocol*.json`

Cấu trúc mỗi lượt: `{"pairs": {<tập con>: {…}}, "pairs_scored", "pairs_total", "lines_anvil_style": {…}}`.

- Tập con: `all` (564), `length_matched_5pct` (337), `patch_adds_code` (482), `patch_removes_code` (65); có thêm `clean` / `leaked` khi truyền `--clean_json`.
- Khóa trong mỗi tập con (bản script hiện tại): `n, rank_acc, rank_acc_ci, rank_acc_debiased, rank_acc_debiased_tiebreak, ties_pct, length_rule_longer_is_fixed, t0, t_median`.
- Khóa trong `t0` và `t_median`: `threshold, flag_rate, P-C, P-V, P-B, P-R, net, net_ci, null_P-C, null_net`.
- Khóa trong `lines_anvil_style`: `n_functions, n_flaw_lines, mfr, n_mfr, rand_mfr, line_roc_auc, top1, top3, top5, top10, top{k}_ci, rand_top{k}`.

**Cảnh báo về phiên bản khóa.** File ghi bằng script cũ chỉ có 7 khóa mỗi tập con (`n, rank_acc, rank_acc_ci, rank_acc_debiased, length_rule_longer_is_fixed, t0, t_median`), và `rank_acc_debiased` của chúng bằng `rank_acc_debiased_tiebreak` của script mới, tức là cặp hòa bị phá hòa bằng phần dư độ dài thay vì tính 0.5. Ví dụ nhánh `audit` của Qwen: file cũ ghi 47.0; file mới ghi `rank_acc_debiased` 56.56, `rank_acc_debiased_tiebreak` 46.99, `ties_pct` 34.04. Với LLM (khoảng 25–50% cặp hòa) hai con số khác nhau cả chục điểm, nên **không được so `rank_acc_debiased` giữa file cũ và file mới.**

| File | Định dạng | Các lượt bên trong |
|---|---|---|
| `results/pair_protocol.json` (35026 B) | cũ, không có `pairs_scored` | `slide_ModernBERT-base_2048_s0`, `_s0_conv`, `_s0_contrast_conv`, `_s0_contrast03_conv`*, `slide_unixcoder-base_1024_s0_conv`, `_s0_synth1`*, `_s0_s13_conv`*, `_s0_s13bal_conv` (* = có `lines_anvil_style`) |
| `results/eval_pv1_best/pair_protocol.json` | cũ | `eval_pv1_best`; `lines_anvil_style`: `top1` 18.8, `top5` 50.4, `mfr` 22.8, `line_roc_auc` 0.747 |
| `results/guard_audit_pv1/pair_protocol.json` (25640 B) + `.md` | cũ | `guard_density, max_logit, neg_guard_count, topk_mean_p, unguarded_count, unguarded_max, unguarded_sum` |
| `results/llm_full_a100/pair_protocol.json` | cũ, `pairs_scored` 564 | `audit, audit_hint, audit_hint_nt, audit_rand, plain` |
| `results/llm_ctx_test/pair_protocol.json` | cũ | `audit, audit_ctx, audit_ctxfake` |
| `results/openvul_test/pair_protocol.json` (giống bản exp6) | cũ | `plain, audit, audit_hint` |
| `results/llm_smoke_a100/pair_protocol.json` | cũ | 20/564 cặp |
| `results/gd0_audit/pair_protocol_check.json` (33855 B) | **mới** | năm nhánh `llm_full_a100` chấm lại, thêm tập con `clean` (396) và `leaked` (168) |
| `results/gd3_1_probe_qwen25_7b/pair_protocol_t1.json` (26802 B) | **mới** | `zero_shot_yesno, probe_std, probe_len_balanced, probe_len_orth, probe_mixed_benign, mlp_len_orth`; **không có** `length_only, tfidf_word, probe_pair_margin` |

Giá trị tập `all` đọc từ các file trên (không tính lại). Cột "debiased" theo định nghĩa của chính file đó.

| Lượt / nhánh | `rank_acc` | `rank_acc_debiased` | `P-C` / `P-V` / `P-B` / `P-R` tại `t0` | `net` tại `t0` | `net` tại `t_median` |
|---|---|---|---|---|---|
| `eval_pv1_best` | 47.6 | 55.9 (cũ) | 0.7 / 2.1 / 97.0 / 0.2 | +0.5 | −1.6 |
| Qwen `plain` | 54.4 | 59.0 (cũ) | 12.9 / 62.8 / 15.8 / 8.5 | +4.4 | +6.4 |
| Qwen `audit` | 56.7 | 47.0 (cũ) | 16.8 / 61.9 / 9.6 / 11.7 | +5.1 | +11.0 |
| Qwen `audit_hint` | 54.7 | 43.6 (cũ) | 19.7 / 46.3 / 20.9 / 13.1 | +6.6 | +7.3 |
| Qwen `audit_rand` | 54.6 | 41.6 (cũ) | 22.7 / 37.1 / 24.1 / 16.1 | +6.6 | +4.4 |
| Qwen `audit_hint_nt` | 53.6 | 54.1 (cũ) | 15.4 / 61.7 / 11.3 / 11.5 | +3.9 | +2.0 |
| ctx `audit` | 56.1 | 49.0 (cũ) | 12.2 / 76.1 / 5.5 / 6.2 | +6.0 | +9.6 |
| ctx `audit_ctx` | 55.6 | 49.4 (cũ) | 13.3 / 69.7 / 9.2 / 7.8 | +5.5 | +9.8 |
| ctx `audit_ctxfake` | 54.5 | 47.2 (cũ) | 13.5 / 70.9 / 6.4 / 9.2 | +4.3 | +5.3 |
| OpenVul `plain` | 55.7 | 53.0 (cũ) | 19.5 / 51.2 / 19.1 / 10.1 | +9.4 | +4.4 |
| OpenVul `audit` | 50.8 | 44.9 (cũ) | 14.2 / 63.8 / 10.8 / 11.2 | +3.0 | +0.7 |
| OpenVul `audit_hint` | 55.1 | 44.7 (cũ) | 18.6 / 53.0 / 17.4 / 11.0 | +7.6 | +5.5 |
| T1 `zero_shot_yesno` | 51.3 | 61.8 (mới) | xem file | +0.0 | +1.4 |
| T1 `probe_std` | 77.5 | 76.1 (mới) | 11.2 / 48.6 / 39.2 / 1.1 | +10.1 | +10.6 |
| T1 `probe_len_balanced` | 77.8 | 75.7 (mới) | xem file | +6.0 | +6.7 |
| T1 `probe_len_orth` | 77.2 | 78.8 (mới) | xem file | +6.7 | +6.7 |
| T1 `probe_mixed_benign` | 60.3 | 65.2 (mới) | xem file | +1.4 | +1.8 |
| T1 `mlp_len_orth` | 72.3 | 75.3 (mới) | xem file | +5.0 | +5.0 |

Guard audit (tập `all`, `rank_acc` / `net` tại `t0` / `net` tại `t_median`): `guard_density` 53.2 / +0.0 / +2.8; `max_logit` 47.6 / +0.5 / −1.6; `neg_guard_count` 69.3 / +0.0 / +3.0; `topk_mean_p` 44.2 / +0.0 / −1.4; `unguarded_count` 51.2 / +0.2 / +2.1; `unguarded_max` 52.0 / +0.2 / +0.2; `unguarded_sum` 49.9 / +0.2 / +0.4. Các mô hình dòng huấn luyện trên SecVulEval có `rank_acc` 58.4–64.8.

### 6.2 `compare_arms.json`

Có ở `results/llm_full_a100/` (26590 B), `results/openvul_test/` (19030 B, giống bản exp6), `results/b8k_testpairs/` (29958 B, `n_pairs` 550, thêm nhánh `audit_8k`).

- Khóa gốc: `arms, contrasts, n_pairs`.
- `arms`: `line_model, plain, audit, audit_hint, audit_rand, audit_hint_nt, llm_mean` (tùy lượt). Tập con: `all` (564), `changed` (357), `add_only` (207), `length_matched` (337). Khóa mỗi ô: `n, P-C, P-V, P-B, P-R, net, net_ci, rank_acc, rank_acc_ci, rank_acc_debiased, rank_acc_debiased_tiebreak, ties, flag_rate`.
- `contrasts`: tên dạng `"audit_hint - audit_rand"`, `"audit_hint - audit"`, `"audit - plain"`, `"audit_hint - plain"`, `"audit_hint - audit_hint_nt"`, `"llm_mean - plain"`, `"plain - line_model"`, và `"audit_8k - audit"` ở b8k. Mỗi cái: `{meaning, <tập con>: {n, net, net_ci, rank, rank_ci, rank_d, rank_d_ci}}`.
- Ví dụ: Qwen `"audit_hint - audit_rand"` `all.net` 0.0 [−6.74; 6.91]; OpenVul `"audit - plain"` −6.38 [−12.23; −0.53]; b8k `"audit_8k - audit"` −1.64 [−6.55; 3.27].

### 6.3 `scores/summary.json` của mỗi lượt LLM

Mỗi nhánh: `n, [n_samples], answered, answer_rate, [parsed_leniently], modes, transport_errors{logged, still_unanswered}, cut_functions, flag_rate, verdict_probability_consistent, gen_tokens{mean, median, max}, lines{n_vul_with_flaw_lines, a_missing_sink_is_a_flaw_line, any_sink_is_a_flaw_line, a_missing_sink_is_a_hint_line, missing_sinks_per_function}, [debate_stats{…}]`.

`flag_rate`: `llm_full_a100` — `audit` 76.5, `audit_hint` 63.3, `audit_hint_nt` 79.4 (`answer_rate` 94.7), `audit_rand` 56.9, `plain` 73.7; `llm_ctx_test` — 85.3 / 80.2 / 82.3 (`answer_rate` 100); `openvul_test` — `audit` 76.7, `audit_hint` 67.8, `plain` 66.0; `b8k_testpairs` — 89.6 (`gen_tokens.mean` 7231, `missing_sinks_per_function` 2.94). Định vị dòng của Qwen: `audit` có `a_missing_sink_is_a_flaw_line` 22.5 và `any_sink_is_a_flaw_line` 32.3; `audit_hint` có 24.7 / 41.0 và `a_missing_sink_is_a_hint_line` 68.3.

### 6.4 Phân tích ngữ cảnh

- `results/llm_ctx_test/by_type.json` (4999 B): khóa `<tầng>|t0` và `<tầng>|t50`. Các tầng: `all` (564), `fix touches a callee shown in context` (149), `fix touches no shown callee` (415), `callers shown` (340), `add-only fix` (205), `manual: needs outside (n small)` (12), `manual: local a_to_b (n small)` (15). Mỗi ô: `{n, net{audit, audit_ctx, audit_ctxfake}, real_minus_none[3], real_minus_fake[3]}`, bộ ba là hiệu, cận dưới, cận trên.
- `results/llm_ctx_test/preregistered_diff.json` (5173 B): khóa `<tập con>|<t0 hoặc t50>|<A-B>`. Tập con: `all` (564), `length_matched` (337), `length_matched_no_leakflag` (330), `length_matched_with_ctx` (320). Tương phản: `audit_ctx-audit_ctxfake`, `audit_ctx-audit`, `audit_ctxfake-audit`. Mỗi ô: `{n, net_A, net_B, diff, ci95}`. Ví dụ `all|t0|audit_ctx-audit_ctxfake` có `diff` 1.24 [−3.09; 5.33]; `length_matched_with_ctx|t50|audit_ctx-audit_ctxfake` có 9.69 [1.03; 19.94].

### 6.5 Tier 1 và Tier 2

- `results/gd3_1_probe_qwen25_7b/t1_results.json` (66406 B): `telemetry` (`model`, `max_len` 2048, `n_unique` 15066, `n_cut` 1979, `cut_pct` 13.14, `layers`, `peak_vram_gb` 15.53, `extract_secs` 3418), `split_stats` (`train_filter{raw 4354, clean 4347, dropped_commit 6, dropped_hash 1}`, `extra_benign_pool` 173561, `extra_benign_sampled` 2000, `test_pairs` 564, `test_seen_projects` 455, `test_unseen_projects` 109), `layer_sweep` (8 dòng: pool last / mean × tầng 13 / 19 / 23 / 27), và `methods[<tên>]` = `{config, pairs, fulltest}`.
  - `pairs` có các tập con `all, length_matched_5pct` (337), `length_matched_balanced` (564), `patch_removes_code` (65), `patch_adds_code` (482), `seen_projects` (455), `unseen_projects` (109), `changed` (357), `add_only` (207). Khóa mỗi tập con: `n, rank_acc, rank_acc_ci, rank_acc_debiased, ties_pct, length_rule_longer_is_fixed, spearman_log_chars, t0, t_median` (không có `null_*`).
  - `fulltest`: `n_scored` 3257, `weighted_prevalence, roc_auc, debiased_roc_auc, auprc, vds_fnr_at_05pct_fpr, recall_at_05pct_fpr, actual_fpr_pct, spearman_log_chars`.
  - Đủ cả 9 phương pháp. `rank_acc` / `rank_acc_debiased` / `roc_auc` / `debiased_roc_auc` / `auprc`: `length_only` 76.42 / 53.19 / 0.1952 / 0.5087 / 0.0152; `tfidf_word` 73.67 / 69.77 / 0.323 / 0.4939 / 0.0179; `zero_shot_yesno` 51.33 / 61.79 / 0.7636 / 0.5653 / 0.0757; `probe_std` 77.48 / 76.06 / 0.3328 / 0.4877 / 0.0188; `probe_pair_margin` 82.98 / 78.37 / 0.2433 / 0.4541 / 0.0178; `probe_len_balanced` 77.84 / 75.71 / 0.3859 / 0.4687 / 0.0253; `probe_len_orth` 77.22 / 78.81 / 0.4303 / 0.4548 / 0.0287; `probe_mixed_benign` 60.28 / 65.25 / 0.7811 / 0.5888 / 0.0857; `mlp_len_orth` 72.25 / 75.27 / 0.7477 / 0.5825 / 0.0653.
  - Kèm `t1_report.md` và hai file log.
- `results/gd3_2_lora_sanity/t2_results.json` (982 B): `telemetry` (`lora_r` 16, `lora_alpha` 16, `trainable_params` 40409607, `peak_vram_gb` 12.49, `train_secs` 1014), `split_stats` (`train_pairs` 200, `valid_pairs` 100, `test_pairs` 564), `curve` (1 điểm: `train_loss` 2.318, `val_bal_rank` 55.97, `val_rem_rank` 46.15, `val_debias_roc` 0.5411, `val_composite` 0.5504), và **`test_pairs`, `test_fulltest`, `gate` đều là `null`** (chạy với `--skip_test`). Tier 2 chưa có số test nào.

### 6.6 Kiểm rò rỉ và tập cặp sạch

- `results/leak_audit_openvul.json`: chỉ so với dữ liệu SFT. `total_pairs` 564, `leaked_pairs_count` 156, `clean_pairs_count` 408, `leak_percentage` 27.66, `clean_pair_indices`, `leaked_pair_indices`.
- `results/gd0_audit/leak_audit_openvul_grpo.json`: SFT ∪ RL. `sft_leaked_count` 156, `rl_leaked_count` 15, `union_leaked_count` 168, `clean_pairs_count` 396, `leak_percentage` 29.79, `clean_pair_indices` (396), `leaked_pair_indices` (168), `per_dataset_overlap`.
- Cả hai lưu `clean_pair_indices` dạng `[v_idx, f_idx]`, khớp với cách khóa ở mục 0.1.
- `results/gd0_audit/smoke50_clean_pairs.json`: `seed` 42, `n_pairs` 50, `n_changed` 32, `n_add_only` 18, `clean_changed_pool` 255, `clean_add_only_pool` 141, `pair_indices`, `changed_pair_indices`, `add_only_pair_indices`.
- `results/leak_audit.json`: các khối trùng lặp và số `all` / `clean` theo lượt. `results/gd3_0_audit/primevul_audit.json` + `.md`: `split_stats, raw_overlap_before_filter, pair_stats, token_stats, project_overlap` (`n_train_projects` 592, `n_test_projects` 200, `n_shared_projects` 119, `test_pairs_seen_projects` 455, `test_pairs_unseen_projects` 109), `manifest_integrity`.

### 6.7 Các file tóm tắt khác

- `results/joint_rescore_summary.json` + `.md`: các nhánh `"plain (Zero-shot)"`, `"audit (Default t0)"`, `"audit (Prob >= 85%)"`, `"audit_hint (Default t0)"`, `"audit_hint (Prob >= 85%)"`, `"audit_hint (Prob >= 85% + Sink-in-Hint)"`, `"audit_rand (Default t0)"`, `"audit_ctx (Default t0)"`, `"audit_ctxfake (Default t0)"` × các tập `"ALL (564 pairs)"`, `"CLEAN (408 pairs)"`, `"LEAKED (156 pairs)"`, `"CHANGED (357 pairs)"`, `"ADD_ONLY (207 pairs)"`, `"LENGTH_MATCHED (<5%)"`; khóa `P-C, P-V, P-B, P-R, Net, n, Net_CI95`. `results/openvul_rescore_summary.json` + `.md` cùng dạng, không có `audit_rand`.
- `results/gd1_smoke50a_partial/partial_eval_vs_sft.json` (5017 B): `grpo_partial_stats` (51 hàm, 153 rollout, 25 cặp đủ, `flag_rate_pct` 86.27), `apples_to_apples_complete_pairs` (25 cặp; các mô hình `"OpenVul-GRPO plain (n=3)"`, `"OpenVul-GRPO plain (n=1, s0)"`, `"OpenVul-SFT plain"`, `"Qwen3.5-9B plain"`, `"Qwen3.5-9B audit_ctx"`, mỗi cái có `P-C_count … P-R_count, P-C … P-R, net, rank_acc, ties_pct, flag_rate`), `smoke50_full_baselines`.
- `results/gd0_audit/nms_hunk_rescore.json` + `.md`: `primevul{changed_357, add_only_after_207, add_only_both_207, all_anchored_after_564}` mỗi cái `{raw, nms_r3, longest, anchor}`; `secvuleval{controls, <6 lượt>{raw, nms_r3}}`. `results/gd0_audit/openvul_grpo_prompt_info.json` (479788 B).
- `results/transfer_analysis.json`: `analysis, baseline_run, n_runs` 13, `runs[{run, label, kind, model, best_epoch, secvuleval, primevul, delta_vs_plain}]`, `cross_run_correlations`.
- `results/controls.json` (độ dài / neo / ngẫu nhiên × `lines_ALL/A/B/C`, `function`, `pairs`), `results/controls_primevul_lines.json` (`longest_line`, `most_tokens` theo định dạng `lines_anvil_style`).
- `results/<run>/primevul_results.json`: `trained_on, model, strategy, max_len, pairs_and_lines{lines_ALL/A/B/C{n, median_ifa, top1, top5, top10, rand_*}, function{n, vulnerable, auprc, roc_auc, spearman_with_tokens}, pairs{n, ties, ranking_acc_ties_half, ranking_acc_non_tied}, same_text_flaw_lines}, full_test{n 25911, vulnerable 695, auprc, roc_auc, spearman_with_tokens}`. Ví dụ `full_test`: `eval_pv1_best` có `auprc` 0.08448, `roc_auc` 0.7848, `spearman_with_tokens` 0.6725; `_s0_conv` có 0.01689 / 0.2484 / −0.7669.
- Bootstrap và khử độ dài, cùng khuôn `{<lượt>: {top1, top5, top10, pair, same_text: {point, ci95}}, "<B> - <A>": {…}}`: `results/bootstrap_conv_vs_contrast_conv.json`, `results/cmp_base2_vs_conv/{bootstrap.json, bootstrap_2seeds.json, debias.json}`, `results/cmp_lw_vs_base2/{bootstrap_vs_s0.json, bootstrap_vs_s1.json}`, `data/bootstrap_*.json` (5 file).
- `data/aggregate_scores.json` (9 cách gộp điểm dòng × `raw` / `debias`), `data/debias_length.json` (`secvuleval_test`, `primevul_full_test`), `data/ensemble_scores.json` (`members, sv_top1, sv_top5, sv_top10, sv_pair_raw, sv_pair_debias, sv_roc_raw, sv_roc_debias, sv_spearman_len, pv_pair_raw, …`), `data/counterfactual_synth1.json` (trùng `results/counterfactual_synth1.json`), `data/probe_guards_*.json` (5 file; `summary`, `insert` ×250, `delete` ×250), `results/label_noise_stats.json` + `.md`. Các file này mới chỉ được xem cấu trúc khóa, chưa đọc giá trị.

### 6.8 `fulltest_metrics.py`

Không tìm thấy file đầu ra nào của script này trên máy. Định dạng nó sẽ ghi: `{"n_full", "n_full_vulnerable", "rows": {"<tên> | <ngưỡng>": {accuracy, precision, recall, f1, benign_flag_rate, balanced_accuracy, tp, fp, tn, fn, *_ci, threshold}}}`. Tham số `--llm name=pairs_scores.jsonl,rest_scores.jsonl` cần file điểm cho các hàm ngoài cặp, thứ không tồn tại (mục 7).

## 7. Chỗ thiếu

### 7.1 Thiếu ảnh hưởng trực tiếp đến phân tích ngoại tuyến

1. **Không có điểm LLM cho hàm ngoài cặp.** `inputs/fulltest_rest.jsonl` (2131 hàm) chưa từng được chấm bằng LLM, trừ 3 dòng thử ở `results/llm_smoke8k/smoke8k_rest.jsonl`. Hệ quả: mọi chỉ số full test (độ chính xác, F1, tỉ lệ báo động giả trên hàm lành) cho nhánh LLM đều không tính được; chỉ mô hình dòng, Tier 1 và exp1–exp3 có.
2. **Không có điểm LLM cho cặp valid.** `inputs/valid_pairs.jsonl` và `inputs/ctx_valid_pairs.jsonl` có văn bản nhưng không có lượt chấm nào trên máy. Lượt `llm_ctx_valid` đã chạy trên Colab ngày 2026-10-24 (60 cặp valid = 120 hàm × `audit` / `audit_ctx` / `audit_ctxfake`, thoát mã 0), nhưng chỉ còn log `colab/work/logs/exp5a100_llm_ctx_valid.log` với dòng tóm tắt (`flag_rate` 80.0 / 79.2 / 82.5). Hệ quả: không có tập giữ riêng để chọn ngưỡng hay trọng số gộp cho LLM; mọi lựa chọn như vậy trên test đều là chọn trên chính tập đánh giá.
3. **Không có đặc trưng ẩn Tier 1.** `PLAN_V3_BREAKTHROUGH.md` dòng 96 nói bộ đệm `colab/work/qwen25_7b_feats.npz` (864.32 MB, 10 mảng) được lưu cục bộ; trên thực tế không có file `.npz`, `.npy`, `.safetensors`, `.pkl` hay `.parquet` nào trong cây repo. Không huấn luyện lại thăm dò được; chỉ còn điểm đã xuất.
4. **Tier 2 chưa có điểm test.** `gd3_2_lora_sanity` chạy với `--skip_test`. Các lượt `gd3_2_lora_nohint` (`scores/lora_nohint`, `pair_protocol_t2.json`), `gd3_2_head_only`, `gd3_2_head_only_sanity` có trong preset nhưng chưa chạy.
5. **`llm_full_a100` không giữ toàn văn suy luận**, chỉ `reasoning_head` 600 ký tự. Muốn phân tích lập luận của Qwen thì phải dùng `llm_ctx_test` hoặc `b8k_testpairs`.
6. **`b8k_testpairs` thiếu 14 cặp** (550/564).
7. **Không có trường CVE**; `cwe` chỉ có ở 29/564 cặp test. Phân tầng theo CWE trên test gần như không khả thi.
8. **Nhánh GRPO chưa hoàn tất.** `gd1_smoke50a` chỉ còn `gd1_smoke50a_partial` với nhánh `plain` (25 cặp đủ); không có `plain_hint_nms.jsonl`, `plain_rand.jsonl`, `pair_protocol.json`, `compare_arms.json`, `ablation_n1_vs_n3.json`. `openvul_smoke` và `gd1_smoke50` không có thư mục kết quả.
9. **Máy này không có numpy / sklearn / torch.** `pair_protocol.py`, `compare_arms.py`, `fulltest_metrics.py` không chạy được; phân tích mới phải viết bằng thư viện chuẩn hoặc chạy trên Colab.

### 7.2 Thiếu về mô hình dòng

- `results/slide_ModernBERT-base_2048_s0_contrast/` không có file điểm.
- `results/slide_ModernBERT-base_2048_s0_pv1_anch/` và `results/pv1_rescore/` không có `primevul_test_scores.jsonl` cho full test, chỉ có `primevul_pair_lines.jsonl`.
- Các biến thể và seed được nhắc trong tài liệu hoặc preset nhưng không có thư mục: `_s{1,2}_conv`, `_s{1,2}_s13_conv`, `_s{1,2}_synth1`, `_s{1,2}_contrast03_conv`, `_s0_conv_clean`, `_s0_pv_lw_clean`, `_s0_secvul_lw_clean`, `_s0_pv_mix_conv`, `_s0_mix_conv` (tài liệu ghi chưa chạy; `data/colab_ckpt/…_s0_mix_conv/` chỉ có `pull.log`), `_s{0,1}_s13b2` (tài liệu ghi mất cùng máy ảo rồi bỏ).
- Chỉ có một seed cho hầu hết biến thể; hai seed chỉ có ở `base2`.
- `data/colab_ckpt/slide_ModernBERT-base_2048_s0_s13bal_conv/` khác bản ở `results/` (mục 3.1).

### 7.3 Đường dẫn được tài liệu nhắc nhưng không tồn tại

- `LABEL_NOISE.md`: `../../data/bootstrap_conv_vs_clean.json`, `../../data/debias_conv_clean.json`, `results/compare_conv_clean.md`, `results/slide_ModernBERT-base_2048_s0_conv_clean`.
- `README.md`: `../../data/bootstrap_s0_vs_s1_conv.json`, `results/slide_ModernBERT-base_2048_s1_conv`.
- `PLAN_V3_BREAKTHROUGH.md`: `colab/work/qwen25_7b_feats.npz`.
- Thư mục dữ liệu dẫn xuất: `data/secvul_lines_clean`, `data/secvul_lines_diff`, `data/primevul_lines_clean`, `data/primevul_lines_b80k`. Trên máy chỉ có `data/primevul_lines`, `data/secvul_lines`, `data/synth_guards`.

### 7.4 Tên file trên máy ảo và bản tương ứng trên máy

| Tên trong preset (`upload/…`) | Bản cục bộ |
|---|---|
| `upload/test_scores.jsonl` | `results/eval_pv1_best/test_scores.jsonl` (đã kiểm bằng cách tái lập `hint_lines`) |
| `upload/taxonomy_test_pairs.jsonl` | nhiều khả năng là `results/patch_taxonomy/test_pairs.jsonl`; không có file nào mang đúng tên này trên máy, và tôi không kiểm được sự tương ứng |
| `upload/manual_labels_test40.json` | `results/patch_taxonomy/manual_labels_test40.json` |
| `upload/fulltest_manifest.json` | `inputs/fulltest_manifest.json` |
| `upload/leak_audit_openvul_grpo.json`, `upload/smoke50_clean_pairs.json` | `results/gd0_audit/…` |
| `upload/openvul_grpo_plain_templates.json` | `inputs/openvul_grpo_plain_templates.json` |

`colab/work/push/` rỗng. `colab/work/` (574 MB) còn lại gồm: 18 script `job_*.sh`, `logs/` (18 file log), `smoke/` (573 MB, chạy khói), bốn file `sync_exp5*.zip`, `watch_events.log`, và các file đánh dấu `exit_*`.

### 7.5 Những thứ tôi chưa mở

Giá trị bên trong các file ở gạch đầu dòng cuối mục 6.7; `results/<run>/results.json` và `curve.json` của từng lượt; `experiments/exp6_openvul_line_audit/README.md`; nội dung `data/primevul_lines/{train,valid}.jsonl` và `data/secvul_lines/{train,valid}.jsonl` (chỉ xem kích thước); các file zip trong `colab/work/`.
