"""Build the completed A1 example board (fictional project) on the A1 portrait Hero layout.
Usage: python3 example_board.py SRC_DIR OUT_DIR"""
import sys, os, math
SRC = sys.argv[1] if __name__ == "__main__" else os.environ["KIT_SRC"]
sys.path.insert(0, SRC)
import layouts
from layouts import COLOURS
import render
from render import PT, layout_text, pdf_text, fontname
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.pdfbase import pdfmetrics

def hx(h):
    h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
INK = hx('1b1b1b'); GREY = hx('6e6b66'); ACC = hx('b4532a'); PH = hx('e7e4de'); PAPER = (1, 1, 1)
GROUND = hx('ece8e1'); ROAD = hx('d9d4cb'); BRICK = hx('cdbfac'); BRICK2 = hx('ab9c88'); ROOF = hx('f2eee7')
GLASS = hx('b9c6c8'); TIMBER = hx('c99c6c'); TIMBER2 = hx('a77b4f'); SHADE = hx('9c958b'); LEAF = hx('a9b39a'); LEAF2 = hx('8e9a80')
SUN = hx('e9b44c')

class D:
    def __init__(s, c, H, box, bg=PAPER, k=1.0):
        s.c, s.H, s.k = c, H, k
        s.bx, s.by, s.w, s.h = box
        s.w, s.h = s.w / k, s.h / k
        c.saveState()
        p = c.beginPath(); p.rect(s.bx * PT, (H - s.by - s.h * k) * PT, s.w * k * PT, s.h * k * PT)
        c.clipPath(p, stroke=0, fill=0)
        s.rect(0, 0, s.w, s.h, fill=bg)
    def done(s): s.c.restoreState()
    def P(s, x, y): return ((s.bx + x * s.k) * PT, (s.H - s.by - y * s.k) * PT)
    def poly(s, pts, fill=None, stroke=None, lw=0.35, dash=None, close=True):
        c = s.c; p = c.beginPath()
        x, y = s.P(*pts[0]); p.moveTo(x, y)
        for q in pts[1:]: p.lineTo(*s.P(*q))
        if close: p.close()
        if fill: c.setFillColorRGB(*fill)
        if stroke: c.setStrokeColorRGB(*stroke); c.setLineWidth(lw * s.k * PT)
        c.setDash(*(dash if dash else ([], 0)))
        c.drawPath(p, stroke=1 if stroke else 0, fill=1 if fill else 0)
        c.setDash([], 0)
    def line(s, a, b, stroke=INK, lw=0.35, dash=None): s.poly([a, b], stroke=stroke, lw=lw, dash=dash, close=False)
    def rect(s, x, y, w, h, fill=None, stroke=None, lw=0.35, dash=None):
        s.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], fill, stroke, lw, dash)
    def circle(s, x, y, r, fill=None, stroke=None, lw=0.35):
        c = s.c; X, Y = s.P(x, y)
        if fill: c.setFillColorRGB(*fill)
        if stroke: c.setStrokeColorRGB(*stroke); c.setLineWidth(lw * s.k * PT)
        c.circle(X, Y, r * s.k * PT, stroke=1 if stroke else 0, fill=1 if fill else 0)
    def ellipse(s, x, y, rx, ry, fill=None, stroke=None, lw=0.35):
        c = s.c; X1, Y1 = s.P(x - rx, y + ry); X2, Y2 = s.P(x + rx, y - ry)
        if fill: c.setFillColorRGB(*fill)
        if stroke: c.setStrokeColorRGB(*stroke); c.setLineWidth(lw * s.k * PT)
        c.ellipse(X1, Y1, X2, Y2, stroke=1 if stroke else 0, fill=1 if fill else 0)
    def text(s, t, x, y, size=9, weight='Medium', col=INK, anchor='l', caps=False, track=0):
        c = s.c; t = t.upper() if caps else t; size = size * s.k
        f = f'Inter-{weight}'
        w = pdfmetrics.stringWidth(t, f, size) + track / 1000 * size * max(len(t) - 1, 0)
        X, Y = s.P(x, y)
        if anchor == 'c': X -= w / 2
        elif anchor == 'r': X -= w
        o = c.beginText(); o.setFont(f, size); o.setCharSpace(track / 1000 * size)
        o.setFillColorRGB(*col); o.setTextOrigin(X, Y); o.textLine(t); c.drawText(o)
    def person(s, x, y, hgt, col=INK):
        r = hgt * 0.085
        s.circle(x, y - hgt + r, r, fill=col)
        s.poly([(x - hgt * .12, y - hgt * .8), (x + hgt * .12, y - hgt * .8), (x + hgt * .09, y - hgt * .42),
                (x + hgt * .07, y), (x - hgt * .07, y), (x - hgt * .09, y - hgt * .42)], fill=col)
    def north(s, x, y, r=5):
        s.circle(x, y, r, stroke=INK, lw=0.3)
        s.poly([(x, y - r * 1.25), (x + r * .45, y + r * .55), (x, y + r * .25), (x - r * .45, y + r * .55)], fill=INK)
        s.text('N', x, y - r * 1.45, 7, 'SemiBold', anchor='c')

