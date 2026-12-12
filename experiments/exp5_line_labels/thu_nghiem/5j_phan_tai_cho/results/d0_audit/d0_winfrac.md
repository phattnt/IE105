# Phần thân hàm lỗi mà cửa sổ W dòng phủ (D0)

Sinh bởi `audit_d0_local.py`. Tỷ lệ phủ trên mỗi hàm lỗi = `min(1, W / số_dòng_hàm_lỗi)` (`func_v.count('\n') + 1`).

| Chỉ số | `train` | `valid` | `test` | `post148` | `e7_post` |
|---|---:|---:|---:|---:|---:|
| Số cặp | 4354 | 562 | 564 | 148 | 45 |
| Trung vị số dòng của hàm lỗi | 72.0 | 63.0 | 73.0 | 66.0 | 83 |
| Hàm ≤ 11 dòng (phủ trọn 100%) | 4.3% | 6.0% | 5.9% | 0.7% | 2.2% |
| Phần hàm cửa sổ W=11 phủ (trung vị) | 15.3% | 17.5% | 15.1% | 16.7% | 13.3% |
| Hàm ≤ 15 dòng (phủ trọn 100%) | 7.9% | 10.5% | 9.2% | 5.4% | 4.4% |
| Phần hàm cửa sổ W=15 phủ (trung vị) | 20.8% | 23.8% | 20.5% | 22.7% | 18.1% |
| Hàm ≤ 21 dòng (phủ trọn 100%) | 13.6% | 15.8% | 14.7% | 10.8% | 8.9% |
| Phần hàm cửa sổ W=21 phủ (trung vị) | 29.2% | 33.3% | 28.8% | 31.8% | 25.3% |
| Hàm ≤ 31 dòng (phủ trọn 100%) | 22.6% | 27.6% | 23.2% | 25.7% | 17.8% |
| Phần hàm cửa sổ W=31 phủ (trung vị) | 43.1% | 49.2% | 42.5% | 47.0% | 37.3% |
| Hàm ≤ 41 dòng (phủ trọn 100%) | 30.8% | 35.8% | 30.9% | 35.1% | 24.4% |
| Phần hàm cửa sổ W=41 phủ (trung vị) | 56.9% | 65.1% | 56.2% | 62.1% | 49.4% |
