"""Photoshop Render Finishing Kit: .cube LUTs, overlay PNGs, layered finishing PSD, demo render, guide.
Usage: python3 psfinish.py FONTS CUTOUT_DIR OUTDIR"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer
from psd_tools.constants import BlendMode, Compression
sys.path.insert(0, os.path.dirname(__file__)); from guidelib import Guide
FONTS, CUT, OUT = sys.argv[1:4]
for d in ("luts", "overlays", "template", "demo"): os.makedirs(os.path.join(OUT, d), exist_ok=True)
F = lambda s, w="Medium": ImageFont.truetype(os.path.join(FONTS, f"Inter-{w}.ttf"), s)
W, H = 3000, 2000; rng = np.random.default_rng(7)
# ---------- demo flat render (our own drawing, a plain massing) ----------
def demo():
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 1250), fill=(176, 196, 214)); d.rectangle((0, 1250, W, H), fill=(150, 152, 146))
    d.polygon([(1150, 1250), (1850, 1250), (2700, H), (300, H)], fill=(186, 184, 178))  # path
    hz = 1250
    # main block: front face + side face (two-point feel)
    d.polygon([(700, 560), (1700, 640), (1700, 1420), (700, 1470)], fill=(224, 222, 216))
    d.polygon([(1700, 640), (2350, 520), (2350, 1340), (1700, 1420)], fill=(196, 194, 188))
    d.polygon([(700, 560), (1700, 640), (2350, 520), (1350, 470)], fill=(236, 234, 229))
    for i in range(4):  # windows on the front face
        x0 = 790 + i * 230
        y0 = 700 + i * 6
        d.polygon([(x0, y0), (x0 + 160, y0 + 12), (x0 + 160, y0 + 330), (x0, y0 + 322)], fill=(92, 102, 110))
    d.polygon([(1130, 1150), (1330, 1165), (1330, 1440), (1130, 1450)], fill=(70, 66, 60))  # door
    for i in range(3):
        x0 = 1800 + i * 180; d.polygon([(x0, 700 - i * 18), (x0 + 110, 680 - i * 18), (x0 + 110, 1000 - i * 16), (x0, 1015 - i * 16)], fill=(84, 94, 102))
    # low block
    d.polygon([(2350, 900), (2900, 960), (2900, 1330), (2350, 1340)], fill=(210, 208, 200))
    # flat lollipop trees
    for x, s in ((300, 1.0), (2700, 0.8)):
        d.rectangle((x - 12 * s, 1000, x + 12 * s, 1300), fill=(90, 84, 76)); d.ellipse((x - 190 * s, 650, x + 190 * s, 1050), fill=(118, 140, 100))
    return im
flat = demo(); flat.save(os.path.join(OUT, "demo", "demo-flat-render.jpg"), quality=88)
# ---------- LUTs ----------
def lum(a): return a[..., :1] * 0.2126 + a[..., 1:2] * 0.7152 + a[..., 2:] * 0.0722
def sat(a, k): L = lum(a); return L + (a - L) * k
def contrast(a, k, p=0.5): return (a - p) * k + p
def tone(a, sh, hi):  # split tone: add colour to shadows / highlights
    L = lum(a); return a + np.array(sh) * (1 - L) ** 2 + np.array(hi) * L ** 2
LUTS = {
 "ARC-warm-afternoon": ("Warm, slightly richer light for a sunny view", lambda a: sat(tone(contrast(a, 1.06), (0.02, 0.0, -0.02), (0.05, 0.02, -0.04)), 1.08)),
 "ARC-soft-overcast": ("Low contrast, cool and calm", lambda a: sat(tone(contrast(a, 0.86) + 0.02, (0, 0.005, 0.02), (-0.01, 0, 0.02)), 0.75)),
 "ARC-dusk-blue": ("Blue shadows, warm highlights, for evening views", lambda a: sat(tone(contrast(a, 1.08, 0.55) - 0.04, (-0.02, 0.0, 0.08), (0.07, 0.02, -0.05)), 0.95)),
 "ARC-muted-presentation": ("Faded, muted colour that sits well on a board", lambda a: sat(tone(a * 0.92 + 0.05, (0.01, 0.005, 0), (0.015, 0.01, -0.01)), 0.6)),
 "ARC-clean-white": ("Bright and clean for white-model views", lambda a: sat(np.clip(a * 1.08 + 0.03, 0, 1) ** 0.92, 0.8)),
}
N = 33
grid = np.linspace(0, 1, N)
b, g_, r = np.meshgrid(grid, grid, grid, indexing="ij")  # r varies fastest when flattened
base = np.stack([r, g_, b], -1).reshape(-1, 3)
def write_cube(name, title, fn):
    out = np.clip(fn(base), 0, 1)
    with open(os.path.join(OUT, "luts", name + ".cube"), "w", newline="\n") as f:
        f.write(f'TITLE "{name}"\n# ARC Platform0. {title}. Free for your own work.\nLUT_3D_SIZE {N}\nDOMAIN_MIN 0.0 0.0 0.0\nDOMAIN_MAX 1.0 1.0 1.0\n')
        for v in out: f.write(f"{v[0]:.6f} {v[1]:.6f} {v[2]:.6f}\n")
def read_cube(path):
    rows, n = [], None
    for l in open(path):
        l = l.strip()
        if l.startswith("LUT_3D_SIZE"): n = int(l.split()[1])
        elif l and (l[0].isdigit() or l[0] == "-") : rows.append([float(x) for x in l.split()])
    t = np.array(rows); assert n and len(t) == n ** 3, (n, len(t)); return t.reshape(n, n, n, 3), n  # [b][g][r]
def apply_cube(img, path):
    t, n = read_cube(path); a = np.asarray(img, dtype=np.float32) / 255 * (n - 1)
    i0 = np.floor(a).astype(int).clip(0, n - 2); f = a - i0; out = 0
    for dr in (0, 1):
        for dg in (0, 1):
            for db in (0, 1):
                w = (f[..., 0] if dr else 1 - f[..., 0]) * (f[..., 1] if dg else 1 - f[..., 1]) * (f[..., 2] if db else 1 - f[..., 2])
                out = out + t[i0[..., 2] + db, i0[..., 1] + dg, i0[..., 0] + dr] * w[..., None]
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))
for k, (title, fn) in LUTS.items(): write_cube(k, title, fn)
# check: file read-back equals the function on random colours
for k, (title, fn) in LUTS.items():
    px = rng.random((1, 200, 3)).astype(np.float32); got = np.asarray(apply_cube(Image.fromarray((px * 255).astype(np.uint8)), os.path.join(OUT, "luts", k + ".cube"))) / 255
    want = np.clip(fn((px * 255).astype(np.uint8) / 255.0), 0, 1); assert np.abs(got - want).max() < 0.03, (k, np.abs(got - want).max())
# ---------- overlays ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); nx, ny = (xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)
def rgba(rgb, alpha): a = np.zeros((H, W, 4), np.uint8); a[..., :3] = rgb; a[..., 3] = (np.clip(alpha, 0, 1) * 255).astype(np.uint8); return Image.fromarray(a, "RGBA")
vign = rgba((0, 0, 0), np.clip((np.sqrt(nx ** 2 * 0.8 + ny ** 2) - 0.55) / 0.75, 0, 1) ** 1.6)
haze = rgba((246, 244, 238), np.exp(-((yy / H - 0.62) / 0.13) ** 2) * 0.9)
light = rgba((255, 196, 140), np.exp(-(((xx - W * 0.85) / (W * 0.45)) ** 2 + ((yy - H * 0.1) / (H * 0.55)) ** 2)))
grain_tile = Image.fromarray(np.clip(128 + rng.normal(0, 18, (1024, 1024)), 0, 255).astype(np.uint8)).convert("RGB")
grain = Image.new("RGB", (W, H))
for gy in range(0, H, 1024):
    for gx in range(0, W, 1024): grain.paste(grain_tile, (gx, gy))
sky = np.zeros((H, W, 3), np.uint8); tt = (yy / (H * 0.65)).clip(0, 1)[..., None]
sky[:] = (np.array([120, 160, 205]) * (1 - tt) + np.array([232, 236, 238]) * tt).astype(np.uint8); sky = Image.fromarray(sky)
OV = {"vignette.png": vign, "horizon-haze.png": haze, "warm-light.png": light, "film-grain-tile.png": grain_tile, "sky-gradient.png": sky}
for n, im in OV.items(): im.save(os.path.join(OUT, "overlays", n), optimize=True)
# ---------- finished demo (LUT + overlays + people) ----------
def blend(base, top, mode, op):
    a = np.asarray(base, np.float32) / 255; t = np.asarray(top.convert("RGBA"), np.float32) / 255; c, al = t[..., :3], t[..., 3:] * op
    if mode == "screen": m = 1 - (1 - a) * (1 - c)
    elif mode == "multiply": m = a * c
    elif mode == "overlay": m = np.where(a < 0.5, 2 * a * c, 1 - 2 * (1 - a) * (1 - c))
    else: m = c
    return Image.fromarray((np.clip(a * (1 - al) + m * al, 0, 1) * 255).astype(np.uint8))
skymask = Image.fromarray(((np.asarray(flat)[..., 2] > 205) & (np.asarray(flat)[..., 0] < 182) & (yy < 1250)).astype(np.uint8) * 255)
step = flat.copy(); step.paste(sky, (0, 0), skymask)
people = Image.new("RGBA", (W, H), (0, 0, 0, 0))
for f, h, x, yb in (("person-walking.png", 430, 1500, 1720), ("person-standing.png", 330, 950, 1560)):
    p = Image.open(os.path.join(CUT, f)).convert("RGBA"); p = p.resize((int(p.width * h / p.height), h))
    sh = Image.open(os.path.join(CUT, "soft-ground-shadow.png")).convert("RGBA"); sh = sh.resize((int(p.width * 1.6), int(p.width * 0.35)))
    people.alpha_composite(sh, (x - sh.width // 2, yb - sh.height // 2)); people.alpha_composite(p, (x - p.width // 2, yb - h))
step = Image.alpha_composite(step.convert("RGBA"), people).convert("RGB")
step = apply_cube(step, os.path.join(OUT, "luts", "ARC-warm-afternoon.cube"))
step = blend(step, haze, "screen", 0.45); step = blend(step, light, "screen", 0.35); step = blend(step, vign, "multiply", 0.35); step = blend(step, grain, "overlay", 0.3)
step.save(os.path.join(OUT, "demo", "demo-finished.jpg"), quality=88)
# ---------- layered PSD ----------
TW, TH = 1500, 1000
def sm(im): return im.resize((TW, TH), Image.LANCZOS)
psd = PSDImage.new("RGB", (TW, TH), color=(255, 255, 255))
sky_cut = Image.new("RGBA", (TW, TH), (0, 0, 0, 0)); sky_cut.paste(sm(sky).convert("RGBA"), (0, 0), sm(skymask.convert("L")))
layers = [("01 YOUR RENDER - paste yours here, delete the demo", sm(flat).convert("RGBA"), None, 1.0),
          ("02 SKY - cut to your sky, or delete", sky_cut, None, 1.0),
          ("03 PEOPLE - from the Collage kit, or your own", sm(people), None, 1.0),
          ("04 HORIZON HAZE - Screen 45%", sm(haze), BlendMode.SCREEN, 0.45),
          ("05 WARM LIGHT - Screen 35%", sm(light), BlendMode.SCREEN, 0.35),
          ("06 VIGNETTE - Multiply 35%", sm(vign), BlendMode.MULTIPLY, 0.35),
          ]
for n, im, mode, op in layers:
    lay = PixelLayer.frompil(im, psd, n, compression=Compression.RLE)
    if mode: lay.blend_mode = mode
    lay.opacity = int(255 * op); psd.append(lay)
comp = psd.composite().convert("RGB"); psd._record.image_data.compression = Compression.RLE
psd._record.image_data.set_data([c.tobytes() for c in comp.split()], psd._record.header)
pp = os.path.join(OUT, "template", "render-finishing-stack.psd"); psd.save(pp)
chk = PSDImage.open(pp); print("psd layers", [l.name[:12] for l in chk], [str(l.blend_mode).split(".")[-1] for l in chk])
chk.composite().convert("RGB").save(os.path.join(OUT, "template", "render-finishing-stack-preview.jpg"), quality=80)
# ---------- previews for the guide ----------
ba = Image.new("RGB", (1500, 520), "white"); ba.paste(flat.resize((750, 500)), (0, 20)); ba.paste(step.resize((740, 500)), (760, 20)); ba.save("/tmp/w/b5/psf-ba.jpg", quality=85)
strip = Image.new("RGB", (5 * 300 + 40, 260), "white"); ds = ImageDraw.Draw(strip)
small = flat.resize((290, 193))
for i, k in enumerate(LUTS):
    strip.paste(apply_cube(small, os.path.join(OUT, "luts", k + ".cube")), (i * 308, 0)); ds.text((i * 308, 205), k.replace("ARC-", ""), font=F(18, "SemiBold"), fill=(27, 27, 27))
strip.save("/tmp/w/b5/psf-luts.png")
# ---------- guide ----------
g = Guide(os.path.join(OUT, "HOW-TO-finish-a-render.pdf"), "Photoshop Render Finishing Kit", "Turn a flat render into a review-ready image", FONTS)
g.lead("A finished render is mostly the same few steps in the same order. This kit gives you five colour looks, five overlays and a layered file with the stack already built. Everything was made by ARC Platform0, including the demo building, so you can use it in any of your work.")
g.image("/tmp/w/b5/psf-ba.jpg", 180, 62, "Left: the plain demo massing we drew. Right: the same image after the steps below, with people from the Collage kit.")
g.h("The order")
g.steps(["<b>Fix the base.</b> Levels or Curves so the brightest white is nearly white and the darkest shadow nearly black.",
         "<b>Sky.</b> Select the sky (Select &gt; Sky in recent Photoshop, or Magic Wand), then put sky-gradient.png or your own photo in its place.",
         "<b>People and planting.</b> Fewer than you think: three to five people, doing something, with a soft shadow under their feet.",
         "<b>Colour look.</b> Add a Color Lookup layer (see below). One look per board, so every image matches.",
         "<b>Depth.</b> horizon-haze.png on Screen, about 30 to 50%, so far things fade.",
         "<b>Light.</b> warm-light.png on Screen, 20 to 40%, from the same side as your shadows.",
         "<b>Vignette.</b> vignette.png on Multiply, 20 to 40%, to pull the eye to the middle.",
         "<b>Grain.</b> Open film-grain-tile.png, <b>Edit &gt; Define Pattern</b>, then <b>Layer &gt; New Fill Layer &gt; Pattern</b> with it, set to Overlay at 20 to 35%, so render, photos and people sit together. It tiles without seams.",
         "<b>Export.</b> File &gt; Export &gt; Export As, JPEG or PNG, sRGB."])
g.h("Use a colour look (.cube)")
g.steps(["<b>Layer &gt; New Adjustment Layer &gt; Color Lookup</b>.", "In the Properties panel, open the <b>3DLUT File</b> list, choose <b>Load 3D LUT</b> and pick a .cube file from the luts folder.",
         "Lower the layer's opacity if the look is too strong. 50 to 80% usually looks best.", "Affinity Photo: add a LUT adjustment and load the same .cube file."])
g.image("/tmp/w/b5/psf-luts.png", 180, 31, "The five looks on the plain demo render: warm afternoon, soft overcast, dusk blue, muted presentation, clean white.")
g.h("The layered template")
g.text("Open <b>render-finishing-stack.psd</b>. Each layer is named with its blend mode and opacity. Paste your render into layer 01, delete the demo, and switch layers on and off to compare. Add the grain as a pattern layer on top (step 8). The overlays are 3000 x 2000 px: in your own file, place them and stretch them to fit.")
g.table(["Overlay", "Blend mode", "Opacity", "What it does"],
        [("sky-gradient.png", "Normal", "100%", "Clean replacement sky"), ("horizon-haze.png", "Screen", "30-50%", "Distance and air"),
         ("warm-light.png", "Screen", "20-40%", "Late sun from the top right; flip it for the left"), ("vignette.png", "Multiply", "20-40%", "Darkens the edges"),
         ("film-grain-tile.png", "Overlay", "20-35%", "Ties everything together; use as a pattern")], [48, 28, 22, 82])
g.h("How big should the render be?")
g.text("Aim for at least 150 ppi at the size it prints. An image 297 mm wide needs about 1750 px; 594 mm (the long side of A2) needs about 3500 px. Render at that size rather than enlarging later.")
g.note("Menu names follow current Photoshop versions and may differ in older ones. The PSD and LUT files were built and checked outside Photoshop. Tell us at arcplatform0@gmail.com if anything doesn't open as described.")
g.save(); print("ok", g.page)
