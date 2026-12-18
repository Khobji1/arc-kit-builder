"""Drawing symbols kit: north arrows, scale bars, section and level markers,
grid bubbles, detail callouts, drawing titles and a title block.

Every symbol is written as its own SVG in millimetres (true size), then
composed onto an A3 reference sheet (PDF) and exported as transparent PNGs.
Usage: python3 symbols.py OUTDIR
"""
import os
import sys
import io

import cairosvg
from pypdf import PdfReader, PdfWriter

from layouts import BRAND, KIT_VERSION

INK = "#1B1B1B"
GREY = "#6E6B66"
ACC = "#B4532A"
FONT = "Inter, Helvetica, Arial, sans-serif"
THIN, MED, THICK = 0.18, 0.35, 0.5


def t(x, y, s, size, weight=400, anchor="start", fill=INK, spacing=0):
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    return (f'<text x="{x:.3f}" y="{y:.3f}" font-family="{FONT}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{anchor}" fill="{fill}"{ls}>{s}</text>')


def line(x1, y1, x2, y2, w=MED, c=INK):
    return f'<line x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" stroke="{c}" stroke-width="{w}"/>'


def circle(cx, cy, r, w=MED, fill="none", c=INK):
    return f'<circle cx="{cx:.3f}" cy="{cy:.3f}" r="{r:.3f}" stroke="{c}" stroke-width="{w}" fill="{fill}"/>'


def poly(pts, fill=INK, w=0, c=INK):
    p = " ".join(f"{x:.3f},{y:.3f}" for x, y in pts)
    stroke = f' stroke="{c}" stroke-width="{w}" stroke-linejoin="miter"' if w else ""
    return f'<polygon points="{p}" fill="{fill}"{stroke}/>'


def rect(x, y, w, h, fill="none", sw=MED, c=INK):
    stroke = f' stroke="{c}" stroke-width="{sw}"' if sw else ""
    return f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" fill="{fill}"{stroke}/>'


def svg_doc(w, h, body, title):
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" '
            f'viewBox="0 0 {w} {h}">\n<title>{BRAND} · {title}</title>\n'
            f'<desc>Drawing symbols kit v{KIT_VERSION}. Units: 1 user unit = 1 mm. Font: Inter (SIL OFL 1.1).</desc>\n'
            f'{body}\n</svg>\n')


# ---------------- symbols: each returns (w, h, body) in mm ----------------

def north_1():
    # circle with a half-filled arrow
    cx, cy, r = 12, 18, 9
    b = circle(cx, cy, r)
    b += poly([(cx, cy - r - 1.5), (cx + 4, cy + 6), (cx, cy + 3.5)], fill=INK)
    b += poly([(cx, cy - r - 1.5), (cx - 4, cy + 6), (cx, cy + 3.5)], fill="#FFFFFF", w=MED)
    b += t(cx, 4.2, "N", 3.5, 600, "middle")
    return 24, 29, b


def north_2():
    # slim needle with N above
    cx = 6
    b = poly([(cx, 7), (cx + 2.2, 26), (cx, 24), (cx - 2.2, 26)], fill=INK)
    b += t(cx, 4.5, "N", 4, 600, "middle")
    return 12, 28, b


def north_3():
    # arrow on a cross
    cx, cy = 14, 16
    b = line(cx - 11, cy, cx + 11, cy, THIN) + line(cx, cy + 11, cx, cy - 6, THIN)
    b += poly([(cx, cy - 12), (cx + 3.2, cy - 4), (cx - 3.2, cy - 4)], fill=INK)
    b += circle(cx, cy, 1.2, THIN, fill="#FFFFFF")
    b += t(cx + 4.5, cy - 9, "N", 3.5, 600)
    return 28, 28, b


def north_4():
    # true north and project north pair
    b = line(8, 26, 8, 6, MED) + poly([(8, 3), (10, 8), (6, 8)], fill=INK)
    b += t(8, 30.5, "TN", 2.6, 500, "middle")
    b += f'<g transform="rotate(15 22 26)">' + line(22, 26, 22, 6, MED, ACC) + \
         poly([(22, 3), (24, 8), (20, 8)], fill=ACC) + '</g>'
    b += t(23.5, 30.5, "PN", 2.6, 500, "middle", ACC)
    return 30, 32, b


SCALES = [  # scale, marks in metres
    (50, [0, 1, 2, 3, 4, 5]),
    (100, [0, 1, 2, 3, 4, 5, 10]),
    (200, [0, 2, 4, 6, 8, 10, 20]),
    (500, [0, 5, 10, 15, 20, 25, 50]),
    (1250, [0, 10, 20, 30, 40, 50, 100]),
]


