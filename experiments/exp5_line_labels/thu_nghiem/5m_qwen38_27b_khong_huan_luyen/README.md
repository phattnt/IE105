# 5m – Qwen3.8-27B (4-bit), không huấn luyện thêm, chỉ nhìn thân hàm, trên cặp vá mới (bước E1 của lộ trình)

> Trạng thái: **đã đóng (11/12/2026) – không củng cố được, dừng nhánh "hỏi một hàm rời trên máy 15–20 GB"** – tác tử duyệt theo ủy quyền của người dùng ([DINH_HUONG.md](../../../../docs/DINH_HUONG.md), nhật ký 11/12/2026) · Trần chi phí: 4,0 CU theo giá cũ, nâng lên 7,0 CU sau lượt thử, **rồi 15 CU** cho bước lặp lại (xem "Bước lặp lại") · Kết quả: `results/`

Đây là bước **E1** trong lộ trình của [docs/DINH_HUONG.md](../../../../docs/DINH_HUONG.md) (mục 5), thử giả thuyết **H8**: một mô hình mở vừa máy 15–20 GB VRAM, không huấn luyện thêm, chỉ nhìn thân hàm, có tách được bản lỗi với bản vá trên cặp vá sau mốc kiến thức rõ hơn các mô hình 4B–9B đã đo (−2 đến +7 trên `e7_post`) và hơn luật độ dài không. E1 cũng là mốc bắt buộc cho E2 (nếu E2 được mở).

## Câu hỏi nghiên cứu

Trên 45 cặp `e7_post` (vá sau mốc, ngoài nhân Linux), `RedHatAI/Qwen3.8-27B-INT4` hỏi thẳng "hàm này có lỗ hổng không" đạt Net@med bao nhiêu, với và không với suy nghĩ trước khi trả lời?

## Cách làm

Mọi lựa chọn dưới đây chốt **trước khi có điểm nào của mô hình**. Lượt chạy thử (`e1_smoke`) chỉ dùng để kiểm kỹ thuật (nạp được, xác suất hợp lệ, tỉ lệ bị cắt suy nghĩ, tốc độ); tác tử không in hay xem Net của lượt thử.

**Mô hình:** `RedHatAI/Qwen3.8-27B-INT4` (W4A16, gốc `Qwen/Qwen3.8-27B`, phát hành 14/08/2026; mốc kiến thức không được công bố). Chạy bằng vLLM bản ổn định mới nhất (ghi phiên bản khi chạy; model card kiểm trên 0.28) trên Colab L4, chế độ offline, `max_model_len = 8192`, bỏ phần xử lý ảnh (`limit_mm_per_prompt` = 0 ảnh, 0 video). Nếu không nạp được trên L4 thì dùng `Qwen/Qwen3-32B-AWQ` như kế hoạch đã ghi, và báo rõ.

**Dữ liệu (hai bộ, báo tách riêng):**

| Bộ | Cặp | Vai trò |
|---|---:|---|
| `main148` = [`post_cutoff_148_pairs.jsonl`](../../inputs/post_cutoff_148_pairs.jsonl) | 148 (`e7_post` 45, `e5_post` 45, `e7_pre` 13, `e5_pre` 45) | **cổng** đặt ở `e7_post` |
| `ext` = cặp `e7_post` mới của đợt thu A2 (`post_cutoff_more_pairs.jsonl`), sau khi `build_e1_inputs.py` loại cặp hỏng hoặc trùng | 145 | báo thêm, **không đặt cổng**; tăng cỡ mẫu cho nhóm `e7_post` (gộp 190 cặp) |

Bộ `ext` chưa từng được kiểm. Kiểm ở `build_e1_inputs.py` loại 19/164 cặp vì trùng hàm với bộ 148 hoặc trùng nhau trong bộ (cùng một hàm được vá ở nhiều commit), không cặp nào hỏng theo các luật còn lại ([ext_check.json](results/e1_inputs/ext_check.json)). 65/145 cặp là FFmpeg, nên báo thêm số khi bỏ FFmpeg.

