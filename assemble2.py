"""Package Diagram, Revit and Photoshop kits. Usage: python3 assemble2.py SRC W OUT"""
import os, sys, shutil, subprocess
SRC, W, OUT = sys.argv[1:4]
sys.path.insert(0, SRC); import guide
P = "ARC-Platform0-"
FOOT = "\nLicence: see LICENCE.txt. Free for your own work; please don't resell or re-upload the files.\n\nMORE FREE KITS\nhttps://arcplatform0.com/library/\n"
def finish(d, title, readme, fonts=True):
    if fonts:
        os.makedirs(os.path.join(d, "fonts"), exist_ok=True)
        for f in os.listdir(os.path.join(SRC, "fonts")): shutil.copy(os.path.join(SRC, "fonts", f), os.path.join(d, "fonts"))
    open(os.path.join(d, "README.txt"), "w", newline="\r\n").write(f"ARC Platform0 · {title} v1.0\nFree tools for architecture students.\n\n{readme}{FOOT}")
    lic = guide.LICENCE.replace(guide.LICENCE.splitlines()[0], f"ARC Platform0 {title} v1.0 - licence")
    if not fonts: lic = lic.split("FONT\n")[0] + "NO WARRANTY" + lic.split("NO WARRANTY")[1]
    open(os.path.join(d, "LICENCE.txt"), "w", newline="\r\n").write(lic)
    z = d + "-v1.0.zip"
    if os.path.exists(z): os.remove(z)
    subprocess.run(["zip", "-qrX", os.path.basename(z), os.path.basename(d)], cwd=os.path.dirname(d), check=True)
    print(os.path.basename(z), os.path.getsize(z))
d = os.path.join(OUT, P + "Diagram-and-Annotation-Kit"); shutil.rmtree(d, ignore_errors=True)
shutil.copytree(os.path.join(W, "b3", "diag"), d)
for f in os.listdir(os.path.join(W, "b3", "style")): shutil.copy(os.path.join(W, "b3", "style", f), d)
finish(d, "Diagram and Annotation Kit", """24 diagram symbols (sun, wind, movement, views, noise, shade, people, labels,
callouts, dimensions, boundaries) and a style guide that keeps diagrams consistent.

START HERE   HOW-TO-GUIDE.pdf, then Diagram-Style-Guide.pdf
svg          vector, true size (Illustrator, InDesign, Affinity, Inkscape, Figma)
png          600 dpi, transparent (PowerPoint, Canva, Google Slides, Photoshop, Procreate)
pdf          one file per symbol
diagram-symbols-sheet.pdf          all symbols on one A3 sheet
ARC-Platform0-diagram-colours.ase  colour swatches for Adobe apps
ARC-Platform0-diagram-colours.gpl  colour palette for GIMP, Inkscape, Krita
""")
d = os.path.join(OUT, P + "Revit-Sheets-and-Annotation-Kit"); shutil.rmtree(d, ignore_errors=True)
shutil.copytree(os.path.join(W, "b4", "revit"), d)
finish(d, "Revit Sheets and Annotation Kit", """Title blocks and annotation heads for Revit, drawn in millimetres at true paper size.
You turn them into Revit families once (about 15 minutes), then reuse them.

START HERE   HOW-TO-make-the-Revit-families.pdf
title-blocks       A1 landscape, A1 portrait, A2 landscape, A3 landscape (DXF + PDF preview)
annotation-heads   north arrow, section head, level head, grid head, detail callout, view title

The DXF files import into Revit with Insert > Import CAD (units: millimetres).
Terracotta text marks the placeholders to replace with Revit labels.
This kit contains DXF files, not .rfa families: Revit families can only be saved from Revit itself.
""", fonts=False)
d = os.path.join(OUT, P + "Photoshop-Collage-and-Texture-Kit"); shutil.rmtree(d, ignore_errors=True)
shutil.copytree(os.path.join(W, "b5", "ps"), d)
finish(d, "Photoshop Collage and Texture Kit", """Textures, brush tips, cut-out people and two layered collage templates.
Every file was made by ARC Platform0, so you can use them anywhere.

START HERE   HOW-TO-GUIDE.pdf
templates    collage-perspective-template.psd, collage-site-plan-template.psd (A3, 150 ppi, layered)
textures     8 seamless textures: paper, kraft, concrete, watercolour sky, timber, grass, halftone, pencil hatch
brush-tips   6 brush tips (black on white): Edit > Define Brush Preset
cutouts      people standing, walking, sitting, child, and a soft ground shadow (transparent PNG)

Also works in Affinity Photo, Photopea and GIMP, which open PSD files.
""", fonts=False)
