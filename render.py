import re
"""Render the kit's layouts to PDF, SVG and PowerPoint."""
import os
import sys
from xml.sax.saxutils import escape

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas as rl_canvas

from layouts import COLOURS, WEIGHTS, KIT_NAME, KIT_VERSION, BRAND, all_formats, extra_formats

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "fonts")
PT = 72 / 25.4  # points per mm

for w in WEIGHTS:
    pdfmetrics.registerFont(TTFont(f"Inter-{w}", os.path.join(FONT_DIR, f"Inter-{w}.ttf")))
ASCENT = 968.75 / 1000

WARNINGS = []


def fontname(style):
    return f"Inter-{style['weight']}"


def prep(s, style):
    return s.upper() if style["caps"] else s


def width_pt(s, style):
    w = pdfmetrics.stringWidth(s, fontname(style), style["size"])
    return w + style["tracking"] / 1000 * style["size"] * max(len(s) - 1, 0)


def wrap(s, style, max_w_pt):
    lines = []
    for hard in s.split("\n"):
        words = hard.split(" ")
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if width_pt(trial, style) <= max_w_pt or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def layout_text(el, styles, where=""):
    """Return list of (line, style, x_mm, baseline_mm) for a text element.
    First baseline sits at the font ascent (as InDesign's default)."""
    out = []
    y = el["y"]
    first = True
    max_w = el["w"] * PT
    for sname, raw in el["paras"]:
        style = styles[sname]
        s = prep(raw, style)
        lines = wrap(s, style, max_w)
        for i, line in enumerate(lines):
            if first:
                y += style["size"] * ASCENT / PT
                first = False
            elif i == 0:
                y += style["leading"] / PT
            else:
                y += style["leading"] / PT
            if width_pt(line, style) > max_w + 0.5:
                WARNINGS.append(f"{where}: word too wide '{line}'")
            if el.get("align") == "right":
                x = el["x"] + el["w"] - width_pt(line, style) / PT
            else:
                x = el["x"]
            out.append((line, style, x, y))
        y += style["after"] / PT
    # overflow check: last baseline + descent within frame
    if out:
        last = out[-1]
        bottom = last[3] + last[1]["size"] * 0.25 / PT
        if bottom > el["y"] + el["h"] + 0.01:
            WARNINGS.append(f"{where}: text overflows by {bottom - el['y'] - el['h']:.1f} mm")
    return out


def rgb(key):
    r, g, b = COLOURS[key]
    return r / 255, g / 255, b / 255


def hexc(key):
    return "#%02x%02x%02x" % COLOURS[key]


# ---------------- PDF ----------------

def pdf_text(c, H, items):
    for line, style, x, y in items:
        c.setFillColorRGB(*rgb(style["colour"]))
        t = c.beginText()
        t.setFont(fontname(style), style["size"])
        t.setCharSpace(style["tracking"] / 1000 * style["size"])
        t.setTextOrigin(x * PT, (H - y) * PT)
        t.textLine(line)
        c.drawText(t)


def pdf_placeholder(c, H, el, styles):
    x, y, w, h = el["x"] * PT, (H - el["y"] - el["h"]) * PT, el["w"] * PT, el["h"] * PT
    c.setFillColorRGB(*rgb("ph"))
    c.rect(x, y, w, h, stroke=0, fill=1)
    c.setStrokeColorRGB(*rgb("phline"))
    c.setLineWidth(0.5)
    c.line(x, y, x + w, y + h)
    c.line(x, y + h, x + w, y)
    st = styles["Placeholder"]
    lab = prep(el["label"], st)
    lines = wrap(lab, st, w * 0.8)
    total = len(lines) * st["leading"]
    # small backing so the label stays readable over the cross
    top = y + h / 2 + total / 2
    maxw = max(width_pt(l, st) for l in lines)
    pad = st["size"] * 0.6
    c.setFillColorRGB(*rgb("ph"))
    c.rect(x + w / 2 - maxw / 2 - pad, top - total - pad * 0.6, maxw + 2 * pad,
           total + pad * 1.2, stroke=0, fill=1)
    c.setFillColorRGB(*rgb(st["colour"]))
    for i, l in enumerate(lines):
        t = c.beginText()
        t.setFont(fontname(st), st["size"])
        t.setCharSpace(st["tracking"] / 1000 * st["size"])
        t.setTextOrigin(x + w / 2 - width_pt(l, st) / 2,
                        top - (i + 1) * st["leading"] + (st["leading"] - st["size"]) / 2 + st["size"] * 0.12)
        t.textLine(l)
        c.drawText(t)