# ---------------- hero: axonometric from the west street, late afternoon ----------------
def hero(d):
    d.rect(0, 0, d.w, d.h, fill=hx('f6f3ee'))
    cA, sA = math.cos(math.radians(30)), math.sin(math.radians(30))
    S = 9.6; ox, oy = d.w * 0.55, d.h * 0.31
    def p(x, y, z=0): return (ox + (x - y) * cA * S, oy + ((x + y) * sA - z) * S)
    def face(pts, fill, stroke=INK, lw=0.3): d.poly([p(*q) for q in pts], fill, stroke, lw)
    # ground, street, pavement
    face([(-14, -6, 0), (34, -6, 0), (34, 30, 0), (-14, 30, 0)], GROUND, None)
    face([(-14, 20, 0), (34, 20, 0), (34, 30, 0), (-14, 30, 0)], ROAD, None)
    face([(-14, 18, 0), (34, 18, 0), (34, 20, 0), (-14, 20, 0)], hx('e2ddd4'), INK, 0.2)
    for x in range(-12, 34, 5):
        face([(x, 24.8, 0), (x + 2.5, 24.8, 0), (x + 2.5, 25.2, 0), (x, 25.2, 0)], PAPER, None)
    # neighbouring terrace (behind, to the north)
    face([(-12, 0, 0), (-1, 0, 0), (-1, 0, 7), (-12, 0, 7)], BRICK2)
    face([(-1, 0, 0), (-1, 13, 0), (-1, 13, 7), (-1, 0, 7)], BRICK2)
    face([(-12, 13, 0), (-1, 13, 0), (-1, 13, 7), (-12, 13, 7)], BRICK)
    face([(-12, 0, 7), (-1, 0, 7), (-1, 13, 7), (-12, 13, 7)], ROOF, INK, 0.3)
    for x in (-10, -6.5, -3.5):
        face([(x, 13, 1), (x + 1.6, 13, 1), (x + 1.6, 13, 2.8), (x, 13, 2.8)], GLASS, INK, 0.2)
        face([(x, 13, 4.2), (x + 1.6, 13, 4.2), (x + 1.6, 13, 6), (x, 13, 6)], GLASS, INK, 0.2)
    # shadow on the yard floor (sun from the west, high-ish)
    face([(1, 14, 0), (21, 14, 0), (21, 17.2, 0), (1, 17.2, 0)], SHADE, None)
    face([(21, 0, 0), (25.5, 0, 0), (25.5, 14, 0), (21, 14, 0)], hx('d8d2c8'), None)  # cast shadow east side
    # main volume x 0..22, y 0..14, z 0..9; recessed glazed front at y=14
    H1 = 9
    face([(22, 0, 0), (22, 14, 0), (22, 14, H1), (22, 0, H1)], BRICK2)          # south (right) face
    face([(0, 14, 0), (22, 14, 0), (22, 14, H1), (0, 14, H1)], BRICK)           # west front
    # ground floor glazing under the canopy
    face([(1.2, 14, 0), (20.8, 14, 0), (20.8, 14, 3.4), (1.2, 14, 3.4)], GLASS, INK, 0.25)
    for x in [1.2 + i * 2.45 for i in range(1, 8)]:
        d.line(p(x, 14, 0), p(x, 14, 3.4), INK, 0.2)
    face([(9.8, 14, 0), (12.2, 14, 0), (12.2, 14, 2.6), (9.8, 14, 2.6)], hx('8b9a9c'), INK, 0.3)  # door
    # upper windows
    for x in (1.5, 6.3, 11.1, 15.9):
        face([(x, 14, 5.1), (x + 3.6, 14, 5.1), (x + 3.6, 14, 7.9), (x, 14, 7.9)], GLASS, INK, 0.25)
        face([(x, 14, 5.1), (x + 3.6, 14, 5.1), (x + 3.6, 14, 4.85), (x, 14, 4.85)], hx('e9e3d9'), INK, 0.15)
    for z in (1.0, 2.0, 3.8, 4.4):  # a few brick courses on the south face
        pass
    # sawtooth roof
    face([(0, 0, H1), (22, 0, H1), (22, 14, H1), (0, 14, H1)], ROOF)
    for i in range(4):
        x0 = 1.5 + i * 5
        face([(x0, 1, H1), (x0 + 4, 1, H1), (x0 + 4, 1, H1 + 1.6), (x0, 1, H1 + 1.6)], hx('dcd6cc'))
        face([(x0, 1, H1 + 1.6), (x0 + 4, 1, H1 + 1.6), (x0 + 4, 13, H1 + 1.6), (x0, 13, H1 + 1.6)], hx('e4ded4'), INK, 0.25)
        face([(x0 + 4, 1, H1), (x0 + 4, 13, H1), (x0 + 4, 13, H1 + 1.6), (x0 + 4, 1, H1 + 1.6)], GLASS, INK, 0.25)
        face([(x0, 13, H1), (x0 + 4, 13, H1), (x0 + 4, 13, H1 + 1.6), (x0, 13, H1 + 1.6)], hx('e7e1d7'))
    # people in the shade, sitting on a bench along the glazing
    face([(3, 14, 0), (9, 14, 0), (9, 14.6, 0), (3, 14.6, 0)], TIMBER2, None)
    face([(3, 14.6, 0), (9, 14.6, 0), (9, 14.6, 0.45), (3, 14.6, 0.45)], TIMBER, INK, 0.2)
    face([(3, 14, 0.45), (9, 14, 0.45), (9, 14.6, 0.45), (3, 14.6, 0.45)], hx('dfb98d'), INK, 0.2)
    for (x, y, h) in ((4.2, 14.9, 1.25), (6.0, 15.0, 1.3), (14.5, 16.0, 1.75), (16.0, 15.6, 1.7), (18.4, 16.5, 1.6)):
        X, Y = p(x, y, 0); d.person(X, Y, h * S, hx('3a3835'))
    # canopy: slab z 3.6..4.1 from y 14 to 18.2, with timber fins at the street edge
    cz0, cz1, ye = 3.6, 4.15, 18.2
    fins = [0.6 + i * 1.4 for i in range(16)]
    for x in fins:  # fins behind slab edge
        face([(x, ye, 0.9), (x + 0.18, ye, 0.9), (x + 0.18, ye, cz0), (x, ye, cz0)], TIMBER2, INK, 0.15)
    face([(0, 14, cz1), (22, 14, cz1), (22, ye, cz1), (0, ye, cz1)], hx('e6d6c2'))       # top
    face([(0, ye, cz0), (22, ye, cz0), (22, ye, cz1), (0, ye, cz1)], TIMBER)              # fascia
    face([(22, 14, cz0), (22, ye, cz0), (22, ye, cz1), (22, 14, cz1)], TIMBER2)
    for x in (0.2, 21.6):  # two posts
        face([(x, ye - 0.3, 0), (x + 0.25, ye - 0.3, 0), (x + 0.25, ye - 0.3, cz0), (x, ye - 0.3, cz0)], TIMBER2, INK, 0.2)
    # person on the hot pavement
    X, Y = p(8, 19.2, 0); d.person(X, Y, 1.75 * S, INK)
    X, Y = p(27, 19.0, 0); d.person(X, Y, 1.7 * S, INK)
    # street trees
    for x in (-8, 26, 31):
        bx_, by_ = p(x, 21, 0); tx, ty = p(x, 21, 4.5)
        d.line((bx_, by_), (tx, ty + 6), hx('6b5a48'), 0.8)
        d.ellipse(tx, ty, 2.6 * S * 0.9, 2.0 * S * 0.9, fill=LEAF, stroke=LEAF2, lw=0.3)
    # sun and rays from the west (upper left)
    sx, sy = d.w * 0.06, d.h * 0.09
    d.circle(sx, sy, 13, fill=SUN)
    for tgt in ((2, 18.2, 4.1), (11, 18.2, 4.1), (20, 18.2, 4.1), (6, 19.4, 0), (24, 19.4, 0)):
        tx, ty = p(*tgt)
        a = math.atan2(ty - sy, tx - sx)
        d.line((sx + 17 * math.cos(a), sy + 17 * math.sin(a)), (tx, ty), ACC, 0.45, dash=([4, 3], 0))
    d.text('4 pm, June: sun from the west', sx - 12, sy - 17, 12, 'SemiBold', ACC)
    d.text('Pavement: 34 °C surface', p(27, 22, 0)[0] - 30, p(27, 22, 0)[1] + 16, 11, 'Medium', INK)
    X, Y = p(2, 16.5, 0)
    d.text('Shaded yard: 24 °C', X - 72, Y + 22, 11, 'SemiBold', INK)
    d.line((X - 22, Y + 18), (X + 8, Y - 2), INK, 0.3)
    d.text('Illustrative temperatures for the example', d.w - 6, d.h - 6, 9, 'Regular', GREY, anchor='r')

