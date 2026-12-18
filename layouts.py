"""Single source of truth for every template in the kit.

All geometry is in millimetres, origin at the top-left of the page.
Every renderer (PDF, SVG, PowerPoint, IDML) reads from here, so the
formats stay identical.
"""

BRAND = "ARC Platform0"
KIT_NAME = "Panel & Portfolio Kit"
SIGNUP_URL = "https://arcplatform0.com"
SITE_URL = "https://arcplatform0.com"
KIT_VERSION = "1.0"

COLOURS = {
    "ink": (27, 27, 27),        # text
    "grey": (110, 107, 102),    # captions, secondary text
    "accent": (180, 83, 42),    # one accent colour (terracotta)
    "ph": (231, 228, 222),      # image placeholder fill
    "phline": (207, 202, 193),  # placeholder cross lines
    "paper": (255, 255, 255),
}

WEIGHTS = ["Regular", "Medium", "SemiBold", "Bold"]

# style: weight, size pt, leading pt, tracking (1/1000 em), caps, colour, space after pt
def st(weight, size, leading, tracking=0, caps=False, colour="ink", after=0):
    return dict(weight=weight, size=size, leading=leading, tracking=tracking,
                caps=caps, colour=colour, after=after)

A1_STYLES = {
    "Title":      st("Bold", 110, 104, -20, after=12),
    "Number":     st("Regular", 180, 170, -20, colour="accent"),
    "Heading":    st("SemiBold", 40, 46, -10, after=10),
    "Subheading": st("SemiBold", 22, 28, after=4),
    "Body":       st("Regular", 16, 23, after=12),
    "Caption":    st("Regular", 12, 16, colour="grey"),
    "Label":      st("Medium", 11, 14, 60, caps=True, colour="accent", after=8),
    "Placeholder": st("Medium", 14, 18, 60, caps=True, colour="grey"),
    "Footer":     st("Medium", 10, 12, 60, caps=True, colour="grey"),
}

A3_STYLES = {
    "Title":      st("Bold", 44, 44, -20, after=6),
    "Number":     st("Regular", 72, 68, -20, colour="accent"),
    "Heading":    st("SemiBold", 20, 24, -10, after=5),
    "Subheading": st("SemiBold", 10, 13, after=2),
    "Body":       st("Regular", 9, 13, after=6),
    "Caption":    st("Regular", 7, 9.5, colour="grey"),
    "Label":      st("Medium", 6.5, 8.5, 60, caps=True, colour="accent", after=4),
    "Placeholder": st("Medium", 7, 9, 60, caps=True, colour="grey"),
    "Footer":     st("Medium", 6, 8, 60, caps=True, colour="grey"),
}


class Grid:
    def __init__(self, W, H, margin, cols, gutter, rows, row_gutter):
        self.W, self.H = W, H
        self.t, self.b, self.l, self.r = margin
        self.cols, self.g = cols, gutter
        self.rows, self.rg = rows, row_gutter
        self.cw = (W - self.l - self.r - (cols - 1) * gutter) / cols
        self.rh = (H - self.t - self.b - (rows - 1) * row_gutter) / rows

    def x(self, c):
        return self.l + c * (self.cw + self.g)

    def w(self, n):
        return n * self.cw + (n - 1) * self.g

    def y(self, r):
        return self.t + r * (self.rh + self.rg)

    def h(self, n):
        return n * self.rh + (n - 1) * self.rg

    def box(self, c, cs, r, rs):
        return self.x(c), self.y(r), self.w(cs), self.h(rs)


# ---------- element helpers ----------

def text(box, paras):
    x, y, w, h = box
    return dict(kind="text", x=x, y=y, w=w, h=h, paras=paras)


def img(box, label):
    x, y, w, h = box
    return dict(kind="img", x=x, y=y, w=w, h=h, label=label)


def bar(x, y, w, h, colour="accent"):
    return dict(kind="bar", x=x, y=y, w=w, h=h, colour=colour)


def fig(box, label, caption, cap_h):
    """Image placeholder with a caption under it, all inside box."""
    x, y, w, h = box
    gap = cap_h * 0.35
    return [img((x, y, w, h - cap_h - gap), label),
            text((x, y + h - cap_h, w, cap_h), [("Caption", caption)])]


def footer(g, left, right, y, h):
    return [text((g.l, y, g.w(6), h), [("Footer", left)]),
            text((g.x(6), y, g.w(6), h), [("Footer", right)]) | {"align": "right"}]