def render_pdf(fmt, path):
    W, H = fmt["W"], fmt["H"]
    c = rl_canvas.Canvas(path, pagesize=(W * PT, H * PT))
    c.setTitle(f"{KIT_NAME} – {fmt['title']}")
    c.setAuthor(BRAND); c.setCreator(BRAND)
    c.setSubject("Free template. Fonts: Inter (SIL Open Font License 1.1)")
    for pi, page in enumerate(fmt["pages"]):
        c.setFillColorRGB(1, 1, 1)
        c.rect(0, 0, W * PT, H * PT, stroke=0, fill=1)
        for el in page["elements"]:
            if el["kind"] == "img":
                pdf_placeholder(c, H, el, fmt["styles"])
            elif el["kind"] == "bar":
                c.setFillColorRGB(*rgb(el["colour"]))
                c.rect(el["x"] * PT, (H - el["y"] - el["h"]) * PT, el["w"] * PT, el["h"] * PT, 0, 1)
            elif el["kind"] == "text":
                pdf_text(c, H, layout_text(el, fmt["styles"], f"{page['name']}"))
        c.bookmarkPage(f"p{pi}")
        c.addOutlineEntry(page["name"], f"p{pi}", 0)
        c.showPage()
    c.save()


def render_grid_pdf(fmts, path):
    """One page per format: margins, columns, rows, with the numbers written on."""
    c = None
    for fmt in fmts:
        W, H, g = fmt["W"], fmt["H"], fmt["grid"]
        if c is None:
            c = rl_canvas.Canvas(path, pagesize=(W * PT, H * PT))
            c.setTitle(f"{KIT_NAME} – layout grids")
            c.setAuthor(BRAND); c.setCreator(BRAND)
        else:
            c.setPageSize((W * PT, H * PT))
        c.setFillColorRGB(1, 1, 1)
        c.rect(0, 0, W * PT, H * PT, 0, 1)
        # columns
        c.setFillColorRGB(*[0.97 * v + 0.03 for v in (1, 0.86, 0.82)])
        for i in range(g.cols):
            c.setFillColorRGB(0.985, 0.93, 0.91)
            c.rect(g.x(i) * PT, g.b * PT, g.cw * PT, (H - g.t - g.b) * PT, 0, 1)
        # rows
        c.setStrokeColorRGB(*rgb("accent"))
        c.setLineWidth(0.4)
        for r in range(g.rows):
            for yy in (g.y(r), g.y(r) + g.rh):
                c.line(g.l * PT, (H - yy) * PT, (W - g.r) * PT, (H - yy) * PT)
        # margin
        c.setStrokeColorRGB(*rgb("ink"))
        c.setLineWidth(0.8)
        c.rect(g.l * PT, g.b * PT, (W - g.l - g.r) * PT, (H - g.t - g.b) * PT, 1, 0)
        s = fmt["styles"]["Footer"]
        c.setFillColorRGB(*rgb("ink"))
        c.setFont(fontname(s), s["size"])
        info = (f"{fmt['title'].upper()} · {W} × {H} MM · MARGINS {g.t:g} MM · "
                f"{g.cols} COLUMNS {g.cw:.2f} MM, GUTTER {g.g:g} MM · "
                f"{g.rows} ROWS {g.rh:.2f} MM, GUTTER {g.rg:g} MM")
        c.drawString(g.l * PT, (H - g.t / 2) * PT - s["size"] / 3, info)
        c.showPage()
    c.save()


# ---------------- SVG ----------------

def svg_text_items(items):
    out = []
    for line, style, x, y in items:
        fs = style["size"]
        ls = style["tracking"] / 1000 * fs
        wt = {"Regular": 400, "Medium": 500, "SemiBold": 600, "Bold": 700}[style["weight"]]
        out.append(
            f'<text x="{x * PT:.2f}" y="{y * PT:.2f}" font-family="Inter, sans-serif" '
            f'font-weight="{wt}" font-size="{fs}" letter-spacing="{ls:.2f}" '
            f'fill="{hexc(style["colour"])}" xml:space="preserve">{escape(line)}</text>')
    return out


