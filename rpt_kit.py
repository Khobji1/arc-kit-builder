"""Revit Presentation Template Kit: .pat fill patterns, pattern previews, before/after plan, settings workbook and guide.
Usage: python3 rpt_kit.py FONTS OUTDIR"""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__)); from guidelib import Guide
FONTS, OUT = sys.argv[1:3]
os.makedirs(os.path.join(OUT, "fill-patterns", "previews"), exist_ok=True)
F = lambda s, w="Medium": ImageFont.truetype(os.path.join(FONTS, f"Inter-{w}.ttf"), s)
# ---------- fill patterns (mm). Drafting = paper size, Model = real size ----------
DRAFT = [
 ("ARC_Ground_Diagonal", "ground under sections, 45 degree lines", ["45, 0,0, 0,1.5"]),
 ("ARC_Masonry_Cut", "cut masonry, close diagonal lines", ["45, 0,0, 0,0.8"]),
 ("ARC_Insulation_Cross", "insulation or soft fill, cross hatch", ["45, 0,0, 0,1.2", "135, 0,0, 0,1.2"]),
 ("ARC_Concrete_Dots", "cut concrete, scattered dots", ["0, 0,0, 0.6,1.2, 0,-1.2", "30, 0.3,0.2, 0.9,1.7, 0,-1.7"]),
 ("ARC_Grass_Dash", "site planting or lawn, short dashes", ["90, 0,0, 0.9,1.2, 0.4,-2.2"]),
]
MODEL = [
 ("ARC_Tile_300", "300 x 300 mm floor tile grid", ["0, 0,0, 0,300", "90, 0,0, 0,300"]),
 ("ARC_Cladding_150", "150 mm vertical board cladding", ["90, 0,0, 0,150"]),
 ("ARC_Brick_Running", "brick running bond, 225 x 75 mm module", ["0, 0,0, 0,75", "90, 0,0, 75,112.5, 75,-75"]),
]
def write_pat(name, items, typ):
    with open(os.path.join(OUT, "fill-patterns", name), "w", newline="\r\n") as f:
        f.write(";ARC Platform0 fill patterns. Free for your own work.\n;%UNITS=MM\n")
        for n, desc, lines in items:
            f.write(f"*{n}, {desc}\n;%TYPE={typ}\n" + "\n".join(lines) + "\n")
write_pat("ARC-Platform0-drafting.pat", DRAFT, "DRAFTING"); write_pat("ARC-Platform0-model.pat", MODEL, "MODEL")
def parse_pat(path):
    pats, cur = {}, None
    for l in open(path):
        l = l.strip()
        if not l or l.startswith(";"): continue
        if l.startswith("*"): cur = l[1:].split(",")[0].strip(); pats[cur] = []; continue
        v = [float(x) for x in l.split(",")]; assert len(v) >= 5, l
        pats[cur].append(v)
    return pats
def render(fams, size_mm, px=600):
    """Draw a parsed pattern into a size_mm square; independent check of the file format."""
    k = px / size_mm; im = Image.new("L", (px, px), 255); d = ImageDraw.Draw(im)
    for a, ox, oy, sx, sy, *dash in fams:
        t = math.radians(a); u = (math.cos(t), math.sin(t)); n = (-u[1], u[0])
        R = size_mm * 1.5; N = int(R / max(sy, 1e-6)) + 2
        for i in range(-N, N + 1):
            bx = ox + i * (sx * u[0] + sy * n[0]); by = oy + i * (sx * u[1] + sy * n[1])
            if not dash:
                p0 = (bx - R * u[0], by - R * u[1]); p1 = (bx + R * u[0], by + R * u[1])
                d.line([(p0[0] * k, px - p0[1] * k), (p1[0] * k, px - p1[1] * k)], fill=0, width=2); continue
            per = sum(abs(x) for x in dash); s = -math.ceil(R / per) * per
            while s < R:
                for dd in dash:
                    L = abs(dd)
                    if dd >= 0:
                        p0 = (bx + s * u[0], by + s * u[1]); p1 = (bx + (s + max(L, 0.001)) * u[0], by + (s + max(L, 0.001)) * u[1])
                        if L == 0: d.ellipse((p0[0] * k - 2, px - p0[1] * k - 2, p0[0] * k + 2, px - p0[1] * k + 2), fill=0)
                        else: d.line([(p0[0] * k, px - p0[1] * k), (p1[0] * k, px - p1[1] * k)], fill=0, width=2)
                    s += L
    return im
