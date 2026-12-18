"""Build the how-to guide (A4 PDF), README and licence."""
import os
import sys

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                PageBreak, KeepTogether)

import render  # registers fonts

TESTED_NOTE = "We checked every PDF and SVG by rendering it, and the PowerPoint files in LibreOffice. If a file does not open as described, tell us and we will fix it."
from layouts import all_formats, COLOURS, KIT_NAME, KIT_VERSION, BRAND, SIGNUP_URL, SITE_URL

INK = colors.Color(*[c / 255 for c in COLOURS["ink"]])
GREY = colors.Color(*[c / 255 for c in COLOURS["grey"]])
ACC = colors.Color(*[c / 255 for c in COLOURS["accent"]])
PH = colors.Color(*[c / 255 for c in COLOURS["ph"]])

S = {
    "title": ParagraphStyle("t", fontName="Inter-Bold", fontSize=30, leading=32, textColor=INK, spaceAfter=6),
    "label": ParagraphStyle("l", fontName="Inter-Medium", fontSize=7.5, leading=10, textColor=ACC, spaceAfter=4),
    "h1": ParagraphStyle("h1", fontName="Inter-SemiBold", fontSize=15, leading=19, textColor=INK, spaceBefore=10, spaceAfter=6),
    "h2": ParagraphStyle("h2", fontName="Inter-SemiBold", fontSize=10.5, leading=14, textColor=INK, spaceBefore=6, spaceAfter=3),
    "body": ParagraphStyle("b", fontName="Inter-Regular", fontSize=9.5, leading=14, textColor=INK, spaceAfter=5),
    "small": ParagraphStyle("s", fontName="Inter-Regular", fontSize=7.5, leading=10.5, textColor=GREY, spaceAfter=3),
    "cell": ParagraphStyle("c", fontName="Inter-Regular", fontSize=8.5, leading=11.5, textColor=INK),
    "cellb": ParagraphStyle("cb", fontName="Inter-SemiBold", fontSize=8.5, leading=11.5, textColor=INK),
}


def P(t, s="body"):
    return Paragraph(t, S[s])


def bullets(items):
    return [Paragraph(f"•&nbsp;&nbsp;{t}", ParagraphStyle("bl", parent=S["body"], leftIndent=10,
                                                         firstLineIndent=-10, spaceAfter=3)) for t in items]


def table(rows, widths, header=True):
    data = [[Paragraph(str(c), S["cellb" if (header and i == 0) else "cell"]) for c in r]
            for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, hAlign="LEFT")
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("LINEBELOW", (0, 0), (-1, -1), 0.4, PH),
          ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
          ("LEFTPADDING", (0, 0), (-1, -1), 0)]
    if header:
        st.append(("LINEBELOW", (0, 0), (-1, 0), 0.8, INK))
    t.setStyle(TableStyle(st))
    return t


def footer(c, doc):
    c.saveState()
    c.setFont("Inter-Medium", 7)
    c.setFillColor(GREY)
    c.drawString(18 * mm, 10 * mm, f"{BRAND.upper()} · {KIT_NAME.upper()} · HOW-TO GUIDE · V{KIT_VERSION}")
    c.drawRightString(A4[0] - 18 * mm, 10 * mm, str(doc.page))
    c.restoreState()