# ---------- A1 portrait ----------

def a1_portrait():
    g = Grid(594, 841, (20, 20, 20, 20), 12, 10, 16, 10)
    cap = 10
    fy, fh = 841 - 14, 6
    pages = []

    # 01 Hero panel
    e = []
    e.append(text(g.box(0, 9, 0, 2), [("Label", "Project 01 · Studio unit · 2026"),
                                       ("Title", "Project title")]))
    e.append(text(g.box(9, 3, 0, 2), [("Label", "Details"),
                                       ("Body", "Your name"),
                                       ("Body", "Module code and tutor"),
                                       ("Body", "Site, city, country"),
                                       ("Body", "Scale of drawings")]))
    e.append(img(g.box(0, 12, 2, 8), "Hero image · render, model photo or collage"))
    e.append(text(g.box(0, 4, 10, 3), [("Subheading", "Concept"),
        ("Body", "Say the idea in one sentence first. Then 60 to 100 words on the problem, "
                 "what you proposed and why it matters for this site and its people. "
                 "Keep it plain: the drawings do the rest.")]))
    e += fig(g.box(4, 4, 10, 3), "Site plan", "Site plan 1:1250 · north up", cap)
    e += fig(g.box(8, 4, 10, 3), "Concept diagram", "Concept diagram · no scale", cap)
    e += fig(g.box(0, 6, 13, 3), "Long section", "Long section AA 1:200", cap)
    e += fig(g.box(6, 3, 13, 3), "Ground floor plan", "Ground floor plan 1:200", cap)
    e += fig(g.box(9, 3, 13, 3), "Detail", "Detail 1:20", cap)
    e += footer(g, "Your name · Project title", "Panel 1 of 3", fy, fh)
    pages.append(dict(name="A1 portrait · 1 Hero", elements=e))

    # 02 Drawings panel
    e = []
    e.append(text(g.box(0, 9, 0, 1), [("Label", "Project 01 · Drawings"),
                                       ("Heading", "Plans and sections")]))
    e += fig(g.box(0, 8, 1, 9), "Main plan", "Ground floor plan 1:100 · north up", cap)
    e.append(text(g.box(8, 4, 1, 4), [("Subheading", "Strategy"),
        ("Body", "Explain how people move through the building, where the main spaces "
                 "sit and why. Point to the drawing: say what to look at first."),
        ("Subheading", "Key"),
        ("Body", "1  Entrance\n2  Main hall\n3  Workshop\n4  Courtyard")]))
    e += fig(g.box(8, 4, 5, 5), "Upper floor plan", "First floor plan 1:200", cap)
    e += fig(g.box(0, 12, 10, 4), "Long section", "Long section AA 1:100", cap)
    e.append(text(g.box(0, 4, 14, 2), [("Subheading", "Notes"),
        ("Body", "Use the same scales across the project and label every drawing "
                 "with its name, scale and north point.")]))
    e += fig(g.box(4, 4, 14, 2), "Elevation", "North elevation 1:200", cap)
    e += fig(g.box(8, 4, 14, 2), "Elevation", "South elevation 1:200", cap)
    e += footer(g, "Your name · Project title", "Panel 2 of 3", fy, fh)
    pages.append(dict(name="A1 portrait · 2 Drawings", elements=e))

    # 03 Process panel
    e = []
    e.append(text(g.box(0, 9, 0, 1), [("Label", "Project 01 · Process"),
                                       ("Heading", "How the design developed")]))
    steps = [("01 Brief", "What you were asked to do and what you decided it really meant."),
             ("02 Site", "What you found on site: light, routes, history, people."),
             ("03 Testing", "The options you tried, and why you dropped them."),
             ("04 Outcome", "How the final scheme answers the brief.")]
    paras = []
    for head, body in steps:
        paras += [("Subheading", head), ("Body", body)]
    e.append(text(g.box(0, 3, 1, 15), paras))
    labels = ["Sketch", "Site photo", "Mapping", "Massing model", "Option A", "Option B",
              "Light study", "Physical model", "Final view"]
    k = 0
    for row in (1, 6, 11):
        for col in (3, 6, 9):
            k += 1
            e += fig(g.box(col, 3, row, 5), labels[k - 1],
                     f"{k:02d} · {labels[k - 1]}", cap)
    e += footer(g, "Your name · Project title", "Panel 3 of 3", fy, fh)
    pages.append(dict(name="A1 portrait · 3 Process", elements=e))

    return dict(id="A1-portrait", title="A1 panels, portrait", W=594, H=841,
                grid=g, styles=A1_STYLES, pages=pages)