prev = []
for fn, items, size in (("ARC-Platform0-drafting.pat", DRAFT, 12), ("ARC-Platform0-model.pat", MODEL, 1200)):
    pats = parse_pat(os.path.join(OUT, "fill-patterns", fn)); assert list(pats) == [i[0] for i in items]
    for name, fams in pats.items():
        im = render(fams, size, 300); im.save(os.path.join(OUT, "fill-patterns", "previews", name + ".png")); prev.append((name, im, fn))
# contact sheet for the guide
cs = Image.new("RGB", (4 * 330, 2 * 380), "white"); dcs = ImageDraw.Draw(cs)
for i, (name, im, fn) in enumerate(prev):
    x, y = (i % 4) * 330 + 15, (i // 4) * 380 + 10
    cs.paste(im.convert("RGB"), (x, y)); dcs.rectangle((x, y, x + 299, y + 299), outline=(180, 176, 168), width=2)
    dcs.text((x, y + 310), name, font=F(20, "SemiBold"), fill=(27, 27, 27))
    dcs.text((x, y + 338), "drafting" if "drafting" in fn else "model", font=F(18, "Regular"), fill=(110, 107, 102))
cs.save("/tmp/w/b5/pat-sheet.png")
# ---------- before / after plan (drawn, not a real project) ----------
def plan(styled):
    S = 46; W, H = 640, 470; im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
    X = lambda m: 60 + m * S; Y = lambda m: 410 - m * S
    ink = (20, 20, 20); grey = (165, 162, 156) if styled else ink
    if not styled:  # grids show in a default working view
        for gx in (0, 5, 10):
            d.line((X(gx), 20, X(gx), 450), fill=(120, 120, 120), width=1)
            d.ellipse((X(gx) - 13, 2, X(gx) + 13, 28), outline=ink); d.text((X(gx) - 4, 7), "ABC"[gx // 5], font=F(13), fill=ink)
    ext = [(0, 0, 10, 0.3), (0, 6.7, 10, 7), (0, 0, 0.3, 7), (9.7, 0, 10, 7)]
    gaps = [((3.5, 0), 1.6, "h"), ((6.4, 7), 1.4, "h"), ((10, 2), 1.8, "v"), ((0, 4.2), 1.4, "v")]
    for x0, y0, x1, y1 in ext + [(5.95, 0.3, 6.05, 4.4), (6.05, 3.6, 9.7, 3.7)]:
        box = (X(x0), Y(y1), X(x1), Y(y0))
        if styled: d.rectangle(box, fill=ink)
        else: d.rectangle(box, outline=ink, width=1)
    for (gx, gy), L, o in gaps:  # windows: clear the wall, then three thin lines
        if o == "h":
            box = (X(gx), Y(gy + 0.3) if gy == 0 else Y(gy), X(gx + L), Y(gy) if gy == 0 else Y(gy - 0.3))
            d.rectangle(box, fill="white")
            for f in (0.0, 0.15, 0.3): yy = Y((gy if gy == 0 else gy - 0.3) + f); d.line((X(gx), yy, X(gx + L), yy), fill=ink, width=1)
        else:
            box = (X(gx) if gx == 0 else X(gx - 0.3), Y(gy + L), X(gx + 0.3) if gx == 0 else X(gx), Y(gy))
            d.rectangle(box, fill="white")
            for f in (0.0, 0.15, 0.3): xx = X((gx if gx == 0 else gx - 0.3) + f); d.line((xx, Y(gy + L), xx, Y(gy)), fill=ink, width=1)
    d.rectangle((X(1.2), Y(0.3), X(2.2), Y(0) + 1), fill="white")  # door
    d.line((X(1.2), Y(0.3), X(1.2), Y(1.3)), fill=ink, width=2 if styled else 1); d.arc((X(1.2) - S, Y(1.3), X(1.2) + S, Y(0.3) + S), 270, 360, fill=ink)
    for cx, cy in ((2.5, 4.5), (8, 5.2)):  # tables + chairs = furniture, halftone when styled
        d.rectangle((X(cx - 0.6), Y(cy + 0.45), X(cx + 0.6), Y(cy - 0.45)), outline=grey, width=1)
        for dx in (-0.35, 0.35):
            for dy in (-0.75, 0.75): d.rectangle((X(cx + dx - 0.2), Y(cy + dy + 0.2), X(cx + dx + 0.2), Y(cy + dy - 0.2)), outline=grey, width=1)
    d.rectangle((X(6.4), Y(3.4), X(9.4), Y(1.0)), outline=grey, width=1); d.text((X(7.3), Y(2.4)), "BED", font=F(12), fill=grey)
    if not styled:
        d.line((X(-0.8), Y(2.8), X(10.8), Y(2.8)), fill=ink, width=1)
        d.polygon([(X(-0.8), Y(2.8)), (X(-0.8) + 12, Y(2.8) - 18), (X(-0.8) + 24, Y(2.8))], fill=ink)
        d.text((X(-0.8) - 2, Y(2.8) + 4), "1", font=F(12), fill=ink)
    else:
        for x0, y0, x1, y1 in ext:  # soft shadow under external walls
            pass
        d.text((X(1.2), Y(5.7)), "LIVING", font=F(13, "SemiBold"), fill=ink); d.text((X(6.6), Y(5.9)), "KITCHEN", font=F(13, "SemiBold"), fill=ink)
        d.polygon([(X(11) - 4, Y(6.8)), (X(11) + 8, Y(6.8) + 28), (X(11) - 16, Y(6.8) + 28)], fill=ink); d.text((X(11) - 8, Y(6.8) + 30), "N", font=F(12, "SemiBold"), fill=ink)
    return im
ba = Image.new("RGB", (1340, 520), "white"); db = ImageDraw.Draw(ba)
ba.paste(plan(False), (10, 40)); ba.paste(plan(True), (690, 40))
db.text((70, 6), "Default working view", font=F(24, "SemiBold"), fill=(110, 107, 102)); db.text((750, 6), "With the ARC presentation template", font=F(24, "SemiBold"), fill=(180, 83, 42))
db.line((670, 40, 670, 510), fill=(220, 218, 214), width=2)
ba.save("/tmp/w/b5/rpt-before-after.png"); ba.save(os.path.join(OUT, "before-and-after.png"))
# ---------- settings tables (shared by guide and workbook) ----------
LW = [(1, "0.10", "0.08", "0.05", "0.03", "hairlines, furniture, patterns"), (2, "0.18", "0.13", "0.10", "0.07", "things seen beyond the cut"),
      (3, "0.25", "0.18", "0.13", "0.10", "doors and windows in cut"), (4, "0.35", "0.25", "0.18", "0.13", "stairs, minor cut elements"),
      (5, "0.50", "0.35", "0.25", "0.18", "floors and ground in cut"), (6, "0.70", "0.50", "0.35", "0.25", "walls, roofs, columns in cut"),
      (7, "1.00", "0.70", "0.50", "0.35", "site boundary, section ground line"), (8, "1.40", "1.00", "0.70", "0.50", "profile lines, sparingly")]
OS = [("Walls", "6", "2", "Solid fill poché set in each view template"), ("Floors", "5", "2", ""), ("Roofs", "6", "2", ""),
      ("Structural Columns", "6", "2", ""), ("Doors", "3", "2", "Leave the swing at pen 1"), ("Windows", "3", "2", ""),
      ("Stairs", "4", "2", ""), ("Railings", "2", "1", ""), ("Ceilings", "3", "1", ""), ("Furniture", "", "1", "Halftone in plan templates"),
      ("Casework", "", "1", ""), ("Planting", "", "1", "Halftone in plan templates"), ("Toposolid / Topography", "5", "1", "Cut pattern ARC_Ground_Diagonal")]
VT = [("ARC Plan 1:100 Presentation", "Floor plan", "1:100", "Medium", "Hidden Line", "Off",
       "Walls, floors, columns cut: solid fill, black. Furniture and planting: halftone. Annotation off: grids, levels, reference planes, sections, elevations, callouts. Underlay: none. Crop region: not visible."),
      ("ARC Plan 1:50 Presentation", "Floor plan", "1:50", "Fine", "Hidden Line", "Off", "As 1:100, but Fine detail so wall layers show. Keep room tags if you want them."),
      ("ARC Section 1:100", "Section", "1:100", "Medium", "Hidden Line", "Off",
       "Cut walls, floors, roofs: solid fill, black. Toposolid cut: ARC_Ground_Diagonal. Annotation off as plans, but keep levels if your tutor wants heights."),
      ("ARC Elevation 1:100", "Elevation", "1:100", "Medium", "Hidden Line", "On (Cast Shadows)",
       "Graphic Display Options: Depth Cueing on, so far things fade. Sun: your site's real location and a stated date and time."),
      ("ARC Site Plan 1:500", "Floor plan / site", "1:500", "Coarse", "Hidden Line", "On (Cast Shadows)",
       "Planting and surroundings halftone. Show the boundary with a pen 7 line. North arrow from the Sheets kit."),
      ("ARC 3D Axo White", "3D view", "none", "Medium", "Hidden Line", "On + Ambient Shadows",
       "Lock the 3D view, turn off annotation. Graphic Display Options: Ambient Shadows on, Silhouettes a medium line.")]
EXP = [("File > Export > PDF Export", "Selected views/sheets, combine into one file"), ("Hidden Line Views", "Vector processing"),
       ("Raster quality", "High (only used if a view needs raster)"), ("Colors", "Color, or Black Lines for line-only drawings"),
       ("Zoom", "100%, never Fit to page for scaled drawings"), ("Hide ref/work planes", "On"), ("Hide unreferenced view tags", "On"),
       ("Hide scope boxes", "On"), ("Hide crop boundaries", "On"), ("Replace halftone with thin lines", "Off")]
# ---------- workbook ----------
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
wb = Workbook(); wb.properties.creator = "ARC Platform0"; wb.properties.lastModifiedBy = "ARC Platform0"; wb.properties.title = "ARC Platform0 Revit presentation settings"
def sheet(ws, title, head, rows, widths):
    ws.title = title; ws.append(head + ["Done?"])
    for c in ws[1]: c.font = Font(bold=True); c.fill = PatternFill("solid", fgColor="F1EFEA")
    for r in rows: ws.append(list(r) + [""])
    for i, w in enumerate(widths + [8]): ws.column_dimensions[chr(65 + i)].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"
sheet(wb.active, "Line weights", ["Pen", "1:50 (mm)", "1:100 (mm)", "1:200 (mm)", "1:500 (mm)", "Use for"], LW, [6, 11, 11, 11, 11, 36])
sheet(wb.create_sheet(), "Object styles", ["Category", "Cut pen", "Projection pen", "Note"], OS, [26, 9, 14, 44])
sheet(wb.create_sheet(), "View templates", ["Name", "View type", "Scale", "Detail level", "Visual style", "Shadows", "Visibility/Graphics"], VT, [28, 14, 8, 11, 12, 18, 70])
sheet(wb.create_sheet(), "PDF export", ["Setting", "Value"], EXP, [34, 50])
wb.save(os.path.join(OUT, "ARC-Platform0-Revit-presentation-settings.xlsx"))
# ---------- guide ----------
g = Guide(os.path.join(OUT, "HOW-TO-set-up-the-presentation-template.pdf"), "Revit Presentation Settings Guide", "Board-ready plans and sections straight out of Revit", FONTS)
g.lead("Revit can't load view templates from a file made outside Revit, so this kit gives you the exact settings and you set them up once, in about 30 to 45 minutes. Then you save the project as your own Revit template and every new project starts board-ready.")
g.image("/tmp/w/b5/rpt-before-after.png", 180, 70, "The same small plan, drawn by us to show the idea: a default working view (left) and with these settings (right). Not a real project.")
g.h("Before you start")
g.steps(["Open the project you are working on and <b>File &gt; Save As</b> a copy, so you can go back.",
         "Keep <b>ARC-Platform0-Revit-presentation-settings.xlsx</b> open beside Revit. Each tab has a Done? column to tick as you go.",
         "Every value here is a starting point we chose for A1 and A3 boards, not a Revit default. Print one sheet and adjust before your review."])
g.h("1. Line weights")
g.text("<b>Manage &gt; Settings &gt; Additional Settings &gt; Line Weights</b>, Model Line Weights tab. Add the 1:50, 1:100, 1:200 and 1:500 columns if they are missing, then type these values (mm) for pens 1 to 8.")
g.table(["Pen", "1:50", "1:100", "1:200", "1:500", "Use for"], LW, [12, 18, 18, 18, 18, 96])
g.h("2. Object styles")
g.text("<b>Manage &gt; Settings &gt; Object Styles</b>, Model Objects tab. Set the cut and projection pens below. Leave line colour black; halftone does the greys.")
g.table(["Category", "Cut", "Projection", "Note"], OS, [48, 16, 22, 94])
g.h("3. Fill patterns")
g.steps(["<b>Manage &gt; Settings &gt; Additional Settings &gt; Fill Patterns</b>.",
         "Under Pattern Type pick <b>Drafting</b>, click <b>New fill pattern</b>, set Type to <b>Custom</b>, then <b>Browse</b> to ARC-Platform0-drafting.pat.",
         "Pick one pattern from the list, keep Import scale at 1, click OK. Repeat for each pattern you want.",
         "Do the same with Pattern Type <b>Model</b> and ARC-Platform0-model.pat for tiles, cladding and brick.",
         "Revit keeps a copy, so you can move or delete the .pat file afterwards."])
g.image("/tmp/w/b5/pat-sheet.png", 116, 67, "Previews drawn straight from the .pat files. Drafting patterns are shown 12 mm square, model patterns 1.2 m square.")
g.h("4. Halftone")
g.text("<b>Manage &gt; Settings &gt; Additional Settings &gt; Halftone/Underlay</b>. Move Brightness towards Light if furniture prints too dark. Check it on a real print, not on screen.")
g.h("5. Make the view templates")
g.steps(["Set up one view by hand first: open a plan, type <b>VG</b> for Visibility/Graphics and apply the settings in the table below.",
         "For the black poché: in Visibility/Graphics, Model Categories, Walls row, click <b>Cut &gt; Patterns</b>, set Foreground to <b>Solid fill</b> and colour black. Repeat for Floors, Roofs and Structural Columns.",
         "Turn off what doesn't belong on a board: Annotation Categories tab, untick Grids, Levels, Reference Planes, Sections, Elevations and Callouts.",
         "In the Project Browser, select that view, then <b>View &gt; Graphics &gt; View Templates &gt; Create Template from Current View</b>. Give it the name in the table and click OK.",
         "In the View Templates dialog, check the values and untick <b>Include</b> for anything you want to change view by view (for example Scale on a site plan).",
         "Repeat for each template. A section or elevation template must be made from a section or elevation."])
g.table(["Template", "Scale", "Detail", "Style", "Shadows", "Visibility/Graphics"], [(v[0], v[2], v[3], v[4], v[5], v[6]) for v in VT], [34, 13, 15, 19, 21, 78])
g.h("6. Apply them")
g.steps(["Select a view, then in the Properties palette click the <b>View Template</b> field and pick one. The view now follows the template and updates when you change it.",
         "Or right-click several views in the Project Browser and choose <b>Apply Template Properties</b> for a one-off copy of the settings.",
         "If a view won't let you change something, it is controlled by its template: change the template, or untick Include for that setting."])
g.h("7. Save it as your template")
g.steps(["When the templates work, delete the model elements you don't want in every project.",
         "<b>File &gt; Save As &gt; Template</b> and name it, for example ARC-presentation.rte.",
         "For a project you already started, open both files and use <b>Manage &gt; Settings &gt; Transfer Project Standards</b>, ticking the view templates and filters, fill patterns, line weights and object styles."])
g.h("8. Export the PDF")
g.text("<b>File &gt; Export &gt; PDF Export</b>. These settings keep scaled drawings true to scale and hide the working clutter.")
g.table(["Setting", "Value"], EXP, [70, 110])
g.note("Menu names are taken from Autodesk's Revit 2024 to 2026 help and may differ in other versions. The .pat files were written to Autodesk's published format and checked by drawing them, but not yet imported in Revit by us. Tell us at arcplatform0@gmail.com if anything doesn't match.")
g.save(); print("ok", g.page, "pages")
