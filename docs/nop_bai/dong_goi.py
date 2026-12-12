"""Đóng gói để nộp (stdlib). Ghi vào data/nop_bai/ (thư mục data/ không commit).

  IE105_code.zip              mã nguồn, tài liệu, kết quả đã lưu: mọi file git theo dõi + file mới không bị .gitignore,
                              trừ thư mục trich_xuat_cong_van/ (không thuộc đồ án)
  IE105_du_lieu_cap_va_moi.zip  bộ cặp vá do đồ án tự thu (148 cặp + 145 cặp e7_post đã kiểm) và README nguồn dữ liệu

    python docs/nop_bai/dong_goi.py
"""
import json
import subprocess
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "data" / "nop_bai"
EXCLUDE_PREFIX = ("trich_xuat_cong_van/",)

DATA_README = """# Dữ liệu của đồ án IE105

## Bộ cặp vá do đồ án tự thu (trong gói này)

| File | Nội dung |
|---|---|
| post_cutoff_148_pairs.jsonl | 148 cặp (bản lỗi `func_v`, bản vá `func_f`): `e5_post` 45 và `e7_post` 45 cặp vá sau mốc 06/2026; `e5_pre` 45 và `e7_pre` 13 cặp trước mốc. Có `cve`, `project`, `sha`, `commit_date`, `path`. |
| pairs_ext_e7_post_145.jsonl | 145 cặp `e7_post` thêm (commit 08–11/2026), đã kiểm và loại 19 cặp trùng hàm (xem ext_check.json). |
| ext_check.json | kết quả kiểm bộ thêm. |
| commit_dates.md | ngày commit của 148 cặp so với ngày phát hành Qwen3.8-27B. |

`e5` = nhân Linux, `e7` = các dự án C/C++ khác. Cách thu: thử nghiệm 5g và `collect_more_post_pairs.py` trong gói mã nguồn.

## Bộ dữ liệu công khai dùng lại (không nằm trong gói này)

- PrimeVul (bản paired dùng trong đồ án): thư mục Google Drive mà script cài đặt tải về,
  https://drive.google.com/drive/folders/{pv_folder}
- SecVulEval: tải theo hướng dẫn của bài báo gốc; cách dựng nhãn dòng ở `prepare_secvuleval.py` (thử nghiệm exp4).
"""


def tracked_and_new():
    run = lambda *a: subprocess.run(["git", *a], cwd=REPO, capture_output=True, text=True, check=True).stdout.splitlines()
    files = sorted(set(run("ls-files")) | set(run("ls-files", "--others", "--exclude-standard")))
    return [f for f in files if not f.startswith(EXCLUDE_PREFIX) and (REPO / f).is_file()]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    files = tracked_and_new()
    code_zip = OUT / "IE105_code.zip"
    total = 0
    with zipfile.ZipFile(code_zip, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(REPO / f, f"IE105/{f}")
            total += (REPO / f).stat().st_size
    print(f"{code_zip.name}: {len(files)} files, {total / 1e6:.1f} MB raw, {code_zip.stat().st_size / 1e6:.1f} MB zipped")

    vm = (REPO / "experiments/exp5_line_labels/colab/vm.py").read_text(encoding="utf-8")
    pv_folder = vm.split('PV_FOLDER = "', 1)[1].split('"', 1)[0] if 'PV_FOLDER = "' in vm else "<xem colab/vm.py>"
    data_zip = OUT / "IE105_du_lieu_cap_va_moi.zip"
    E = REPO / "experiments/exp5_line_labels"
    with zipfile.ZipFile(data_zip, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("README.md", DATA_README.replace("{pv_folder}", pv_folder))
        z.write(E / "inputs/post_cutoff_148_pairs.jsonl", "post_cutoff_148_pairs.jsonl")
        z.write(REPO / "data/e1_inputs/pairs_ext.jsonl", "pairs_ext_e7_post_145.jsonl")
        z.write(E / "thu_nghiem/5m_qwen38_27b_khong_huan_luyen/results/e1_inputs/ext_check.json", "ext_check.json")
        z.write(E / "thu_nghiem/5l_cong_cu_tinh_phu/results/e0_inputs/commit_dates.md", "commit_dates.md")
    print(f"{data_zip.name}: {data_zip.stat().st_size / 1e6:.1f} MB; PrimeVul folder id: {pv_folder}")


if __name__ == "__main__":
    main()
