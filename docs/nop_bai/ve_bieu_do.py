"""Biểu đồ cho báo cáo nộp (docs/nop_bai). Mọi số chép từ file kết quả trong repo; nguồn ghi cạnh từng số.

    python docs/nop_bai/ve_bieu_do.py      -> docs/nop_bai/hinh/*.png
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

OUT = Path(__file__).resolve().parent / "hinh"
OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "Arial", "font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#6B7280", "axes.labelcolor": "#1F2937", "xtick.color": "#374151",
                     "ytick.color": "#374151"})
BLUE, ORANGE, GRAY, INK = "#1F6FB2", "#C2410C", "#9AA3AD", "#1F2937"


def line_level():
    # 5a nms_hunk_rescore.md (changed_357) và 5j d0_report.md mục 5 (148 cặp, nhóm `changed`, n = 94), Hunk±2 Top-3 sau NMS r=3
    groups = ["PrimeVul test\n(357 hàm có dòng bị sửa)", "148 cặp tự thu thập, chưa dùng để huấn luyện\n(94 hàm có dòng bị sửa)"]
    vals = {"ModernBERT học nhãn theo dòng (5a)": [56.3, 52.1], "Chọn dòng dài nhất": [42.9, 36.2], "Chọn ngẫu nhiên": [42.8, 39.7]}
    colors = [BLUE, GRAY, "#C9CED4"]
    fig, ax = plt.subplots(figsize=(7.2, 3.6), dpi=200)
    w = 0.26
    for k, (name, v) in enumerate(vals.items()):
        xs = [i + (k - 1) * (w + 0.02) for i in range(len(groups))]
        bars = ax.bar(xs, v, w, color=colors[k], label=name, edgecolor="white", linewidth=1.5)
        for b, y in zip(bars, v):
            ax.text(b.get_x() + b.get_width() / 2, y + 1, f"{y:.1f}".replace(".", ","), ha="center", fontsize=10, color=INK)
    ax.set_xticks(range(len(groups)), groups)
    ax.set_ylabel("Hunk±2 Top-3 (%)")
    ax.set_ylim(0, 80)
    ax.grid(axis="y", color="#E5E7EB", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=9.5, loc="upper center", ncol=3)
    ax.set_title("Định vị dòng lỗi: trong 3 dòng gợi ý có ít nhất một dòng cách dòng bị sửa ≤ 2 dòng", fontsize=11.5, loc="left", color=INK)
    fig.tight_layout()
    fig.savefig(OUT / "h1_dinh_vi_dong.png")
    plt.close(fig)


def function_level(rows, fname, title, xlim=(-15, 62)):
    """rows: (nhãn, giá trị, (lo, hi) hoặc None, màu)"""
    fig, ax = plt.subplots(figsize=(8.6, 0.42 * len(rows) + 1.3), dpi=200)
    ys = list(range(len(rows)))[::-1]
    for y, (lab, v, ci, col) in zip(ys, rows):
        if ci:
            ax.plot(ci, [y, y], color=col, linewidth=2 if v is not None else 6, solid_capstyle="round")
        if v is None:              # only a measured range (two runs), no point estimate to draw
            txt = f"{ci[0]:+.1f} … {ci[1]:+.1f}".replace(".", ",")
            v = ci[1]
        else:
            ax.plot([v], [y], "o", color=col, markersize=8, markeredgecolor="white", markeredgewidth=1.5)
            txt = f"{v:+.1f}".replace(".", ",")
        ax.text((ci[1] if ci else v) + 1.5, y, txt, va="center", fontsize=9.5, color=INK)
    ax.axvline(0, color="#6B7280", linewidth=0.8)
    ax.axvline(14, color=ORANGE, linewidth=1, linestyle=(0, (4, 3)))
    ax.text(14.6, -0.85, "ngưỡng đạt +14", color=ORANGE, fontsize=9)
    ax.set_yticks(ys, [r[0] for r in rows])
    ax.set_xlabel("Net@med (%), khoảng tin cậy 95%; 0 = tung đồng xu")
    ax.set_xlim(*xlim)
    ax.set_ylim(-1.2, len(rows) - 0.4)
    ax.grid(axis="x", color="#E5E7EB", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.set_title(title, fontsize=11.5, loc="left", color=INK)
    fig.tight_layout()
    fig.savefig(OUT / fname)
    plt.close(fig)


def memorization():
    # 5g README / KET_LUAN.md: giám khảo Fable 5.2 chấm mù; khoảng = hai đợt chấm / hai cấu hình
    cats = ["Nhân Linux,\nvá trước mốc", "Nhân Linux,\nvá sau mốc", "Dự án C/C++ khác,\nvá sau mốc"]
    lo, hi = [75.6, 6.7, 37.8], [75.6, 20.0, 44.4]
    fig, ax = plt.subplots(figsize=(6.4, 3.3), dpi=200)
    for i, (a, b) in enumerate(zip(lo, hi)):
        ax.bar(i, b, 0.55, color=GRAY if i else ORANGE, edgecolor="white")
        lab = f"+{a:.1f}".replace(".", ",") if a == b else f"+{a:.1f} … +{b:.1f}".replace(".", ",")
        ax.text(i, b + 2, lab, ha="center", fontsize=10, color=INK)
    ax.set_xticks(range(3), cats)
    ax.set_ylabel("Net theo câu trả lời có/không (%)")
    ax.set_ylim(0, 90)
    ax.grid(axis="y", color="#E5E7EB", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.set_title("Đánh giá mù bằng LLM mạnh: điểm cao trên cặp cũ phần lớn do nhớ", fontsize=11.5, loc="left", color=INK)
    fig.tight_layout()
    fig.savefig(OUT / "h3_nho_hay_doc.png")
    plt.close(fig)


LIGHT_BLUE, LIGHT_ORANGE, LIGHT_GRAY = "#E3EDF7", "#FBEAE2", "#EEF0F2"


def _box(ax, x, y, w, h, text, fc, ec=None, fs=9.0, bold=False, color=INK):
    from matplotlib.patches import FancyBboxPatch
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=fc, ec=ec or fc, linewidth=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=color,
            fontweight="bold" if bold else "normal", linespacing=1.25)


def _arrow(ax, x1, y1, x2, y2, color="#6B7280", style="-|>", ls="-"):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle=style, color=color, linewidth=1.3, linestyle=ls, shrinkA=2, shrinkB=2))


def _canvas(w, h, xmax, ymax):
    fig, ax = plt.subplots(figsize=(w, h), dpi=200)
    ax.set_xlim(0, xmax)
    ax.set_ylim(0, ymax)
    ax.axis("off")
    return fig, ax


def split_tasks():
    """Sơ đồ: LineVul gộp hai việc trong một mô hình; đồ án tách hai bài toán. Không có số đo."""
    fig, ax = _canvas(9.2, 5.0, 10, 6.2)
    ax.text(0.1, 5.95, "LineVul (đề bài): một mô hình đảm nhận cả hai nhiệm vụ", fontsize=11, fontweight="bold", color=INK)
    _box(ax, 0.1, 4.35, 1.9, 1.1, "Hàm C/C++\n(chỉ đọc 512 token đầu)", LIGHT_GRAY)
    _box(ax, 2.5, 4.35, 2.7, 1.1, "CodeBERT phân loại hàm\n(nhãn 0/1, Big-Vul)", LIGHT_GRAY)
    _box(ax, 5.75, 4.95, 1.9, 0.6, "Có lỗi / không", LIGHT_GRAY)
    _box(ax, 5.75, 4.15, 1.9, 0.6, "Điểm dòng = trọng số chú ý", LIGHT_GRAY)
    _arrow(ax, 2.0, 4.9, 2.5, 4.9)
    _arrow(ax, 5.2, 5.0, 5.75, 5.25)
    _arrow(ax, 5.2, 4.75, 5.75, 4.45)
    ax.text(7.9, 4.9, "Điểm dòng chỉ là sản phẩm\nphụ của bộ phân loại hàm:\nhàm dài bị cắt thì điểm\ndòng cũng mất (exp1: 0,0%).",
            fontsize=8.8, color=ORANGE, va="center", linespacing=1.3)
    ax.plot([0.1, 9.9], [3.75, 3.75], color="#C9CED4", linewidth=1)
    ax.text(0.1, 3.4, "Đồ án: hai bài toán, hai mô hình, hai cách đánh giá", fontsize=11, fontweight="bold", color=INK)
    # mức dòng
    _box(ax, 0.1, 2.05, 1.9, 0.95, "Hàm C/C++\n(cửa sổ trượt 2048 token)", LIGHT_BLUE)
    _box(ax, 2.5, 2.05, 2.7, 0.95, "ModernBERT học nhãn\ntheo dòng (tạo từ bản vá)", LIGHT_BLUE, ec=BLUE)
    _box(ax, 5.75, 2.05, 1.9, 0.95, "3 dòng đáng nghi nhất\n(chọn vùng bằng NMS)", LIGHT_BLUE)
    _arrow(ax, 2.0, 2.52, 2.5, 2.52)
    _arrow(ax, 5.2, 2.52, 5.75, 2.52)
    ax.text(7.9, 2.52, "Mức dòng – chỉ số: Hunk±2 Top-3.\nĐối chứng: chọn dòng dài nhất,\nchọn ngẫu nhiên (cùng NMS).", fontsize=8.8, color=BLUE,
            va="center", linespacing=1.3)
    # mức hàm
    _box(ax, 0.1, 0.45, 1.9, 0.95, "Hàm C/C++\n(toàn bộ thân hàm)", LIGHT_ORANGE)
    _box(ax, 2.5, 0.45, 2.7, 0.95, "Mô hình phân loại hàm,\nđánh giá theo cặp\nbản lỗi – bản đã vá", LIGHT_ORANGE, ec=ORANGE)
    _box(ax, 5.75, 0.45, 1.9, 0.95, "Có lỗi / không", LIGHT_ORANGE)
    _arrow(ax, 2.0, 0.92, 2.5, 0.92)
    _arrow(ax, 5.2, 0.92, 5.75, 0.92)
    ax.text(7.9, 0.92, "Mức hàm – chỉ số: Net trên cặp.\nĐối chứng: quy tắc độ dài;\nkiểm tra trên cặp vá sau mốc.", fontsize=8.8,
            color=ORANGE, va="center", linespacing=1.3)
    fig.tight_layout(pad=0.3)
    fig.savefig(OUT / "h5_tach_hai_phan.png")
    plt.close(fig)


def final_system():
    """Sơ đồ ghép hai khâu đã đo riêng. Số: 5o README (e4_summary.json), 5a nms_hunk_rescore.md, 5j d0_report.md mục 5."""
    fig, ax = _canvas(9.2, 4.1, 10, 5.0)
    _box(ax, 0.1, 3.3, 1.8, 1.2, "Hàm C/C++\nchỉ mã nguồn", LIGHT_GRAY, fs=9.5)
    _box(ax, 2.4, 3.3, 3.2, 1.2, "Qwen3.8-27B 4-bit (15–20 GB)\n“Sửa lỗ hổng nếu có,\nnếu không thì giữ nguyên”", LIGHT_ORANGE,
         ec=ORANGE, fs=9.2)
    _box(ax, 6.1, 3.45, 1.6, 0.9, "Mô hình\ncó sửa?", "#FFFFFF", ec="#6B7280", fs=9.5)
    _box(ax, 8.2, 3.45, 1.7, 0.9, "Không sửa:\nxếp cuối danh sách", LIGHT_GRAY, fs=9)
    _arrow(ax, 1.9, 3.9, 2.4, 3.9)
    _arrow(ax, 5.6, 3.9, 6.1, 3.9)
    _arrow(ax, 7.7, 3.9, 8.2, 3.9)
    ax.text(7.95, 4.05, "không", fontsize=8.5, color="#4B5563", ha="center")
    _box(ax, 6.1, 1.55, 1.6, 1.0, "Hàm đáng nghi", LIGHT_ORANGE, fs=9.5)
    _arrow(ax, 6.9, 3.45, 6.9, 2.55)
    ax.text(7.0, 3.0, "có", fontsize=8.5, color="#4B5563")
    _box(ax, 2.4, 1.55, 3.2, 1.0, "ModernBERT-base chỉ ra\n3 dòng đáng nghi nhất", LIGHT_BLUE, ec=BLUE, fs=9.2)
    _arrow(ax, 6.1, 2.05, 5.6, 2.05)
    _box(ax, 0.1, 1.55, 1.8, 1.0, "Người kiểm tra\nxem 3 vùng trước", LIGHT_GRAY, fs=9.2)
    _arrow(ax, 2.4, 2.05, 1.9, 2.05)
    ax.text(2.4, 0.95, "Khâu định vị dòng (đạt): Hunk±2 Top-3 56,3% so với 42,9% / 42,8% của hai đối chứng (PrimeVul);\n"
            "52,1% so với 36,2% / 39,7% trên 94 hàm có dòng bị sửa thuộc 148 cặp tự thu thập.", fontsize=8.6, color=BLUE, va="top", linespacing=1.3)
    ax.text(2.4, 4.8, "Khâu mức hàm (chưa kết luận): Net@med +11,7 [+4,8; +18,6] trên 145 cặp mới, chưa đạt ngưỡng +14.",
            fontsize=8.6, color=ORANGE, va="center")
    ax.text(0.1, 0.2, "Hai khâu được đánh giá riêng; toàn bộ chuỗi kết hợp chưa được đánh giá.", fontsize=8.6, color="#4B5563", style="italic")
    fig.tight_layout(pad=0.3)
    fig.savefig(OUT / "h6_he_thong_cuoi.png")
    plt.close(fig)


def renaming():
    """5p results/e5_report/e5_report.md mục "Độ chính xác theo mức" (190 cặp e7_post, cách hỏi trực tiếp)."""
    levels = ["Mã gốc", "Đổi tên do\ndự án đặt", "Bỏ thêm chú thích\nvà chuỗi ký tự", "Đổi cả tên\nhàm thư viện"]
    acc = [92.9, 83.4, 71.1, 70.5]
    ci = [(88.9, 96.3), (77.9, 88.7), (64.7, 77.4), (63.9, 76.8)]
    length_rule = [87.9, 86.8, 85.8, 85.8]
    checks_rule = 74.2
    fig, ax = plt.subplots(figsize=(7.2, 4.0), dpi=200)
    xs = range(len(levels))
    bars = ax.bar(xs, acc, 0.55, color=[BLUE, BLUE, ORANGE, ORANGE], edgecolor="white")
    ax.errorbar(xs, acc, yerr=[[a - lo for a, (lo, hi) in zip(acc, ci)], [hi - a for a, (lo, hi) in zip(acc, ci)]],
                fmt="none", ecolor=INK, elinewidth=1, capsize=4)
    for b, v, (lo, hi) in zip(bars, acc, ci):
        ax.text(b.get_x() + b.get_width() / 2, hi + 2.5, f"{v:.1f}".replace(".", ","), ha="center", fontsize=10, color=INK)
    ax.plot(xs, length_rule, color=GRAY, marker="s", linewidth=1.5, label="Quy tắc độ dài (bản ngắn hơn là bản lỗi)")
    ax.axhline(checks_rule, color=GRAY, linestyle=(0, (4, 3)), linewidth=1.2, label="Quy tắc “bản có ít phép kiểm hơn là bản lỗi” (74,2)")
    ax.axhline(50, color="#6B7280", linewidth=0.8, label="Đoán ngẫu nhiên (50)")
    ax.set_xticks(list(xs), levels)
    ax.set_ylabel("Tỉ lệ chỉ ra đúng bản lỗi (%)")
    ax.set_ylim(0, 125)
    ax.set_yticks(range(0, 101, 20))
    ax.grid(axis="y", color="#E5E7EB", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8.5, loc="upper right", ncol=1)
    ax.set_title("So sánh hai phiên bản sau khi đổi tên định danh (190 cặp mới, hỏi trực tiếp)", fontsize=11, loc="left", color=INK)
    fig.tight_layout()
    fig.savefig(OUT / "h7_doi_ten.png")
    plt.close(fig)


if __name__ == "__main__":
    renaming()
    line_level()
    memorization()
    split_tasks()
    final_system()
    # 145 cặp e7_post mới (ext), cùng mô hình 27B. Nguồn: 5m results/e1_report/ext/report.md, 5o results/e4_report/e7_post_ext145.md
    rows27 = [
        ("Quy tắc độ dài (bản ngắn hơn là bản lỗi)", 2.1, (0.0, 4.8), GRAY),
        ("27B, hỏi trực tiếp", 2.1, (-1.4, 5.5), BLUE),
        ("27B, hỏi có suy luận", 2.1, (-4.8, 9.0), BLUE),
        ("27B, tự sửa rồi so sánh", 11.7, (4.8, 18.6), ORANGE),
    ]
    function_level(rows27, "h4_cach_hoi_27b.png", "Cùng mô hình 27B, 145 cặp mới giữ riêng để kiểm tra: cách hỏi quyết định kết quả",
                   xlim=(-10, 30))
    # 45 cặp e7_post (vá sau mốc, ngoài nhân Linux). Nguồn: 5h post148_report.md, 5l e0_report.md, 5m e1_report, 5g.
    rows = [
        ("Quy tắc độ dài (bản ngắn hơn là bản lỗi)", 2.2, (0.0, 6.7), GRAY),
        ("Phân tích tĩnh Cppcheck + Semgrep (5l)", 0.0, (0.0, 0.0), GRAY),
        ("ModernBERT, điểm dòng cao nhất (5a)", -2.2, (-11.1, 4.4), BLUE),
        ("Probe trên Qwen2.5-7B, khử ảnh hưởng độ dài (5e)", 6.7, (0.0, 15.6), BLUE),
        ("Qwen2.5-7B tinh chỉnh LoRA theo cặp (5f)", 2.2, (0.0, 6.7), BLUE),
        ("Qwen3.8-27B 4-bit, hỏi trực tiếp (5m)", 6.7, (0.0, 15.6), BLUE),
        ("Qwen3.8-27B 4-bit, có suy luận, seed 0", 33.3, (20.0, 46.7), BLUE),
        ("Qwen3.8-27B 4-bit, có suy luận, seed 1", 15.6, (0.0, 31.1), BLUE),
        ("Fable 5.2, LLM mạnh (5g; Net theo có/không)", None, (37.8, 44.4), ORANGE),
    ]
    function_level(rows, "h2_muc_ham_e7post.png", "Mức hàm trên 45 cặp mới ngoài nhân Linux (e7_post)")
    print("ok", sorted(p.name for p in OUT.iterdir()))
