"""Soát bố cục slide khi máy không có PowerPoint hay LibreOffice (python-pptx + Pillow + font Calibri của Windows).

Với mỗi hộp chữ, script ngắt dòng bằng đúng font Calibri (thường, đậm, nghiêng) ở đúng cỡ chữ, cộng khoảng cách
đoạn, lề trong và thụt đầu dòng của dấu đầu dòng, rồi tính vùng chữ thật sự chiếm. Sau đó báo:

  TRÀN       chữ cần cao hơn hộp chứa nó
  TỪ DÀI     một từ rộng hơn hộp
  ĐÈ CHỮ     vùng chữ của hai hộp chồng lên nhau
  ĐÈ HÌNH    vùng chữ cắt ngang mép một hình (thanh, khung, vòng tròn) hay một đường kẻ, mũi tên
  SÁT CHỮ    hai vùng chữ cách nhau theo chiều dọc dưới 0,04 in
  LỀ         chữ cách mép slide dưới 0,5 in, hoặc chạm vùng chân trang
  NGOÀI SLIDE, BIỂU ĐỒ, BẢNG   (biểu đồ và bảng của PowerPoint tự xếp lại khi mở nên không soát được)

Chiều rộng chữ được nhân hệ số an toàn 1,05 vì PowerPoint có thể dựng chữ rộng hơn Pillow một chút.
Ảnh PNG chỉ để xem nhanh bố cục, không thay cho việc mở bằng PowerPoint.

    python docs/nop_bai/kiem_bo_cuc_slide.py docs/nop_bai/IE105_trinh_bay.pptx <thư mục ảnh>

Trả mã thoát 1 nếu có cảnh báo.
"""
import sys

sys.stdout.reconfigure(encoding="utf-8")
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.util import Emu

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
DPI = 150
LINE = 1.22   # Calibri: ascent + descent + line gap xấp xỉ 1,22 lần cỡ chữ
SAFE = 1.05   # hệ số an toàn cho chiều rộng chữ
FONT_FILES = {(False, False): "calibri.ttf", (True, False): "calibrib.ttf",
              (False, True): "calibrii.ttf", (True, True): "calibriz.ttf"}
_cache = {}


def font(bold, italic, pt):
    key = (bool(bold), bool(italic), max(1, round(pt * DPI / 72)))
    if key not in _cache:
        _cache[key] = ImageFont.truetype("C:/Windows/Fonts/" + FONT_FILES[key[:2]], key[2])
    return _cache[key]


def px(emu):
    return Emu(int(emu)).inches * DPI


def inch(v):
    return v / DPI


def hex_rgb(h, default=(31, 41, 55)):
    try:
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    except Exception:
        return default


def first_attr(el, tag, attr):
    if el is None:
        return None
    for node in el.iter(A + tag):
        if node.get(attr) is not None:
            return node.get(attr)
    return None


def run_color(rpr):
    if rpr is None:
        return None
    c = rpr.find(f"{A}solidFill/{A}srgbClr")
    return c.get("val") if c is not None else None


def paragraphs(txbody, dflt):
    """Trả về danh sách đoạn: dict(tokens=[(chữ, font, pt, màu)], before, after, marl, algn, lnspc)."""
    out = []
    for p in txbody.findall(A + "p"):
        ppr = p.find(A + "pPr")
        g = (lambda k, d=None: ppr.get(k, d)) if ppr is not None else (lambda k, d=None: d)
        def spc(tag):
            v = first_attr(ppr.find(A + tag) if ppr is not None else None, "spcPts", "val")
            return int(v) / 100 if v else 0.0
        lp = first_attr(ppr.find(A + "lnSpc") if ppr is not None else None, "spcPct", "val")
        para = {"tokens": [], "before": spc("spcBef"), "after": spc("spcAft"), "marl": px(int(g("marL", 0))),
                "algn": g("algn", dflt["algn"]), "lnspc": int(lp) / 100000 if lp else 1.0, "lines_forced": 0}
        for node in p:
            if node.tag == A + "r":
                rpr = node.find(A + "rPr")
                pt = int(rpr.get("sz")) / 100 if rpr is not None and rpr.get("sz") else dflt["pt"]
                b = rpr.get("b") == "1" if rpr is not None and rpr.get("b") is not None else dflt["bold"]
                it = rpr.get("i") == "1" if rpr is not None and rpr.get("i") is not None else False
                col = run_color(rpr) or dflt["color"]
                text = "".join(t.text or "" for t in node.findall(A + "t"))
                for k, word in enumerate(text.split(" ")):
                    para["tokens"].append(("" if k == 0 else " ", word, font(b, it, pt), pt, col))
            elif node.tag == A + "br":
                para["tokens"].append(("\n", "", None, dflt["pt"], dflt["color"]))
        if not para["tokens"]:
            para["empty_pt"] = dflt["pt"]
        out.append(para)
    return out


