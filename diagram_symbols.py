"""Diagram and annotation symbols: one PDF per symbol, then SVG + transparent PNG (600 dpi) via pdftocairo,
plus an A3 reference sheet. Usage: python3 diagram_symbols.py FONTS OUTDIR"""
import os, sys, math, subprocess
FONTS, OUT = sys.argv[1:3]
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
for w in ("Regular", "Medium", "SemiBold", "Bold"):
    pdfmetrics.registerFont(TTFont(f"Inter-{w}", os.path.join(FONTS, f"Inter-{w}.ttf")))
INK=(27/255,27/255,27/255); GREY=(110/255,107/255,102/255); ACC=(180/255,83/255,42/255); SUN=(233/255,180/255,76/255)
BLUE=(92/255,128/255,150/255); LEAF=(169/255,179/255,154/255); LEAF2=(142/255,154/255,128/255); SH=(156/255,149/255,139/255)

class G:
    """Drawing in mm, origin top-left of the symbol box."""
    def __init__(s, c, h): s.c, s.h = c, h
    def P(s, x, y): return x * mm, (s.h - y) * mm
    def line(s, pts, col=INK, lw=0.35, dash=None, cap=1):
        c = s.c; p = c.beginPath(); p.moveTo(*s.P(*pts[0]))
        for q in pts[1:]: p.lineTo(*s.P(*q))
        c.setStrokeColorRGB(*col); c.setLineWidth(lw * mm); c.setLineCap(cap); c.setDash(*(dash or ([], 0)))
        c.drawPath(p, stroke=1, fill=0); c.setDash([], 0)
    def poly(s, pts, col=INK):
        c = s.c; p = c.beginPath(); p.moveTo(*s.P(*pts[0]))
        for q in pts[1:]: p.lineTo(*s.P(*q))
        p.close(); c.setFillColorRGB(*col); c.drawPath(p, stroke=0, fill=1)
    def circle(s, x, y, r, fill=None, col=INK, lw=0.35):
        c = s.c; X, Y = s.P(x, y)
        if fill: c.setFillColorRGB(*fill)
        if col: c.setStrokeColorRGB(*col); c.setLineWidth(lw * mm)
        c.circle(X, Y, r * mm, stroke=1 if col and lw else 0, fill=1 if fill else 0)
    def text(s, t, x, y, size=7, font="Inter-Medium", col=INK, anchor="l"):
        c = s.c; c.setFont(font, size); c.setFillColorRGB(*col); X, Y = s.P(x, y)
        {"l": c.drawString, "c": c.drawCentredString, "r": c.drawRightString}[anchor](X, Y, t)
    def arrow(s, a, b, col=INK, lw=0.5, dash=None, head=2.4):
        s.line([a, b], col, lw, dash)
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        p1 = (b[0] - head * math.cos(ang - 0.42), b[1] - head * math.sin(ang - 0.42))
        p2 = (b[0] - head * math.cos(ang + 0.42), b[1] - head * math.sin(ang + 0.42))
        s.poly([b, p1, p2], col)

def sun_rays(g):
    g.circle(6, 6, 4.5, fill=SUN, col=None, lw=0)
    for i in range(3): g.arrow((11, 8 + i * 4), (36, 18 + i * 2.2), ACC, 0.4, ([1.6, 1], 0))
def sun_path(g):
    pts = [(25 + 22 * math.cos(math.radians(a)), 26 - 20 * math.sin(math.radians(a))) for a in range(0, 181, 6)]
    g.line(pts, SUN, 0.7, ([2, 1.2], 0))
    for a, t in ((160, "8"), (90, "12"), (20, "16")):
        x, y = 25 + 22 * math.cos(math.radians(a)), 26 - 20 * math.sin(math.radians(a))
        g.circle(x, y, 1.6, fill=SUN, col=None, lw=0); g.text(t, x, y - 2.6, 5.5, anchor="c", col=GREY)
    g.line([(1, 27), (49, 27)], INK, 0.3); g.text("E", 1, 30.5, 6, col=GREY); g.text("W", 49, 30.5, 6, anchor="r", col=GREY)
def wind(g):
    for i, off in enumerate((0, 6, 12)):
        pts = [(2 + x, 4 + off + 1.4 * math.sin(x / 3.5)) for x in [j * 0.5 for j in range(60)]]
        g.line(pts, BLUE, 0.45)
        g.arrow(pts[-2], (33, pts[-1][1]), BLUE, 0.45)
    g.text("Prevailing wind", 2, 22, 6, col=BLUE)
def mv_ped(g): g.arrow((1, 4), (48, 4), INK, 0.45, ([1.2, 1], 0))
def mv_car(g): g.arrow((1, 4), (48, 4), INK, 1.0, None, 3.2)
def mv_cyc(g): g.arrow((1, 4), (48, 4), BLUE, 0.6, ([3, 1, 0.6, 1], 0))
def view_cone(g):
    g.poly([(4, 15), (38, 3), (38, 27)], (0.95, 0.88, 0.83))
    g.line([(38, 3), (4, 15), (38, 27)], ACC, 0.4)
    g.circle(4, 15, 1.6, fill=ACC, col=None, lw=0); g.text("View", 30, 16.5, 6.5, col=ACC)