Lát cắt báo thêm (đặt trước, theo DINH_HUONG): `e7_post_strict39` (39 cặp `e7_post` commit từ 14/08/2026) và `all_post_84` (90 cặp sau mốc trừ 6 cặp commit 04–08/08/2026) ([commit_dates.md](../5l_cong_cu_tinh_phu/results/e0_inputs/commit_dates.md)).

**Prompt (giống nhau cho mọi hàm; chỉ có thân hàm, không có tên file, CVE, commit hay bản còn lại của cặp):**

```
Here is a C/C++ function. You only see this function, not the rest of its project.

```<c|cpp>
<thân hàm>
```

Does this function contain a security vulnerability? Answer with exactly one word: YES or NO.
```

`<c|cpp>` lấy theo đuôi file trong trường `path`. Thứ tự 586 hàm được xáo (hạt giống 0); mỗi hàm là một yêu cầu độc lập.

**Hai nhánh:**

- **(A) `direct`:** `enable_thinking = False`, nhiệt độ 0, sinh đúng 1 token, đọc 20 xác suất đầu.
- **(B) `cot`:** `enable_thinking = True`, `reasoning_effort = "medium"` (mức mà bài `SBVUL` báo cho mô hình này, [lit_5](../../../../docs/tai_lieu/lit_5_bai_bao_cuoi_2026.md)), trần suy nghĩ 2.048 token, nhiệt độ 0,6 / `top_p` 0,95 / `top_k` 20, hạt giống 0. Hết trần mà chưa đóng `</think>` thì chèn câu đóng cưỡng bức (giống [llm_audit.py](../../llm_audit.py)) và tính là "bị cắt". Sau đó đọc 20 xác suất đầu của token trả lời đầu tiên. Nếu lượt thử cho thấy tỉ lệ bị cắt > 25% thì đổi sang `reasoning_effort = "low"` (chỉ theo tiêu chí kỹ thuật này, không nhìn độ chính xác).

**Điểm của một hàm:** `log P(YES) − log P(NO)` ở token trả lời đầu tiên. `P(YES)` cộng mọi token trong 20 token đầu mà chữ (bỏ khoảng trắng, viết hoa) là `YES`; tương tự `NO`. Thiếu một bên thì lấy xác suất của token thứ 20 làm cận trên cho bên đó. Ghi kèm `P(YES) + P(NO)`.

**Chấm:** [score_post148.py](../../score_post148.py) (cùng hàm `compute_pair_eval` của 5e–5h): Net@med, Net@t0 (ngưỡng 0 của điểm = mô hình nghiêng về YES), xếp hạng cặp, tách bản vá dài hơn / ngắn hơn, hiệu với `chars_longer` / `chars_shorter` trên cùng cặp kèm khoảng tin cậy.

## Cổng qua, luật dừng và quyết định theo từng kết cục

Chép từ bước E1 ở [DINH_HUONG.md](../../../../docs/DINH_HUONG.md) mục 5.

**Cổng kỹ thuật ở `e1_smoke`** (10 cặp đầu của bộ 148 = 20 hàm, cả hai nhánh): nạp sạch trên L4; `P(YES) + P(NO) ≥ 0,5` ở ≥ 90% hàm; nhánh B bị cắt ≤ 25%; ngoại suy tổng chi phí ≤ 4,0 CU. Nếu ngoại suy vượt trần: bỏ bộ `ext` khỏi nhánh B trước, rồi mới tính lại.

| Kết cục (trên 45 cặp `e7_post`, Net@med) | Quyết định |
|---|---|
| Ít nhất một nhánh **≥ +20**, hơn cả hai luật độ dài (khoảng tin cậy 95% của hiệu không chứa 0), giữ chiều trên `e7_post_strict39`, không đoán ngược ở nhóm bản vá ngắn hơn của `all_148`; nhánh B phải lặp lại ở hạt giống 1 | **Tín hiệu dương** cho H8. Ghi dữ kiện mới; xét mở rộng A2 và các bước dựa trên mô hình này. |
| Mọi nhánh **< +10** | **Luật dừng:** dừng nhánh "hỏi thẳng một hàm rời trên máy 15–20 GB". Mức hàm với ràng buộc hiện tại ghi là chưa giải được; chỉ còn E2 nếu E0 qua. |
| Từ **+10** tới dưới **+20** | Trước đây "báo người dùng trước khi mở A2". Theo ủy quyền: tác tử ghi số, dùng bộ `ext` (190 cặp `e7_post`) để xem khoảng tin cậy có hẹp lại quanh mức nào, rồi quyết và ghi lý do vào DINH_HUONG.md trước bước sau. |

