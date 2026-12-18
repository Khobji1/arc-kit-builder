"""Photoshop Collage and Texture Kit assets, all generated here (no third-party images).
Usage: python3 textures.py OUTDIR"""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = sys.argv[1]; rng = np.random.default_rng(7)
T = os.path.join(OUT, "textures"); B = os.path.join(OUT, "brush-tips"); F = os.path.join(OUT, "cutouts")
for d in (T, B, F): os.makedirs(d, exist_ok=True)
N = 2400
def field(n, lo, hi, aniso=(1, 1)):
    """Seamless band-limited noise via FFT (periodic by construction). lo/hi in cycles per tile."""
    f = np.fft.fftfreq(n) * n
    fx, fy = np.meshgrid(f * aniso[0], f * aniso[1])
    r = np.sqrt(fx ** 2 + fy ** 2)
    mask = ((r >= lo) & (r <= hi)).astype(float) / np.maximum(r, 1)
    spec = np.fft.fft2(rng.standard_normal((n, n))) * mask
    a = np.real(np.fft.ifft2(spec)); a -= a.min(); return a / a.max()
def save(arr, name, tint):
    rgb = np.stack([np.clip(arr * t[0] + t[1], 0, 255) for t in tint], -1).astype(np.uint8)
    Image.fromarray(rgb).save(os.path.join(T, name + ".jpg"), quality=88, optimize=True)
grain = field(N, 300, 1200)
save(0.6 + 0.4 * (0.7 * field(N, 2, 30) + 0.3 * grain), "paper-grain-warm", [(40, 205), (40, 199), (40, 188)])
save(0.5 * field(N, 1, 12) + 0.5 * field(N, 200, 900), "kraft-paper", [(70, 150), (60, 118), (50, 84)])
con = 0.45 * field(N, 1, 8) + 0.35 * field(N, 30, 200) + 0.2 * field(N, 600, 1200)
pores = (field(N, 150, 400) > 0.82) * -0.25
save(np.clip(con + pores, 0, 1), "concrete-board-marked", [(90, 125), (90, 123), (88, 118)])
wash = field(N, 1, 6); edge = np.abs(np.gradient(field(N, 2, 10))[0]) * 30
save(np.clip(0.8 * wash + edge, 0, 1), "watercolour-wash-sky", [(-60, 236), (-40, 236), (-10, 238)])
tg = field(N, 2, 40, aniso=(0.04, 1)); rings = 0.5 + 0.5 * np.sin(tg * 60)
save(0.6 * rings + 0.4 * field(N, 100, 600, aniso=(0.05, 1)), "timber-grain-light", [(70, 160), (60, 125), (45, 88)])
grass = 0.6 * field(N, 60, 500, aniso=(0.25, 1)) + 0.4 * field(N, 2, 20)
save(grass, "grass-soft-plan", [(90, 110), (90, 135), (60, 85)])
# halftone overlay (PNG, transparent)
h = np.zeros((N, N), np.uint8); im = Image.fromarray(h, "L"); dr = ImageDraw.Draw(im)
step = 24
for y in range(0, N, step):
    for x in range(0, N, step):
        r = 3 + 5 * (0.5 + 0.5 * np.sin(x / 300) * np.cos(y / 260))
        dr.ellipse((x - r, y - r, x + r, y + r), fill=255)
rgba = Image.merge("RGBA", (Image.new("L", (N, N), 27),) * 3 + (im.point(lambda v: v * 0.35),))
rgba.save(os.path.join(T, "halftone-overlay.png"), optimize=True)
# pencil hatch overlay
im = Image.new("L", (N, N), 0); dr = ImageDraw.Draw(im)
for i in range(-N, N, 9):
    j = rng.integers(-2, 3); dr.line((i + j, 0, i + N + j, N), fill=int(rng.integers(90, 200)), width=1)
im = im.filter(ImageFilter.GaussianBlur(0.6))
Image.merge("RGBA", (Image.new("L", (N, N), 40),) * 3 + (im.point(lambda v: v * 0.5),)).save(os.path.join(T, "pencil-hatch-overlay.png"), optimize=True)

# brush tips: black on transparent, 1000 px
def tip(name, draw):
    im = Image.new("L", (1000, 1000), 0); draw(ImageDraw.Draw(im), im)
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    Image.merge("RGBA", (Image.new("L", im.size, 0),) * 3 + (im,)).save(os.path.join(B, name + ".png"), optimize=True)
def grass_tuft(d, im):
    for _ in range(70):
        x0 = 500 + rng.normal(0, 90); h = rng.uniform(250, 700); lean = rng.normal(0, 120)
        pts = [(x0 + lean * t * t, 950 - h * t) for t in np.linspace(0, 1, 20)]
        d.line(pts, fill=int(rng.integers(150, 255)), width=int(rng.integers(3, 8)))
