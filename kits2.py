"""New kit formats: A2/A0 panels (scaled from A1) and the A3 Site Analysis and Concept sheets."""
import copy
import layouts
from layouts import Grid, A3_STYLES, text, img, bar, fig, footer

def scaled(fmt, k, W, H, new_id, title, size_tag):
    g0 = fmt["grid"]
    g = Grid(W, H, (g0.t * k, g0.b * k, g0.l * k, g0.r * k), g0.cols, g0.g * k, g0.rows, g0.rg * k)
    styles = {n: dict(s, size=s["size"] * k, leading=s["leading"] * k, after=s["after"] * k) for n, s in fmt["styles"].items()}
    pages = []
    for p in fmt["pages"]:
        els = []
        for e in p["elements"]:
            e = copy.deepcopy(e)
            for key in ("x", "y", "w", "h"):
                e[key] = e[key] * k
            els.append(e)
        pages.append(dict(name=p["name"].replace("A1", size_tag), elements=els))
    return dict(id=new_id, title=title, W=W, H=H, grid=g, styles=styles, pages=pages)

def a2a0_formats():
    p, l = layouts.a1_portrait(), layouts.a1_landscape()
    r2, r0 = 420 / 594, 841 / 594
    return [scaled(p, r2, 420, 594, "A2-portrait", "A2 panels, portrait", "A2"),
            scaled(l, r2, 594, 420, "A2-landscape", "A2 panels, landscape", "A2"),
            scaled(p, r0, 841, 1189, "A0-portrait", "A0 panels, portrait", "A0"),
            scaled(l, r0, 1189, 841, "A0-landscape", "A0 panels, landscape", "A0")]

def site_analysis():
    g = Grid(420, 297, (15, 15, 15, 15), 12, 5, 6, 5)
    cap = 5
    fy, fh = 297 - 10, 4
    def foot(n):
        return footer(g, "Your name · Project title · Site analysis", f"{n:02d}", fy, fh)
    def head(lab, h, box=None):
        return text(box or g.box(0, 8, 0, 1), [("Label", lab), ("Heading", h)])
    def sowhat(box, prompt):
        x, y, w, h = box
        return [bar(x, y, 1.2, h), text((x + 5, y, w - 5, h), [("Label", "So what?"),
                ("Subheading", prompt),
                ("Body", "One design consequence for each observation. If there isn't one, the observation probably doesn't belong on your board.")])]
    pages = []
    # 1 site at a glance
    e = [head("Site analysis · 1", "Site at a glance", g.box(0, 4, 0, 1))]
    e += fig(g.box(0, 4, 1, 3), "Location plan", "Location plan 1:5000 · north up", cap)
    e.append(text(g.box(0, 4, 4, 2), [("Subheading", "Key facts"),
        ("Body", "Address or grid reference\nSite area and boundary length\nOrientation: which way the main edge faces\nLevels: highest and lowest point\nPlanning context: conservation area, height limits, listed neighbours")]))
    e += fig(g.box(4, 8, 0, 5), "Site plan", "Site plan 1:500 · north up · scale bar", cap)
    e.append(text(g.box(4, 8, 5, 1), [("Subheading", "First impressions"),
        ("Body", "Three things you noticed in the first ten minutes on site, before you measured anything.")]))
    e += foot(1); pages.append(dict(name="Site analysis · 1 Site at a glance", elements=e))
    # 2 sun and shadow
    e = [head("Site analysis · 2", "Sun and shadow")]
    for i, t in enumerate(("Morning", "Midday", "Afternoon")):
        e += fig(g.box(i * 4, 4, 1, 3), f"Shadow plan · {t.lower()}", f"Shadows at 10 am / 1 pm / 4 pm · date · 1:500".split(" / ")[0] if False else f"Shadows · {t.lower()} · date and time · 1:500", cap)
    e.append(text(g.box(0, 4, 4, 2), [("Subheading", "What I noticed"),
        ("Body", "Where is it bright, where is it shaded, and when? Where do people choose to stand or sit? Write the time next to every note.")]))
    e += fig(g.box(4, 4, 4, 2), "Sun path diagram", "Sun path · summer and winter", cap)
    e += sowhat(g.box(8, 4, 4, 2), "Because the ... gets sun from ..., I will ...")
    e += foot(2); pages.append(dict(name="Site analysis · 2 Sun and shadow", elements=e))
    # 3 movement and access
    e = [head("Site analysis · 3", "Movement and access")]
    e += fig(g.box(0, 8, 1, 5), "Movement map", "Movement · people, bikes, cars, deliveries · 1:1000", cap)
    e.append(text(g.box(8, 4, 1, 3), [("Subheading", "What I noticed"),
        ("Body", "Count people passing for 5 minutes, at two different times of day. Where do they cross? Where do they slow down or stop? How do deliveries, bins and bikes arrive?"),
        ("Subheading", "Busiest time"),
        ("Body", "Day, time and what was happening.")]))
    e += sowhat(g.box(8, 4, 4, 2), "Because people arrive from ..., the entrance should ...")
    e += foot(3); pages.append(dict(name="Site analysis · 3 Movement and access", elements=e))
    # 4 edges, views, noise
    e = [head("Site analysis · 4", "Edges, views and noise")]
    for i, (t, c) in enumerate((("Views", "Best view in and out · photo or sketch"), ("Edges and thresholds", "Where public meets private"), ("Noise", "Loudest and quietest edges"))):
        e += fig(g.box(i * 4, 4, 1, 3), t, c, cap)
    e.append(text(g.box(0, 8, 4, 2), [("Subheading", "What I noticed"),
        ("Body", "Which edge is busy, which is quiet, which is blank? What can you see from the site, and what can people see of it? Mark one view worth keeping and one worth hiding.")]))
    e += sowhat(g.box(8, 4, 4, 2), "Because the ... edge is ..., I will put ... there")
    e += foot(4); pages.append(dict(name="Site analysis · 4 Edges, views and noise", elements=e))
    # 5 observation to decision
    e = [head("Site analysis · 5", "From observation to design decision")]
    for i, (t, c, b) in enumerate((("1 Observe", "Photo or sketch of what you saw", "What did you see, where and when?"),
                                   ("2 Draw", "Diagram that explains it", "Draw it so someone who has never been there understands it."),
                                   ("3 Decide", "Plan, section or view of your response", "What did you change in the design because of it?"))):
        e += fig(g.box(i * 4, 4, 1, 3), t, c, cap)
        e.append(text(g.box(i * 4, 4, 4, 1), [("Subheading", t), ("Body", b)]))
    e.append(bar(g.l, g.y(5) - 1, g.W - g.l - g.r, 0.4, "ink"))
    e.append(text(g.box(0, 12, 5, 1), [("Label", "Concept in one sentence"),
        ("Heading", "A ... that ... because ...")]))
    e += foot(5); pages.append(dict(name="Site analysis · 5 Observation to decision", elements=e))
    return dict(id="A3-site-analysis", title="A3 site analysis and concept sheets", W=420, H=297,
                grid=g, styles=A3_STYLES, pages=pages)