Nhánh B chạy hạt giống 1 chỉ khi hạt giống 0 đạt Net@med ≥ +14 hoặc Net@t0 ≥ +14 trên `e7_post`.

Định nghĩa chốt thêm (tác tử, trước khi có số): "giữ chiều trên `e7_post_strict39`" = Net@med > 0 trên lát đó; "không đoán ngược ở nhóm bản vá ngắn hơn" = xếp hạng cặp ≥ 50% trên 15 cặp bản vá ngắn hơn của `all_148` (ước lượng điểm). Tất cả tính bằng [score_e1.py](../../score_e1.py).

## Chi phí

| Việc | Máy | Ước lượng |
|---|---|---:|
| Dựng danh sách hàm, kiểm bộ `ext` | máy cá nhân | 0 CU |
| Cài vLLM, tải mô hình (~19,5 GB), `e1_smoke` | L4 | ~0,4–0,6 CU |
| Nhánh A trên 586 hàm (chỉ đọc vào, 1 token ra) | L4 | ~0,1–0,3 CU |
| Nhánh B trên 586 hàm (≤ 2.048 token suy nghĩ mỗi hàm) | L4 | ~1,0–2,5 CU, chốt lại sau lượt thử |
| **Tổng** | | **trần 4,0 CU** |

## Lượt thử và quyết định chi phí (trước khi chạy thật)

Ba lượt `e1_smoke` trên 10 cặp đầu của bộ 148 (20 hàm). Tác tử chỉ xem chỉ số kỹ thuật, không xem điểm hay Net.

1. Lượt 1: vLLM 0.35.0 không còn khối KV nào sau khi nạp 16,72 GiB trọng số ở `gpu_memory_utilization = 0,92`.
2. Lượt 2: đặt thẳng 3,0 GB cho KV cache thì nạp được nhưng hết bộ nhớ ở lần prefill đầu.
3. Lượt 3: KV cache 2,0 GB, mỗi bước prefill tối đa 4.096 token, `expandable_segments`. Chạy được ([direct](results/e1_smoke/direct_s0/run_meta.json), [cot](results/e1_smoke/cot_s0/run_meta.json)).

| Cổng kỹ thuật | Ngưỡng | Lượt 3 |
|---|---|---|
| Nạp sạch trên L4 | có | có (16,72 GiB trọng số, bỏ phần xử lý ảnh) |
| `P(YES) + P(NO) ≥ 0,5` | ≥ 90% hàm | 100% ở cả hai nhánh; token đầu luôn là `YES` hoặc `NO` |
| Nhánh B bị cắt | ≤ 25% | 20% (4/20), trung bình 1.166 token suy nghĩ, `reasoning_effort = medium` giữ nguyên |
| Ngoại suy chi phí | ≤ 4,0 CU | **không đạt**: nhánh A 0,07 CU/100 hàm, nhánh B 1,5 CU/100 hàm (khoảng 20 giây mỗi hàm, 50–70 token/giây) |

**Quyết định (tác tử, theo ủy quyền, trước khi chạy thật):**

- Làm đúng phương án dự phòng đã ghi: **bỏ bộ `ext` khỏi nhánh B**. Nhánh A vẫn chạy cả 586 hàm; nhánh B chạy 296 hàm của bộ 148. Cổng nằm trọn trong bộ 148 nên không đổi.
- Ngoại suy sau khi bỏ: khoảng 0,4 CU (A) + 4,4 CU (B) ≈ 4,9 CU, vẫn trên 4,0. Trần 4,0 CU được đặt khi L4 giá 1,94 CU/giờ (khoảng 2,06 giờ máy). `colabctl usage` ngày 11/12/2026 cho 2,73 CU/giờ, nên cùng số giờ máy là 5,6 CU. Tác tử **nâng trần E1 lên 7,0 CU**, gồm cả khoảng 1,5 CU của ba lượt thử. Trần cả đợt (30 CU) giữ nguyên. Không đổi cổng nào.
- Script ghi kết quả sau mỗi khối 64 hàm và chạy tiếp được nếu bị ngắt.

