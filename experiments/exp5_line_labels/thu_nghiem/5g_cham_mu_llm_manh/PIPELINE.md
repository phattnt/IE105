# Pipeline 5g – Chấm mù bằng LLM mạnh và thước đo sau mốc kiến thức

Mọi lệnh chạy từ `experiments/exp5_line_labels/`, thêm `PYTHONUTF8=1` trên Windows (các script in tiếng Việt). Toàn bộ pipeline không cần GPU; phần tốn kém là token của giám khảo.

## Sơ đồ

```
A. Phân tích lại điểm đã lưu (không cần giám khảo)
   điểm của 5a / 5b / 5c / 5e ──► e1_cross_arm.py ─────► e1_cross_arm.out.txt
   data/primevul (toàn tập test) ► e4_fulltest_trivial.py ► e4_*.out.txt
   điểm toàn tập test của 5e ───► e3_vds_coupling.py ───► e3_vds_coupling.out.txt

B. Giám khảo mù
   [1] thu cặp sau mốc            e5_collect.py (nhân Linux), e7_collect.py (dự án khác)
            │                         └─► e5_pairs.jsonl, e7_pairs.jsonl
            ▼
   [2] dựng đề                    e*_make_batches.py ──► đề B01..Bnn.txt  +  *_key.json (đáp án, giấu)
            │                     (hai bản của một cặp không chung lô; có nhánh thêm ngữ cảnh cùng file)
            ▼
   [3] giám khảo chấm             mỗi lô một phiên LLM mới, chỉ đưa file đề ──► e*_out/<...>_Bnn.jsonl
            ▼
   [4] chấm điểm                  e*_score.py, e6_compare.py, score_changa.py ──► *.out.txt, changa_report.txt

C. Bộ 148 cặp cho các mô hình của dự án
   build_changa_and_post148.py ──► inputs/post_cutoff_148_pairs.jsonl ──► dùng ở 5f (--extra_pair_eval)
```

## Dữ liệu vào

| Dữ liệu | Ở đâu | Ghi chú |
|---|---|---|
| Điểm đã lưu của các thử nghiệm khác | tra bằng `paths.run_path(<tên run>, ...)` | E1, E2, E3 đọc `eval_pv1_best`, `gd3_1_probe_qwen25_7b`, `llm_full_a100`, `llm_ctx_test`, `openvul_test` |
| 564 cặp test PrimeVul | `inputs/pv_test_pairs.jsonl` (không commit) | dùng cho E1, E2 |
| Toàn tập PrimeVul | `data/primevul/` (không commit) | dùng cho E4 |
| Danh sách CVE và commit vá | tải bằng `e5_collect.py`, `e7_collect.py` (API NVD và GitHub qua `gh`) | lưu tạm ngoài repo; mã nguồn cần cho ngữ cảnh nằm ở `cache_files/` |

## Các bước

**A. Phân tích lại (chạy được ngay, vài giây đến một phút)**

```
python thu_nghiem/5g_cham_mu_llm_manh/e1_cross_arm.py        > thu_nghiem/5g_cham_mu_llm_manh/e1_cross_arm.out.txt
python thu_nghiem/5g_cham_mu_llm_manh/e3_vds_coupling.py     > thu_nghiem/5g_cham_mu_llm_manh/e3_vds_coupling.out.txt
python thu_nghiem/5g_cham_mu_llm_manh/e4_fulltest_trivial.py > thu_nghiem/5g_cham_mu_llm_manh/e4_fulltest_trivial.out.txt
```

Ba lệnh này đã được chạy lại sau khi sắp xếp thư mục (22/11/2026) và cho ra đúng nội dung các file `.out.txt` đang lưu.

**B. Giám khảo mù**