def scale_bar(scale, marks):
    k = 1000 / scale  # mm on paper per metre
    x0, y0, h = 3, 7, 2.2
    b = ""
    for i in range(len(marks) - 1):
        xa, xb = x0 + marks[i] * k, x0 + marks[i + 1] * k
        b += rect(xa, y0, xb - xa, h, fill=INK if i % 2 == 0 else "#FFFFFF", sw=THIN)
    for m in marks:
        b += t(x0 + m * k, y0 - 1.3, f"{m:g}", 2.4, 400, "middle")
    end = x0 + marks[-1] * k
    b += t(end + 2, y0 + h - 0.2, "m", 2.4, 400)
    b += t(x0, y0 + h + 4.2, f"SCALE 1:{scale}", 2.2, 500, fill=GREY, spacing=0.15)
    return end + 8, 15, b


def section_marker(letter="A"):
    # pair of section heads joined by a cut line
    r = 4.5
    b = ""
    for cx in (6, 64):
        b += poly([(cx - 2.6, 12 + r - 0.6), (cx + 2.6, 12 + r - 0.6), (cx, 12 + r + 3)], fill=INK)
        b += circle(cx, 12, r, MED, fill="#FFFFFF")
        b += line(cx - r, 12, cx + r, 12, THIN)
        b += t(cx, 10.8, letter, 3.2, 600, "middle")
        b += t(cx, 15.2, "A-201", 1.7, 500, "middle")
    b += f'<line x1="10.5" y1="12" x2="59.5" y2="12" stroke="{INK}" stroke-width="{THIN}" stroke-dasharray="6 1.5 1 1.5"/>'
    return 70, 21, b


def level_marker():
    b = poly([(4, 10), (7, 5), (1, 5)], fill=INK)
    b += line(0, 10, 46, 10, MED)
    b += t(10, 8.6, "+0.000  FFL", 2.8, 600)
    b += t(10, 14, "Ground floor", 2.4, 400, fill=GREY)
    return 46, 16, b


def grid_bubbles():
    b = ""
    for i, s in enumerate(["1", "2", "3", "A", "B", "C"]):
        cx = 6 + i * 13
        b += circle(cx, 6, 4.5, MED)
        b += t(cx, 7.3, s, 3.6, 600, "middle")
        b += f'<line x1="{cx}" y1="10.5" x2="{cx}" y2="22" stroke="{INK}" stroke-width="{THIN}" stroke-dasharray="4 1 1 1"/>'
    return 77, 23, b


def detail_callout():
    b = circle(6, 7, 5, MED) + line(1, 7, 11, 7, THIN)
    b += t(6, 5.8, "1", 3.2, 600, "middle") + t(6, 10.6, "D-05", 2.2, 500, "middle")
    b += line(11, 7, 18, 3, THIN)
    b += '<circle cx="30" cy="13" r="11" fill="none" stroke="#1B1B1B" stroke-width="0.18" stroke-dasharray="2 1"/>'
    return 42, 25, b


def drawing_title():
    b = circle(5, 6, 4.5, MED) + t(5, 7.5, "1", 4, 600, "middle")
    b += t(13, 5.6, "GROUND FLOOR PLAN", 4.2, 600, spacing=0.3)
    b += line(13, 7.6, 110, 7.6, MED)
    b += t(13, 11.6, "Scale 1:100 at A1  ·  North up", 2.6, 400, fill=GREY)
    return 112, 14, b


def entrance_arrow():
    b = poly([(2, 3), (14, 8), (2, 13), (5, 8)], fill=ACC)
    b += t(17, 9.2, "ENTRANCE", 3, 600, fill=ACC, spacing=0.3)
    return 38, 16, b


def title_block():
    W, H = 180, 36
    b = rect(0, 0, W, H, sw=MED)
    cols = [0, 70, 110, 145, W]
    b += line(70, 0, 70, H, THIN) + line(0, 18, W, 18, THIN)
    for x in cols[2:-1]:
        b += line(x, 0, x, H, THIN)
    cells = [
        (0, 0, "PROJECT", "Project title"),
        (70, 0, "STUDENT", "Your name"),
        (110, 0, "MODULE", "Code · tutor"),
        (145, 0, "DATE", "09.12.2026"),
        (0, 18, "DRAWING", "Ground floor plan"),
        (70, 18, "SCALE", "1:100 at A1"),
        (110, 18, "STATUS", "Final review"),
        (145, 18, "SHEET", "A-101"),
    ]
    for x, y, lab, val in cells:
        b += t(x + 3, y + 5.2, lab, 2.1, 500, fill=ACC, spacing=0.2)
        size = 5 if (x == 0) else 3.6
        b += t(x + 3, y + 13, val, size, 600 if x == 0 else 400)
    return W, H, b


