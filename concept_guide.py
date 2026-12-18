"""Concept writing guide + precedent sheet (A4 PDF) and editable DOCX. Usage: python3 concept_guide.py FONTS OUTDIR"""
import os, sys
FONTS, OUT = sys.argv[1:3]
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
for w in ("Regular", "Medium", "SemiBold", "Bold"):
    pdfmetrics.registerFont(TTFont(f"Inter-{w}", os.path.join(FONTS, f"Inter-{w}.ttf")))
INK=(27/255,27/255,27/255); GREY=(110/255,107/255,102/255); ACC=(180/255,83/255,42/255); PH=(231/255,228/255,222/255)
W,H=210,297
FORMULA = "A [what it is] that [what it does, for whom] because [what you found on the site or in the brief]."
EXAMPLES = [
 ("My project explores the relationship between inside and outside through light and materiality.",
  "A library that opens its reading room onto the canal towpath, because walkers already stop there to rest."),
 ("A sustainable, community-focused hub that celebrates the history of the site.",
  "A market hall built inside the shell of the old tram depot, so the street keeps its biggest public room."),
 ("The design is inspired by the flow of water.",
  "Housing around a sunken garden that floods in heavy rain, so the site holds its own storm water."),
]
AVOID = "explores, celebrates, dialogue, materiality, journey, iconic, vibrant, seamless"
PARTS = [("What I noticed", "One observation from the site or the brief, with when and where."),
         ("What I tested", "The options you tried, and what each one got wrong."),
         ("What I decided", "The design move, in plain words."),
         ("Where to look", "Which drawing proves it: \"see the section\".")]
PREC = [("Project, architect, year, place", 1), ("Plan: sketch the part that matters", 4), ("Section: sketch the part that matters", 4),
        ("The one move that makes it work", 2), ("How is it different from my site? Climate, orientation, size, budget", 2), ("What I will borrow, and where it goes in my design", 2)]
def P(c, t, x, y, w, size=9.5, font="Inter-Regular", col=INK, lead=None):
    st = ParagraphStyle("p", fontName=font, fontSize=size, leading=lead or size * 1.42, textColor=col)
    p = Paragraph(t, st); _, h = p.wrap(w * mm, 500 * mm); p.drawOn(c, x * mm, (H - y) * mm - h); return y + h / mm
def foot(c, n, total=3):
    c.setFont("Inter-Medium", 6.5); c.setFillColorRGB(*GREY)
    c.drawString(15*mm, 9*mm, "ARC PLATFORM0 · SITE ANALYSIS AND CONCEPT KIT · CONCEPT WRITING GUIDE")
    c.drawRightString(195*mm, 9*mm, f"arcplatform0.com · page {n} of {total}")
def lines(c, y, n, gap=8):
    c.setStrokeColorRGB(*PH); c.setLineWidth(0.6)
    for i in range(n): c.line(15*mm, (H-y-(i+1)*gap)*mm, 195*mm, (H-y-(i+1)*gap)*mm)
    return y + n * gap
c = canvas.Canvas(os.path.join(OUT, "Concept-Writing-Guide.pdf"), pagesize=(W*mm, H*mm))
c.setTitle("Concept writing guide · ARC Platform0"); c.setAuthor("ARC Platform0"); c.setCreator("ARC Platform0")
# page 1
y = P(c, "CONCEPT WRITING GUIDE", 15, 16, 180, 7.5, "Inter-SemiBold", ACC)
y = P(c, "Say the idea in one sentence first", 15, y + 3, 180, 20, "Inter-Bold", lead=24)
y = P(c, "A tutor or a juror reads your concept in a few seconds. If they can repeat it back to you, it worked.", 15, y + 3, 180, 9.5, col=GREY)
c.setFillColorRGB(0.97, 0.95, 0.92); c.rect(15*mm, (H-y-30)*mm, 180*mm, 24*mm, 0, 1)
P(c, "THE FORMULA", 20, y + 10, 170, 7, "Inter-SemiBold", ACC)
P(c, FORMULA, 20, y + 15, 170, 12, "Inter-SemiBold", lead=16)
y += 38
y = P(c, "Weak and strong", 15, y, 180, 12, "Inter-SemiBold") + 3
for weak, strong in EXAMPLES:
    y0 = y
    P(c, "WEAK", 15, y, 20, 7, "Inter-SemiBold", GREY); y1 = P(c, weak, 33, y, 160, 9.5, col=GREY)
    P(c, "STRONG", 15, y1 + 2, 20, 7, "Inter-SemiBold", ACC); y = P(c, strong, 33, y1 + 2, 160, 9.5, "Inter-Medium") + 6