# ---------------- site plan 1:1250 ----------------
def site_plan(d):
    d.rect(0, 0, d.w, d.h, fill=GROUND)
    k = 0.8  # mm per metre at 1:1250
    # street running north-south on the west
    sx0 = 48
    d.rect(sx0, -5, 12 * k * 1.6, d.h + 10, fill=ROAD)
    d.text('MILL ST', sx0 + 9.5, d.h / 2 + 30, 7.5, 'Medium', GREY, anchor='c')
    # terraces east and west
    for y in range(4, int(d.h), 14):
        d.rect(6, y, 34, 11, fill=hx('cfc9bf'), stroke=hx('b9b2a6'), lw=0.2)
    for y in (4, 18):
        d.rect(sx0 + 22, y, 70, 11, fill=hx('cfc9bf'), stroke=hx('b9b2a6'), lw=0.2)
    for y in (96, 110):
        d.rect(sx0 + 22, y, 70, 11, fill=hx('cfc9bf'), stroke=hx('b9b2a6'), lw=0.2)
    # site
    x0, y0 = sx0 + 19.5, 36
    d.rect(x0, y0, 34 * k * 1.0 + 30, 52, stroke=ACC, lw=0.6, dash=([2, 1.2], 0))
    d.rect(x0 + 4.2, y0 + 4, 14 * k * 2.2 + 4, 22 * k * 2.0, fill=INK)        # building footprint
    d.rect(x0 + 0.8, y0 + 4, 3.4, 22 * k * 2.0, fill=TIMBER, stroke=INK, lw=0.2)  # canopy / yard
    d.text('SITE', x0 + 50, y0 + 49, 8, 'SemiBold', ACC)
    # trees
    for y in (12, 50, 88, 120):
        d.circle(sx0 + 18, y, 3, fill=LEAF, stroke=LEAF2, lw=0.2)
    # afternoon sun arc and arrow from the west
    cx, cy = x0 + 22, y0 + 26
    pts = [(cx + 46 * math.cos(math.radians(a)), cy + 46 * math.sin(math.radians(a))) for a in range(90, 200, 5)]
    d.poly(pts, stroke=SUN, lw=0.8, close=False, dash=([2, 1.5], 0))
    ax, ay = cx - 46, cy + 4
    d.line((ax + 2, ay), (x0 - 1, cy), ACC, 0.6)
    d.poly([(x0 - 1, cy), (x0 - 5, cy - 2), (x0 - 5, cy + 2)], fill=ACC)
    d.circle(cx - 46 + 1, cy + 4, 2.6, fill=SUN)
    d.text('4 PM SUN', 3, cy + 14, 8, 'SemiBold', ACC)
    d.north(d.w - 10, 14, 4.5)
    # scale bar 0-25 m at 1:1250 (25 m = 20 mm)
    bx, by = d.w - 34, d.h - 8
    for i in range(5):
        d.rect(bx + i * 4, by, 4, 1.6, fill=INK if i % 2 == 0 else PAPER, stroke=INK, lw=0.2)
    d.text('0', bx, by - 1.5, 6, 'Regular', INK, anchor='c'); d.text('25 m', bx + 20, by - 1.5, 6, 'Regular', INK, anchor='c')