1. **Thu cặp.** `e5_collect.py --vulns <dir> --cache <dir> --out thu_nghiem/5g_cham_mu_llm_manh/e5_pairs.jsonl`; `e7_collect.py nvd --cache <dir>` rồi `e7_collect.py gh --cache <dir> --out .../e7_pairs.jsonl`. Luật chọn (cửa sổ ngày, loại file, kích thước hàm) ghi ở đầu mỗi script.
2. **Dựng đề.** `e5_make_batches.py --out <thư mục đề>`; `e6_make_batches.py --cache ... --out ...` (thêm ngữ cảnh cùng file); `e7_make_batches.py --arm func|ctx ...`. Chặng A: `build_changa_and_post148.py` sinh `changa_batches/<nhánh>/` và `changa_keys/`.
3. **Chấm.** Mỗi file đề đưa cho một phiên giám khảo mới, không kèm gì khác. Giám khảo trả về một dòng JSON cho mỗi hàm (phán quyết, xác suất, dòng nghi ngờ). Lưu vào `e*_out/` hoặc `changa_out/<nhánh>/`.
4. **Tính điểm.** `e5_score.py --out_dir thu_nghiem/5g_cham_mu_llm_manh/e5_out`, tương tự cho `e2_score.py`, `e7_score.py`; `e6_compare.py --e5 .../e5_out --e6 .../e6_out`; `score_changa.py --out_dir changa_out --keys_dir changa_keys --report changa_report.txt` (chạy trong thư mục 5g).

**C. Bộ 148 cặp.** `python thu_nghiem/5g_cham_mu_llm_manh/build_changa_and_post148.py` ghi `inputs/post_cutoff_148_pairs.jsonl` (45 + 45 cặp nhân Linux trước/sau mốc, 13 + 45 cặp dự án khác trước/sau mốc).

## Kiểm chứng bắt buộc

| Quy tắc | Vì sao |
|---|---|
| Ghi thiết kế và luật kết luận vào `NHAT_KY.md` **trước** khi xem kết quả | tránh diễn giải theo kết quả |
| Hai bản của một cặp không chung lô; mỗi lô một phiên mới | giám khảo không so được hai bản với nhau |
| Giám khảo không thấy file `*_key.json`, tên CVE, thông điệp commit, ngày vá | tránh rò đáp án |
| Luôn có nhóm trước mốc và sau mốc từ cùng nguồn, cùng luật chọn | tách "đọc ra" khỏi "nhớ ra" |
| Nhánh ngữ cảnh phải có đối chứng ngữ cảnh giả cùng độ dài | tách tác dụng của thông tin khỏi tác dụng của "đề dài hơn" |
| Báo Net kèm khoảng tin cậy bootstrap theo cặp; so hai nhánh bằng hiệu trên cùng cặp | 45 cặp là mẫu nhỏ |
| Báo kèm mốc "bản ngắn hơn là bản lỗi" cho mọi con số xếp hạng trong cặp | mốc này đúng 88–92% (nguồn: `KET_LUAN.md`) |
| **Chấm lặp lại ít nhất 2 lần trước khi kết luận** | hai đợt chấm trên cùng 45 cặp đã lệch nhau 13 điểm Net |

## Chạy lại từ đầu

> `python` trong các lệnh dưới là bản Python 3.12 có đủ thư viện. Trong PowerShell gọi bằng đường dẫn đầy đủ; lệnh `python` trần trong shell là bản msys, thiếu thư viện ([AGENTS.md](../../../../AGENTS.md), mục 7).

Phần A chạy lại được nguyên vẹn bằng ba lệnh ở trên. Phần B không tái lập được từng con số vì giám khảo là LLM không cố định; muốn kiểm thì chấm lại trên cùng file đề (đề của Chặng A còn trong `changa_batches/`, đề đợt 1 được dựng lại bằng `e*_make_batches.py` với cùng hạt giống).

## File code liên quan

| File | Vai trò |
|---|---|
| `e1_cross_arm.py` | so chéo các nhánh đã có điểm trên 564 cặp |
| `e2_make_batches.py`, `e2_score.py`, `e2_partial.py`, `e2b_*.py` | giám khảo mù trên PrimeVul |
| `e3_vds_coupling.py` | quan hệ giữa VD-S và việc tách cặp |
| `e4_fulltest_trivial.py` | luật tầm thường trên toàn tập test |
| `e5_collect.py`, `e5_make_batches.py`, `e5_score.py` | cặp nhân Linux trước / sau mốc |
| `e6_make_batches.py`, `e6_compare.py` | thêm ngữ cảnh cùng file |
| `e7_collect.py`, `e7_make_batches.py`, `e7_score.py` | cặp ngoài nhân Linux |
| `build_changa_and_post148.py`, `score_changa.py` | Chặng A và bộ 148 cặp |
| `../../paths.py` | tra thư mục kết quả của các thử nghiệm khác |
