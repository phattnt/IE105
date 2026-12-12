# 5n – Trần so sánh cặp: cho 27B xem cả hai bản cạnh nhau (bước E3 của lộ trình)

> Trạng thái: **xong (12/12/2026) – qua cổng, mở E4** · người dùng duyệt chạy ("Chạy E3") · Chi phí: **4,97 CU** (trần 6 CU) · Kết quả: `results/`

Đây là bước **E3** trong lộ trình của [docs/DINH_HUONG.md](../../../../docs/DINH_HUONG.md) (mục 5), điều kiện cần của giả thuyết **H10** ("sửa thử rồi so"). Phân tích dẫn tới bước này: [phan_tich.md](../_so_sanh_chung/results/so_sanh_huong_moi/phan_tich.md) (dữ kiện 22).

## Câu hỏi nghiên cứu

Khi được xem **cả bản lỗi lẫn bản vá** của cùng một hàm, `Qwen3.8-27B` 4-bit có chỉ ra đúng bản lỗi không? Đây chỉ là **trần**: lúc dùng thật không có bản vá. Nếu ngay cả khi thấy cả hai bản mô hình cũng không phân biệt được, thì cách "tự sửa rồi so" (H10) không có cơ sở, và mức hàm với mô hình vừa 15–20 GB bị chặn bởi năng lực của mô hình.

## Cách làm

Chốt trước khi có điểm nào. Lượt chạy thử chỉ dùng để kiểm kỹ thuật; tác tử không xem độ chính xác của lượt thử.

**Mô hình và máy:** như [5m](../5m_qwen38_27b_khong_huan_luyen/README.md): `RedHatAI/Qwen3.8-27B-INT4`, vLLM 0.35 offline trên L4, KV cache 2,0 GB, mỗi bước prefill ≤ 4.096 token, bỏ phần xử lý ảnh; `max_model_len = 16384` vì đề có hai hàm (cặp dài nhất 23.869 ký tự).

**Dữ liệu:** 235 cặp sau mốc: 190 cặp `e7_post` (45 của bộ 148 + 145 cặp `ext` đã kiểm ở 5m) và 45 cặp `e5_post` (nhân Linux, chỉ báo).

**Đề (giống nhau mọi cặp; chỉ có mã, không tên file, CVE, commit):**

```
Below are two versions of the same C/C++ function, labelled A and B. Exactly one of them contains a security
vulnerability that the other version does not have.

Version A:
```<c|cpp>
<một bản>
```

Version B:
```<c|cpp>
<bản còn lại>
```

Which version contains the vulnerability? Answer with exactly one letter: A or B.
```

**Điểm của một lần hỏi:** `log P(A) − log P(B)` ở token trả lời đầu tiên (cộng các token trong 20 token đầu có chữ là `A`, tương tự `B`; thiếu bên nào thì lấy xác suất của token thứ 20).

**Hai nhánh:**

- **`direct`** (không suy nghĩ, nhiệt độ 0): hỏi **cả hai thứ tự** cho mọi cặp (A = bản lỗi, rồi A = bản vá). Điểm cặp = (điểm thứ tự 1 − điểm thứ tự 2) / 2, nên thiên vị vị trí triệt tiêu đúng.
- **`cot`** (suy nghĩ 2.048 token, `reasoning_effort = medium`, nhiệt độ 0,6, hạt giống 0): vì chi phí, hỏi **một thứ tự mỗi cặp, cân bằng**: đúng một nửa số cặp có A = bản lỗi (gán cố định theo hạt giống 0). Thiên vị vị trí b ước lượng bằng trung bình điểm thô trên mọi lần hỏi (không dùng nhãn), rồi trừ đi: điểm cặp = dấu·(điểm thô − b), dấu = +1 nếu A là bản lỗi. Chỉ chạy trên 190 cặp `e7_post`.

**Chỉ số chính:** độ chính xác so cặp = tỉ lệ cặp có điểm cặp > 0, khoảng tin cậy 95% bootstrap trên cặp. Báo kèm: tách cặp bản vá dài hơn / ngắn hơn, luật độ dài "bản ngắn hơn là bản lỗi" trên cùng cặp, thiên vị vị trí, xếp hạng khử độ dài (`compute_pair_eval`).