def layout_lines(para, width):
    """Ngắt dòng tham lam. Trả về [(các token, rộng, cao dòng)] và danh sách từ rộng hơn hộp."""
    lines, cur, cur_w, too_wide = [], [], 0.0, []
    for sep, word, f, pt, col in para["tokens"]:
        if sep == "\n":
            lines.append(cur)
            cur, cur_w = [], 0.0
            continue
        ww = f.getlength(word) * SAFE
        sw = f.getlength(" ") * SAFE if (sep and cur) else 0.0
        if ww > width:
            too_wide.append(word)
        if cur and cur_w + sw + ww > width:
            lines.append(cur)
            cur, cur_w = [(word, f, pt, col, 0.0)], ww
        else:
            cur.append((word, f, pt, col, sw))
            cur_w += sw + ww
    lines.append(cur)
    res = []
    for ln in lines:
        w = sum(tok[4] + tok[1].getlength(tok[0]) * SAFE for tok in ln) if ln else 0.0
        pt = max((tok[2] for tok in ln), default=para.get("empty_pt", 12))
        res.append((ln, w, pt * DPI / 72 * LINE * para["lnspc"]))
    return res, too_wide


def text_block(sh_el, box, dflt):
    """Tính vùng chữ thật sự chiếm trong hộp box=(x, y, w, h) (đơn vị px)."""
    x, y, w, h = box
    txbody = sh_el.find(f".//{P}txBody")
    if txbody is None:
        txbody = sh_el.find(f".//{A}txBody")
    if txbody is None:
        return None
    bp = txbody.find(A + "bodyPr")
    ins = [px(int(bp.get(k))) if bp is not None and bp.get(k) is not None else px(d)
           for k, d in (("lIns", 91440), ("tIns", 45720), ("rIns", 91440), ("bIns", 45720))]
    anchor = (bp.get("anchor") if bp is not None else None) or dflt["anchor"]
    paras = paragraphs(txbody, dflt)
    if not any(t[1].strip() for p in paras for t in p["tokens"]):
        return None
    inner_w = w - ins[0] - ins[2]
    blocks, need, ink_w, wide = [], 0.0, 0.0, []
    for i, p in enumerate(paras):
        lines, tw = layout_lines(p, inner_w - p["marl"])
        wide += tw
        need += p["before"] * DPI / 72
        blocks.append((p, lines, need))
        need += sum(lh for _, _, lh in lines)
        if i < len(paras) - 1:
            need += p["after"] * DPI / 72
        ink_w = max(ink_w, max((lw for _, lw, _ in lines), default=0) + p["marl"])
    total = need + ins[1] + ins[3]
    top = y + ins[1] if anchor == "t" else (y + (h - total) / 2 + ins[1] if anchor == "ctr" else y + h - total + ins[1])
    algns = {p["algn"] for p in paras}
    if algns <= {"ctr"}:
        left = x + ins[0] + (inner_w - ink_w) / 2
    elif algns <= {"r"}:
        left = x + w - ins[2] - ink_w
    else:
        left = x + ins[0]
    return {"blocks": blocks, "need": total, "ink": (left, top, ink_w, need), "wide": wide,
            "inner": (x + ins[0], inner_w), "text": "".join(t[1] + " " for p in paras for t in p["tokens"]).strip()}


def draw_block(d, tb):
    x0, inner_w = tb["inner"]
    top = tb["ink"][1]
    for p, lines, start in tb["blocks"]:
        cy = top + start
        for ln, lw, lh in lines:
            if p["algn"] == "ctr":
                cx = x0 + (inner_w - lw) / 2
            elif p["algn"] == "r":
                cx = x0 + inner_w - lw
            else:
                cx = x0 + p["marl"]
            for word, f, pt, col, sw in ln:
                cx += sw
                d.text((cx, cy + lh * 0.08), word, font=f, fill=hex_rgb(col))
                cx += f.getlength(word) * SAFE
            cy += lh


