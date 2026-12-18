"""Revit Sheets and Annotation Kit: DXF title blocks + annotation heads (mm), preview PDFs, and a step-by-step guide.
Usage: python3 revit_kit.py FONTS OUTDIR"""
import os, sys, math
import ezdxf
from ezdxf.enums import TextEntityAlignment
FONTS, OUT = sys.argv[1:3]
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
for w in ("Regular", "Medium", "SemiBold", "Bold"):
    pdfmetrics.registerFont(TTFont(f"Inter-{w}", os.path.join(FONTS, f"Inter-{w}.ttf")))
os.makedirs(os.path.join(OUT, "title-blocks"), exist_ok=True); os.makedirs(os.path.join(OUT, "annotation-heads"), exist_ok=True)

class Both:
    """Draw the same geometry to a DXF (mm, y up) and a PDF preview."""
    def __init__(s, name, W, H, folder):
        s.W, s.H = W, H
        s.doc = ezdxf.new("R2010", setup=True); s.doc.units = ezdxf.units.MM
        s.doc.header["$INSUNITS"] = 4; s.doc.header["$MEASUREMENT"] = 1
        s.doc.styles.add("ARC", font="arial.ttf")
        for ly, col, lw in (("TB-BORDER", 7, 50), ("TB-LINES", 7, 25), ("TB-TEXT", 7, 18), ("TB-FIELDS", 1, 18)):
            s.doc.layers.add(ly, color=col, lineweight=lw)
        s.msp = s.doc.modelspace()
        s.path = os.path.join(OUT, folder, name)
        s.c = canvas.Canvas(s.path + ".pdf", pagesize=(W * mm, H * mm))
        s.c.setAuthor("ARC Platform0"); s.c.setCreator("ARC Platform0"); s.c.setTitle(name)
    def line(s, a, b, layer="TB-LINES", lw=0.25):
        s.msp.add_line(a, b, dxfattribs={"layer": layer}); s.c.setLineWidth(lw * mm); s.c.line(a[0] * mm, a[1] * mm, b[0] * mm, b[1] * mm)
    def rect(s, x, y, w, h, layer="TB-LINES", lw=0.25):
        s.msp.add_lwpolyline([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], close=True, dxfattribs={"layer": layer})
        s.c.setLineWidth(lw * mm); s.c.rect(x * mm, y * mm, w * mm, h * mm, 1, 0)
    def circle(s, x, y, r, layer="TB-LINES", lw=0.25, fill=False):
        s.msp.add_circle((x, y), r, dxfattribs={"layer": layer})
        if fill: s.msp.add_hatch(color=7, dxfattribs={"layer": layer}).paths.add_edge_path().add_arc((x, y), r, 0, 360)
        s.c.setLineWidth(lw * mm); s.c.circle(x * mm, y * mm, r * mm, 1, 1 if fill else 0)
    def solid(s, pts, layer="TB-LINES"):
        h = s.msp.add_hatch(color=7, dxfattribs={"layer": layer}); h.paths.add_polyline_path(pts, is_closed=True)
        p = s.c.beginPath(); p.moveTo(pts[0][0] * mm, pts[0][1] * mm)
        for q in pts[1:]: p.lineTo(q[0] * mm, q[1] * mm)
        p.close(); s.c.drawPath(p, stroke=0, fill=1)
    def text(s, t, x, y, h=2.5, layer="TB-TEXT", align="l", bold=False):
        al = {"l": TextEntityAlignment.BOTTOM_LEFT, "c": TextEntityAlignment.BOTTOM_CENTER, "r": TextEntityAlignment.BOTTOM_RIGHT, "m": TextEntityAlignment.MIDDLE_CENTER}[align]
        s.msp.add_text(t, height=h, dxfattribs={"layer": layer, "style": "ARC"}).set_placement((x, y), align=al)
        pt = h / 0.72 * 72 / 25.4 * 0.72 / 0.72  # cap height to pt, approx
        size = h * 2.83 / 0.72
        s.c.setFont("Inter-SemiBold" if bold else "Inter-Regular", size)
        if layer == "TB-FIELDS": s.c.setFillColorRGB(0.71, 0.33, 0.16)
        else: s.c.setFillColorRGB(0.11, 0.11, 0.11)
        yy = y - h / 2 if align == "m" else y
        {"l": s.c.drawString, "c": s.c.drawCentredString, "r": s.c.drawRightString, "m": s.c.drawCentredString}[align](x * mm, yy * mm, t)
    def save(s):
        s.doc.saveas(s.path + ".dxf"); s.c.save()