y = P(c, "Why the strong ones work: each names a real thing (a reading room, a tram depot, a sunken garden), a real group of people or a real problem, and a reason you could check on a drawing.", 15, y, 180, 9.5) + 6
y = P(c, "Then add 60 to 100 words", 15, y, 180, 12, "Inter-SemiBold") + 3
for h, t in PARTS:
    P(c, h, 15, y, 45, 9.5, "Inter-SemiBold"); y = P(c, t, 62, y, 133, 9.5) + 2.5
y += 4
y = P(c, f"<b>Words to use only if you can point to them on a drawing:</b> {AVOID}.", 15, y, 180, 9.5)
foot(c, 1); c.showPage()
# page 2 worksheet
y = P(c, "WORKSHEET", 15, 16, 180, 7.5, "Inter-SemiBold", ACC)
y = P(c, "Write yours", 15, y + 3, 180, 20, "Inter-Bold", lead=24)
y = P(c, "Fill in the left column first. The sentence comes last, not first.", 15, y + 3, 180, 9.5, col=GREY) + 6
for h, t in PARTS[:3]:
    y = P(c, h, 15, y, 180, 11, "Inter-SemiBold"); y = P(c, t, 15, y + 1, 180, 8.5, col=GREY); y = lines(c, y, 3) + 6
y = P(c, "My concept in one sentence", 15, y, 180, 11, "Inter-SemiBold"); y = P(c, FORMULA, 15, y + 1, 180, 8.5, col=GREY); y = lines(c, y, 2) + 6
y = P(c, "60 to 100 words", 15, y, 180, 11, "Inter-SemiBold"); y = lines(c, y, 6)
foot(c, 2); c.showPage()
# page 3 precedent
y = P(c, "PRECEDENT SHEET", 15, 16, 180, 7.5, "Inter-SemiBold", ACC)
y = P(c, "Take one lesson from a precedent", 15, y + 3, 180, 20, "Inter-Bold", lead=24)
y = P(c, "Choose a building with a published plan and section, so you can see how it works, not only how it looks. Architecture magazines, practice websites and your library's databases are good places to look. Credit the architect and the photographer.", 15, y + 3, 180, 9.5, col=GREY) + 5
for h, n in PREC:
    y = P(c, h, 15, y, 180, 10.5, "Inter-SemiBold")
    if n >= 4:
        c.setStrokeColorRGB(*PH); c.setLineWidth(0.6); c.rect(15*mm, (H-y-n*9.5)*mm, 180*mm, (n*9.5-2)*mm); y += n * 9.5 + 4
    else:
        y = lines(c, y, n) + 5
foot(c, 3); c.save()
# DOCX
from docx import Document
from docx.shared import Pt, RGBColor, Mm
d = Document(); s = d.sections[0]; s.page_width = Mm(210); s.page_height = Mm(297)
for m in ("left_margin", "right_margin"): setattr(s, m, Mm(18))
d.styles["Normal"].font.name = "Inter"; d.styles["Normal"].font.size = Pt(10)
cp = d.core_properties; cp.author = "ARC Platform0"; cp.last_modified_by = "ARC Platform0"; cp.title = "Concept writing worksheet"; cp.comments = ""
def para(t, size=10, bold=False, col=None, after=4):
    p = d.add_paragraph(); r = p.add_run(t); r.font.size = Pt(size); r.bold = bold
    if col: r.font.color.rgb = RGBColor(*col)
    p.paragraph_format.space_after = Pt(after); return p
para("CONCEPT WRITING WORKSHEET · ARC PLATFORM0", 8, True, (180, 83, 42))
para("Write your concept", 20, True)
para("The formula: " + FORMULA, 10, col=(110, 107, 102), after=10)
for h, t in PARTS[:3]:
    para(h, 12, True); para(t, 9, col=(110, 107, 102)); para("", 10, after=18)
para("My concept in one sentence", 12, True); para("", 10, after=18)
para("60 to 100 words", 12, True); para("", 10, after=40)
d.add_page_break()
para("PRECEDENT SHEET", 8, True, (180, 83, 42)); para("Take one lesson from a precedent", 20, True)
for h, n in PREC:
    para(h, 12, True); para("", 10, after=12 * n)
d.save(os.path.join(OUT, "Concept-and-Precedent-Worksheet-editable.docx"))
print("ok")