# ---------- A1 landscape ----------

def a1_landscape():
    g = Grid(841, 594, (20, 20, 20, 20), 12, 10, 8, 10)
    cap = 10
    fy, fh = 594 - 14, 6
    pages = []

    e = []
    e.append(text(g.box(0, 3, 0, 5), [("Label", "Project 01 · 2026"),
        ("Title", "Project title"),
        ("Body", "Say the idea in one sentence first. Then 60 to 100 words on the problem, "
                 "what you proposed and why it matters for this site and its people."),
        ("Label", "Details"),
        ("Body", "Your name\nModule code and tutor\nSite, city, country")]))
    e.append(img(g.box(3, 9, 0, 5), "Hero image · render, model photo or collage"))
    e += fig(g.box(0, 3, 5, 3), "Site plan", "Site plan 1:1250", cap)
    e += fig(g.box(3, 4, 5, 3), "Long section", "Long section AA 1:200", cap)
    e += fig(g.box(7, 3, 5, 3), "Plan", "Ground floor plan 1:200", cap)
    e += fig(g.box(10, 2, 5, 3), "Detail", "Detail 1:20", cap)
    e += footer(g, "Your name · Project title", "Panel 1 of 2", fy, fh)
    pages.append(dict(name="A1 landscape · 1 Narrative", elements=e))

    e = []
    e.append(text(g.box(0, 9, 0, 1), [("Label", "Project 01 · Technical"),
                                       ("Heading", "Construction and environment")]))
    e += fig(g.box(0, 9, 1, 4), "Detailed section", "Detailed section BB 1:50", cap)
    e.append(text(g.box(9, 3, 1, 4), [("Subheading", "Structure"),
        ("Body", "Name the structural system and why you chose it."),
        ("Subheading", "Materials"),
        ("Body", "List the main materials and where they come from."),
        ("Subheading", "Environment"),
        ("Body", "Daylight, ventilation, heating and water: one line each.")]))
    for i, col in enumerate((0, 3, 6, 9)):
        e += fig(g.box(col, 3, 5, 3), f"Detail {'ABCD'[i]}", f"Detail {'ABCD'[i]} 1:5", cap)
    e += footer(g, "Your name · Project title", "Panel 2 of 2", fy, fh)
    pages.append(dict(name="A1 landscape · 2 Technical", elements=e))

    return dict(id="A1-landscape", title="A1 panels, landscape", W=841, H=594,
                grid=g, styles=A1_STYLES, pages=pages)


# ---------- A3 landscape portfolio ----------

