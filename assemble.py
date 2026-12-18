"""Assemble the three new kits into folders + ZIPs. Usage: python3 assemble.py SRC W OUT"""
import os, sys, shutil, subprocess
SRC, W, OUT = sys.argv[1:4]
sys.path.insert(0, SRC)
import guide
from layouts import BRAND
P = "ARC-Platform0-"
FOOT = "\nLicence: see LICENCE.txt. Free for your own work; please don't resell or re-upload the files.\n\nMORE FREE KITS\nNew kits are added to the library first: https://arcplatform0.com/library/\n"
def licence(title, ver):
    return guide.LICENCE.replace(guide.LICENCE.splitlines()[0], f"{BRAND} {title} v{ver} - licence")
def fonts(d):
    os.makedirs(os.path.join(d, "fonts"), exist_ok=True)
    for f in os.listdir(os.path.join(SRC, "fonts")):
        shutil.copy(os.path.join(SRC, "fonts", f), os.path.join(d, "fonts"))
def previews(d, pdfs):
    os.makedirs(os.path.join(d, "previews"), exist_ok=True)
    for name, pdf in pdfs:
        subprocess.run(["pdftoppm", "-r", "18", "-png", pdf, os.path.join(d, "previews", name)], check=True)
def finish(d, title, ver, readme):
    open(os.path.join(d, "README.txt"), "w", newline="\r\n").write(f"{BRAND} · {title} v{ver}\nFree templates for architecture students.\n\n" + readme + FOOT)
    open(os.path.join(d, "LICENCE.txt"), "w", newline="\r\n").write(licence(title, ver))
    z = d + f"-v{ver}.zip"
    if os.path.exists(z): os.remove(z)
    subprocess.run(["zip", "-qrX", os.path.basename(z), os.path.basename(d)], cwd=os.path.dirname(d), check=True)
    print(os.path.basename(z), os.path.getsize(z))
def fmtdir(fid, dst):
    shutil.copytree(os.path.join(W, "b1", fid), os.path.join(dst, fid))

# 1 Site Analysis and Concept Kit
d = os.path.join(OUT, P + "Site-Analysis-and-Concept-Kit"); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
os.makedirs(os.path.join(d, "1-worked-example"))
shutil.copy(os.path.join(W, "out", "worked.pdf"), os.path.join(d, "1-worked-example", "Worked-example-The-Shaded-Yard.pdf"))
shutil.copy(os.path.join(W, "out", "A1-example-board-The-Shaded-Yard.pdf"), os.path.join(d, "1-worked-example", "Finished-A1-board-The-Shaded-Yard.pdf"))
os.makedirs(os.path.join(d, "2-site-analysis-sheets")); fmtdir("A3-site-analysis", os.path.join(d, "2-site-analysis-sheets"))
shutil.copytree(os.path.join(W, "b2", "guide"), os.path.join(d, "3-concept-writing"))
shutil.copytree(os.path.join(W, "b2", "sym"), os.path.join(d, "4-diagram-symbols"))
fonts(d); previews(d, [("site-analysis-sheets", os.path.join(d, "2-site-analysis-sheets/A3-site-analysis/A3-site-analysis-template.pdf")),
                       ("worked-example", os.path.join(d, "1-worked-example/Worked-example-The-Shaded-Yard.pdf"))])
finish(d, "Site Analysis and Concept Kit", "1.0", """How to turn what you see on site into a design decision you can explain.

START HERE
1-worked-example   A 4-page example (fictional project, made by us): observe, draw,
                   test, decide. Then the finished A1 board it leads to.
                   Read it before you start yours. PDF: view and print.

THEN USE
2-site-analysis-sheets   5 A3 sheets: site at a glance, sun and shadow, movement
                         and access, edges views and noise, observation to decision.
                         Every sheet has a "So what?" box.
   - InDesign or Affinity Publisher: open the .idml (edit)
   - Illustrator, Inkscape, Affinity Designer, Figma: open the .svg files (edit)
   - PowerPoint, Keynote, Google Slides, Canva: open the .pptx (edit)
   - Any PDF viewer: the .pdf (view and print only)
3-concept-writing        Concept writing guide (PDF) and an editable worksheet with a
                         precedent sheet (DOCX: Word, Google Docs, Pages, LibreOffice).
4-diagram-symbols        15 symbols: sun, sun path, wind, movement, views, noise, shade,
                         trees, people, labels. SVG (vector, true size), PNG (600 dpi,
                         transparent) and PDF. diagram-symbols-sheet.pdf shows them all.

Install the Inter font from the fonts folder first, or text will look wrong.
Sun angles in the example are calculated for a fictional site at 53.5 degrees N.
Use a sun-path tool or your modelling software's sun settings for your own site.
""")