def build_guide(path):
    fmts = all_formats()
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=18 * mm, bottomMargin=18 * mm,
                            title=f"{KIT_NAME} – how-to guide", author=BRAND,
                            creator=BRAND, subject="Free template guide")
    s = []
    s += [P(f"FREE TEMPLATES FOR ARCHITECTURE STUDENTS · BY {BRAND.upper()}", "label"),
          P(KIT_NAME, "title"),
          P("A1 presentation panels and an A3 portfolio, built on one grid and one type scale. "
            "Open them in InDesign, Affinity, Illustrator, Inkscape, Figma, PowerPoint, Google Slides, "
            "Keynote or Canva. Everything here is free to use for your own work."),
          Spacer(1, 4)]

    s.append(P("1  What is in the kit", "h1"))
    s.append(table([
        ["Folder", "What it holds"],
        ["A1-portrait", "3 panels: Hero, Drawings, Process. IDML, PDF, PPTX and one SVG per panel."],
        ["A1-landscape", "2 panels: Narrative, Technical. IDML, PDF, PPTX and SVGs."],
        ["A3-portfolio", "8 pages: cover, about and contents, project opener, drawings, process, "
                         "technical, other work, back cover. IDML, PDF, PPTX and SVGs."],
        ["layout-grids.pdf", "Every kit grid on its own (A1, A3 and the A4 CV), with every measurement written on."],
        ["fonts", "Inter (Regular, Medium, SemiBold, Bold) and its licence."],
        ["previews", "PNG previews of every page."],
    ], [38 * mm, 136 * mm]))

    s.append(P("2  Which file to open", "h1"))
    s.append(table([
        ["You use", "Open this", "Notes"],
        ["Adobe InDesign", ".idml", "Paragraph styles, colour swatches, master page with "
                                    "12 columns and row guides, and layers are all set up."],
        ["Affinity Publisher", ".idml", "Publisher imports IDML (File &gt; Open). It converts it to "
                                        "its own format.*"],
        ["Illustrator, Inkscape, Affinity Designer", ".svg or .pdf", "One SVG per page. Layers: "
                                        "Grid (hidden), Images, Graphics, Text."],
        ["Figma", ".svg", "Drag the SVG onto the canvas. Inter is built into Figma."],
        ["PowerPoint, Keynote, Google Slides", ".pptx", "Slides are set to the real paper size. "
                                        "In Google Slides, add Inter from Fonts &gt; More fonts."],
        ["Canva", ".pptx", "Import it on canva.com in a desktop browser (Canva calls this feature beta).** Check text and page size after import."],
        ["Printing a grid to sketch on", "layout-grids.pdf", "Print at 100% (no 'fit to page')."],
    ], [44 * mm, 28 * mm, 102 * mm]))
    s.append(P("* Source: Affinity help, “Importing InDesign documents”, "
               "affinity.help/publisher2/en-US.lproj/pages/GetStarted/importInDesign.html", "small"))
    s.append(P("** Source: Canva Help Center, “Import PowerPoint presentations” "
               "(canva.com/help/powerpoint-import).", "small"))
    s.append(P(TESTED_NOTE, "small"))

    s.append(P("3  Install the font first", "h1"))
    s += bullets([
        "Everything uses <b>Inter</b>, a free font under the SIL Open Font License 1.1. "
        "It is in the <i>fonts</i> folder.",
        "Windows: right-click the .ttf files &gt; Install. Mac: double-click each file &gt; Install Font.",
        "Restart your design app after installing, or it may swap the font.",
        "PowerPoint files use Inter Regular and Bold only, so they behave the same everywhere.",
    ])

    s.append(PageBreak())
    s.append(P("4  The grids", "h1"))
    s.append(P("Every layout sits on a column and row grid. Keep image edges and text on the "
               "grid lines and the panel will look ordered even when the content is busy."))
    rows = [["Format", "Size (mm)", "Margins", "Columns", "Rows"]]
    for fm in fmts:
        g = fm["grid"]
        rows.append([fm["title"], f"{fm['W']} × {fm['H']}", f"{g.t:g} mm",
                     f"{g.cols} × {g.cw:.2f} mm, gutter {g.g:g} mm",
                     f"{g.rows} × {g.rh:.2f} mm, gutter {g.rg:g} mm"])
    s.append(table(rows, [36 * mm, 24 * mm, 18 * mm, 48 * mm, 48 * mm]))
    s.append(P("A1 is 594 × 841 mm and A3 is 297 × 420 mm (ISO 216 A series).", "small"))

    s.append(P("5  The type scale", "h1"))
    s.append(P("Use the paragraph styles instead of picking sizes by eye. A1 sizes are set to be "
               "read from about a metre or two away at a review; A3 sizes are for reading in the hand "
               "or on screen. These are our recommendations, not a rule from any standard."))
    a1 = fmts[0]["styles"]
    a3 = fmts[2]["styles"]
    rows = [["Style", "Use it for", "A1 (pt)", "A3 (pt)", "Weight"]]
    uses = {"Title": "Project title", "Number": "Project number on openers",
            "Heading": "Panel or page heading", "Subheading": "Short headings in text",
            "Body": "Paragraphs", "Caption": "Drawing names and scales",
            "Label": "Small caps labels, accent colour", "Placeholder": "Labels inside empty image boxes",
            "Footer": "Name and page number"}
    for k in a1:
        rows.append([k, uses[k], f"{a1[k]['size']:g} / {a1[k]['leading']:g}",
                     f"{a3[k]['size']:g} / {a3[k]['leading']:g}", a1[k]["weight"]])
    s.append(table(rows, [26 * mm, 62 * mm, 26 * mm, 26 * mm, 34 * mm]))
    s.append(P("Size / leading. Colours: ink #1B1B1B, grey #6E6B66, accent #B4532A, "
               "placeholder #E7E4DE. Change the accent swatch once in InDesign and every label follows.",
               "small"))

    s.append(P("6  Placing your work in InDesign", "h1"))
    s += bullets([
        "Open the .idml. InDesign opens it as a new, untitled document: save it as .indd.",
        "Click an empty grey frame, then <b>File &gt; Place</b> (Ctrl+D or Cmd+D) and pick your image.",
        "<b>Object &gt; Fitting &gt; Fill Frame Proportionally</b> fills the box without distorting it.",
        "Grey labels such as 'SITE PLAN' sit on the layer <i>Placeholder labels (do not print)</i>. "
        "Hide or delete that layer when you are done.",
        "Edit text in place. To change every caption at once, edit the <i>Caption</i> paragraph style.",
        "Need another panel? Duplicate a page in the Pages panel and swap the content.",
    ])

    s.append(P("7  Exporting and printing", "h1"))
    s += bullets([
        "Export a PDF for printing: <b>File &gt; Export &gt; Adobe PDF (Print)</b>, preset "
        "<i>High Quality Print</i>, or whatever preset your print shop asks for.",
        "No bleed is needed: nothing in the templates runs to the paper edge. If you make an image "
        "run to the edge, add 3 mm bleed and ask your print shop for crop marks.",
        "Image size rule of thumb: about 150 ppi at final size for A1 plots, 300 ppi for A3 prints. "
        "So a full-width A1 image wants about 3500 px across; a full-width A3 image about 5000 px.",
        "Export drawings from your CAD or BIM software as vector PDF where you can. They stay sharp "
        "at any size.",
        "Check spelling, scales and north points on every drawing before you print.",
    ])

    s.append(P("8  Ten layout habits that help at review", "h1"))
    s += bullets([
        "One hero image per panel. Make it the biggest thing on the page.",
        "Read order: top left to bottom right. Put the story in that order.",
        "Every drawing gets a name, a scale and, for plans, a north point.",
        "Use the same scale for drawings you want people to compare.",
        "Line weights: thicker for cut lines, thinner for things beyond.",
        "Write less. A sentence that says the idea beats a paragraph that describes the drawing.",
        "Leave empty space. Not every grid cell needs something in it.",
        "One accent colour, used for labels and key moments only.",
        "Print a test at A3 before you plot A1. Small text that is fine on screen often is not on paper.",
        "Keep a consistent footer: your name, project and page or panel number.",
    ])

    s.append(P("9  Licence", "h1"))
    s.append(P("<b>Templates:</b> free to use and change for your own coursework, portfolios, "
               "competitions, job applications and paid work. No credit needed. Please do not sell "
               "or re-upload the template files themselves, changed or not: share the link to the kit "
               "instead. Full text in LICENCE.txt."))
    s.append(P("<b>Font:</b> Inter, © The Inter Project Authors, SIL Open Font License 1.1 "
               "(github.com/rsms/inter). The font licence is in fonts/LICENSE.txt and applies to the "
               "font files."))
    s.append(P("<b>Images:</b> the kit contains no photos or drawings, only empty frames, so there is "
               "nothing to clear. Make sure you have the right to use any image you place."))

    s.append(P("10  What is next", "h1"))
    s.append(P("The ARC Platform0 library also has a free Drawing Symbols Kit (north arrows, true-size "
               "scale bars, section and level markers, title block) and a CV and Portfolio Sample Kit "
               "that match this system. New kits are added there first, and the free kits stay free. "
               f"Bookmark the library: <a href='{SITE_URL}' color='#B4532A'>{SITE_URL}</a>"))
    doc.build(s, onFirstPage=footer, onLaterPages=footer)