def a3_portfolio():
    g = Grid(420, 297, (15, 15, 15, 15), 12, 5, 6, 5)
    cap = 5
    fy, fh = 297 - 10, 4
    pages = []
    n_pages = 8

    def foot(n):
        return footer(g, "Your name · Architecture portfolio", f"{n:02d}", fy, fh)

    # 1 cover
    e = [text(g.box(0, 5, 0, 4), [("Label", "Architecture portfolio"),
                                   ("Title", "Your Name"),
                                   ("Body", "Selected work 2023 to 2026\nBA (Hons) Architecture")]),
         text(g.box(0, 5, 5, 1), [("Label", "Contact"),
                                   ("Caption", "email@example.com\nyourwebsite.com")]),
         img(g.box(5, 7, 0, 6), "Cover image · your strongest single image")]
    pages.append(dict(name="A3 · 1 Cover", elements=e))

    # 2 about + contents
    e = [text(g.box(0, 4, 0, 6), [("Heading", "About"),
            ("Body", "Two or three sentences about you: what you care about in "
                     "architecture and what you want to do next."),
            ("Subheading", "Education"),
            ("Body", "2023 to 2026  BA (Hons) Architecture, University name"),
            ("Subheading", "Experience"),
            ("Body", "2025  Summer placement, Practice name"),
            ("Subheading", "Skills"),
            ("Body", "Revit · Rhino · AutoCAD · Photoshop · InDesign · Illustrator · "
                     "physical models · hand drawing"),
            ("Subheading", "Languages"),
            ("Body", "English · add yours")]),
         text(g.box(5, 7, 0, 6), [("Heading", "Contents"),
            ("Subheading", "01  Project title"),
            ("Caption", "Year 3 · Housing · page 3"),
            ("Subheading", "02  Project title"),
            ("Caption", "Year 2 · Library · page 9"),
            ("Subheading", "03  Project title"),
            ("Caption", "Year 2 · Pavilion · page 15"),
            ("Subheading", "04  Other work"),
            ("Caption", "Sketches, models, competitions · page 19")])]
    e += foot(2)
    pages.append(dict(name="A3 · 2 About and contents", elements=e))

    # 3 project opener
    e = [text(g.box(0, 4, 0, 6), [("Number", "01"),
            ("Heading", "Project title"),
            ("Label", "Year 3 · Site, city · 2026"),
            ("Body", "The brief in one sentence. Then your answer to it in two or three "
                     "sentences: who it is for, what it does, why it looks the way it does."),
            ("Caption", "Group or individual · tutor name · weeks spent")]),
         img(g.box(4, 8, 0, 6), "Hero image · render or model photo")]
    e += foot(3)
    pages.append(dict(name="A3 · 3 Project opener", elements=e))

    # 4 drawings
    e = fig(g.box(0, 8, 0, 6), "Main plan", "Ground floor plan 1:200 · north up", cap)
    e += fig(g.box(8, 4, 0, 3), "Section", "Section AA 1:200", cap)
    e.append(text(g.box(8, 4, 3, 3), [("Subheading", "Plan and section"),
        ("Body", "Tell the reader what to look at first. Keep scales consistent "
                 "and label every drawing.")]))
    e += foot(4)
    pages.append(dict(name="A3 · 4 Drawings", elements=e))

    # 5 process
    e = [text(g.box(0, 6, 0, 1), [("Heading", "Process"),
            ("Body", "Show how you got there: sketches, models, the options you dropped.")])]
    labels = ["Sketch", "Site", "Mapping", "Massing", "Option A", "Option B", "Model", "Light study"]
    k = 0
    top = g.y(1)
    rowh = (g.y(6) - top - g.rg) / 2
    for r in range(2):
        for col in (0, 3, 6, 9):
            k += 1
            e += fig((g.x(col), top + r * (rowh + g.rg), g.w(3), rowh),
                     labels[k - 1], f"{k:02d} · {labels[k - 1]}", cap)
    e += foot(5)
    pages.append(dict(name="A3 · 5 Process", elements=e))

    # 6 technical
    e = fig(g.box(0, 7, 0, 6), "Detailed section", "Detailed section 1:20", cap)
    e += fig(g.box(7, 5, 0, 2), "Detail", "Detail 1:5", cap)
    e += fig(g.box(7, 5, 2, 2), "Model photo", "Model 1:50 · card and timber", cap)
    e.append(text(g.box(7, 5, 4, 2), [("Subheading", "Construction"),
        ("Body", "Structure, materials and environmental strategy, one line each.")]))
    e += foot(6)
    pages.append(dict(name="A3 · 6 Technical", elements=e))

    # 7 other work
    e = [text(g.box(0, 6, 0, 1), [("Heading", "Other work"),
            ("Body", "Sketchbook pages, competitions, workshops, photography.")])]
    k = 0
    rowh = (g.y(6) - top - g.rg) / 2
    for r in range(2):
        for col in (0, 3, 6, 9):
            k += 1
            e += fig((g.x(col), top + r * (rowh + g.rg), g.w(3), rowh),
                     "Image", f"Title · medium · year", cap)
    e += foot(7)
    pages.append(dict(name="A3 · 7 Other work", elements=e))

    # 8 back cover
    e = [text(g.box(0, 6, 3, 3), [("Heading", "Thank you"),
            ("Body", "Your Name\nemail@example.com\nyourwebsite.com\nCity, country"),
            ("Label", "Portfolio 2026")])]
    pages.append(dict(name="A3 · 8 Back cover", elements=e))

    assert len(pages) == n_pages
    return dict(id="A3-portfolio", title="A3 portfolio, landscape", W=420, H=297,
                grid=g, styles=A3_STYLES, pages=pages)


def all_formats():
    return [a1_portrait(), a1_landscape(), a3_portfolio()]


# ---------- A4 CV and one-page portfolio (separate kit) ----------

