"""Editable A4 CV in Word format (sample text only). Usage: python3 cv_docx.py OUT_DOCX"""
import sys
from docx import Document
from docx.shared import Pt, RGBColor, Mm
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
ACC = RGBColor(180, 83, 42); GREY = RGBColor(110, 107, 102)
d = Document(); s = d.sections[0]; s.page_width = Mm(210); s.page_height = Mm(297)
for m in ("left_margin", "right_margin", "top_margin", "bottom_margin"): setattr(s, m, Mm(15))
d.styles["Normal"].font.name = "Inter"; d.styles["Normal"].font.size = Pt(9)
cp = d.core_properties; cp.author = "ARC Platform0"; cp.last_modified_by = "ARC Platform0"; cp.title = "Architecture CV template"; cp.comments = ""
def run(p, t, size=9, bold=False, col=None, caps=False):
    r = p.add_run(t.upper() if caps else t); r.font.size = Pt(size); r.bold = bold
    if col: r.font.color.rgb = col
    return r
def para(cell, t, size=9, bold=False, col=None, after=3, caps=False):
    p = cell.add_paragraph() if cell.paragraphs[0].text or len(cell.paragraphs) > 1 else cell.paragraphs[0]
    run(p, t, size, bold, col, caps); p.paragraph_format.space_after = Pt(after); return p
def noborders(t):
    tbl = t._tbl; pr = tbl.tblPr; b = OxmlElement("w:tblBorders")
    for e in ("top", "left", "bottom", "right", "insideH", "insideV"):
        x = OxmlElement(f"w:{e}"); x.set(qn("w:val"), "nil"); b.append(x)
    pr.append(b)
t = d.add_table(rows=1, cols=2); noborders(t)
a, b = t.rows[0].cells; a.width = Mm(120); b.width = Mm(60)
para(a, "Architecture student · placement or first job", 7, True, ACC, caps=True)
para(a, "Your Name", 26, True, after=2)
para(a, "One line on what you do best and the work you want next.", 9)
para(b, "Contact", 7, True, ACC, caps=True)
for x in ("email@example.com", "+44 0000 000000", "yourwebsite.com/portfolio", "City, country"): para(b, x, 9, after=0)
d.add_paragraph().paragraph_format.space_after = Pt(2)
t = d.add_table(rows=1, cols=2); noborders(t)
a, b = t.rows[0].cells; a.width = Mm(60); b.width = Mm(120)
L = [("Profile", ["Three sentences: what you studied, what you are good at, and what kind of practice you want to join. Keep it specific."]),
     ("Software", ["Revit · Rhino · AutoCAD · SketchUp", "Photoshop · InDesign · Illustrator", "Enscape or Twinmotion · Excel"]),
     ("Making", ["Physical models · laser cutting · hand drawing · site survey"]),
     ("Languages", ["English (fluent) · add yours"])]
for h, items in L:
    para(a, h, 12, True, after=3)
    for x in items: para(a, x, 9, after=2)
    para(a, "", 4, after=4)
R = [("Education", [("2023 to 2026  BA (Hons) Architecture", "University name · expected grade", "Final project: one line on the brief and your answer."),
                    ("2021 to 2023  A levels or equivalent", "School name · subjects and grades", "")]),
     ("Experience", [("2025  Summer placement · Practice name", "City · 8 weeks", "What you did, in two lines: drawings, models, site visits, the stage the project was at."),
                     ("2024  Part-time job · Employer", "City · alongside study", "Skills that carry over: clients, teamwork, deadlines.")]),
     ("Awards and competitions", [("2025  Competition name, shortlisted", "", ""), ("2024  Studio prize, year 1", "", "")])]
for h, items in R:
    para(b, h, 12, True, after=3)
    for s1, s2, s3 in items:
        para(b, s1, 9.5, True, after=0)
        if s2: para(b, s2, 7.5, col=GREY, after=1)
        if s3: para(b, s3, 9, after=4)
    para(b, "", 4, after=4)
p = d.add_paragraph(); run(p, "Add three small project images here: Insert > Pictures, then set the width to 5.8 cm each.", 8, col=GREY)
p = d.add_paragraph(); run(p, "References on request", 7, col=GREY)
d.save(sys.argv[1]); print("ok")