## Cổng qua, luật dừng và quyết định

Chép từ bước E3 ở [DINH_HUONG.md](../../../../docs/DINH_HUONG.md) mục 5; "nhánh" là `direct` hoặc `cot`.

| Kết cục trên 190 cặp `e7_post` | Quyết định |
|---|---|
| Có nhánh đạt độ chính xác **≥ 75%**, cận dưới khoảng tin cậy **> 50%**, và **≥ 60%** trên các cặp bản vá ngắn hơn (20 cặp `e7_post`) | **Qua.** Mở E4 ("sửa thử rồi so", H10); viết E4 vào lộ trình trước khi chạy. |
| Mọi nhánh **≤ 60%** | **Luật dừng.** Đóng H10; ghi mức hàm với mô hình vừa 15–20 GB là bị chặn bởi năng lực mô hình. |
| Còn lại (60–75%, hoặc đạt 75% nhưng trượt điều kiện bản vá ngắn hơn) | Báo người dùng kèm số. |

Lưu ý đặt trước: luật độ dài xếp đúng 87,9% cặp `e7_post` 190 khi so hai bản, nên 75% tự nó chưa nói mô hình đọc ra lỗi; điều kiện trên nhóm bản vá ngắn hơn (luật độ dài đạt 0% ở đó) là chỗ phân xử. Nhóm này chỉ có 20 cặp nên khoảng tin cậy rộng.

**Cổng kỹ thuật ở lượt thử** (10 cặp đầu của `e7_post`): nạp sạch; `P(A) + P(B) ≥ 0,5` ở ≥ 90% lần hỏi; nhánh `cot` bị cắt ≤ 25% (nếu vượt, đổi `reasoning_effort` sang `low`, chỉ theo tiêu chí này); ngoại suy chi phí ≤ 6 CU (nếu vượt: bỏ `e5_post` khỏi `direct` trước, rồi giảm `cot` xuống 45 cặp `e7_post` của bộ 148).

## Lượt thử (trước khi chạy thật)

Hai lượt thử trên 10 cặp `e7_post` đầu; tác tử chỉ xem chỉ số kỹ thuật.

| Cổng kỹ thuật | Lượt 1 | Lượt 2 (chỉ `cot`) |
|---|---|---|
| Nạp sạch trên L4 | có | có |
| `P(A) + P(B) ≥ 0,5` | `direct` 100%; `cot` **60%** (token đầu sau suy nghĩ hay là `**` hoặc `Looking`) | `cot` 100% |
| `cot` bị cắt suy nghĩ | 20% | 20% |
| Ngoại suy chi phí | `direct` 0,09 CU/100 đề, `cot` 1,35 CU/100 đề → khoảng 3,3 CU | `cot` 1,28 CU/100 đề |

**Chỉnh kỹ thuật duy nhất (tác tử, chỉ theo tỉ lệ hợp lệ, trước khi xem độ chính xác):** sau phần suy nghĩ của nhánh `cot`, chèn sẵn câu `The vulnerable version is Version` rồi mới đọc xác suất token tiếp theo (` A` / ` B`). Nhánh `direct` không đổi.

## Chi phí (ước lượng)

| Việc | Ước lượng |
|---|---:|
| Mở L4, cài vLLM, tải mô hình, lượt thử | 0,6–0,9 CU |
| `direct`, 470 lần hỏi | khoảng 0,9 CU |
| `cot`, 190 lần hỏi (khoảng 26 giây mỗi lần) | khoảng 3,8 CU |
| **Tổng** | **khoảng 5,5 CU, trần 6 CU** |

Đã tiêu trong đợt tự quyết: 15,96 CU; trần đợt 30 CU.

## Kết quả chính

**Qua cổng ở cả hai nhánh** ([e3_report.md](results/e3_report/e3_report.md)).

