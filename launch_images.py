"""Launch images for One Board, One Question (1080x1080 post, 1080x1920 story). Usage: python3 launch_images.py FONTS BOARD_JPG OUT"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FONTS, BOARD, OUT = sys.argv[1:4]
F = lambda s, w: ImageFont.truetype(os.path.join(FONTS, f"Inter-{w}.ttf"), s)
BG = (18, 18, 17); INK = (241, 239, 234); ACC = (224, 122, 79); GREY = (168, 164, 156)
def wrap(d, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur]
def make(W, H, name):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    for y in range(0, H, 16):
        for x in range(0, W, 16): d.point((x, y), fill=(42, 40, 38))
    pad = 80
    d.text((pad, pad), "ARC PLATFORM0 · EVERY MONDAY", font=F(26, "SemiBold"), fill=ACC)
    y = pad + 60
    for line in wrap(d, "One board. One question.", F(96 if W == H else 110, "Bold"), W - 2 * pad):
        d.text((pad, y), line, font=F(96 if W == H else 110, "Bold"), fill=INK); y += 104 if W == H else 120
    b = Image.open(BOARD).convert("RGB"); bh = int(H * (0.42 if W == H else 0.45)); b = b.resize((int(b.width * bh / b.height), bh))
    sh = Image.new("RGBA", (b.width + 60, b.height + 60), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((30, 40, b.width + 30, b.height + 40), fill=(0, 0, 0, 170))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    if W == H: bx = W - pad - b.width; by = y + 30
    else: bx = (W - b.width) // 2; by = y + 40
    im.paste(sh, (bx - 30, by - 30), sh); im.paste(b, (bx, by))
    d.ellipse((bx + b.width // 2 - 11, by - 14, bx + b.width // 2 + 11, by + 8), fill=ACC)
    qx, qy, qw = (pad, by + 20, bx - pad - 40) if W == H else (pad, by + b.height + 60, W - 2 * pad)
    bubble = "My tutor says the entrance is unclear. Where would you enter from this plan?"
    lines = wrap(d, bubble, F(30, "Medium"), qw - 40)
    bh2 = 40 + len(lines) * 42
    d.rounded_rectangle((qx, qy, qx + qw, qy + bh2), 18, fill=(36, 34, 31), outline=ACC, width=2)
    for i, l in enumerate(lines): d.text((qx + 22, qy + 22 + i * 42), l, font=F(30, "Medium"), fill=INK)
    ry = qy + bh2 + 30
    for t in ("I noticed...", "You could test..."):
        d.rounded_rectangle((qx, ry, qx + qw * 0.8, ry + 64), 32, fill=(36, 34, 31)); d.text((qx + 26, ry + 15), t, font=F(28, "Regular"), fill=GREY); ry += 82
    foot = "Post one image, one sentence and one question. Free templates at arcplatform0.com"
    fy = H - pad - 70
    for i, l in enumerate(wrap(d, foot, F(28, "Regular"), W - 2 * pad)): d.text((pad, fy + i * 38), l, font=F(28, "Regular"), fill=GREY)
    im.save(os.path.join(OUT, name), quality=90)
make(1080, 1080, "launch-post-1080x1080.jpg"); make(1080, 1920, "launch-story-1080x1920.jpg"); print("ok")
