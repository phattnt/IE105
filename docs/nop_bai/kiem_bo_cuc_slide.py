"""Kiểm bố cục slide khi máy không có PowerPoint hay LibreOffice (dùng python-pptx + Pillow, font Windows).

Vẽ gần đúng từng slide ra PNG (hình, đường, chữ ngắt dòng theo font Calibri/Cambria thật, bảng; biểu đồ chỉ là khung)
và in cảnh báo khi chữ cao hơn khung chứa nó, một từ dài hơn khung, hay một hình nằm ngoài slide.
Ảnh chỉ để soát bố cục: không căn giữa chữ, không vẽ biểu đồ.

    python docs/nop_bai/kiem_bo_cuc_slide.py docs/nop_bai/IE105_trinh_bay.pptx <thư mục ảnh>
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.util import Emu
from pptx.enum.shapes import MSO_SHAPE_TYPE

DPI = 150
FONTS = {
    ("Calibri", False): "C:/Windows/Fonts/calibri.ttf", ("Calibri", True): "C:/Windows/Fonts/calibrib.ttf",
    ("Cambria", False): "C:/Windows/Fonts/cambria.ttc", ("Cambria", True): "C:/Windows/Fonts/cambriab.ttf",
}
_cache = {}


def font(face, bold, pt):
    face = "Cambria" if face and "Cambria" in face else "Calibri"
    key = (face, bold, round(pt * DPI / 72))
    if key not in _cache:
        _cache[key] = ImageFont.truetype(FONTS[(face, bold)], key[2])
    return _cache[key]


def px(emu):
    return int(Emu(emu).inches * DPI)


def wrap(text, f, width):
    lines = []
    for para in text.split("\n"):
        words, cur = para.split(" "), ""
        for w in words:
            t = (cur + " " + w).strip()
            if f.getlength(t) <= width or not cur:
                cur = t
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def para_runs(tf, default_pt, default_face, default_bold):
    out = []
    for p in tf.paragraphs:
        text = "".join(r.text for r in p.runs)
        r0 = p.runs[0] if p.runs else None
        pt = (r0.font.size.pt if r0 is not None and r0.font.size else default_pt)
        bold = bool(r0.font.bold) if r0 is not None and r0.font.bold is not None else default_bold
        face = (r0.font.name if r0 is not None and r0.font.name else default_face)
        out.append((text, pt, bold, face))
    return out


def insets(tf):
    bp = tf._txBody.find("{http://schemas.openxmlformats.org/drawingml/2006/main}bodyPr")
    def g(k, d):
        v = bp.get(k) if bp is not None else None
        return px(int(v)) if v is not None else px(d)
    return g("lIns", 91440), g("tIns", 45720), g("rIns", 91440), g("bIns", 45720)


def draw_text(d, box, tf, defaults, label, warns, color=(31, 41, 55)):
    x, y, w, h = box
    l, t, r, b = insets(tf)
    width = w - l - r
    total = 0
    blocks = []
    for text, pt, bold, face in para_runs(tf, *defaults):
        f = font(face, bold, pt)
        lh = int(pt * DPI / 72 * 1.2)
        lines = wrap(text, f, width) if text else [""]
        blocks.append((lines, f, lh))
        total += lh * len(lines)
    need = total + t + b
    if need > h + 2:
        warns.append(f"OVERFLOW {label}: needs {need / DPI:.2f}in, box {h / DPI:.2f}in :: {tf.text[:60]!r}")
    for lines, f, _ in blocks:
        for ln in lines:
            if f.getlength(ln) > width + 2:
                warns.append(f"WORD TOO WIDE {label}: {ln[:40]!r}")
    cy = y + t
    for lines, f, lh in blocks:
        for ln in lines:
            d.text((x + l, cy), ln, font=f, fill=color)
            cy += lh


def main(deck, outdir):
    prs = Presentation(deck)
    W, H = px(prs.slide_width), px(prs.slide_height)
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    for i, slide in enumerate(prs.slides, 1):
        dark = "DARK" in slide.slide_layout.name
        im = Image.new("RGB", (W, H), (23, 50, 77) if dark else (255, 255, 255))
        d = ImageDraw.Draw(im)
        warns = []
        for sh in slide.shapes:
            x, y, w, h = px(sh.left or 0), px(sh.top or 0), px(sh.width or 0), px(sh.height or 0)
            if sh.is_placeholder and (sh.width is None or sh.width == 0):
                lp = sh.placeholder_format
                for lsh in slide.slide_layout.placeholders:
                    if lsh.placeholder_format.type == lp.type:
                        x, y, w, h = px(lsh.left), px(lsh.top), px(lsh.width), px(lsh.height)
            if x + w > W + 2 or y + h > H + 2 or x < -2 or y < -2:
                warns.append(f"OFF SLIDE {sh.name}: x={x / DPI:.2f} y={y / DPI:.2f} w={w / DPI:.2f} h={h / DPI:.2f}")
            if sh.shape_type == MSO_SHAPE_TYPE.CHART:
                d.rectangle([x, y, x + w, y + h], outline=(150, 150, 150), fill=(246, 247, 249))
                d.text((x + 8, y + 8), "[chart] " + (sh.chart.chart_title.text_frame.text if sh.chart.has_title else ""), font=font("Calibri", True, 12), fill=(80, 80, 80))
                continue
            if sh.has_table if hasattr(sh, "has_table") else False:
                tb = sh.table
                cy = y
                for r_i, row in enumerate(tb.rows):
                    rh = px(row.height)
                    need_row = rh
                    cx = x
                    for c_i, cell in enumerate(row.cells):
                        cw = px(tb.columns[c_i].width)
                        text = cell.text_frame.text
                        r0 = cell.text_frame.paragraphs[0].runs[0] if cell.text_frame.paragraphs[0].runs else None
                        pt = r0.font.size.pt if r0 is not None and r0.font.size else 13
                        bold = bool(r0.font.bold) if r0 is not None else False
                        f = font("Calibri", bold, pt)
                        lines = wrap(text, f, cw - 12)
                        need_row = max(need_row, int(len(lines) * pt * DPI / 72 * 1.2) + 8)
                        cx += cw
                    cx = x
                    for c_i, cell in enumerate(row.cells):
                        cw = px(tb.columns[c_i].width)
                        d.rectangle([cx, cy, cx + cw, cy + need_row], outline=(201, 206, 212), fill=(232, 238, 245) if r_i == 0 else (255, 255, 255))
                        r0 = cell.text_frame.paragraphs[0].runs[0] if cell.text_frame.paragraphs[0].runs else None
                        pt = r0.font.size.pt if r0 is not None and r0.font.size else 13
                        bold = bool(r0.font.bold) if r0 is not None else False
                        f = font("Calibri", bold, pt)
                        yy = cy + 4
                        for ln in wrap(cell.text_frame.text, f, cw - 12):
                            d.text((cx + 6, yy), ln, font=f, fill=(31, 41, 55))
                            yy += int(pt * DPI / 72 * 1.2)
                        cx += cw
                    cy += need_row
                warns.append(f"TABLE {sh.name}: rendered bottom at {cy / DPI:.2f}in (planned {(y + h) / DPI:.2f}in)")
                continue
            geom = sh._element.find(".//{http://schemas.openxmlformats.org/drawingml/2006/main}prstGeom")
            prst = geom.get("prst") if geom is not None else None
            fill = None
            try:
                if sh.fill.type == 1:
                    fill = "#" + str(sh.fill.fore_color.rgb)
            except Exception:
                pass
            if prst == "line" or sh.shape_type == MSO_SHAPE_TYPE.LINE:
                xf = sh._element.find(".//{http://schemas.openxmlformats.org/drawingml/2006/main}xfrm")
                fh, fv = xf.get("flipH") == "1", xf.get("flipV") == "1"
                x1, x2 = (x + w, x) if fh else (x, x + w)
                y1, y2 = (y + h, y) if fv else (y, y + h)
                d.line([x1, y1, x2, y2], fill=(156, 163, 175), width=2)
                d.ellipse([x2 - 4, y2 - 4, x2 + 4, y2 + 4], fill=(156, 163, 175))
            elif prst == "ellipse":
                d.ellipse([x, y, x + w, y + h], fill=fill)
            elif prst in ("roundRect", "rect") and (fill or True):
                ln = None
                try:
                    ln = "#" + str(sh.line.color.rgb) if sh.line.fill.type == 1 else None
                except Exception:
                    pass
                d.rounded_rectangle([x, y, x + w, y + h], radius=12 if prst == "roundRect" else 0, fill=fill, outline=ln, width=2)
            if sh.has_text_frame and sh.text_frame.text.strip() and "Slide Number" not in sh.name:
                if sh.is_placeholder:
                    t = sh.placeholder_format.type
                    is_title = "TITLE" in str(t)
                    defaults = ((36 if dark else 28) if is_title else 17, "Cambria" if is_title else "Calibri", is_title)
                    col = (255, 255, 255) if dark else (23, 50, 77)
                else:
                    defaults = (18, "Calibri", False)
                    col = (255, 255, 255) if dark else (31, 41, 55)
                draw_text(d, (x, y, w, h), sh.text_frame, defaults, sh.name, warns, col)
        im.save(outdir / f"slide-{i:02d}.png")
        for wmsg in warns:
            if not wmsg.startswith("TABLE") or "planned" in wmsg:
                print(f"slide {i}: {wmsg}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
