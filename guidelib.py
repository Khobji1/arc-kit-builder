"""Multi-page A4 guide writer with headings, numbered steps, bullets, tables and images. Breaks pages automatically."""
import os
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
INK = (27/255,)*3; ACC = (180/255, 83/255, 42/255); GREY = (110/255, 107/255, 102/255); RULE = (0.85, 0.84, 0.82)
def fonts(FONTS):
    for w in ("Regular", "Medium", "SemiBold", "Bold"):
        try: pdfmetrics.getFont(f"Inter-{w}")
        except KeyError: pdfmetrics.registerFont(TTFont(f"Inter-{w}", os.path.join(FONTS, f"Inter-{w}.ttf")))
class Guide:
    H = 297; X = 15; Wd = 180; BOT = 280
    def __init__(s, path, kit, title, FONTS):
        fonts(FONTS); s.kit = kit; s.page = 1
        s.c = canvas.Canvas(path, pagesize=(210 * mm, 297 * mm)); s.c.setTitle(title); s.c.setAuthor("ARC Platform0"); s.c.setCreator("ARC Platform0")
        s.y = s.P(kit.upper(), 15, 16, 180, 7.5, "Inter-SemiBold", ACC); s.y = s.P(title, 15, s.y + 3, 180, 20, "Inter-Bold", lead=24) + 3
    def para(s, t, size=9.5, font="Inter-Regular", col=INK, w=None, x=None, lead=None):
        st = ParagraphStyle("p", fontName=font, fontSize=size, leading=lead or size * 1.42, textColor=col)
        p = Paragraph(t, st); _, h = p.wrap((w or s.Wd) * mm, 500 * mm); return p, h / mm
    def P(s, t, x, y, w, size=9.5, font="Inter-Regular", col=INK, lead=None):
        p, h = s.para(t, size, font, col, w, lead=lead); p.drawOn(s.c, x * mm, (s.H - y) * mm - h * mm); return y + h
    def need(s, h):
        if s.y + h > s.BOT: s.newpage()
    def foot(s):
        s.c.setFont("Inter-Medium", 6.5); s.c.setFillColorRGB(*GREY)
        s.c.drawString(15 * mm, 9 * mm, "ARC PLATFORM0 · " + s.kit.upper()); s.c.drawRightString(195 * mm, 9 * mm, f"arcplatform0.com · {s.page}")
    def newpage(s):
        s.foot(); s.c.showPage(); s.page += 1; s.y = 16
    def lead(s, t): s.y = s.P(t, 15, s.y, 180, 9.5, col=GREY) + 5
    def h(s, t, newpage=False):
        if newpage: s.newpage()
        s.need(22); s.y = s.P(t, 15, s.y, 180, 12.5, "Inter-SemiBold") + 2
    def h3(s, t): s.need(14); s.y = s.P(t, 15, s.y, 180, 9.5, "Inter-SemiBold", ACC) + 1
    def text(s, t, col=INK, size=9.5):
        _, hh = s.para(t, size); s.need(hh); s.y = s.P(t, 15, s.y, 180, size, col=col) + 2.5
    def steps(s, items, bullet=False):
        for i, t in enumerate(items, 1):
            _, hh = s.para(t, 9.5, w=173); s.need(hh + 2)
            s.P("•" if bullet else str(i), 15, s.y, 6, 9.5, "Inter-SemiBold", ACC); s.y = s.P(t, 22, s.y, 173, 9.5) + 2.2
        s.y += 3
    def table(s, head, rows, widths, size=8.2):
        def row(cells, font, bg=None):
            hs = [s.para(str(c), size, font, w=wd - 3)[1] for c, wd in zip(cells, widths)]; rh = max(hs) + 3
            s.need(rh)
            if bg: s.c.setFillColorRGB(*bg); s.c.rect(15 * mm, (s.H - s.y - rh) * mm, sum(widths) * mm, rh * mm, 0, 1)
            x = 15
            for c, wd in zip(cells, widths): s.P(str(c), x + 1.5, s.y + 1.5, wd - 3, size, font); x += wd
            s.c.setStrokeColorRGB(*RULE); s.c.setLineWidth(0.3); s.c.line(15 * mm, (s.H - s.y - rh) * mm, (15 + sum(widths)) * mm, (s.H - s.y - rh) * mm)
            s.y += rh
        row(head, "Inter-SemiBold", (0.95, 0.94, 0.92))
        for r in rows: row(r, "Inter-Regular")
        s.y += 4
    def image(s, path, w, h, caption=None):
        s.need(h + (6 if caption else 0)); s.c.drawImage(path, 15 * mm, (s.H - s.y - h) * mm, w * mm, h * mm, preserveAspectRatio=True, anchor="nw")
        s.y += h + 1.5
        if caption: s.y = s.P(caption, 15, s.y, 180, 7.5, col=GREY) + 3
    def note(s, t): s.text(t, GREY, 8.5)
    def save(s): s.foot(); s.c.save()