def shrub(d, im):
    for _ in range(260):
        a = rng.uniform(0, 2 * np.pi); r = abs(rng.normal(0, 210)); x, y = 500 + r * np.cos(a), 520 + r * np.sin(a) * 0.8
        s = rng.uniform(15, 55); d.ellipse((x - s, y - s, x + s, y + s), fill=int(rng.integers(120, 255)))
def canopy(d, im):
    for k in range(18):
        a = k / 18 * 2 * np.pi; r = 330 + rng.normal(0, 25)
        x, y = 500 + r * np.cos(a), 500 + r * np.sin(a); d.ellipse((x - 150, y - 150, x + 150, y + 150), fill=200)
    d.ellipse((260, 260, 740, 740), fill=200); d.ellipse((488, 488, 512, 512), fill=0)
def cloud(d, im):
    for _ in range(40):
        x = 500 + rng.normal(0, 200); y = 560 + rng.normal(0, 60); s = rng.uniform(70, 170)
        d.ellipse((x - s, y - s * 0.8, x + s, y + s * 0.8), fill=int(rng.integers(60, 140)))
def speckle(d, im):
    for _ in range(900):
        x, y = rng.uniform(50, 950, 2); s = rng.uniform(1, 6); d.ellipse((x - s, y - s, x + s, y + s), fill=int(rng.integers(80, 255)))
def dry_stroke(d, im):
    for k in range(60):
        y = 380 + k * 4 + rng.normal(0, 2); x0, x1 = 80 + rng.uniform(0, 60), 920 - rng.uniform(0, 120)
        segs = np.linspace(x0, x1, 30)
        for a, b2 in zip(segs[:-1], segs[1:]):
            if rng.random() > 0.15: d.line((a, y, b2, y + rng.normal(0, 1)), fill=int(rng.integers(120, 255)), width=3)
for n, f in (("grass-tuft", grass_tuft), ("shrub", shrub), ("tree-canopy-plan", canopy), ("soft-cloud", cloud), ("grain-speckle", speckle), ("dry-brush-stroke", dry_stroke)):
    tip(n, f)

# cut-out figures: soft grey silhouettes, transparent
def figure(name, parts, w=400, h=1000, col=(70, 68, 64)):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for kind, xy in parts:
        (d.ellipse if kind == "e" else d.polygon)(xy, fill=col + (235,))
    im.filter(ImageFilter.GaussianBlur(0.8)).save(os.path.join(F, name + ".png"), optimize=True)
figure("person-standing", [("e", (160, 20, 240, 110)), ("p", [(130, 130), (270, 130), (262, 520), (240, 990), (205, 990), (200, 600), (195, 990), (160, 990), (138, 520)])])
figure("person-walking", [("e", (165, 20, 245, 110)), ("p", [(140, 130), (270, 130), (268, 520), (330, 980), (290, 990), (205, 620), (120, 990), (80, 975), (140, 520)])])
figure("person-sitting", [("e", (140, 120, 220, 210)), ("p", [(110, 230), (250, 230), (250, 560), (380, 580), (370, 990), (330, 990), (320, 660), (120, 640)])], w=400, h=1000)
figure("child", [("e", (170, 300, 240, 375)), ("p", [(150, 390), (260, 390), (255, 690), (240, 990), (210, 990), (205, 760), (200, 990), (170, 990), (155, 690)])])
figure("cyclist", [("e", (330, 40, 400, 110)), ("p", [(300, 130), (390, 140), (420, 420), (300, 430)]), ("p", [(300, 420), (520, 420), (500, 460), (310, 470)])], w=800, h=800)
d = ImageDraw.Draw(im := Image.open(os.path.join(F, "cyclist.png")))
for cx in (200, 600): d.ellipse((cx - 170, 450, cx + 170, 790), outline=(70, 68, 64, 235), width=14)
im.save(os.path.join(F, "cyclist.png"), optimize=True)
# soft contact shadow
im = Image.new("L", (800, 200), 0); ImageDraw.Draw(im).ellipse((60, 60, 740, 140), fill=150)
im = im.filter(ImageFilter.GaussianBlur(28))
Image.merge("RGBA", (Image.new("L", im.size, 0),) * 3 + (im,)).save(os.path.join(F, "soft-ground-shadow.png"), optimize=True)
print("ok")