# ---------------- concept diagram: observation -> drawing -> decision ----------------
def concept(d):
    d.rect(0, 0, d.w, d.h, fill=PAPER)
    cw = d.w / 3
    heads = ['1  Observe', '2  Test', '3  Decide']
    subs = [['West front is in full sun', 'from 2 pm. People wait', 'on a hot pavement.'],
            ['Pulling the door back', '4 m is not enough: low', 'sun still reaches it.'],
            ['Canopy plus a fin screen', 'shades the yard to', 'queue, sit and watch.']]
    for i in range(3):
        x = i * cw + 6
        gy = 74
        d.text(heads[i], x, 14, 12, 'SemiBold', ACC)
        d.line((x - 2, gy), (x + cw - 10, gy), INK, 0.5)
        if i == 0:
            d.rect(x + 22, gy - 36, 26, 36, fill=hx('d9d2c6'), stroke=INK, lw=0.4)
            d.person(x + 12, gy, 12, INK)
        elif i == 1:
            d.rect(x + 22, gy - 36, 26, 36, fill=hx('d9d2c6'), stroke=INK, lw=0.4)
            d.rect(x + 14, gy - 14, 8, 14, fill=PAPER, stroke=INK, lw=0.4, dash=([1.5, 1], 0))
            d.person(x + 18.5, gy, 12, INK)
        else:
            d.rect(x + 22, gy - 36, 26, 36, fill=hx('d9d2c6'), stroke=INK, lw=0.4)
            d.rect(x + 10, gy - 16, 12, 2.2, fill=TIMBER, stroke=INK, lw=0.3)
            for fx in (10.3, 12.6, 14.9):
                pass
            d.rect(x + 10, gy - 14, 0.9, 7, fill=TIMBER2)
            d.poly([(x + 10.5, gy - 13.8), (x + 22, gy - 13.8), (x + 22, gy), (x + 18, gy)], fill=SHADE)
            d.person(x + 17, gy, 12, INK)
        # sun rays
        for k in range(3):
            d.line((x + 1, gy - 52 + k * 7), (x + 20 if i else x + 21, gy - 30 + k * 7 if i == 0 else gy - 18 + k * 4), ACC, 0.4, dash=([2, 1.4], 0))
        d.circle(x + 1, gy - 52, 3, fill=SUN)
        if i < 2:
            d.poly([(x + cw - 9, 40), (x + cw - 5, 43), (x + cw - 9, 46)], fill=ACC)
        for j, s in enumerate(subs[i]):
            d.text(s, x, 86 + j * 5.2, 9, 'Regular', INK)
    d.text('Observation  >  drawing  >  design decision', 6, d.h - 6, 9, 'SemiBold', GREY)

