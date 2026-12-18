"""Crit and Submission Checklist kit: A4 PDF (print) + DOCX (editable). Usage: python3 checklist.py FONTS OUT"""
import sys, os
FONTS, OUT = sys.argv[1:3]
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
for w in ("Regular", "Medium", "SemiBold", "Bold"):
    pdfmetrics.registerFont(TTFont(f"Inter-{w}", os.path.join(FONTS, f"Inter-{w}.ttf")))
INK=(27/255,27/255,27/255); GREY=(110/255,107/255,102/255); ACC=(180/255,83/255,42/255); PH=(231/255,228/255,222/255)
W,H=210,297
SECTIONS=[
 ("1  Every drawing",[
   "Title, scale and north point on every plan and site plan",
   "Scale bar on every drawing (stays true if the board is printed smaller)",
   "Section lines on the plan match the section titles (A–A, B–B)",
   "Entrance shown and easy to find on the main plan",
   "People in sections and views, so size reads at a glance",
   "Line weights: cut lines heavy, things beyond light",
 ]),
 ("2  The whole sheet",[
   "Project title and one-sentence idea readable from 2 metres",
   "Reading order is clear: big image, then plans, then detail",
   "Every image answers a question in the brief, or it comes off",
   "Captions say what to look at, not just what it is",
   "Margins and gaps are the same everywhere (use the grid)",
   "Spelling checked, and the same names used for the same spaces",
 ]),
 ("3  Print and export",[
   "Exported as PDF at the real sheet size (A1 = 594 × 841 mm)",
   "Images at least 150 ppi at print size, 300 ppi for small detail",
   "Fonts embedded, or text converted to outlines",
   "No text smaller than 10 pt on A1 (7 pt on A3)",
   "Test print one corner at 100% and check it with the test strip",
   "Printer booked, and money on your print account the day before",
 ]),
 ("4  Upload and hand-in",[
   "File named the way your brief asks, e.g. Surname_Module_Board1.pdf",
   "File size under the upload limit (check the brief)",
   "Opened the uploaded file again to make sure it is the right one",
   "Copy saved somewhere that is not your laptop",
   "Hand-in time written down, with your time zone",
 ]),
]
def txt(c,s,x,y,size,w="Regular",col=INK):
    c.setFillColorRGB(*col); c.setFont(f"Inter-{w}",size); c.drawString(x*mm,(H-y)*mm,s)
def page_foot(c,n):
    txt(c,"ARC PLATFORM0 · CRIT AND SUBMISSION CHECKLIST · v1.0",15,288,6.5,"Medium",GREY)
    s=f"arcplatform0.com · page {n} of 2"; c.setFont("Inter-Medium",6.5); c.drawRightString(195*mm,(H-288)*mm,s)
c=canvas.Canvas(os.path.join(OUT,"Crit-and-Submission-Checklist.pdf"),pagesize=(W*mm,H*mm))
c.setTitle("Crit and Submission Checklist · ARC Platform0"); c.setAuthor("ARC Platform0"); c.setCreator("ARC Platform0")
txt(c,"FREE · FOR A CRIT, JURY OR FINAL SUBMISSION",15,20,7.5,"SemiBold",ACC)
txt(c,"Before you print, pin up or upload",15,32,20,"Bold")
txt(c,"Tick as you go. Anything you can't tick: fix it, or decide out loud why it's fine.",15,40,9,"Regular",GREY)
y=52
for head,items in SECTIONS:
    txt(c,head,15,y,11.5,"SemiBold"); y+=6.5
    for it in items:
        c.setStrokeColorRGB(*INK); c.setLineWidth(0.7); c.rect(16*mm,(H-y-3.0)*mm,3.4*mm,3.4*mm)
        txt(c,it,23,y+2.2,9.5); y+=7.4
    y+=6
page_foot(c,1); c.showPage()
# page 2: speaking prompt + print test strip
txt(c,"YOUR TWO-MINUTE STORY",15,20,7.5,"SemiBold",ACC)
txt(c,"What to say when the review starts",15,32,20,"Bold")
txt(c,"Fill this in the night before. Say it out loud once, standing up, with a timer.",15,40,9,"Regular",GREY)
P=[("1  The brief, in my words","This project is a ... for ... on a site that ...",2),
   ("2  What I noticed on site","When I visited, I found that ... (point to the site plan or photo)",2),
   ("3  The one big decision","Because of that, I decided to ... (point to the main plan or view)",2),
   ("4  How you can see it","Look at ... in the section: it shows ...",2),
   ("5  What I'd like help with","I'm least sure about ... What would you change?",2)]
