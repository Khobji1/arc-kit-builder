"""Diagram style guide (A4 PDF) + colour swatches (.ase for Adobe, .gpl for GIMP/Inkscape/Krita).
Usage: python3 style_guide.py FONTS OUTDIR"""
import os, sys, struct
FONTS, OUT = sys.argv[1:3]
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
for w in ("Regular", "Medium", "SemiBold", "Bold"):
    pdfmetrics.registerFont(TTFont(f"Inter-{w}", os.path.join(FONTS, f"Inter-{w}.ttf")))
COLS = [("Ink", "1B1B1B", "Linework, people, vehicles, text"), ("Grey", "6E6B66", "Captions, things beyond the cut, quiet context"),
        ("Terracotta", "B4532A", "Sun, heat, your design moves, the one thing to notice"), ("Sun yellow", "E9B44C", "The sun itself, sun paths"),
        ("Water blue", "5C8096", "Wind, rain, water, cycles"), ("Planting green", "A9B39A", "Trees, planting, green space"),
        ("Shade", "9C958B", "Shadow and shade areas (use at 35% opacity)"), ("Paper", "E7E4DE", "Backgrounds, placeholders, ground")]
WEIGHTS = [("0.70 mm", "Section cut lines, site boundary"), ("0.50 mm", "Building outline in plan, main arrows"), ("0.35 mm", "Walls beyond, standard arrows, symbols"),
           ("0.25 mm", "Furniture, leader lines, dimensions"), ("0.18 mm", "Hatching, textures, grid lines"), ("0.13 mm", "Faint context: neighbours, contours")]
RULES = ["One idea per diagram. If it needs a long legend, split it into two diagrams.",
         "Three colours at most, plus ink. Use terracotta for the one thing you want noticed.",
         "Label things directly, next to what they name, instead of using a key where you can.",
         "Keep the north arrow and a scale bar on every plan-based diagram.",
         "Same symbol, same meaning, across the whole board. A dashed arrow is always people.",
         "Put the diagram's conclusion in its caption: \"Shade reaches the bench after 3 pm\", not \"Sun study\"."]
H = 297
def P(c, t, x, y, w, size=9.5, font="Inter-Regular", col=(27/255,)*3, lead=None):
    st = ParagraphStyle("p", fontName=font, fontSize=size, leading=lead or size * 1.42, textColor=col)
    p = Paragraph(t, st); _, h = p.wrap(w * mm, 500 * mm); p.drawOn(c, x * mm, (H - y) * mm - h); return y + h / mm
def hexrgb(h): return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
c = canvas.Canvas(os.path.join(OUT, "Diagram-Style-Guide.pdf"), pagesize=(210 * mm, 297 * mm))
c.setTitle("Diagram style guide · ARC Platform0"); c.setAuthor("ARC Platform0"); c.setCreator("ARC Platform0")
ACC = hexrgb("B4532A"); GREY = hexrgb("6E6B66"); INK = hexrgb("1B1B1B")
y = P(c, "DIAGRAM AND ANNOTATION KIT", 15, 16, 180, 7.5, "Inter-SemiBold", ACC)
y = P(c, "Diagram style guide", 15, y + 3, 180, 22, "Inter-Bold", lead=26)
y = P(c, "A diagram should make one point that someone can get in five seconds. These rules and settings keep every diagram on your board looking like one family.", 15, y + 3, 180, 9.5, col=GREY) + 6
y = P(c, "Six rules", 15, y, 180, 12, "Inter-SemiBold") + 2
for i, r in enumerate(RULES, 1):
    P(c, str(i), 15, y, 6, 9.5, "Inter-SemiBold", ACC); y = P(c, r, 22, y, 173, 9.5) + 2.5
y += 5
y = P(c, "Colours", 15, y, 180, 12, "Inter-SemiBold") + 3
for name, hx_, use in COLS:
    c.setFillColorRGB(*hexrgb(hx_)); c.rect(15 * mm, (H - y - 7) * mm, 12 * mm, 7 * mm, 0, 1)
    P(c, f"<b>{name}</b>  #{hx_}", 31, y + 0.3, 60, 9); P(c, use, 85, y + 0.3, 110, 9, col=GREY); y += 9.5