FIELDS = [("PROJECT", "PROJECT NAME"), ("DRAWING", "SHEET NAME"), ("SCALE", "1:100 @ A1"), ("DATE", "DD.MM.YYYY"),
          ("SHEET NO.", "A101"), ("NAME", "STUDENT NAME"), ("MODULE", "MODULE CODE"), ("REVISION", "-")]

def title_block(name, W, H, strip="right"):
    b = Both(name, W, H, "title-blocks")
    m = 10 if W > 450 else 7
    b.rect(m, m, W - 2 * m, H - 2 * m, "TB-BORDER", 0.5)
    sw = 62 if W > 450 else 48  # strip width (right) or height (bottom)
    rowh = 13 if W > 450 else 10
    th = 2.5 if W > 450 else 2.0
    if strip == "right":
        x0 = W - m - sw
        b.line((x0, m), (x0, H - m), "TB-LINES", 0.35)
        y = m
        rows = list(reversed(FIELDS))
        for lab, val in rows:
            b.line((x0, y + rowh), (W - m, y + rowh))
            b.text(lab, x0 + 3, y + rowh - th - 2.2, th * 0.7)
            b.text(val, x0 + 3, y + 3, th, "TB-FIELDS", bold=True)
            y += rowh
        # space for north arrow / scale + key plan
        b.text("NORTH / SCALE BAR", x0 + 3, y + 3, th * 0.7)
        b.line((x0, y + 30), (W - m, y + 30)); y += 30
        b.text("KEY PLAN / NOTES", x0 + 3, y + 3, th * 0.7)
        b.text("ARC Platform0", W - m - 3, H - m - 6, th * 0.6, align="r")
    else:  # bottom strip for portrait sheets
        y0 = m + sw * 0.55
        b.line((m, y0), (W - m, y0), "TB-LINES", 0.35)
        cols = 4; cw = (W - 2 * m) / cols; rh = (y0 - m) / 2
        for i, (lab, val) in enumerate(FIELDS):
            cx = m + (i % cols) * cw; cy = y0 - (i // cols + 1) * rh
            if i % cols: b.line((cx, cy), (cx, cy + rh))
            b.text(lab, cx + 3, cy + rh - th - 1.8, th * 0.7)
            b.text(val, cx + 3, cy + 3, th, "TB-FIELDS", bold=True)
        b.line((m, y0 - rh), (W - m, y0 - rh))
        b.text("ARC Platform0", W - m - 3, y0 + 3, th * 0.6, align="r")
    b.save()

title_block("A1-landscape-title-block", 841, 594, "right")
title_block("A1-portrait-title-block", 594, 841, "bottom")
title_block("A3-landscape-title-block", 420, 297, "right")
title_block("A2-landscape-title-block", 594, 420, "right")

# annotation heads, drawn at paper size (mm) as Revit annotation families expect
def head(name, W, H, fn):
    b = Both(name, W, H, "annotation-heads"); fn(b); b.save()
def north(b):
    cx, cy, r = 12, 12, 9
    b.circle(cx, cy, r, lw=0.35); b.solid([(cx, cy + r + 1.5), (cx + 3.6, cy - 4), (cx, cy - 1.5), (cx - 3.6, cy - 4)])
    b.text("N", cx, cy + r + 2.5, 3, align="c", bold=True)
def section(b):
    cx, cy, r = 8, 8, 6
    b.circle(cx, cy, r, lw=0.35); b.line((cx - r, cy), (cx + r, cy))
    b.solid([(cx + r, cy), (cx + r + 5, cy), (cx + r, cy + 5)])
    b.text("A", cx, cy + 1.3, 2.5, "TB-FIELDS", "c", True); b.text("A101", cx, cy - 3.6, 1.8, "TB-FIELDS", "c")
def level(b):
    b.solid([(4, 4), (8, 8), (0, 8)]); b.line((8, 4), (40, 4), lw=0.25)
    b.text("Level 1", 10, 5.2, 2.5, "TB-FIELDS", bold=True); b.text("+0.000", 30, 5.2, 2.0, "TB-FIELDS")
def grid(b):
    b.circle(6, 6, 5, lw=0.35); b.text("1", 6, 6, 3, "TB-FIELDS", "m", True)
def callout(b):
    b.circle(7, 7, 6, lw=0.35); b.line((1, 7), (13, 7))
    b.text("1", 7, 8.3, 2.5, "TB-FIELDS", "c", True); b.text("A501", 7, 3.4, 1.8, "TB-FIELDS", "c")
def view_title(b):
    b.circle(5, 5, 4.5, lw=0.35); b.text("1", 5, 5, 2.8, "TB-FIELDS", "m", True)
    b.line((11, 3), (70, 3), lw=0.35); b.text("GROUND FLOOR PLAN", 11, 4.5, 3, "TB-FIELDS", bold=True); b.text("1:100", 70, 4.5, 2.2, "TB-FIELDS", "r")
for n, w, h, f in (("north-arrow", 24, 27, north), ("section-head", 21, 16, section), ("level-head", 44, 10, level),
                   ("grid-head", 12, 12, grid), ("detail-callout-head", 14, 14, callout), ("view-title", 72, 10, view_title)):
    head(n, w, h, f)

# guide
H = 297
def P(c, t, x, y, w, size=9.5, font="Inter-Regular", col=(27/255,)*3, lead=None):
    st = ParagraphStyle("p", fontName=font, fontSize=size, leading=lead or size * 1.42, textColor=col)
    p = Paragraph(t, st); _, h = p.wrap(w * mm, 500 * mm); p.drawOn(c, x * mm, (H - y) * mm - h); return y + h / mm
ACC = (180/255, 83/255, 42/255); GREY = (110/255, 107/255, 102/255)
c = canvas.Canvas(os.path.join(OUT, "HOW-TO-make-the-Revit-families.pdf"), pagesize=(210 * mm, 297 * mm))
c.setTitle("Revit Sheets and Annotation Kit · guide"); c.setAuthor("ARC Platform0"); c.setCreator("ARC Platform0")
y = P(c, "REVIT SHEETS AND ANNOTATION KIT", 15, 16, 180, 7.5, "Inter-SemiBold", ACC)
y = P(c, "Turn these drawings into Revit families", 15, y + 3, 180, 20, "Inter-Bold", lead=24)
y = P(c, "The kit gives you the geometry as DXF files, drawn in millimetres at true paper size. You turn them into Revit families once, then reuse them on every project. Allow about 15 minutes for a title block and 5 minutes for each head.", 15, y + 3, 180, 9.5, col=GREY) + 6
y = P(c, "A. Title block (A1, A2 or A3)", 15, y, 180, 12, "Inter-SemiBold") + 2
steps = ["In Revit: <b>File &gt; New &gt; Title Block</b>. Pick the template that matches the sheet size (for example A1), or <b>New Size</b> for a custom size. Click Open.",
         "<b>Insert &gt; Import CAD</b>. Choose the matching DXF from the title-blocks folder. Set import units to millimetres and positioning to origin to origin. Type <b>ZF</b> if you can't see it.",
         "If the border doesn't line up with the template's sheet edge, move the import so they match. The printed area is the template's border.",
         "Select the import. On <b>Modify | Imports in Families</b>, choose <b>Explode &gt; Full Explode</b>. Lines and text become separate objects.",
         "Delete each terracotta placeholder (PROJECT NAME, SHEET NAME, SCALE and so on) and replace it with a <b>Label</b> using the matching sheet or project parameter, such as Sheet Name, Sheet Number or Project Name.",
         "Change the text type to Inter if you have it installed. The DXF uses Arial so it opens anywhere.",
         "Save the family, then load it into your project or template."]
for i, t in enumerate(steps, 1):
    P(c, str(i), 15, y, 6, 9.5, "Inter-SemiBold", ACC); y = P(c, t, 22, y, 173, 9.5) + 2.5
y += 4
y = P(c, "B. Annotation heads", 15, y, 180, 12, "Inter-SemiBold") + 2
y = P(c, "Section head, level head, grid head, detail callout head, view title and north arrow. For each one: <b>File &gt; New &gt; Annotation Symbol</b>, pick the template that matches what you are making, then import the DXF from the annotation-heads folder, explode it, and replace the terracotta text with labels. The family's existing reference lines show where the head attaches: line the DXF up with them.", 15, y, 180, 9.5) + 4
y = P(c, "C. Line weights that match the other kits", 15, y, 180, 12, "Inter-SemiBold") + 2
y = P(c, "Use the six line weights in the Diagram and Annotation Kit's style guide (0.13 to 0.70 mm) when you set up Object Styles and view templates, so your Revit drawings and your board diagrams look like one set.", 15, y, 180, 9.5) + 4
y = P(c, "Sources and testing", 15, y, 180, 12, "Inter-SemiBold") + 2
y = P(c, "Steps follow Autodesk's Revit help pages \"Create a Title Block\" and \"Import a Title Block from a CAD Program\" (help.autodesk.com). Menu names can differ between Revit versions. These DXF files were built and checked outside Revit: please tell us at arcplatform0@gmail.com if anything doesn't import cleanly.", 15, y, 180, 8.5, col=GREY)
c.setFont("Inter-Medium", 6.5); c.setFillColorRGB(*GREY); c.drawString(15 * mm, 9 * mm, "ARC PLATFORM0 · REVIT SHEETS AND ANNOTATION KIT"); c.drawRightString(195 * mm, 9 * mm, "arcplatform0.com")
c.save()
print("ok")
