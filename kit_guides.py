"""Short A4 how-to PDFs for the Photoshop and Diagram kits. Usage: python3 kit_guides.py FONTS OUT_PS OUT_DIAG"""
import os, sys
FONTS, OPS, ODG = sys.argv[1:4]
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
for w in ("Regular", "Medium", "SemiBold", "Bold"):
    pdfmetrics.registerFont(TTFont(f"Inter-{w}", os.path.join(FONTS, f"Inter-{w}.ttf")))
H = 297; ACC = (180/255, 83/255, 42/255); GREY = (110/255, 107/255, 102/255)
def P(c, t, x, y, w, size=9.5, font="Inter-Regular", col=(27/255,)*3, lead=None):
    st = ParagraphStyle("p", fontName=font, fontSize=size, leading=lead or size * 1.42, textColor=col)
    p = Paragraph(t, st); _, h = p.wrap(w * mm, 500 * mm); p.drawOn(c, x * mm, (H - y) * mm - h); return y + h / mm
def doc(path, kit, title, lead, sections, note):
    c = canvas.Canvas(path, pagesize=(210 * mm, 297 * mm)); c.setTitle(title); c.setAuthor("ARC Platform0"); c.setCreator("ARC Platform0")
    y = P(c, kit.upper(), 15, 16, 180, 7.5, "Inter-SemiBold", ACC); y = P(c, title, 15, y + 3, 180, 20, "Inter-Bold", lead=24)
    y = P(c, lead, 15, y + 3, 180, 9.5, col=GREY) + 6
    for h, steps in sections:
        y = P(c, h, 15, y, 180, 12, "Inter-SemiBold") + 2
        for i, t in enumerate(steps, 1):
            P(c, str(i), 15, y, 6, 9.5, "Inter-SemiBold", ACC); y = P(c, t, 22, y, 173, 9.5) + 2.2
        y += 4
    P(c, note, 15, y, 180, 8.5, col=GREY)
    c.setFont("Inter-Medium", 6.5); c.setFillColorRGB(*GREY); c.drawString(15 * mm, 9 * mm, "ARC PLATFORM0 · " + kit.upper()); c.drawRightString(195 * mm, 9 * mm, "arcplatform0.com")
    c.save()
doc(os.path.join(OPS, "HOW-TO-GUIDE.pdf"), "Photoshop Collage and Texture Kit", "Make a collage that looks finished",
    "Everything in this kit was made by ARC Platform0, so you can use it in coursework, competitions and paid work. The two templates are layered PSD files at A3, 150 ppi.",
    [("Textures as patterns", ["Open a texture from the textures folder. They tile without seams.", "<b>Edit &gt; Define Pattern</b> and give it a name.",
      "In your collage: <b>Layer &gt; New Fill Layer &gt; Pattern</b>, pick the texture, and set the scale. A pattern layer stays editable and keeps the file small.",
      "Put grain on top: a pattern layer of paper-grain-warm set to <b>Multiply</b> at 20 to 40% opacity makes everything below it sit together."]),
     ("Brush tips", ["Open a PNG from the brush-tips folder (black on white).", "<b>Edit &gt; Define Brush Preset</b>.",
      "In the Brush Settings panel, add Shape Dynamics (size and angle jitter) and Scattering so repeated stamps don't look copied.", "Paint planting on its own layer in a muted green, never pure green."]),
     ("The templates", ["Open collage-perspective-template.psd or collage-site-plan-template.psd. Each layer is named for what goes in it.",
      "Paste your render or site photo into the matching layer and delete the grey box.", "People and shadows: move the cut-outs to where they belong. Keep the soft shadow under each person's feet.",
      "Site plan: place your vector PDF linework on the top layer last, so lines stay sharp.", "Delete the guides layer, then export: <b>File &gt; Export &gt; Export As</b>, or save a flattened copy."])],
    "Menu names follow current Photoshop versions and may differ in older ones. The layered PSD files were built and checked outside Photoshop. Tell us at arcplatform0@gmail.com if anything doesn't open as described.")
doc(os.path.join(ODG, "HOW-TO-GUIDE.pdf"), "Diagram and Annotation Kit", "Use the symbols in your software",
    "24 symbols drawn true size. Use them with the Diagram Style Guide so every diagram on your board looks like part of one family.",
    [("Which file", ["<b>Illustrator, InDesign, Affinity, Inkscape, Figma:</b> place the .svg (vector, recolour freely) or the .pdf.",
      "<b>PowerPoint, Google Slides, Canva, Keynote:</b> insert the .png (600 dpi, transparent).",
      "<b>Photoshop or Procreate:</b> place the .png on its own layer.", "<b>Colours:</b> load ARC-Platform0-diagram-colours.ase (Adobe) or .gpl (GIMP, Inkscape, Krita) into your swatches."]),
     ("Good habits", ["Keep symbols at 100% where you can, so line weights stay consistent.", "Resize the whole diagram, never one arrow on its own.",
      "Use the same symbol for the same thing across the whole board."])],
    "SVG files were converted from PDF, so text inside a symbol is outlined. Change labels with your own text on top.")
print("ok")
