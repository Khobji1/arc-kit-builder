"""Assemble the separate kit folders and ZIPs from a build folder.
Usage: python3 kits.py BUILD_DIR SYMBOLS_DIR FONTS_DIR OUT_DIR
"""
import os, sys, shutil, subprocess, zipfile
from layouts import BRAND, KIT_VERSION, SITE_URL
import guide

B, SYM, FONTS, OUT = sys.argv[1:5]
P = "ARC-Platform0-"

FOOT = f"""
Licence: see LICENCE.txt. Free for your own work; please don't resell or re-upload the files.

MORE FREE KITS
Bookmark the ARC Platform0 library. New kits are added there first:
{SITE_URL}
"""

KITS = {
  "A1-Panel-Kit": dict(
    title="A1 Panel Kit",
    parts=["A1-portrait", "A1-landscape", "layout-grids.pdf", "HOW-TO-GUIDE.pdf"],
    previews=["A1-portrait", "A1-landscape"],
    readme="""5 ready-made A1 presentation panels for crits and final reviews:
3 portrait (Hero, Drawings, Process) and 2 landscape (Narrative, Technical).

QUICK START
1. Install the Inter font from the fonts folder (Windows: right-click > Install. Mac: double-click > Install Font).
2. Pick your software:
   - InDesign or Affinity Publisher: open the .idml file
   - Illustrator, Inkscape, Affinity Designer, Figma: open the .svg files (or the .pdf)
   - PowerPoint, Keynote, Google Slides, Canva: open the .pptx file
3. Replace the grey boxes with your images, and the text with yours.
4. HOW-TO-GUIDE.pdf explains the grid, the type scale and printing. It also covers
   the A3 Portfolio Kit, which uses the same system.

FOLDERS
A1-portrait        3 panels, 594 x 841 mm
A1-landscape       2 panels, 841 x 594 mm
layout-grids.pdf   every kit grid with measurements
fonts              Inter + SIL Open Font License
previews           PNG previews
"""),
  "A3-Portfolio-Kit": dict(
    title="A3 Portfolio Kit",
    parts=["A3-portfolio", "layout-grids.pdf", "HOW-TO-GUIDE.pdf"],
    previews=["A3-portfolio"],
    readme="""An 8-page A3 landscape portfolio, cover to back cover: about and contents,
project opener, drawings, process, technical, other work.

QUICK START
1. Install the Inter font from the fonts folder (Windows: right-click > Install. Mac: double-click > Install Font).
2. Pick your software:
   - InDesign or Affinity Publisher: open the .idml file
   - Illustrator, Inkscape, Affinity Designer, Figma: open the .svg files (or the .pdf)
   - PowerPoint, Keynote, Google Slides, Canva: open the .pptx file
3. Duplicate the project pages for each project. Replace the grey boxes and the text.
4. HOW-TO-GUIDE.pdf explains the grid, the type scale, exporting and file size.

FOLDERS
A3-portfolio       8 pages, 420 x 297 mm
layout-grids.pdf   every kit grid with measurements
fonts              Inter + SIL Open Font License
previews           PNG previews
"""),
  "CV-Kit": dict(
    title="CV and Portfolio Sample Kit",
    parts=["A4-cv"],
    previews=["A4-cv"],
    readme="""A one-page A4 architecture CV and a one-page A4 portfolio sample, the two
files most practices ask for with a placement, internship or first-job application.

QUICK START
1. Install the Inter font from the fonts folder.
2. Open the .idml (InDesign, Affinity), .pptx (PowerPoint, Google Slides, Canva)
   or .svg (Illustrator, Figma, Inkscape) file.
3. Replace every line of sample text. Keep the CV to one page.
4. Export to PDF and keep each file under 5 MB unless the practice asks otherwise.

TIPS
- Put your strongest image first on the portfolio sample.
- Name the files YourName-CV.pdf and YourName-Portfolio-Sample.pdf.
- The grid is 12 columns, 15 mm margins, 4 mm gutters (see the .idml master page).

FOLDERS
A4-cv      page 1 CV, page 2 portfolio sample, 210 x 297 mm
fonts      Inter + SIL Open Font License
previews   PNG previews
"""),
  "Drawing-Symbols-Kit": dict(
    title="Drawing Symbols Kit",
    parts=[],
    previews=[],
    readme="""16 drawing symbols for plans, sections and panels: 4 north arrows,
true-size scale bars (1:50, 1:100, 1:200, 1:500, 1:1250), section marker,
level marker, grid bubbles, detail callout, drawing title, entrance arrow
and a title block.

HOW TO USE
- Illustrator, InDesign, Affinity, Figma, Inkscape: place the .svg files.
  They are vector and true size (1 unit = 1 mm). Text stays editable.
- PowerPoint, Google Slides, Canva: insert the .png files (600 dpi, transparent).
- drawing-symbols-sheet.pdf shows everything at true size on one A3 sheet.

SCALE BARS
A scale bar is only correct when the drawing is printed at the scale shown,
on the sheet size it was made for. Scale the drawing and its scale bar
together; never stretch a scale bar on its own. If you place the SVG at 100%,
the bar is true size on paper.

FOLDERS
svg     one file per symbol, true size
png     one file per symbol, 600 dpi, transparent
fonts   Inter + SIL Open Font License
"""),
}


def licence(title):
    return guide.LICENCE.replace(guide.LICENCE.splitlines()[0],
                                 f"{BRAND} {title} v{KIT_VERSION} - licence")


def make(slug, k):
    name = P + slug
    d = os.path.join(OUT, name)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(os.path.join(d, "fonts"))
    for p in k["parts"]:
        src = os.path.join(B, p)
        (shutil.copytree if os.path.isdir(src) else shutil.copy)(src, os.path.join(d, p))
    if slug == "Drawing-Symbols-Kit":
        for p in ("svg", "png"):
            shutil.copytree(os.path.join(SYM, p), os.path.join(d, p))
        for p in ("drawing-symbols-sheet.pdf", "drawing-symbols-sheet.svg"):
            shutil.copy(os.path.join(SYM, p), d)
    for f in os.listdir(FONTS):
        if f.endswith(".ttf") or f == "LICENSE.txt":
            shutil.copy(os.path.join(FONTS, f), os.path.join(d, "fonts"))
    if k["previews"]:
        os.makedirs(os.path.join(d, "previews"))
        for f in k["previews"]:
            subprocess.run(["pdftoppm", "-r", "18", "-png", os.path.join(d, f, f + "-template.pdf"),
                            os.path.join(d, "previews", f)], check=True)
    head = f"{BRAND} · {k['title']} v{KIT_VERSION}\nFree templates for architecture students.\n\n"
    open(os.path.join(d, "README.txt"), "w", newline="\r\n").write(head + k["readme"] + FOOT)
    open(os.path.join(d, "LICENCE.txt"), "w", newline="\r\n").write(licence(k["title"]))
    z = os.path.join(OUT, f"{name}-v{KIT_VERSION}.zip")
    if os.path.exists(z):
        os.remove(z)
    subprocess.run(["zip", "-qrX", os.path.basename(z), name], cwd=OUT, check=True)
    print(os.path.basename(z), os.path.getsize(z))


if __name__ == "__main__":
    for slug, k in KITS.items():
        make(slug, k)