P(c, "Swatches: ARC-Platform0-diagram-colours.ase (Illustrator, InDesign, Photoshop) and .gpl (GIMP, Inkscape, Krita).", 15, y + 2, 180, 8, col=GREY)
c.setFont("Inter-Medium", 6.5); c.setFillColorRGB(*GREY); c.drawString(15 * mm, 9 * mm, "ARC PLATFORM0 · DIAGRAM STYLE GUIDE"); c.drawRightString(195 * mm, 9 * mm, "page 1 of 2")
c.showPage()
y = P(c, "Line weights", 15, 16, 180, 12, "Inter-SemiBold") + 2
y = P(c, "For drawings printed at A1 or A3. Pick from these six and nothing in between.", 15, y, 180, 9, col=GREY) + 4
for w, use in WEIGHTS:
    c.setStrokeColorRGB(*INK); c.setLineWidth(float(w.split()[0]) * mm); c.line(15 * mm, (H - y - 3) * mm, 60 * mm, (H - y - 3) * mm)
    P(c, f"<b>{w}</b>", 66, y, 25, 9); P(c, use, 92, y, 103, 9); y += 9
y += 6
y = P(c, "Text on diagrams", 15, y, 180, 12, "Inter-SemiBold") + 3
for a, b in (("Labels", "Inter Medium. 10 to 12 pt on A1, 7 to 8 pt on A3. Sentence case."), ("Numbers in circles", "Inter SemiBold, white on terracotta. Explain them in the caption."),
             ("Captions", "Inter Regular, grey. Say the conclusion, then the scale: \"Shade reaches the bench after 3 pm · 1:200\"."), ("Never", "Outline or shadow on text, more than two text sizes in one diagram, or rotated labels you can't read without turning your head.")):
    P(c, a, 15, y, 40, 9.5, "Inter-SemiBold"); y = P(c, b, 58, y, 137, 9.5) + 3
y += 6
y = P(c, "Before you put it on the board", 15, y, 180, 12, "Inter-SemiBold") + 3
for t in ("Cover the caption. Can a friend say what the diagram shows in one sentence?", "Print it at final size. Can you read the smallest label at arm's length?",
          "Count the colours. More than three plus ink? Remove one.", "Does it point to a decision? If not, it may not belong on the board."):
    c.setStrokeColorRGB(*INK); c.setLineWidth(0.7); c.rect(16 * mm, (H - y - 3.4) * mm, 3.4 * mm, 3.4 * mm); y = P(c, t, 23, y, 172, 9.5) + 3
c.setFont("Inter-Medium", 6.5); c.setFillColorRGB(*GREY); c.drawString(15 * mm, 9 * mm, "ARC PLATFORM0 · DIAGRAM STYLE GUIDE"); c.drawRightString(195 * mm, 9 * mm, "arcplatform0.com · page 2 of 2")
c.save()
# ASE (Adobe Swatch Exchange)
blocks = b""
for name, hx_, _ in COLS:
    nm = (name + "\0").encode("utf-16-be")
    body = struct.pack(">H", len(nm) // 2) + nm + b"RGB " + struct.pack(">fff", *hexrgb(hx_)) + struct.pack(">H", 2)
    blocks += struct.pack(">HI", 0x0001, len(body)) + body
open(os.path.join(OUT, "ARC-Platform0-diagram-colours.ase"), "wb").write(b"ASEF" + struct.pack(">HHI", 1, 0, len(COLS)) + blocks)
with open(os.path.join(OUT, "ARC-Platform0-diagram-colours.gpl"), "w") as f:
    f.write("GIMP Palette\nName: ARC Platform0 diagram colours\nColumns: 4\n#\n")
    for name, hx_, _ in COLS:
        r, g, b = (int(hx_[i:i+2], 16) for i in (0, 2, 4)); f.write(f"{r:3d} {g:3d} {b:3d}\t{name}\n")
print("ok")