## Kết quả chính

**Kết luận trước:** nhánh suy nghĩ đạt +33,3 trên 45 cặp `e7_post` ở hạt giống 0, nhưng **không lặp lại** ở hạt giống 1 (+15,6) và **không giữ được** trên 145 cặp `e7_post` mới (+2,1 [−4,8; +9,0], xếp hạng cặp 49,3%). Gộp 190 cặp: +6,3 [+0,0; +12,1]. Nhánh hỏi thẳng: +3,2 [+0,5; +6,3] trên 190 cặp. Cả hai nhánh đều không qua cổng ([e1_summary.json](results/e1_report/e1_summary.json), [ext/report.md](results/e1_report/ext/report.md), [e7_post_190/report.md](results/e1_report/e7_post_190/report.md)).

| Bộ cặp `e7_post` (Net@med [CI 95%]) | `chars_shorter` | `direct` | `cot` hạt giống 0 | `cot` hạt giống 1 |
|---|---:|---:|---:|---:|
| 45 cặp gốc (cổng) | +2,2 | +6,7 | +33,3 [+20,0; +46,7] | +15,6 [+0,0; +31,1] |
| 145 cặp mới (`ext`) | +2,1 | +2,1 [−1,4; +5,5] | **+2,1** [−4,8; +9,0] | – |
| 190 cặp gộp | +2,1 | +3,2 [+0,5; +6,3] | +6,3 [+0,0; +12,1] | – |
| 121 cặp gộp, bỏ FFmpeg | +2,5 | +2,5 [−0,8; +6,6] | +9,1 [+0,8; +17,4] | – |

Chi tiết từng bước bên dưới.

**Hạt giống 0 (chưa lặp lại; xem mục "Bước lặp lại" bên dưới).** Nguồn: [main148/report.md](results/e1_report/main148/report.md), [e1_summary.json](results/e1_report/e1_summary.json).

| Nhóm (Net@med [CI 95%]) | `chars_shorter` | `direct` (A) | `cot` (B), hạt giống 0 |
|---|---:|---:|---:|
| **`e7_post`** (45, cổng) | +2,2 [+0,0; +6,7] | +6,7 [+0,0; +15,6] | **+33,3** [+20,0; +46,7] |
| `e7_post_strict39` (39) | – | +7,7 | **+33,3** |
| `e5_post` (45, nhân Linux) | +2,2 | −2,2 | +11,1 [+0,0; +22,2] |
| `e7_pre` (13, trước mốc) | +7,7 | −7,7 | +7,7 [−15,4; +30,8] |
| `e5_pre` (45, trước mốc) | +2,2 | +6,7 | +6,7 [−8,9; +24,4] |

- **Nhánh B qua mọi điều kiện của cổng ở hạt giống 0:** Net@med +33,3 ≥ +20; hơn `chars_longer` (+35,6 [+22,2; +51,1]) và `chars_shorter` (+31,1 [+17,8; +46,7]) trên cùng cặp; +33,3 trên `e7_post_strict39`; xếp hạng cặp 66,7% trên 15 cặp bản vá ngắn hơn của `all_148`. Net@t0 +28,9 [+13,3; +46,7].
- **Nhánh A dưới ngưỡng dừng:** +6,7 trên `e7_post`; trên 190 cặp `e7_post` (gộp `ext`) +3,2 [+0,5; +6,3].
- **Xếp hạng cặp thì luật độ dài vẫn hơn:** `cot` xếp đúng 66,7% cặp `e7_post`, `chars_shorter` 92,2% (hiệu −25,6 [−42,2; −10,0]). Net@med là chỉ số chính của dự án; xếp hạng cặp báo để không giấu điều này.
- **Không phải do nhớ:** cặp vá trước mốc (`e5_pre`, `e7_pre`) thấp hơn hẳn (+6,7, +7,7), còn 39 cặp commit sau ngày phát hành mô hình vẫn +33,3.
- **Kiểm dấu vết bản vá (0 CU, chạy sau khi có số; mô tả, không phải cổng):** ở 14 cặp `e7_post` mà bản vá thêm chú thích, Net@med của nhánh B là +14,3; ở 31 cặp không thêm chú thích là +41,9. Phần suy nghĩ chỉ nhắc "patch/CVE/commit/upstream" ở 1/45 bản vá và 0/45 bản lỗi. Cách tính: ngưỡng trung vị của cả nhóm `e7_post`, đếm trên chú thích trong dòng bản vá thêm vào.
- Kỹ thuật nhánh B: 296 hàm, 18,1 giây mỗi hàm; 8,78% bị cắt suy nghĩ; trung bình 1.138 token suy nghĩ; xác suất hợp lệ 99,66% ([run_meta.json](results/e1_cot_s0/run_meta.json)).