def intersect(a, b, tol=2.0):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return ax < bx + bw - tol and bx < ax + aw - tol and ay < by + bh - tol and by < ay + ah - tol


def inside(a, b, tol=2.0):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return ax >= bx - tol and ay >= by - tol and ax + aw <= bx + bw + tol and ay + ah <= by + bh + tol


def placeholder_defaults(sh, slide):
    """Vị trí và cỡ chữ mặc định của placeholder lấy từ layout."""
    ph = sh.placeholder_format
    for lsh in slide.slide_layout.placeholders:
        if lsh.placeholder_format.type == ph.type:
            el = lsh._element
            sz = first_attr(el, "defRPr", "sz") or first_attr(el, "rPr", "sz")
            b = first_attr(el, "defRPr", "b") or first_attr(el, "rPr", "b")
            col = first_attr(el.find(f".//{A}defRPr") if el.find(f".//{A}defRPr") is not None else el, "srgbClr", "val")
            bp = el.find(f".//{A}bodyPr")
            return ((px(lsh.left), px(lsh.top), px(lsh.width), px(lsh.height)),
                    {"pt": int(sz) / 100 if sz else 18, "bold": b == "1", "color": col or "111827",
                     "algn": "l", "anchor": (bp.get("anchor") if bp is not None else None) or "t"})
    return None, None


def check_slide(slide, W, H, warns):
    texts, solids, lines, draw_ops = [], [], [], []
    is_content = slide.slide_layout.name != "BIA"
    # Vật cố định của layout (chân trang, số trang) cũng là vật cản.
    for lsh in slide.slide_layout.shapes:
        if lsh.is_placeholder and lsh.placeholder_format.type is not None and "TITLE" in str(lsh.placeholder_format.type):
            continue
        box = (px(lsh.left), px(lsh.top), px(lsh.width), px(lsh.height))
        el = lsh._element
        if lsh.is_placeholder and "SLIDE_NUMBER" in str(lsh.placeholder_format.type):
            texts.append(("số trang (layout)", (box[0] + box[2] - 0.25 * DPI, box[1], 0.25 * DPI, 0.17 * DPI), None))
            draw_ops.append(("num", box))
            continue
        tb = text_block(el, box, {"pt": 18, "bold": False, "color": "9CA3AF", "algn": "l", "anchor": "t"})
        if tb:
            texts.append((f"{lsh.name} (layout)", tb["ink"], None))
            draw_ops.append(("text", tb))
    for sh in slide.shapes:
        name = sh.name
        if sh.shape_type == MSO_SHAPE_TYPE.CHART:
            warns.append(f"BIỂU ĐỒ {name}: biểu đồ PowerPoint tự xếp nhãn khi mở, không soát được")
            continue
        if getattr(sh, "has_table", False) and sh.has_table:
            warns.append(f"BẢNG {name}: hàng bảng tự giãn khi mở, không soát được")
            continue
        dflt = {"pt": 18, "bold": False, "color": "111827", "algn": "l", "anchor": "t"}
        if sh.is_placeholder:
            lbox, ldflt = placeholder_defaults(sh, slide)
            box = lbox if (sh.width is None or sh.width == 0) else (px(sh.left), px(sh.top), px(sh.width), px(sh.height))
            dflt = ldflt or dflt
        else:
            box = (px(sh.left or 0), px(sh.top or 0), px(sh.width or 0), px(sh.height or 0))
        x, y, w, h = box
        if x < -2 or y < -2 or x + w > W + 2 or y + h > H + 2:
            warns.append(f"NGOÀI SLIDE {name}: x={inch(x):.2f} y={inch(y):.2f} w={inch(w):.2f} h={inch(h):.2f}")
        geom = sh._element.find(f".//{A}prstGeom")
        prst = geom.get("prst") if geom is not None else None
        sppr = sh._element.find(f"{P}spPr")
        fill = first_attr(sppr.find(A + "solidFill") if sppr is not None else None, "srgbClr", "val") if sppr is not None else None
        if prst == "line":
            xf = sh._element.find(f".//{A}xfrm")
            fh, fv = xf.get("flipH") == "1", xf.get("flipV") == "1"
            x1, x2 = (x + w, x) if fh else (x, x + w)
            y1, y2 = (y + h, y) if fv else (y, y + h)
            ln = sh._element.find(f".//{A}ln")
            col = first_attr(ln, "srgbClr", "val") if ln is not None else "9CA3AF"
            arrow = ln is not None and ln.find(A + "tailEnd") is not None and ln.find(A + "tailEnd").get("type") not in (None, "none")
            lines.append((name, (min(x1, x2) - 1, min(y1, y2) - 1, abs(x2 - x1) + 2, abs(y2 - y1) + 2)))
            draw_ops.append(("line", (x1, y1, x2, y2, col, arrow)))
        elif prst in ("rect", "roundRect", "ellipse") and fill:
            solids.append((name, box))
            draw_ops.append(("shape", (prst, box, fill)))
        if sh.has_text_frame and sh.text_frame.text.strip():
            tb = text_block(sh._element, box, dflt)
            if tb is None:
                continue
            if tb["need"] > h + 2:
                warns.append(f"TRÀN {name}: cần {inch(tb['need']):.2f} in, hộp {inch(h):.2f} in :: {tb['text'][:60]!r}")
            for wd in tb["wide"]:
                warns.append(f"TỪ DÀI {name}: {wd[:40]!r}")
            lx, ly, lw, lh = tb["ink"]
            if lx < 0.5 * DPI - 1 or lx + lw > W - 0.5 * DPI + 1:
                warns.append(f"LỀ {name}: chữ từ x={inch(lx):.2f} đến {inch(lx + lw):.2f} in :: {tb['text'][:40]!r}")
            if is_content and ly + lh > 5.18 * DPI:
                warns.append(f"LỀ {name}: chữ xuống tới y={inch(ly + lh):.2f} in, chạm chân trang :: {tb['text'][:40]!r}")
            texts.append((name, tb["ink"], box))
            draw_ops.append(("text", tb))
    # Đè chữ, sát chữ.
    for i in range(len(texts)):
        for j in range(i + 1, len(texts)):
            (n1, a, _), (n2, b, _) = texts[i], texts[j]
            if intersect(a, b):
                warns.append(f"ĐÈ CHỮ {n1} / {n2}")
            elif a[0] < b[0] + b[2] - 2 and b[0] < a[0] + a[2] - 2:
                gap = max(b[1] - (a[1] + a[3]), a[1] - (b[1] + b[3]))
                if 0 <= gap < 0.04 * DPI:
                    warns.append(f"SÁT CHỮ {n1} / {n2}: cách {inch(gap):.3f} in")
    # Chữ cắt mép hình hay đè lên đường kẻ.
    for n, ink, box in texts:
        for sn, sb in solids:
            if intersect(ink, sb) and not inside(ink, sb):
                warns.append(f"ĐÈ HÌNH {n} / {sn}")
        for ln_name, lb in lines:
            if intersect(ink, lb, tol=0.5):
                warns.append(f"ĐÈ HÌNH {n} / {ln_name}")
    return draw_ops