def noise(g):
    g.circle(5, 12, 2, fill=INK, col=None, lw=0)
    for r in (5, 9, 13, 17):
        pts = [(5 + r * math.cos(math.radians(a)), 12 + r * math.sin(math.radians(a))) for a in range(-50, 51, 5)]
        g.line(pts, GREY, 0.35)
def entrance(g):
    g.poly([(1, 2), (13, 7.5), (1, 13)], ACC)
def key_point(g):
    g.circle(5, 5, 4, fill=ACC, col=None, lw=0); g.text("1", 5, 6.8, 7, "Inter-SemiBold", (1, 1, 1), "c")
def label(g):
    g.circle(2, 9, 0.9, fill=INK, col=None, lw=0); g.line([(2, 9), (12, 3), (38, 3)], INK, 0.25)
    g.text("Label text", 13, 2, 6.5, "Inter-Medium")
def shade(g):
    c = g.c; c.saveState(); p = c.beginPath(); p.rect(*g.P(1, 19), 28 * mm, 18 * mm); c.clipPath(p, stroke=0, fill=0)
    c.setFillColorRGB(*SH); c.setFillAlpha(0.35); c.rect(*g.P(1, 19), 28 * mm, 18 * mm, 0, 1); c.setFillAlpha(1)
    for i in range(-20, 30, 2): g.line([(1 + i, 19), (19 + i, 1)], SH, 0.25)
    c.restoreState()
def tree(g):
    g.circle(9, 9, 8, fill=LEAF, col=LEAF2, lw=0.3); g.circle(9, 9, 0.8, fill=INK, col=None, lw=0)
def person(g):
    g.circle(3, 2.2, 1.4, fill=INK, col=None, lw=0)
    g.poly([(1, 4.2), (5, 4.2), (4.6, 11), (4.1, 17.5), (1.9, 17.5), (1.4, 11)], INK)
def heat(g):
    for i in range(3):
        pts = [(4 + i * 6 + 1.2 * math.sin(y / 1.6), 18 - y) for y in [j * 0.4 for j in range(40)]]
        g.line(pts, ACC, 0.45)
    g.line([(0, 19), (22, 19)], INK, 0.5)

SYMBOLS = [("sun-and-rays", 40, 25, sun_rays), ("sun-path-plan", 50, 32, sun_path), ("wind-prevailing", 36, 24, wind),
           ("movement-people", 50, 8, mv_ped), ("movement-vehicles", 50, 8, mv_car), ("movement-cycles", 50, 8, mv_cyc),
           ("view-cone", 40, 30, view_cone), ("noise-source", 24, 24, noise), ("entrance-arrow", 14, 15, entrance),
           ("key-point-number", 10, 10, key_point), ("label-with-leader", 40, 11, label), ("shade-area", 30, 20, shade),
           ("tree-plan", 18, 18, tree), ("person-scale-1-100", 6, 18, person), ("hot-surface", 24, 20, heat)]

def flow_curve(g):
    pts = [(2 + t * 40, 18 - 14 * math.sin(t * math.pi)) for t in [i / 40 for i in range(41)]]
    g.line(pts[:-1], ACC, 0.6); g.arrow(pts[-3], pts[-1], ACC, 0.6)
def two_way(g):
    g.arrow((10, 4), (48, 4), INK, 0.45); g.arrow((40, 4), (2, 4), INK, 0.45)
def boundary(g): g.line([(1, 3), (48, 3)], (0.78, 0.16, 0.16), 0.7, ([4, 1.2, 0.8, 1.2], 0))
def zone_bubble(g):
    c = g.c; c.saveState(); c.setFillColorRGB(*ACC); c.setFillAlpha(0.18)
    X, Y = g.P(2, 20); c.ellipse(X, Y, *g.P(38, 2), stroke=0, fill=1); c.restoreState()
    c.setDash(1.5 * mm, 1 * mm); c.setStrokeColorRGB(*ACC); c.setLineWidth(0.35 * mm); X, Y = g.P(2, 20); c.ellipse(X, Y, *g.P(38, 2), stroke=1, fill=0); c.setDash([], 0)
    g.text("Zone name", 20, 12.2, 6.5, "Inter-SemiBold", ACC, "c")
def callout(g):
    c = g.c; c.setStrokeColorRGB(*INK); c.setLineWidth(0.3 * mm); c.setFillColorRGB(1, 1, 1)
    c.rect(*g.P(14, 12), 30 * mm, 10 * mm, 1, 1); g.line([(14, 9), (2, 15)], INK, 0.3); g.circle(2, 15, 0.9, fill=INK, col=None, lw=0)
    g.text("Callout heading", 16, 6, 6, "Inter-SemiBold"); g.text("One line of detail", 16, 10, 5.5, "Inter-Regular", GREY)