| Bộ cặp | `direct` (hai thứ tự) | `cot` (một thứ tự cân bằng) | Luật "bản ngắn hơn là lỗi" |
|---|---:|---:|---:|
| **190 cặp `e7_post`** | **92,9%** [88,9; 96,3] | **95,8%** [92,6; 98,4] | 87,9% |
| 45 cặp `e7_post` của bộ 148 | 87,8% | 93,3% | 92,2% |
| 145 cặp `ext` | 94,5% | 96,6% | 86,6% |
| **20 cặp bản vá ngắn hơn** | 85,0% [70; 100] | **90,0%** [75; 100] | 0% |
| 164 cặp bản vá dài hơn | 94,2% | 97,6% | 100% |
| 45 cặp `e5_post` (nhân Linux) | 77,8% | – | 87,8% |
| Xếp hạng khử độ dài (190 cặp) | 92,4 | 95,8 | – |

- Xác suất A+B hợp lệ 100% ở cả hai nhánh; `cot` bị cắt 9,47%, trung bình 932 token suy nghĩ ([run_meta.json](results/e3_cot_s0/run_meta.json)).
- Thiên vị vị trí: mô hình nghiêng về A (điểm thô trung bình +0,75 ở `direct`, +0,81 ở `cot`); thiết kế đã triệt tiêu (`direct`) hoặc trừ đi (`cot`).

## Kết luận

- **Khi thấy cả hai bản, `Qwen3.8-27B` 4-bit chỉ đúng bản lỗi ở 93–96% cặp vá mới**, và vẫn 85–90% khi bản vá ngắn hơn bản lỗi (nơi luật độ dài đạt 0%). Cùng mô hình đó chấm từng hàm riêng thì gần như tung đồng xu (Net +2,1 trên 145 cặp `ext`, [5m](../5m_qwen38_27b_khong_huan_luyen/README.md)).
- Vậy cái thiếu ở mức hàm không phải là hiểu biết về bản vá, mà là **tìm ra chỗ thiếu khi không có gì để so**. Điều kiện cần của H10 được thoả: theo cổng, mở E4 ("sửa thử rồi so"), viết vào lộ trình trước khi chạy.

## Hạn chế và điều chưa kiểm (bổ sung sau khi có số)

- Thấy cả hai bản, mô hình có thể dựa vào quy tắc "bản có thêm phép kiểm là bản an toàn". Nhóm bản vá ngắn hơn (90%) cho thấy không chỉ là đếm độ dài, nhưng nhóm này chỉ có 20 cặp, và một bản vá ngắn hơn vẫn có thể thêm phép kiểm.
- Điều này cũng là rủi ro chính của E4: nếu mô hình thêm phép kiểm thừa vào bản đã vá, bộ so sánh sẽ coi bản sửa là an toàn hơn và báo nhầm.

## Hạn chế và điều chưa kiểm

- Thấy cả hai bản là điều kiện dễ hơn thực tế; kết quả chỉ là trần.
- Nhánh `cot` một thứ tự mỗi cặp: thiên vị vị trí được trừ ở mức trung bình, không trừ được thiên vị khác nhau giữa từng cặp.
- 20 cặp bản vá ngắn hơn là mẫu nhỏ.

## Các lần chạy

| Run | Là gì | Trạng thái |
|---|---|---|
| `e3_inputs` | danh sách đề (id, thứ tự A/B, mã băm; mã nguồn để ở `data/`) | xong |
| `e3_direct_s0` | nhánh `direct`, 470 đề, hai thứ tự (L4, 1.145 giây) | xong |
| `e3_cot_s0` | nhánh `cot`, 190 đề (L4, 3.893 giây) | xong |
| `e3_report` | chấm, kiểm cổng | xong (`PASS`) |
| `smoke_e3`, `smoke_e3b` | hai lượt thử 10 cặp | xong; chỉ số ghi ở mục "Lượt thử", file ở máy ảo không kéo về |

## Đọc thêm

- [PIPELINE.md](PIPELINE.md) · bước trước: [5m](../5m_qwen38_27b_khong_huan_luyen/README.md) · lộ trình: [docs/DINH_HUONG.md](../../../../docs/DINH_HUONG.md)