README = f"""{BRAND} · {KIT_NAME} v{KIT_VERSION}
Free A1 presentation panel and A3 portfolio templates for architecture students.

QUICK START
1. Install the Inter font from the fonts folder (Windows: right-click > Install. Mac: double-click > Install Font).
2. Pick your software:
   - InDesign or Affinity Publisher: open the .idml file
   - Illustrator, Inkscape, Affinity Designer, Figma: open the .svg files (or the .pdf)
   - PowerPoint, Keynote, Google Slides, Canva: open the .pptx file
3. Replace the grey boxes with your images, and the text with yours.
4. Read HOW-TO-GUIDE.pdf for the grid, the type scale, printing and layout tips.

FOLDERS
A1-portrait    3 panels (Hero, Drawings, Process)
A1-landscape   2 panels (Narrative, Technical)
A3-portfolio   8 pages (cover to back cover)
layout-grids.pdf   every kit grid with measurements
fonts          Inter + SIL Open Font License
previews       PNG previews

Licence: see LICENCE.txt. Free for your own work; please don't resell or re-upload the templates.

MORE FREE KITS
Bookmark the ARC Platform0 library. New kits are added there first:
{SITE_URL}
"""

LICENCE = f"""{BRAND} {KIT_NAME} v{KIT_VERSION} - template licence

YOU MAY
- Use, edit and adapt these templates for your own coursework, portfolios,
  competition entries, job applications and paid client work.
- Print, publish and share the work you make with them.
No credit is needed, though it is always appreciated.

YOU MAY NOT
- Sell, re-upload or share the template files themselves, original or changed,
  as templates or as part of another template pack or product.
  Share the link to the kit instead.

FONT
The kit includes Inter, copyright (c) 2016 The Inter Project Authors
(https://github.com/rsms/inter), licensed under the SIL Open Font License,
Version 1.1. The full font licence is in fonts/LICENSE.txt. That licence,
not this one, applies to the font files.

NO WARRANTY
The templates are provided as they are, without warranty of any kind.
"""

if __name__ == "__main__":
    out = sys.argv[1]
    build_guide(os.path.join(out, "HOW-TO-GUIDE.pdf"))
    open(os.path.join(out, "README.txt"), "w", newline="\r\n").write(README)
    open(os.path.join(out, "LICENCE.txt"), "w", newline="\r\n").write(LICENCE)
    print("guide ok")