def dimension(g):
    g.line([(3, 6), (47, 6)], INK, 0.25)
    for x in (3, 47): g.line([(x, 2), (x, 10)], INK, 0.25); g.line([(x - 1.2, 7.2), (x + 1.2, 4.8)], INK, 0.45)
    g.text("4 000", 25, 5, 6, "Inter-Regular", INK, "c")
def ramp(g):
    g.line([(2, 5), (40, 5)], INK, 0.35); g.poly([(40, 5), (36.5, 3.2), (36.5, 6.8)], INK); g.text("UP 1:15", 2, 3, 5.5, "Inter-Medium")
def sightline(g):
    g.circle(3, 10, 1.5, fill=INK, col=None, lw=0); g.line([(5, 10), (46, 3)], INK, 0.3, ([0.6, 1.2], 0)); g.text("eye 1.6 m", 3, 15.5, 5.5, "Inter-Regular", GREY)
def rain(g):
    for i in range(6): g.arrow((4 + i * 5, 2), (2 + i * 5, 14), BLUE, 0.3, None, 1.4)
    g.line([(0, 17), (34, 17)], INK, 0.4)
EXTRA = [("flow-curved-arrow", 44, 20, flow_curve), ("two-way-arrow", 50, 8, two_way), ("site-boundary-line", 50, 6, boundary),
         ("zone-bubble", 40, 22, zone_bubble), ("callout-box", 46, 18, callout), ("dimension-line", 50, 12, dimension),
         ("ramp-up-arrow", 44, 8, ramp), ("sightline", 48, 18, sightline), ("rain-and-water", 36, 19, rain)]
if len(sys.argv) > 3 and sys.argv[3] == "all":
    SYMBOLS = SYMBOLS + EXTRA

os.makedirs(os.path.join(OUT, "pdf"), exist_ok=True); os.makedirs(os.path.join(OUT, "svg"), exist_ok=True); os.makedirs(os.path.join(OUT, "png"), exist_ok=True)
for name, w, h, fn in SYMBOLS:
    pdf = os.path.join(OUT, "pdf", name + ".pdf")
    c = canvas.Canvas(pdf, pagesize=(w * mm, h * mm)); c.setAuthor("ARC Platform0"); c.setCreator("ARC Platform0"); c.setTitle(name)
    fn(G(c, h)); c.save()
    subprocess.run(["pdftocairo", "-svg", pdf, os.path.join(OUT, "svg", name + ".svg")], check=True)
    subprocess.run(["pdftocairo", "-png", "-transp", "-r", "600", "-singlefile", pdf, os.path.join(OUT, "png", name)], check=True)
# reference sheet A3 landscape
W, H = 420, 297
c = canvas.Canvas(os.path.join(OUT, "diagram-symbols-sheet.pdf"), pagesize=(W * mm, H * mm))
c.setAuthor("ARC Platform0"); c.setCreator("ARC Platform0"); c.setTitle("Diagram and annotation symbols")
c.setFont("Inter-SemiBold", 7.5); c.setFillColorRGB(*ACC); c.drawString(15 * mm, (H - 18) * mm, "DIAGRAM AND ANNOTATION KIT" if len(SYMBOLS) > 15 else "SITE ANALYSIS AND CONCEPT KIT")
c.setFont("Inter-Bold", 22); c.setFillColorRGB(*INK); c.drawString(15 * mm, (H - 30) * mm, "Diagram and annotation symbols")
c.setFont("Inter-Regular", 9); c.setFillColorRGB(*GREY)
c.drawString(15 * mm, (H - 37) * mm, "True size at 100%. One colour per idea: terracotta for sun and heat, blue for wind and cycles, black for people and vehicles.")
cols = 5 if len(SYMBOLS) <= 15 else 6
cw = 390 / cols; rh = 72 if len(SYMBOLS) <= 15 else 52
for i, (name, w, h, fn) in enumerate(SYMBOLS):
    x = 15 + (i % cols) * cw; y = 50 + (i // cols) * rh
    c.saveState(); c.translate((x + (cw - 8 - w) / 2) * mm, (H - y - 4 - (rh - 22 - h) / 2) * mm - h * mm)
    fn(G(c, h)); c.restoreState()
    c.setFont("Inter-Medium", 7.5); c.setFillColorRGB(*INK); c.drawString(x * mm, (H - y - rh + 12) * mm, name.replace("-", " "))
c.setFont("Inter-Medium", 6.5); c.setFillColorRGB(*GREY)
c.drawString(15 * mm, 8 * mm, "ARC PLATFORM0 · DIAGRAM AND ANNOTATION SYMBOLS · arcplatform0.com")
c.save()
print(len(SYMBOLS), "symbols")