# 2 CV and Portfolio Sample Kit
d = os.path.join(OUT, P + "CV-Kit"); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
fmtdir("A4-cv", d)
shutil.copy(os.path.join(W, "out", "CV-template-editable.docx"), os.path.join(d, "A4-cv", "A4-cv-template.docx"))
fonts(d); previews(d, [("A4-cv", os.path.join(d, "A4-cv/A4-cv-template.pdf"))])
finish(d, "CV and Portfolio Sample Kit", "1.0", """A one-page A4 architecture CV and a one-page A4 portfolio sample, the two
files most practices ask for with a placement, internship or first-job application.

QUICK START
1. Install the Inter font from the fonts folder.
2. Pick your software:
   - InDesign or Affinity Publisher: open the .idml (edit)
   - Illustrator, Figma, Inkscape: open the .svg files (edit)
   - PowerPoint, Keynote, Google Slides, Canva: open the .pptx (edit)
   - Word, Google Docs, Pages: open the .docx (edit, CV page only)
   - Any PDF viewer: the .pdf (view and print only)
3. Replace every line of sample text. Keep the CV to one page.
4. Export to PDF and keep each file under 5 MB unless the practice asks otherwise.

TIPS
- Put your strongest image first on the portfolio sample.
- Name the files YourName-CV.pdf and YourName-Portfolio-Sample.pdf.
- Check what each practice asks for: some want a CV and sample in one PDF.

FOLDERS
A4-cv      page 1 CV, page 2 portfolio sample, 210 x 297 mm
fonts      Inter + SIL Open Font License
previews   PNG previews
""")

# 3 A2 and A0 Panel Kit
d = os.path.join(OUT, P + "A2-and-A0-Panel-Kit"); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
for f in ("A2-portrait", "A2-landscape", "A0-portrait", "A0-landscape"): fmtdir(f, d)
shutil.copy(os.path.join(W, "b1", "layout-grids-a2a0.pdf"), os.path.join(d, "layout-grids.pdf"))
fonts(d); previews(d, [(f, os.path.join(d, f, f + "-template.pdf")) for f in ("A2-portrait", "A2-landscape", "A0-portrait", "A0-landscape")])
finish(d, "A2 and A0 Panel Kit", "1.0", """The A1 Panel Kit layouts, resized for A2 pin-ups and A0 final boards.
Grid, margins and type are scaled for each sheet, so text stays readable.

FOLDERS
A2-portrait    3 panels, 420 x 594 mm      A2-landscape   2 panels, 594 x 420 mm
A0-portrait    3 panels, 841 x 1189 mm     A0-landscape   2 panels, 1189 x 841 mm
layout-grids.pdf   all four grids with measurements

WHICH FILE
- InDesign or Affinity Publisher: the .idml (edit)
- Illustrator, Inkscape, Affinity Designer, Figma: the .svg files (edit)
- PowerPoint, Keynote, Google Slides, Canva: the .pptx (edit)
- Any PDF viewer: the .pdf (view and print only)
Install the Inter font from the fonts folder first.

SCALE: READ THIS BEFORE YOU PRINT
The panels are scaled, but your drawings must not be. A 1:100 plan stays 1:100
on any sheet size. If you shrink or enlarge a drawing to fit, change its scale
label, or better, use a scale bar so it stays true.

PRINT TIPS
- A2: images at 150 ppi need about 2500 px across the sheet. A0: about 5000 px.
- Big files: export as PDF with images downsampled to 200 ppi. Check the upload limit.
- Print a test strip first. The Crit and Submission Checklist kit has one.
""")