y=52
for h,hint,n in P:
    txt(c,h,15,y,11,"SemiBold"); txt(c,hint,15,y+5.5,8.5,"Regular",GREY)
    c.setStrokeColorRGB(*PH); c.setLineWidth(0.6)
    for i in range(n): c.line(15*mm,(H-y-13-i*8)*mm,195*mm,(H-y-13-i*8)*mm)
    y+=13+n*8+3
txt(c,"Tips: point at the drawing while you talk. Stop after the last line and let them ask.",15,y+1,8.5,"Regular",GREY)
y+=12
txt(c,"PRINT TEST STRIP",15,y,7.5,"SemiBold",ACC)
txt(c,"Print this page at 100% (Actual size), then check:",15,y+6,9,"Regular")
y+=12
# 100 mm bar
c.setFillColorRGB(*INK)
for i in range(10):
    if i%2==0: c.rect((15+i*10)*mm,(H-y-3)*mm,10*mm,3*mm,stroke=0,fill=1)
c.setStrokeColorRGB(*INK); c.setLineWidth(0.5); c.rect(15*mm,(H-y-3)*mm,100*mm,3*mm)
txt(c,"This bar should measure exactly 100 mm. If not, your print is scaled.",15,y+8,8.5)
# grey ramp
for i,g in enumerate([0.95,0.85,0.7,0.55,0.4,0.25,0.1]):
    c.setFillColorRGB(g,g,g); c.rect((125+i*10)*mm,(H-y-8)*mm,10*mm,8*mm,stroke=0,fill=1)
txt(c,"All 7 greys should look different.",125,y+13,8.5)
txt(c,"Read each line from arm's length:",15,y+20,8.5,"Regular",GREY)
y+=28
for s,sz in ((14,"14 pt: captions on A1"),(10,"10 pt: smallest on A1"),(7,"7 pt: smallest on A3")):
    txt(c,sz,15,y,s); y+=s*0.45+3
c.setLineWidth(0.25); c.setStrokeColorRGB(*INK)
for i,lw in enumerate([0.13,0.18,0.25,0.35,0.5,0.7]):
    c.setLineWidth(lw*mm); c.line((125+i*11)*mm,(H-254)*mm,(125+i*11)*mm,(H-266)*mm)
txt(c,"Pen weights 0.13–0.7 mm: the thinnest must still show.",125,272,7.5,"Regular",GREY)
page_foot(c,2); c.save()

# DOCX editable copy
from docx import Document
from docx.shared import Pt, RGBColor, Mm
d=Document(); sec=d.sections[0]; sec.page_width=Mm(210); sec.page_height=Mm(297)
for m in ("left_margin","right_margin"): setattr(sec,m,Mm(15))
sec.top_margin=Mm(14); sec.bottom_margin=Mm(14)
st=d.styles["Normal"]; st.font.name="Inter"; st.font.size=Pt(10)
d.core_properties.author="ARC Platform0"; d.core_properties.title="Crit and Submission Checklist"; d.core_properties.last_modified_by="ARC Platform0"; d.core_properties.comments=""
def para(t,size=10,bold=False,col=None):
    p=d.add_paragraph(); r=p.add_run(t); r.font.size=Pt(size); r.bold=bold
    if col: r.font.color.rgb=RGBColor(*col)
    p.paragraph_format.space_after=Pt(3); return p
para("FREE · FOR A CRIT, JURY OR FINAL SUBMISSION",8,True,(180,83,42))
para("Before you print, pin up or upload",20,True)
para("Tick as you go. Edit this list to match your own brief.",9,col=(110,107,102))
for h,items in SECTIONS:
    para(h,12,True)
    for it in items: para("☐  "+it,10)
d.add_page_break()
para("YOUR TWO-MINUTE STORY",8,True,(180,83,42)); para("What to say when the review starts",20,True)
for h,hint,n in P:
    para(h,12,True); para(hint,9,col=(110,107,102)); para("\n",10)
para("Print test strip: use the PDF version, printed at 100%.",9,col=(110,107,102))
d.save(os.path.join(OUT,"Crit-and-Submission-Checklist-editable.docx"))
open(os.path.join(OUT,"README.txt"),"w").write("""CRIT AND SUBMISSION CHECKLIST · ARC Platform0 · v1.0

Crit-and-Submission-Checklist.pdf
  Print it (A4, Actual size / 100%). Page 1 is the checklist. Page 2 is a
  two-minute speaking prompt and a print test strip.
  Opens in any PDF viewer. View and print only.

Crit-and-Submission-Checklist-editable.docx
  Editable copy. Opens in Word, Google Docs, Pages or LibreOffice.
  Add the checks your own brief asks for.

Free for your own work. Please share arcplatform0.com rather than the file.
""")
print("ok")