# ---------------- long section AA 1:200 ----------------
def section(d):
    d.rect(0, 0, d.w, d.h, fill=PAPER)
    k = 5.0  # mm per m at 1:200
    gy = d.h - 22
    X = lambda m: 8 + m * k
    Y = lambda m: gy - m * k
    # ground with earth hatch
    d.rect(0, gy, d.w, 22, fill=hx('ddd7cd'))
    for i in range(-30, int(d.w), 4):
        d.line((i, gy + 22), (i + 22, gy), hx('c3bcb0'), 0.2)
    d.line((0, gy), (d.w, gy), INK, 0.6)
    # opposite terrace (elevation, grey) 0..6
    d.rect(X(0), Y(8), 6 * k, 8 * k, fill=hx('e4dfd7'), stroke=GREY, lw=0.25)
    # street 6..16, pavement 16..18, yard 18..22 (canopy), building 22..36, rear yard 36..44, neighbour 44..50
    d.text('STREET', X(11), gy + 6, 8, 'Medium', GREY, anchor='c')
    d.text('YARD', X(20), gy + 6, 8, 'SemiBold', INK, anchor='c')
    d.text('WORKSHOP', X(27), gy + 6, 8, 'SemiBold', INK, anchor='c')
    d.text('STORE', X(33.5), gy + 6, 8, 'SemiBold', INK, anchor='c')
    d.text('REAR YARD', X(40), gy + 6, 8, 'Medium', GREY, anchor='c')
    # shade on the yard floor
    d.rect(X(18.3), gy - 1.4, (22 - 18.3) * k, 1.4, fill=SHADE)
    t = 0.35
    # floors, roof, walls (poche)
    d.rect(X(22), Y(0.3), 14 * k, 0.3 * k, fill=INK)        # ground slab
    d.rect(X(22), Y(4.4), 14 * k, 0.35 * k, fill=INK)       # first floor
    d.rect(X(22), Y(9), 14 * k, 0.4 * k, fill=INK)          # roof
    d.rect(X(22) - t * k, Y(9), t * k, 9 * k, fill=INK)     # front wall upper part
    d.rect(X(22) - t * k, Y(9), t * k, (9 - 3.4) * k, fill=INK)
    d.rect(X(36), Y(9), t * k, 9 * k, fill=INK)             # rear wall
    d.rect(X(31), Y(4.4), 0.2 * k, 4.4 * k, fill=INK)       # internal wall
    # glazing under canopy
    d.line((X(22) - 0.9, Y(0.3)), (X(22) - 0.9, Y(3.4)), hx('6d8a8e'), 0.6)
    # sawtooth rooflights
    for i in range(3):
        x0 = 23 + i * 4.3
        d.poly([(X(x0), Y(9.4)), (X(x0), Y(11)), (X(x0 + 3.6), Y(9.4))], fill=hx('e1dbd1'), stroke=INK, lw=0.3)
        d.line((X(x0), Y(11)), (X(x0), Y(9.4)), hx('6d8a8e'), 0.8)
    # canopy: slab 18..22 at 3.6..4.1, fin at the edge
    d.rect(X(18), Y(4.1), 4 * k, 0.5 * k, fill=TIMBER, stroke=INK, lw=0.3)
    d.rect(X(18), Y(3.6), 0.15 * k, 2.6 * k, fill=TIMBER2)
    # rear neighbour
    d.rect(X(44), Y(7), 6 * k, 7 * k, fill=hx('e4dfd7'), stroke=GREY, lw=0.25)
    # people
    for m, h in ((19.2, 1.3), (20.5, 1.75), (25, 1.7), (28, 1.75), (33, 1.7), (14.5, 1.75)):
        d.person(X(m), gy - (0.3 * k if 22 <= m <= 36 else 0), h * k, INK if m < 18 or m > 22 else hx('3a3835'))
    # bench
    d.rect(X(21.2), gy - 0.45 * k, 0.6 * k, 0.45 * k, fill=TIMBER2)
    # 4 pm sun line, 35 degrees, grazing the canopy edge
    a = math.radians(35)
    ex, ey = X(18), Y(3.6)
    L = 120
    d.line((ex - L * math.cos(a), ey - L * math.sin(a)), (ex + (gy - ey) / math.tan(a), gy), ACC, 0.5, dash=([3, 2], 0))
    d.text('4 pm sun, 35°', ex - 70, ey - 44, 9, 'SemiBold', ACC)
    # level markers
    for lv, lab in ((0, '+0.00'), (4.4, '+4.40'), (9, '+9.00')):
        d.line((X(36) + 3, Y(lv)), (X(36) + 14, Y(lv)), INK, 0.25)
        d.poly([(X(36) + 3, Y(lv)), (X(36) + 5.5, Y(lv) - 2.2), (X(36) + 0.5, Y(lv) - 2.2)], fill=INK)
        d.text(lab, X(36) + 15, Y(lv) + 1.2, 8, 'Regular', INK)
    # scale bar 0..10 m (10 m = 50 mm)
    bx, by = d.w - 60, 10
    for i in range(5):
        d.rect(bx + i * 10, by, 10, 1.6, fill=INK if i % 2 == 0 else PAPER, stroke=INK, lw=0.2)
    for i, lab in ((0, '0'), (5, '5'), (10, '10 m')):
        d.text(lab, bx + i * 5, by - 1.5, 6, 'Regular', INK, anchor='c')
    d.text('A', 4, gy - 50, 9, 'Bold', ACC); d.text('A', d.w - 6, gy - 50, 9, 'Bold', ACC, anchor='r')