**Hạt giống 1: không lặp lại được** ([run_meta.json](results/e1_cot_s1/run_meta.json); bảng chấm đầy đủ sẽ nằm ở `results/e1_report/` khi chấm lại sau bước `ext`).

| Nhóm (Net@med [CI 95%]) | `cot` hạt giống 0 | `cot` hạt giống 1 |
|---|---:|---:|
| **`e7_post`** (45) | +33,3 [+20,0; +46,7] | **+15,6** [+0,0; +31,1] |
| `e7_post_strict39` (39) | +33,3 | +17,9 |
| `e5_post` (45) | +11,1 | −6,7 |
| `all_post_90` (90) | +8,9 | +6,7 |

- Hạt giống 1 trượt cổng lặp lại: dưới +20 và không hơn cả hai luật độ dài với khoảng tin cậy trên 0. Vì vậy **cổng dương của E1 không qua**. Nhánh `cot` cũng không dưới +10, nên kết cục nằm ở vùng giữa: phân xử bằng bộ `ext` như đã ghi.
- Hai hạt giống xếp cùng chiều ở 28/45 cặp `e7_post`: phán quyết của từng hàm dao động mạnh giữa hai lần lấy mẫu.
- Tham khảo, tính sau khi thấy số (không phải cổng): trung bình điểm hai hạt giống cho Net@med +20,0 [+6,7; +33,3] trên `e7_post`.

### Bước lặp lại (tác tử quyết theo ủy quyền, ghi trước khi chạy)

1. **Hạt giống 1** (bắt buộc theo cổng): nhánh B, 296 hàm của bộ 148, `--seed 1`, mọi thứ khác giữ nguyên. Lặp lại đạt nếu trên `e7_post`: Net@med ≥ +20, hơn cả hai luật độ dài (cận dưới khoảng tin cậy của hiệu > 0), Net@med > 0 trên `e7_post_strict39`. Báo kèm hiệu hạt giống 1 trừ hạt giống 0 trên cùng cặp.
2. **Bộ `ext` cho nhánh B** (hạt giống 0, 290 hàm; trước đây bỏ vì chi phí): thêm cỡ mẫu cho nhóm `e7_post`. Cách đọc đặt trước: **củng cố** nếu Net@med trên 145 cặp `ext` ≥ +14 và cận dưới khoảng tin cậy > 0; **không củng cố** nếu dưới mức đó, và khi ấy kết luận dương chỉ giới hạn ở 45 cặp, ghi rõ là mong manh. Báo thêm trên 190 cặp gộp và khi bỏ FFmpeg.
3. Chi phí ước lượng: khoảng 4,3 CU cho mỗi việc, khoảng 8,6 CU tổng. Trần E1 nâng tới 15 CU; trần cả đợt (30 CU) không đổi. Đã tiêu tới lúc này: 6,04 CU cả đợt ([SO_CU.md](../../../../docs/SO_CU.md)).

