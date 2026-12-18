"""Site Analysis and Concept Kit: 4-page A3 worked example (fictional project, The Shaded Yard).
Usage: KIT_SRC=src python3 worked_example.py OUT_PDF BOARD_JPG"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import example_board as eb
from example_board import D, INK, GREY, ACC, PH, PAPER, GROUND, ROAD, SHADE, SUN, TIMBER, TIMBER2, LEAF, LEAF2, hx
from render import PT, layout_text, pdf_text
from layouts import A3_STYLES
from reportlab.pdfgen import canvas as rl_canvas
OUT, BOARD = sys.argv[1:3]
W, H = 420, 297
LAT = 53.5

def sun(hour, lat=LAT, decl=23.44):
    h = math.radians(15 * (hour - 12)); p = math.radians(lat); dl = math.radians(decl)
    alt = math.asin(math.sin(p) * math.sin(dl) + math.cos(p) * math.cos(dl) * math.cos(h))
    caz = (math.sin(dl) - math.sin(alt) * math.sin(p)) / (math.cos(alt) * math.cos(p))
    az = math.degrees(math.acos(max(-1, min(1, caz))))
    if hour > 12: az = 360 - az
    return math.degrees(alt), az

def T(c, box, paras):
    x, y, w, h = box
    pdf_text(c, H, layout_text(dict(kind="text", x=x, y=y, w=w, h=h, paras=paras), A3_STYLES, "worked"))

def header(c, n, title, lead):
    T(c, (15, 15, 300, 40), [("Label", f"Worked example · step {n} of 4 · The Shaded Yard (fictional)"), ("Title", title)])
    T(c, (15, 47, 250, 20), [("Body", lead)])
    T(c, (15, 287, 200, 4), [("Footer", "ARC Platform0 · Site Analysis and Concept Kit · worked example")])
    T(c, (205, 287, 200, 4), [("Footer", f"{n:02d} / 04")]) if False else None
    c.setFont("Inter-Medium", 6); c.setFillColorRGB(*GREY); c.drawRightString(405 * PT, (H - 287 - 3) * PT, f"{n:02d} / 04")

def hull(pts):
    pts = sorted(set(pts))
    def cross(o, a, b): return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]

def table(c, x, y, cols, rows, size=7.5, lead=3.6, head=True):
    """cols: list of widths mm; rows: list of lists of strings (wrapped)."""
    from render import wrap
    st = dict(weight="Regular", size=size, leading=size * 1.35, tracking=0, caps=False, colour="ink", after=0)
    sth = dict(st, weight="SemiBold")
    yy = y
    for ri, r in enumerate(rows):
        s = sth if (head and ri == 0) else st
        cells = [wrap(t, s, (w - 3) * PT) for t, w in zip(r, cols)]
        nl = max(len(cl) for cl in cells)
        xx = x
        for cl, w in zip(cells, cols):
            for li, line in enumerate(cl):
                c.setFont(f"Inter-{s['weight']}", size); c.setFillColorRGB(*INK)
                c.drawString(xx * PT, (H - yy - 4 - li * lead) * PT, line)
            xx += w
        yy += nl * lead + 3
        c.setStrokeColorRGB(*(INK if ri == 0 and head else PH)); c.setLineWidth(0.5 if ri == 0 else 0.4)
        c.line(x * PT, (H - yy + 0.5) * PT, (x + sum(cols)) * PT, (H - yy + 0.5) * PT)
    return yy

# ---------- page 1: observe ----------
def page1(c):
    header(c, 1, "Observe", "Go to the site at different times and write down what you see, with the time next to every note. Here the student noticed people waiting outside, in full sun, in the afternoon.")
    d = D(c, H, (15, 68, 178 * 1.15, 128.6 * 1.15), k=1.15); eb.site_plan(d); d.done()
    T(c, (15, 68 + 148 + 3, 205, 6), [("Caption", "Site plan 1:1250 at A3 · the site is on the east side of Mill Street, facing west")])
    rows = [["Time", "Where", "What I saw", "So what?"],
            ["10 am", "Front pavement", "Cool and shaded by the street trees. Two people passing, nobody waiting.", "Mornings are fine as they are."],
            ["1 pm", "Whole street", "Sun almost overhead. Little shade anywhere on either side.", "Shade at midday must come from above."],
            ["4 pm", "Site frontage", "Full sun on the west side. Pavement too hot to stand on for long. Three people waited with bags of things to repair.", "The entrance needs shade in the afternoon, when people arrive."],
            ["5.30 pm", "Café opposite", "All the café tables are pulled under its awning.", "Given the choice, people pick shade."]]
    yy = table(c, 232, 70, [20, 30, 70, 53], rows)
    T(c, (232, yy + 6, 173, 30), [("Subheading", "Tip"), ("Body", "Notes beat photos. A photo shows what the site looked like. A note says what mattered and when.")])
    # quick sketch of the hot pavement
    d = D(c, H, (232, yy + 34, 173, 230 - yy - 34 + 30), bg=hx('f6f3ee'))
    gy = d.h - 10
    d.line((0, gy), (d.w, gy), INK, 0.5)
    d.rect(d.w * 0.55, gy - 45, 60, 45, fill=hx('d9d2c6'), stroke=INK, lw=0.4)
    for i, x in enumerate((d.w * 0.30, d.w * 0.38, d.w * 0.45)):
        d.person(x, gy, 15 - i, INK)
    d.circle(14, 14, 7, fill=SUN)
    for k in range(4):
        d.line((22, 16 + k * 6), (d.w * 0.55 - 2, gy - 30 + k * 7), ACC, 0.45, dash=([2, 1.4], 0))
    d.text("4 pm · people wait in the sun", 4, gy + 7, 8, "SemiBold", INK)
    d.done()
    T(c, (232, 280, 173, 5), [("Caption", "Observations are illustrative, for a fictional site.")])

# ---------- page 2: draw ----------
def shadow_plan(d, hour):
    alt, az = sun(hour)
    k = 2.6  # mm per m
    ox, oy = 52, 6
    X = lambda m: ox + m * k
    Y = lambda m: oy + m * k
    d.rect(0, 0, d.w, d.h, fill=GROUND)
    d.rect(X(-16), 0, 20 * k, d.h, fill=ROAD)
    d.rect(X(4), 0, 4 * k, d.h, fill=hx('e2ddd4'))
    blocks = [((-30, -16, 0, 34), 8), ((8, 22, 2, 24), 9)]  # (x0,x1,y0,y1), height ; y down = south
    L = lambda h: h / math.tan(math.radians(alt))
    a = math.radians(az + 180)  # shadow direction (from north, clockwise)
    dx, dy = math.sin(a), -math.cos(a)  # plan: x east, y south (down)
    for (x0, x1, y0, y1), h in blocks:
        pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        sh = pts + [(px + dx * L(h), py + dy * L(h)) for px, py in pts]
        d.poly([(X(px), Y(py)) for px, py in hull(sh)], fill=hx('b8b0a4'))
    for (x0, x1, y0, y1), h in blocks:
        d.rect(X(x0), Y(y0), (x1 - x0) * k, (y1 - y0) * k, fill=INK if x0 > 0 else hx('8f887d'))
    for ty in (4, 16, 28):
        d.circle(X(2), Y(ty), 2.2 * k, fill=LEAF, stroke=LEAF2, lw=0.2)
    # entrance zone
    d.rect(X(4), Y(10), 4 * k, 6 * k, stroke=ACC, lw=0.6, dash=([1.6, 1], 0))
    d.north(d.w - 8, 10, 3.6)
    # is the entrance zone centre in shade? test the point (6,13) against the shadow hulls
    def inside(poly, p):
        n = len(poly); s = 0
        for i in range(n):
            (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
            cr = (x2 - x1) * (p[1] - y1) - (y2 - y1) * (p[0] - x1)
            if cr != 0: s += 1 if cr > 0 else -1
        return abs(s) == n
    shaded = False
    for (x0, x1, y0, y1), h in blocks:
        pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        sh = hull(pts + [(px + dx * L(h), py + dy * L(h)) for px, py in pts])
        if inside(sh, (6, 13)): shaded = True
    return alt, az, shaded

def page2(c):
    header(c, 2, "Draw", "Turn the notes into a drawing that someone who has never been there can read. Three shadow plans show when the entrance zone (dashed) is in sun.")
    res = []
    for i, (hr, lab) in enumerate(((10, "10 am"), (13, "1 pm"), (16, "4 pm"))):
        x = 15 + i * 132
        d = D(c, H, (x, 72, 126, 120)); alt, az, sh = shadow_plan(d, hr); d.done()
        res.append((lab, alt, az, sh))
        T(c, (x, 196, 126, 20), [("Subheading", lab + (" · entrance zone in shade" if sh else " · entrance zone in sun")),
                                  ("Caption", f"Sun {alt:.0f}° above the horizon, from {az:.0f}° (clockwise from north). Not to scale.")])
    # morning zone in tree shade note (trees not in the geometric test)
    T(c, (15, 222, 190, 50), [("Subheading", "What the drawing shows"),
        ("Body", "In the morning and at midday, the street trees and the building keep the entrance zone cool enough. From about 3 pm the low western sun reaches it, which is exactly when most people arrive with repairs.")])
    T(c, (215, 222, 190, 50), [("Subheading", "Do this for your site"),
        ("Body", "Pick the 3 times that matter for your brief, not just noon. Use a sun-path tool or your modelling software's sun settings for your real location and date."),
        ("Caption", f"Sun angles here are calculated for {LAT}° N on 21 June, solar time, for a fictional site.")])
    return res

# ---------- page 3: test ----------
def section_option(d, opt):
    """A: building on the site edge. B: building set back 4 m behind a canopy at 3.6 m.
    C: as B plus a timber fin screen hanging to 0.9 m above the ground."""
    alt = sun(16)[0]
    k = 6.0
    gy = d.h - 16
    X = lambda m: 6 + m * k
    Y = lambda m: gy - m * k
    d.rect(0, gy, d.w, 16, fill=hx('ddd7cd')); d.line((0, gy), (d.w, gy), INK, 0.5)
    edge = 4.0                      # site edge (back of pavement)
    door = edge if opt == "A" else edge + 4
    d.rect(X(door), Y(9), 10 * k, 9 * k, fill=hx('e7e1d7'), stroke=INK, lw=0.4)
    d.line((X(door), Y(4.4)), (X(door + 10), Y(4.4)), INK, 0.3)
    d.line((X(door) - 0.3, Y(0)), (X(door) - 0.3, Y(3.4)), hx('6d8a8e'), 1.0)
    t = math.tan(math.radians(alt))
    if opt == "A":
        hx_, hy_ = door, 1.6
        hit = door
    else:
        d.rect(X(edge), Y(4.1), 4 * k, 0.5 * k, fill=TIMBER, stroke=INK, lw=0.3)
        eh = 3.6 if opt == "B" else 0.9
        if opt == "C":
            d.rect(X(edge), Y(3.6), 0.25 * k, (3.6 - 0.9) * k, fill=TIMBER2)
        hit = edge + eh / t
        hx_, hy_ = (hit, 0) if hit < door else (door, (hit - door) * t)
        eX, eY = edge, eh
    d.rect(X(door - 1.0), gy - 0.45 * k, 0.6 * k, 0.45 * k, fill=TIMBER2)
    d.person(X(door - 0.7), gy, 1.3 * k, INK)
    d.person(X(door - 2.2), gy, 1.75 * k, INK)
    L = 75
    tx, ty = X(hx_), Y(hy_)
    x0, y0 = tx - L * math.cos(math.radians(alt)), ty - L * math.sin(math.radians(alt))
    d.line((x0, y0), (tx, ty), ACC, 0.6, dash=([2.5, 1.5], 0))
    shade = max(0.0, door - hit) if opt != "A" else 0.0
    if shade > 0:
        d.rect(X(hit), gy - 1.2, shade * k, 1.2, fill=SHADE)
    d.circle(x0, y0, 3.5, fill=SUN)
    return alt, shade, (hit - edge) if opt != "A" else 0.0

def page3(c):
    header(c, 3, "Test", "Try more than one answer, and test each against the observation. Each section shows the 4 pm sun grazing the edge of the shade.")
    opts = [("A", "Build up to the pavement", "The door opens straight onto the street."),
            ("B", "Set the door back behind a 4 m canopy", "Canopy underside at 3.6 m."),
            ("C", "Canopy plus a fin screen", "Timber fins hang from the canopy edge to 0.9 m above the ground.")]
    results = []
    for i, (o, t, sub) in enumerate(opts):
        x = 15 + i * 132
        d = D(c, H, (x, 72, 126, 105), bg=hx('fbfaf7')); alt, shade, reach = section_option(d, o); d.done()
        results.append((o, shade, reach))
        T(c, (x, 181, 126, 16), [("Subheading", f"Option {o}: {t}"), ("Caption", sub)])
    alt = sun(16)[0]
    rows = [["", "Option A", "Option B", "Option C"],
            ["Shaded floor at the door, 4 pm", "None", f"{results[1][1]:.1f} m" if results[1][1] > 0.05 else "None: the sun reaches the door", f"{results[2][1]:.1f} m of the 4 m yard"],
            ["Site area given to the yard", "0 m²", "88 m² (22 m × 4 m)", "88 m² (22 m × 4 m)"],
            ["What the street gets", "Nothing new", "A deeper doorway", "A covered yard to queue, sit and watch"],
            ["Verdict", "Fails the observation", "Fails: low west sun gets under the canopy", "Passes. Costs a canopy and screen"]]
    yy = table(c, 15, 202, [100, 70, 110, 110], rows, size=8, lead=3.9)
    T(c, (15, yy + 5, 390, 20), [("Body", f"Why B fails: at 4 pm the sun is only {alt:.0f}° high, so its rays pass under a 3.6 m canopy and reach about {results[1][2]:.1f} m in from its edge, past the 4 m deep yard. A shade for low western sun has to be vertical, or come down low. That is what the fins do.")])

# ---------- page 4: decide ----------
def page4(c):
    header(c, 4, "Decide and show it", "Say what you decided and point to where it appears on your board. The observation, the drawing and the decision each get their own box on the A1 sheet.")
    d = D(c, H, (15, 72, 190, 125), bg=hx('fbfaf7'), k=1.5); section_option(d, "C"); d.done()
    T(c, (15, 200, 190, 8), [("Caption", "Option C, the chosen design: section through the yard at 4 pm, not to scale")])
    T(c, (15, 214, 190, 70), [("Label", "Concept in one sentence"),
        ("Heading", "A repair workshop that gives its hot west-facing street a shaded front step."),
        ("Body", "Then 60 to 100 words: what you noticed, what you tested and what you decided. The full text is on the board.")])
    # the board, with callouts
    from reportlab.lib.utils import ImageReader
    bw = 150; bh = bw * 2384 / 1684
    bx, by = 250, 66
    c.drawImage(ImageReader(BOARD), bx * PT, (H - by - bh) * PT, bw * PT, bh * PT)
    c.setStrokeColorRGB(*PH); c.setLineWidth(0.5); c.rect(bx * PT, (H - by - bh) * PT, bw * PT, bh * PT)
    calls = [(1, "Observe", "site plan", 0.48, 0.70), (2, "Draw", "concept diagram", 0.80, 0.70), (3, "Decide", "section and detail", 0.40, 0.89), (4, "The idea", "hero view and concept text", 0.5, 0.35)]
    for n, a, b, fx, fy in calls:
        X, Y = bx + fx * bw, by + fy * bh
        c.setFillColorRGB(*ACC); c.circle(X * PT, (H - Y) * PT, 3.2 * PT, stroke=0, fill=1)
        c.setFillColorRGB(1, 1, 1); c.setFont("Inter-SemiBold", 7); c.drawCentredString(X * PT, (H - Y - 1.2) * PT, str(n))
    yy = 214
    for n, a, b, fx, fy in calls:
        pass
    T(c, (215, 214 - 140, 30, 140), [("Label", "On the board")] + sum([[("Subheading", f"{n} {a}"), ("Caption", b)] for n, a, b, fx, fy in calls], []))

def build():
    c = rl_canvas.Canvas(OUT, pagesize=(W * PT, H * PT))
    c.setTitle("Site Analysis and Concept Kit · worked example"); c.setAuthor("ARC Platform0"); c.setCreator("ARC Platform0")
    c.setSubject("Fictional worked example made by ARC Platform0")
    for p in (page1, page2, page3, page4):
        c.setFillColorRGB(1, 1, 1); c.rect(0, 0, W * PT, H * PT, 0, 1)
        p(c); c.showPage()
    c.save()
    import render; print("warnings:", render.WARNINGS)

build()