# ---------------- ground floor plan 1:200 ----------------
def plan(d):
    d.rect(0, 0, d.w, d.h, fill=PAPER)
    k = 5.0
    x0, y0 = 14, 8  # top-left: north is up, street on the left (west)
    W, Dp = 14, 22   # building depth E-W 14 m, length N-S 22 m
    bx = x0 + 4 * k + 8  # yard 4 m in front of the building
    # street strip
    d.rect(0, 0, x0 + 4, d.h, fill=ROAD)
    d.text('STREET', x0 - 4, d.h / 2 + 10, 6, 'Medium', GREY, anchor='c')
    # yard + canopy (dashed)
    d.rect(bx - 4 * k, y0, 4 * k, Dp * k, fill=hx('efe9df'))
    d.rect(bx - 4 * k, y0, 4 * k, Dp * k, stroke=INK, lw=0.25, dash=([1.5, 1], 0))
    for i in range(16):
        d.rect(bx - 4 * k, y0 + 1 + i * 6.9, 0.9, 1.6, fill=TIMBER2)
    # walls
    t = 1.6
    d.rect(bx, y0, W * k, t, fill=INK); d.rect(bx, y0 + Dp * k - t, W * k, t, fill=INK)
    d.rect(bx + W * k - t, y0, t, Dp * k, fill=INK)
    # front glazing with door gap
    d.rect(bx, y0, 0.8, Dp * k * 0.43, fill=hx('6d8a8e')); d.rect(bx, y0 + Dp * k * 0.57, 0.8, Dp * k * 0.43, fill=hx('6d8a8e'))
    # internal walls
    ix = bx + 9 * k
    d.rect(ix, y0, 0.8, Dp * k, fill=INK)
    d.rect(ix, y0 + 7 * k, W * k - 9 * k, 0.8, fill=INK)
    d.rect(ix, y0 + 12 * k, W * k - 9 * k, 0.8, fill=INK)
    d.rect(ix, y0 + 16 * k, W * k - 9 * k, 0.8, fill=INK)
    for gy_ in (y0 + 3 * k, y0 + 9 * k, y0 + 14 * k, y0 + 19 * k):  # door gaps
        d.rect(ix - 0.1, gy_, 1.0, 4.5, fill=PAPER)
    # stair
    for i in range(9):
        d.line((ix + 3 + i * 2.2, y0 + 17 * k + 1), (ix + 3 + i * 2.2, y0 + Dp * k - 3), INK, 0.2)
    # benches
    d.rect(bx - 3.4, y0 + 10, 3, 30, fill=TIMBER2)
    # entrance arrow
    ey = y0 + Dp * k / 2
    d.line((x0 - 6, ey), (bx - 2, ey), ACC, 0.6)
    d.poly([(bx - 1, ey), (bx - 5, ey - 2.2), (bx - 5, ey + 2.2)], fill=ACC)
    # room numbers
    for n, (x, y) in {1: (bx - 2 * k, y0 + 4 * k), 2: (bx + 4.5 * k, y0 + 11 * k), 3: (ix + 2.5 * k, y0 + 3.5 * k),
                      4: (ix + 2.5 * k, y0 + 9.5 * k), 5: (ix + 2.5 * k, y0 + 14 * k), 6: (ix + 2.5 * k, y0 + 19 * k)}.items():
        d.circle(x, y, 2.6, fill=PAPER, stroke=INK, lw=0.3)
        d.text(str(n), x, y + 1.2, 6.5, 'SemiBold', INK, anchor='c')
    # key
    key = ['1 Shaded yard', '2 Repair workshop', '3 Tool library', '4 WC', '5 Office', '6 Stair']
    for i, s in enumerate(key):
        d.text(s, bx + 1, y0 + Dp * k + 6 + i * 0, 0, 'Regular', INK) if False else None
    d.rect(2, d.h - 15, 62, 14.5, fill=PAPER)
    d.text('1 Yard  2 Workshop  3 Tool library', 4, d.h - 9, 8, 'Regular', INK)
    d.text('4 WC  5 Office  6 Stair', 4, d.h - 3, 8, 'Regular', INK)
    d.north(d.w - 8, d.h - 12, 3.6)
    # section line A-A
    sy = y0 + 6 * k
    d.line((x0 - 10, sy), (bx + W * k + 5, sy), ACC, 0.35, dash=([4, 1.5, 1, 1.5], 0))
    d.text('A', bx + W * k + 6, sy + 1.6, 7, 'Bold', ACC)