**Kết quả bước lặp lại:** hạt giống 1 trượt (xem trên); bộ `ext` **không củng cố** (+2,1, dưới +14 và cận dưới khoảng tin cậy âm). Thực tế bước lặp lại tốn 9,92 CU (nhánh `cot` trên `ext` chậm hơn ước lượng: 23 giây mỗi hàm), nên E1 tốn tổng **15,84 CU**, vượt trần 15 CU của chính tác tử 0,84 CU; cả đợt 15,96 CU, dưới trần 30 CU.


## Kết luận

- **H8 không được ủng hộ.** Mô hình mở lớn nhất vừa máy 15–20 GB (`Qwen3.8-27B` 4-bit), không huấn luyện thêm, chỉ nhìn thân hàm, không tách được bản lỗi với bản vá trên cặp vá mới một cách ổn định. Hỏi thẳng thì ngang các mô hình 4B–9B (+2 đến +7). Cho suy nghĩ thì có lúc cao (+33,3 trên 45 cặp) nhưng không lặp lại được giữa hai hạt giống và biến mất trên 145 cặp mới.
- **Phán quyết từng hàm dao động mạnh:** hai hạt giống chỉ xếp cùng chiều ở 28/45 cặp. Con số +33,3 là một lần lấy mẫu may mắn trên mẫu nhỏ, không phải năng lực ổn định. Đây là bài học về cỡ mẫu: 45 cặp đủ để thấy +33,3 có khoảng tin cậy [+20; +47] mà vẫn sai.
- Theo luật dừng đã ghi: dừng nhánh "hỏi một hàm rời trên máy 15–20 GB". Cùng với E0, hai hướng "mô hình mở + chỉ thân hàm" và "công cụ tĩnh + mô hình" đều đóng.

## Hạn chế và điều chưa kiểm

- Mốc kiến thức của `Qwen3.8-27B` không được công bố; ngày phát hành (14/08/2026) chỉ là cận trên. Lát `e7_post_strict39` giảm rủi ro nhưng không loại được việc dữ liệu huấn luyện chứa bản vá của tháng 8–11/2026 (khó xảy ra với mô hình phát hành 14/08).
- Bản 4-bit có thể kém bản gốc; không so được với bản gốc vì bản gốc không vừa 15–20 GB.
- Một prompt. Chưa thử lấy trung bình nhiều lần lấy mẫu cho mỗi hàm (tự nhất quán); trung bình hai hạt giống trên 45 cặp (tính sau khi thấy số) là +20,0 [+6,7; +33,3], nhưng bộ `ext` cho thấy ngay cả hạt giống tốt nhất cũng không giữ được trên cặp mới.
- Bộ `ext` chưa từng được kiểm thủ công ngoài các luật trong `build_e1_inputs.py`; 65/145 cặp là FFmpeg.

## Các lần chạy

| Run | Là gì | Trạng thái |
|---|---|---|
| `e1_inputs` | danh sách 586 hàm, hai bộ cặp, kiểm bộ `ext` (máy cá nhân) | xong |
| `e1_smoke` | ba lượt thử kỹ thuật, 20 hàm (L4); chỉ giữ `run_meta.json` của lượt 3 | xong |
| `e1_direct_s0` | nhánh A, điểm từng hàm, 586 hàm (L4, 703 giây) | xong |
| `e1_cot_s0` | nhánh B hạt giống 0: 296 hàm bộ 148 + 290 hàm `ext` (bản ghi riêng của lượt bộ 148: `run_meta_main148.json`) | xong |
| `e1_cot_s1` | nhánh B hạt giống 1, 296 hàm của bộ 148 | xong; không lặp lại được |
| `e1_report` | chấm và kiểm cổng ([e1_summary.json](results/e1_report/e1_summary.json)) | chạy lại sau mỗi lượt |
| `e1_report` | chấm, kiểm cổng (máy cá nhân) | chưa chạy |

## Đọc thêm

- Lộ trình và cổng: [docs/DINH_HUONG.md](../../../../docs/DINH_HUONG.md), bước E1 và giả thuyết H8.
- Bước trước: [5l (E0)](../5l_cong_cu_tinh_phu/README.md).
- Số của các mô hình khác trên cùng 148 cặp: [5h](../5h_do_tren_cap_va_moi/README.md).
- Quy trình: [PIPELINE.md](PIPELINE.md).
