"""Layered collage templates (PSD) built from the kit's own assets. Usage: python3 collage_psd.py ASSET_DIR FONTS OUT_DIR"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer
from psd_tools.constants import BlendMode, Compression
A, FONTS, OUT = sys.argv[1:4]
F = lambda s, w="Medium": ImageFont.truetype(os.path.join(FONTS, f"Inter-{w}.ttf"), s)
def tex(name, size):
    t = Image.open(os.path.join(A, "textures", name)).convert("RGB")
    out = Image.new("RGB", size)
    for y in range(0, size[1], t.height):
        for x in range(0, size[0], t.width): out.paste(t, (x, y))
    return out
def placeholder(size, box, label, fill=(205, 200, 191, 255)):
    im = Image.new("RGBA", size, (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle(box, fill=fill); x0, y0, x1, y1 = box
    d.line((x0, y0, x1, y1), fill=(185, 179, 168, 255), width=3); d.line((x0, y1, x1, y0), fill=(185, 179, 168, 255), width=3)
    f = F(34); w = d.textlength(label, font=f); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    d.rectangle((cx - w / 2 - 20, cy - 30, cx + w / 2 + 20, cy + 30), fill=fill); d.text((cx - w / 2, cy - 21), label, font=f, fill=(110, 107, 102, 255))
    return im
def paste_asset(size, items):
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    for path, h, x, y in items:
        a = Image.open(path).convert("RGBA"); a = a.resize((int(a.width * h / a.height), h)); im.alpha_composite(a, (x, y - h))
    return im
def tint(path, rgb):
    a = Image.open(path).convert("RGBA"); r, g, b, al = a.split()
    return Image.merge("RGBA", (Image.new("L", a.size, rgb[0]), Image.new("L", a.size, rgb[1]), Image.new("L", a.size, rgb[2]), al))
def build(name, size, layers):
    psd = PSDImage.new("RGB", size, color=(255, 255, 255))
    for lname, img, blend, opacity in layers:
        lay = PixelLayer.frompil(img, psd, lname, compression=Compression.RLE)
        if blend: lay.blend_mode = blend
        lay.opacity = int(255 * opacity)
        psd.append(lay)
    comp = psd.composite().convert("RGB")
    psd._record.image_data.compression = Compression.RLE
    psd._record.image_data.set_data([ch.tobytes() for ch in comp.split()], psd._record.header)
    psd.save(os.path.join(OUT, name + ".psd"))
    psd2 = PSDImage.open(os.path.join(OUT, name + ".psd"))
    psd2.composite().convert("RGB").save(os.path.join(OUT, name + "-preview.jpg"), quality=80)
    print(name, [l.name for l in psd2])
os.makedirs(OUT, exist_ok=True)
W, H = 2480, 1754  # A3 landscape at 150 ppi
C = os.path.join(A, "cutouts"); BT = os.path.join(A, "brush-tips")
gy = 1320
planting = Image.new("RGBA", (W, H), (0, 0, 0, 0))
for x in range(150, 2400, 170):
    t = tint(os.path.join(BT, "grass-tuft.png"), (120, 140, 95)).resize((220, 220)); planting.alpha_composite(t, (x, gy - 200))
for x in (300, 2050):
    s = tint(os.path.join(BT, "shrub.png"), (110, 128, 90)).resize((420, 420)); planting.alpha_composite(s, (x, gy - 380))
people = paste_asset((W, H), [(os.path.join(C, "person-walking.png"), 360, 700, gy + 30), (os.path.join(C, "person-standing.png"), 370, 1250, gy + 40),
                               (os.path.join(C, "child.png"), 370, 1380, gy + 40), (os.path.join(C, "person-sitting.png"), 300, 1800, gy + 20)])
shadows = paste_asset((W, H), [(os.path.join(C, "soft-ground-shadow.png"), 60, x, gy + 55) for x in (640, 1170, 1340, 1760)])
guides = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(guides)
d.text((60, 50), "ARC Platform0 · collage perspective template · A3 at 150 ppi", font=F(28), fill=(180, 83, 42, 255))
d.text((60, 92), "Turn each layer on and off to see what it does. Replace the grey boxes. Delete this layer before you export.", font=F(24, "Regular"), fill=(110, 107, 102, 255))
sky = tex("watercolour-wash-sky.jpg", (W, H)).convert("RGBA"); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle((0, 0, W, gy - 300), fill=255); sky.putalpha(m)
build("collage-perspective-template", (W, H), [
    ("Paper: fill with the paper-grain pattern", Image.new("RGB", (W, H), (238, 233, 224)), None, 1.0),
    ("Sky wash", sky, BlendMode.MULTIPLY, 0.7),
    ("Context: site photo or massing", placeholder((W, H), (60, 420, W - 60, gy), "PASTE A SITE PHOTO OR MASSING HERE"), None, 1.0),
    ("Your render: paste here", placeholder((W, H), (620, 560, 1860, gy), "YOUR RENDER OR LINE DRAWING", (220, 215, 207, 255)), None, 1.0),
    ("Planting (brushes)", planting, None, 1.0),
    ("Shadows (Multiply)", shadows, BlendMode.MULTIPLY, 0.8),
    ("People", people, None, 1.0),
    ("Guides: delete before export", guides, None, 1.0)])
# site plan collage, A3 landscape
planlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
for i, (x, y) in enumerate(((400, 500), (560, 700), (1900, 520), (2050, 1150), (420, 1250))):
    c = tint(os.path.join(BT, "tree-canopy-plan.png"), (118, 135, 96)).resize((260, 260)); planlay.alpha_composite(c, (x - 130, y - 130))
grass = Image.new("RGBA", (W, H), (150, 172, 120, 255)); mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).rectangle((250, 350, 2250, 1450), fill=255)
grass.putalpha(mask)
guides2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(guides2)
d.text((60, 50), "ARC Platform0 · site plan collage template · A3 at 150 ppi", font=F(28), fill=(180, 83, 42, 255))
d.text((60, 92), "Put your vector linework on top, at the end, so it stays sharp. Delete this layer before you export.", font=F(24, "Regular"), fill=(110, 107, 102, 255))
build("collage-site-plan-template", (W, H), [
    ("Paper: fill with the paper-grain pattern", Image.new("RGB", (W, H), (238, 233, 224)), None, 1.0),
    ("Ground: fill with the grass pattern", grass, None, 0.9),
    ("Hard ground: paste concrete or paving here", placeholder((W, H), (900, 600, 1600, 1100), "BUILDING FOOTPRINT / HARD GROUND"), None, 1.0),
    ("Trees (brush tip)", planlay, None, 1.0),
    ("Shadows (Multiply)", Image.new("RGBA", (W, H), (0, 0, 0, 0)), BlendMode.MULTIPLY, 0.6),
    ("Linework: place your PDF here last", Image.new("RGBA", (W, H), (0, 0, 0, 0)), BlendMode.MULTIPLY, 1.0),
    ("Guides: delete before export", guides2, None, 1.0)])
