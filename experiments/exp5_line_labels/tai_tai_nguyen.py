"""Tải các tài nguyên không nằm trong git từ GitHub Release của dự án (chỉ dùng thư viện chuẩn).

Hai tài nguyên:
  checkpoint  ModernBERT-base định vị dòng (mốc eval_pv1_best của 5a), khoảng 300 MB
              -> data/colab_ckpt/slide_ModernBERT-base_2048_s0_pv1/ckpt_best.pt
  du_lieu     bộ cặp tự thu thập (148 cặp + 145 cặp e7_post bổ sung), khoảng 0,3 MB
              -> experiments/exp5_line_labels/inputs/post_cutoff_148_pairs.jsonl
              -> data/e1_inputs/pairs_ext.jsonl

Đường đích trùng với các lệnh trong docs/TRIEN_KHAI.md. Mỗi tệp được kiểm sha256; tệp đã có thì giữ nguyên
(dùng --ghi-de để thay). PrimeVul không phát hành lại ở đây: colab/vm.py tự tải từ thư mục Drive của bản gốc.

    python experiments/exp5_line_labels/tai_tai_nguyen.py                 # tải cả hai
    python experiments/exp5_line_labels/tai_tai_nguyen.py --chi checkpoint
    python experiments/exp5_line_labels/tai_tai_nguyen.py --goc D:/thu_muc_khac   # ghi vào thư mục khác thay cho gốc repo
"""
import argparse
import hashlib
import shutil
import sys
import urllib.request
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RELEASE = "https://github.com/phattnt/IE105/releases/download/v1.0-nop-bai"
CKPT_REL = "data/colab_ckpt/slide_ModernBERT-base_2048_s0_pv1/ckpt_best.pt"
ZIP_REL = "data/nop_bai/IE105_du_lieu_cap_va_moi.zip"
ASSETS = {
    "checkpoint": ("modernbert_pv1_eval_pv1_best.pt", "9f66f3e444e50db2b4cd73a2237d2eef8958cfb3e5b84e56b98c537329a8f934", CKPT_REL),
    "du_lieu": ("IE105_du_lieu_cap_va_moi.zip", "255c4ffecdac9a4a388a34dc1587f819848515ea26ef1003d33b7803a73d4574", ZIP_REL),
}
# tệp trong gói dữ liệu -> đường đích (tương đối với gốc)
ZIP_MEMBERS = {
    "post_cutoff_148_pairs.jsonl": "experiments/exp5_line_labels/inputs/post_cutoff_148_pairs.jsonl",
    "pairs_ext_e7_post_145.jsonl": "data/e1_inputs/pairs_ext.jsonl",
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def download(url, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_name(dest.name + ".part")
    with urllib.request.urlopen(url) as r, open(part, "wb") as f:
        total = int(r.headers.get("Content-Length") or 0)
        done = 0
        while True:
            block = r.read(1 << 20)
            if not block:
                break
            f.write(block)
            done += len(block)
            if total:
                print(f"\r  {done / 1e6:7.1f} / {total / 1e6:.1f} MB", end="", flush=True)
    print()
    return part


def fetch(name, root, overwrite):
    asset, digest, rel = ASSETS[name]
    dest = root / rel
    if dest.exists() and not overwrite:
        if sha256(dest) == digest:
            print(f"{name}: đã có, đúng sha256 -> {dest}")
        else:
            print(f"{name}: {dest} đã có nhưng khác bản phát hành; giữ nguyên (thêm --ghi-de để thay)")
        return dest
    print(f"{name}: tải {RELEASE}/{asset}")
    part = download(f"{RELEASE}/{asset}", dest)
    got = sha256(part)
    if got != digest:
        part.unlink()
        sys.exit(f"{name}: sai sha256 ({got}), đã xoá tệp tải dở")
    part.replace(dest)
    print(f"{name}: xong -> {dest}")
    return dest


def unpack(zip_path, root, overwrite):
    with zipfile.ZipFile(zip_path) as z:
        for member, rel in ZIP_MEMBERS.items():
            dest = root / rel
            if dest.exists() and not overwrite:
                same = z.read(member) == dest.read_bytes()
                print(f"  {rel}: đã có{'' if same else ', khác bản trong gói; giữ nguyên (thêm --ghi-de để thay)'}")
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            with z.open(member) as src, open(dest, "wb") as out:
                shutil.copyfileobj(src, out)
            print(f"  {rel}: đã giải nén")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--chi", choices=sorted(ASSETS), help="chỉ tải một tài nguyên")
    ap.add_argument("--goc", type=Path, default=REPO, help="thư mục gốc để ghi (mặc định: gốc repo)")
    ap.add_argument("--ghi-de", action="store_true", help="thay tệp đã có")
    a = ap.parse_args()
    for name in [a.chi] if a.chi else list(ASSETS):
        path = fetch(name, a.goc, a.ghi_de)
        if name == "du_lieu":
            unpack(path, a.goc, a.ghi_de)


if __name__ == "__main__":
    main()