# ---------------- detail 1:20, canopy edge ----------------
def detail(d):
    d.rect(0, 0, d.w, d.h, fill=PAPER)
    k = 50  # mm per m at 1:20 (scaled section of the canopy edge)
    ox, oy = 18, 24
    # CLT slab
    d.rect(ox, oy + 0.26 * k, 1.6 * k, 0.14 * k, fill=hx('e3c9a6'), stroke=INK, lw=0.35)
    for i in range(1, 5):
        d.line((ox, oy + 0.26 * k + i * 0.028 * k), (ox + 1.6 * k, oy + 0.26 * k + i * 0.028 * k), TIMBER2, 0.15)
    # tapered insulation + membrane
    d.poly([(ox, oy + 0.26 * k), (ox + 1.6 * k, oy + 0.26 * k), (ox + 1.6 * k, oy + 0.16 * k), (ox, oy + 0.10 * k)], fill=hx('f3eab4'), stroke=INK, lw=0.3)
    for i in range(14):
        xx = ox + 3 + i * 5.4
        d.line((xx, oy + 0.24 * k), (xx + 3, oy + 0.15 * k), hx('c8b870'), 0.2)
    d.poly([(ox, oy + 0.10 * k - 0.6), (ox + 1.6 * k, oy + 0.16 * k - 0.6), (ox + 1.6 * k, oy + 0.16 * k), (ox, oy + 0.10 * k)], fill=INK)
    # zinc fascia with drip
    fx = ox + 1.6 * k
    d.poly([(fx, oy + 0.08 * k), (fx + 2.2, oy + 0.08 * k), (fx + 2.2, oy + 0.47 * k), (fx + 4.5, oy + 0.50 * k), (fx + 4.0, oy + 0.52 * k), (fx, oy + 0.48 * k)], fill=hx('9aa3a6'), stroke=INK, lw=0.3)
    # glulam beam
    d.rect(ox + 1.05 * k, oy + 0.40 * k, 0.2 * k, 0.38 * k, fill=hx('d9b58a'), stroke=INK, lw=0.35)
    for i in range(1, 6):
        d.line((ox + 1.05 * k, oy + 0.40 * k + i * 0.063 * k), (ox + 1.25 * k, oy + 0.40 * k + i * 0.063 * k), TIMBER2, 0.15)
    # fin hanging off the beam
    d.rect(ox + 1.10 * k, oy + 0.78 * k, 0.1 * k, 0.55 * k, fill=TIMBER, stroke=INK, lw=0.35)
    d.line((ox + 1.15 * k, oy + 0.78 * k), (ox + 1.15 * k, oy + 1.33 * k), TIMBER2, 0.15)
    # leaders + numbers
    pts = [(ox + 0.4 * k, oy + 0.18 * k, 1), (ox + 0.8 * k, oy + 0.33 * k, 2), (fx + 2, oy + 0.3 * k, 3),
           (ox + 1.15 * k, oy + 0.6 * k, 4), (ox + 1.15 * k, oy + 1.1 * k, 5)]
    tx = {1: (ox + 0.4 * k, 8), 2: (ox + 0.25 * k, oy + 0.75 * k), 3: (d.w - 8, 8), 4: (ox + 0.55 * k, oy + 1.0 * k), 5: (d.w - 12, oy + 1.25 * k)}
    for (x, y, n) in pts:
        cx, cy = tx[n]
        d.line((x, y), (cx, cy), INK, 0.2)
        d.circle(cx, cy, 2.4, fill=PAPER, stroke=INK, lw=0.3)
        d.text(str(n), cx, cy + 1.1, 6, 'SemiBold', INK, anchor='c')
    key = ['1 Membrane on tapered insulation', '2 CLT canopy slab, 140 mm', '3 Zinc fascia with drip',
           '4 Glulam edge beam, 200 × 380', '5 Larch fin, 50 × 550, at 600 c/c']
    for i, s in enumerate(key):
        d.text(s, 4, d.h - 30 + i * 6, 8, 'Regular', INK)