A4_STYLES = {
    "Title":      st("Bold", 30, 32, -20, after=3),
    "Number":     st("Regular", 40, 40, -20, colour="accent"),
    "Heading":    st("SemiBold", 13, 17, -10, after=5),
    "Subheading": st("SemiBold", 9.5, 13, after=1),
    "Body":       st("Regular", 9, 13.5, after=9),
    "Caption":    st("Regular", 7, 10, colour="grey", after=2),
    "Label":      st("Medium", 6, 8, 60, caps=True, colour="accent", after=3),
    "Placeholder": st("Medium", 6, 8, 60, caps=True, colour="grey"),
    "Footer":     st("Medium", 5.5, 7, 60, caps=True, colour="grey"),
}


def a4_cv():
    g = Grid(210, 297, (15, 15, 15, 15), 12, 4, 12, 4)
    cap = 4
    fy, fh = 297 - 9, 3.5
    pages = []

    # 1 CV
    e = [text(g.box(0, 8, 0, 2), [("Label", "Architecture student · placement or first job"),
                                   ("Title", "Your Name"),
                                   ("Body", "One line on what you do best and the work you want next.")]),
         text(g.box(8, 4, 0, 2), [("Label", "Contact"),
                                   ("Body", "email@example.com\n+44 0000 000000\nyourwebsite.com/portfolio\nCity, country")]),
         bar(g.l, g.y(2) - 2.5, g.W - g.l - g.r, 0.4, "ink"),
         text(g.box(0, 4, 2, 6), [("Heading", "Profile"),
            ("Body", "Three sentences: what you studied, what you are good at, and what "
                     "kind of practice you want to join. Keep it specific."),
            ("Heading", "Software"),
            ("Body", "Revit · Rhino · AutoCAD · SketchUp\nPhotoshop · InDesign · Illustrator\nEnscape or Twinmotion · Excel"),
            ("Heading", "Making"),
            ("Body", "Physical models · laser cutting · hand drawing · site survey"),
            ("Heading", "Languages"),
            ("Body", "English (fluent) · add yours")]),
         text(g.box(4, 8, 2, 6), [("Heading", "Education"),
            ("Subheading", "2023 to 2026  BA (Hons) Architecture"),
            ("Caption", "University name · expected grade"),
            ("Body", "Final project: one line on the brief and your answer."),
            ("Subheading", "2021 to 2023  A levels or equivalent"),
            ("Caption", "School name · subjects and grades"),
            ("Heading", "Experience"),
            ("Subheading", "2025  Summer placement · Practice name"),
            ("Caption", "City · 8 weeks"),
            ("Body", "What you did, in two lines: drawings, models, site visits, the "
                     "stage the project was at."),
            ("Subheading", "2024  Part-time job · Employer"),
            ("Caption", "City · alongside study"),
            ("Body", "Skills that carry over: clients, teamwork, deadlines."),
            ("Heading", "Awards and competitions"),
            ("Body", "2025  Competition name, shortlisted\n2024  Studio prize, year 1")])]
    k = 0
    for col in (0, 4, 8):
        k += 1
        e += fig(g.box(col, 4, 8, 4), f"Project {k} image", f"0{k} · Project title · year", cap)
    e += footer(g, "Your Name · CV", "References on request", fy, fh)
    pages.append(dict(name="A4 · 1 CV", elements=e))

    # 2 one-page portfolio
    e = [text(g.box(0, 8, 0, 1), [("Label", "Selected work · 2023 to 2026"),
                                   ("Heading", "Your Name · Portfolio sample")]),
         text(g.box(8, 4, 0, 1), [("Caption", "Full portfolio: yourwebsite.com/portfolio")]) | {"align": "right"}]
    e += fig(g.box(0, 12, 1, 5), "Strongest image · render or model photo",
             "01 · Project title · Year 3 · what the image shows", cap)
    e += fig(g.box(0, 6, 6, 3), "Plan or section", "01 · Ground floor plan 1:200", cap)
    e += fig(g.box(6, 6, 6, 3), "Process or model", "01 · Massing models 1:500", cap)
    e += fig(g.box(0, 4, 9, 3), "Project 2", "02 · Project title · year", cap)
    e += fig(g.box(4, 4, 9, 3), "Project 3", "03 · Project title · year", cap)
    e += fig(g.box(8, 4, 9, 3), "Other work", "04 · Sketch, competition or live build", cap)
    e += footer(g, "Your Name · Portfolio sample", "email@example.com", fy, fh)
    pages.append(dict(name="A4 · 2 Portfolio sample", elements=e))

    return dict(id="A4-cv", title="A4 CV and portfolio sample", W=210, H=297,
                grid=g, styles=A4_STYLES, pages=pages)


def extra_formats():
    return [a4_cv()]