def render_svg(fmt, page, path):
    W, H = fmt["W"], fmt["H"]
    st = fmt["styles"]
    g = fmt["grid"]
    imgs, texts, bars = [], [], []
    for el in page["elements"]:
        if el["kind"] == "img":
            x, y, w, h = el["x"] * PT, el["y"] * PT, el["w"] * PT, el["h"] * PT
            imgs.append(f'<g><rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
                        f'fill="{hexc("ph")}"/>'
                        f'<path d="M{x:.2f} {y:.2f}L{x + w:.2f} {y + h:.2f}M{x + w:.2f} {y:.2f}L{x:.2f} {y + h:.2f}" '
                        f'stroke="{hexc("phline")}" stroke-width="0.5" fill="none"/>')
            ps = st["Placeholder"]
            lab = prep(el["label"], ps)
            lines = wrap(lab, ps, w * 0.8)
            total = len(lines) * ps["leading"]
            maxw = max(width_pt(l, ps) for l in lines)
            pad = ps["size"] * 0.6
            top = y + h / 2 - total / 2
            imgs.append(f'<rect x="{x + w / 2 - maxw / 2 - pad:.2f}" y="{top - pad * 0.6:.2f}" '
                        f'width="{maxw + 2 * pad:.2f}" height="{total + pad * 1.2:.2f}" fill="{hexc("ph")}"/>')
            for i, l in enumerate(lines):
                by = top + (i + 1) * ps["leading"] - (ps["leading"] - ps["size"]) / 2 - ps["size"] * 0.12
                imgs.append(f'<text x="{x + w / 2:.2f}" y="{by:.2f}" text-anchor="middle" '
                            f'font-family="Inter, sans-serif" font-weight="500" font-size="{ps["size"]}" '
                            f'letter-spacing="{ps["tracking"] / 1000 * ps["size"]:.2f}" '
                            f'fill="{hexc(ps["colour"])}">{escape(l)}</text>')
            imgs.append('</g>')
        elif el["kind"] == "bar":
            bars.append(f'<rect x="{el["x"] * PT:.2f}" y="{el["y"] * PT:.2f}" width="{el["w"] * PT:.2f}" '
                        f'height="{el["h"] * PT:.2f}" fill="{hexc(el["colour"])}"/>')
        elif el["kind"] == "text":
            texts += svg_text_items(layout_text(el, st, page["name"]))
    # grid layer, hidden by default
    gl = []
    for i in range(g.cols):
        gl.append(f'<rect x="{g.x(i) * PT:.2f}" y="{g.t * PT:.2f}" width="{g.cw * PT:.2f}" '
                  f'height="{(H - g.t - g.b) * PT:.2f}" fill="{hexc("accent")}" fill-opacity="0.08"/>')
    for r in range(g.rows):
        for yy in (g.y(r), g.y(r) + g.rh):
            gl.append(f'<line x1="{g.l * PT:.2f}" x2="{(W - g.r) * PT:.2f}" y1="{yy * PT:.2f}" '
                      f'y2="{yy * PT:.2f}" stroke="{hexc("accent")}" stroke-width="0.3" stroke-opacity="0.5"/>')
    svg = [f'<?xml version="1.0" encoding="UTF-8"?>',
           f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" '
           f'viewBox="0 0 {W * PT:.2f} {H * PT:.2f}">',
           f'<title>{escape(BRAND)} {escape(KIT_NAME)} – {escape(page["name"])}</title>',
           f'<desc>Free template v{KIT_VERSION}. Font: Inter (SIL Open Font License 1.1). '
           f'Units: 1 user unit = 1 pt.</desc>',
           f'<rect id="Paper" width="{W * PT:.2f}" height="{H * PT:.2f}" fill="#ffffff"/>',
           '<g id="Grid" display="none">', *gl, '</g>',
           '<g id="Images">', *imgs, '</g>',
           '<g id="Graphics">', *bars, '</g>',
           '<g id="Text">', *texts, '</g>',
           '</svg>']
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(svg))


# ---------------- PowerPoint ----------------