def render(draw_ops, W, H, path, num):
    im = Image.new("RGB", (int(W), int(H)), (255, 255, 255))
    d = ImageDraw.Draw(im)
    for kind, op in draw_ops:
        if kind == "shape":
            prst, (x, y, w, h), fill = op
            if prst == "ellipse":
                d.ellipse([x, y, x + w, y + h], fill=hex_rgb(fill))
            else:
                d.rounded_rectangle([x, y, x + w, y + h], radius=12 if prst == "roundRect" else 0, fill=hex_rgb(fill))
    for kind, op in draw_ops:
        if kind == "line":
            x1, y1, x2, y2, col, arrow = op
            d.line([x1, y1, x2, y2], fill=hex_rgb(col, (156, 163, 175)), width=2)
            if arrow:
                d.polygon([(x2, y2), (x2 - 9, y2 - 5), (x2 - 9, y2 + 5)], fill=hex_rgb(col, (156, 163, 175)))
        elif kind == "text":
            draw_block(d, op)
        elif kind == "num":
            x, y, w, h = op
            d.text((x + w - 0.2 * DPI, y), str(num), font=font(False, False, 10), fill=(156, 163, 175))
    im.save(path)


def main(deck, outdir):
    prs = Presentation(deck)
    W, H = px(prs.slide_width), px(prs.slide_height)
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    total = 0
    for i, slide in enumerate(prs.slides, 1):
        warns = []
        ops = check_slide(slide, W, H, warns)
        render(ops, W, H, outdir / f"slide-{i:02d}.png", i)
        for w in warns:
            print(f"slide {i}: {w}")
        total += len(warns)
    print(f"{len(prs.slides)} slide, {total} cảnh báo")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