SYMBOLS = [
    ("north-arrow-01-circle", "North arrow · circle", north_1),
    ("north-arrow-02-needle", "North arrow · needle", north_2),
    ("north-arrow-03-cross", "North arrow · cross", north_3),
    ("north-arrow-04-true-and-project", "True north and project north", north_4),
] + [
    (f"scale-bar-1-{s}", f"Scale bar 1:{s}", (lambda s=s, m=m: scale_bar(s, m))) for s, m in SCALES
] + [
    ("section-marker", "Section marker", section_marker),
    ("level-marker", "Level marker", level_marker),
    ("grid-bubbles", "Grid bubbles", grid_bubbles),
    ("detail-callout", "Detail callout", detail_callout),
    ("drawing-title", "Drawing title", drawing_title),
    ("entrance-arrow", "Entrance arrow", entrance_arrow),
    ("title-block", "Title block", title_block),
]


def set_pdf_meta(path, title):
    r = PdfReader(path)
    w = PdfWriter()
    for p in r.pages:
        w.add_page(p)
    w.add_metadata({"/Title": title, "/Author": BRAND, "/Creator": BRAND,
                    "/Producer": BRAND, "/Subject": "Free drawing symbols. Font: Inter (SIL OFL 1.1)"})
    with open(path, "wb") as f:
        w.write(f)


def sheet(items):
    """A3 landscape reference sheet with every symbol at true size."""
    W, H, m = 420, 297, 15
    b = rect(0, 0, W, H, fill="#FFFFFF", sw=0)
    b += t(m, m + 3, f"{BRAND.upper()} · DRAWING SYMBOLS KIT · V{KIT_VERSION}", 2.6, 500, fill=ACC, spacing=0.3)
    b += t(m, m + 14, "Drawing symbols", 11, 700)
    b += t(m, m + 21, "All symbols are true size on this A3 sheet. Scale bars are only correct "
           "when the drawing is printed at the scale shown: never stretch a scale bar on its own.", 3.2, 400, fill=GREY)
    # layout positions (x, y) for each symbol, top-left
    pos = {
        "north-arrow-01-circle": (15, 52), "north-arrow-02-needle": (62, 52),
        "north-arrow-03-cross": (105, 52), "north-arrow-04-true-and-project": (150, 50),
        "scale-bar-1-50": (215, 50), "scale-bar-1-100": (215, 72),
        "scale-bar-1-200": (215, 94), "scale-bar-1-500": (215, 116),
        "scale-bar-1-1250": (215, 138),
        "section-marker": (15, 110), "level-marker": (100, 113),
        "grid-bubbles": (15, 150), "detail-callout": (120, 148),
        "drawing-title": (215, 170), "entrance-arrow": (340, 50),
        "title-block": (15, 205),
    }
    for slug, label, (w, h, body) in items:
        x, y = pos[slug]
        b += f'<g transform="translate({x} {y})">{body}</g>'
        b += t(x, y - 3, label.upper(), 2.1, 500, fill=GREY, spacing=0.2)
    b += t(m, H - 8, "Free for your own work. Please do not resell or re-upload the files. "
           "More free kits: arcplatform0.com", 2.4, 500, fill=GREY)
    return svg_doc(W, H, b, "Drawing symbols reference sheet")


def build(out):
    sv = os.path.join(out, "svg")
    png = os.path.join(out, "png")
    os.makedirs(sv, exist_ok=True)
    os.makedirs(png, exist_ok=True)
    items = []
    for slug, label, fn in SYMBOLS:
        w, h, body = fn()
        items.append((slug, label, (w, h, body)))
        doc = svg_doc(w, h, body, label)
        with open(os.path.join(sv, f"{slug}.svg"), "w", encoding="utf-8") as f:
            f.write(doc)
        # 600 dpi transparent PNG for PowerPoint, Canva and Google Slides users
        cairosvg.svg2png(bytestring=doc.encode(), write_to=os.path.join(png, f"{slug}.png"),
                         dpi=600)
    s = sheet(items)
    with open(os.path.join(out, "drawing-symbols-sheet.svg"), "w", encoding="utf-8") as f:
        f.write(s)
    pdf = os.path.join(out, "drawing-symbols-sheet.pdf")
    cairosvg.svg2pdf(bytestring=s.encode(), write_to=pdf)
    set_pdf_meta(pdf, "Drawing symbols kit – reference sheet")
    print("symbols ok", len(items))


if __name__ == "__main__":
    build(sys.argv[1])