def render_pptx(fmt, path):
    from pptx import Presentation
    from pptx.util import Emu, Pt
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE

    def mm(v):
        return Emu(int(round(v * 36000)))

    prs = Presentation()
    prs.slide_width = mm(fmt["W"])
    prs.slide_height = mm(fmt["H"])
    blank = prs.slide_layouts[6]
    st = fmt["styles"]

    def set_font(run, style):
        # PowerPoint and Google Slides map Inter Regular/Bold reliably as one family.
        # Medium and SemiBold are mapped to Bold to stay portable.
        run.font.name = "Inter"
        run.font.size = Pt(style["size"])
        run.font.bold = style["weight"] in ("SemiBold", "Bold")
        run.font.color.rgb = RGBColor(*COLOURS[style["colour"]])
        if style["tracking"]:
            rPr = run._r.get_or_add_rPr()
            rPr.set("spc", str(int(style["tracking"] / 1000 * style["size"] * 100)))

    def frame(tf):
        tf.word_wrap = True
        tf.auto_size = MSO_AUTO_SIZE.NONE
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    for page in fmt["pages"]:
        s = prs.slides.add_slide(blank)
        for el in page["elements"]:
            if el["kind"] == "img":
                sh = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, mm(el["x"]), mm(el["y"]), mm(el["w"]), mm(el["h"]))
                sh.name = "Image placeholder: " + el["label"]
                sh.fill.solid()
                sh.fill.fore_color.rgb = RGBColor(*COLOURS["ph"])
                sh.line.fill.background()
                sh.shadow.inherit = False
                tf = sh.text_frame
                frame(tf)
                tf.vertical_anchor = MSO_ANCHOR.MIDDLE
                p = tf.paragraphs[0]
                p.alignment = PP_ALIGN.CENTER
                r = p.add_run()
                r.text = prep(el["label"], st["Placeholder"])
                set_font(r, st["Placeholder"])
            elif el["kind"] == "bar":
                sh = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, mm(el["x"]), mm(el["y"]), mm(el["w"]), mm(el["h"]))
                sh.fill.solid()
                sh.fill.fore_color.rgb = RGBColor(*COLOURS[el["colour"]])
                sh.line.fill.background()
                sh.shadow.inherit = False
            elif el["kind"] == "text":
                tb = s.shapes.add_textbox(mm(el["x"]), mm(el["y"]), mm(el["w"]), mm(el["h"]))
                tf = tb.text_frame
                frame(tf)
                for i, (sname, raw) in enumerate(el["paras"]):
                    style = st[sname]
                    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                    p.line_spacing = Pt(style["leading"])
                    p.space_after = Pt(style["after"])
                    if el.get("align") == "right":
                        p.alignment = PP_ALIGN.RIGHT
                    for li, part in enumerate(prep(raw, style).split("\n")):
                        if li:
                            p.add_line_break()
                        r = p.add_run()
                        r.text = part
                        set_font(r, style)
                tb.name = el["paras"][-1][0] if len(el["paras"]) == 1 else "Text"
        s.notes_slide.notes_text_frame.text = (
            f"{page['name']}. Grey boxes are image placeholders: insert your image, "
            "crop it to the box, then delete the box. Font: Inter (free, Google Fonts).")
    prs.core_properties.title = f"{KIT_NAME} – {fmt['title']}"
    prs.core_properties.author = BRAND
    prs.core_properties.last_modified_by = BRAND
    prs.core_properties.comments = 'Free template. Font: Inter (SIL OFL 1.1).'
    import datetime as _dt
    _now = _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0, tzinfo=None)
    prs.core_properties.created = _now
    prs.core_properties.modified = _now
    prs.save(path)
    _clean_pptx(path)


def _clean_pptx(path):
    """Replace python-pptx's default app.xml and thumbnail (from its stock template)."""
    import zipfile, shutil, io
    from PIL import Image
    tmp = path + ".tmp"
    thumb = io.BytesIO(); Image.new("RGB", (256, 192), (231, 228, 222)).save(thumb, "JPEG")
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "docProps/app.xml":
                data = re.sub(rb"<Application>[^<]*</Application>", f"<Application>{BRAND}</Application>".encode(), data)
                data = re.sub(rb"<AppVersion>[^<]*</AppVersion>", b"", data)
                data = re.sub(rb"<TotalTime>[^<]*</TotalTime>", b"<TotalTime>0</TotalTime>", data)
            elif item.filename == "docProps/thumbnail.jpeg":
                data = thumb.getvalue()
            zout.writestr(item, data)
    shutil.move(tmp, path)


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    fmts = all_formats() + extra_formats()
    for fmt in fmts:
        d = os.path.join(out, fmt["id"])
        os.makedirs(os.path.join(d, "svg"), exist_ok=True)
        render_pdf(fmt, os.path.join(d, f"{fmt['id']}-template.pdf"))
        for i, page in enumerate(fmt["pages"], 1):
            render_svg(fmt, page, os.path.join(d, "svg", f"{fmt['id']}-{i:02d}.svg"))
        render_pptx(fmt, os.path.join(d, f"{fmt['id']}-template.pptx"))
    render_grid_pdf(fmts, os.path.join(out, "layout-grids.pdf"))
    print("\n".join(WARNINGS) or "no warnings")