def build(out_dir):
    fmt = layouts.a1_portrait()
    page = fmt['pages'][0]
    W, H = fmt['W'], fmt['H']
    over = {
        'Project 01 · Studio unit · 2026': 'Example board · Year 2 studio',
        'Project title': 'The Shaded Yard',
        'Your name': 'Example project by ARC Platform0',
        'Module code and tutor': 'Community repair workshop, 420 m²',
        'Site, city, country': 'Fictional corner site, northern UK town',
        'Scale of drawings': 'Drawings at 1:1250, 1:200 and 1:20',
        'Your name · Project title': 'ARC Platform0 · The Shaded Yard · example board',
        'Panel 1 of 3': 'Panel 1 of 3 · made with the free A1 Panel Kit',
        'Site plan 1:1250 · north up': 'Site plan 1:1250 · afternoon sun from the west',
        'Concept diagram · no scale': 'Concept diagram · from observation to decision',
        'Long section AA 1:200': 'Long section AA 1:200 · 4 pm sun in June',
        'Ground floor plan 1:200': 'Ground floor plan 1:200',
        'Detail 1:20': 'Canopy edge detail 1:20',
    }
    concept_txt = ("A repair workshop that gives its street a shaded front step. On site in June, the west "
                   "pavement was too hot to wait on after 2 pm, which is exactly when people bring things in "
                   "to be fixed. So the entrance is pulled back 4 m behind a timber canopy and fins. The "
                   "covered yard becomes the place to queue, sit and watch repairs through the glass. "
                   "The rest of the plan follows: workshop on the street, quiet rooms to the east.")
    drawers = {'Hero image · render, model photo or collage': hero, 'Site plan': site_plan, 'Concept diagram': concept,
               'Long section': section, 'Ground floor plan': plan, 'Detail': detail}
    pdf = os.path.join(out_dir, 'A1-example-board-The-Shaded-Yard.pdf')
    c = rl_canvas.Canvas(pdf, pagesize=(W * PT, H * PT))
    c.setTitle('ARC Platform0 · Example A1 board · The Shaded Yard'); c.setAuthor('ARC Platform0'); c.setCreator('ARC Platform0')
    c.setSubject('Example board made with the free A1 Panel Kit. Fictional project.')
    c.setFillColorRGB(1, 1, 1); c.rect(0, 0, W * PT, H * PT, 0, 1)
    for el in page['elements']:
        if el['kind'] == 'img':
            d = D(c, H, (el['x'], el['y'], el['w'], el['h']))
            drawers[el['label']](d); d.done()
        elif el['kind'] == 'text':
            paras = []
            for s, t in el['paras']:
                if t.startswith('Say the idea'): t = concept_txt
                paras.append((s, over.get(t, t)))
            pdf_text(c, H, layout_text(dict(el, paras=paras), fmt['styles'], 'example'))
    c.showPage(); c.save()
    print('warnings:', render.WARNINGS)
    return pdf

if __name__ == '__main__':
    OUT = sys.argv[2]
    os.makedirs(OUT, exist_ok=True)
    print(build(OUT))
