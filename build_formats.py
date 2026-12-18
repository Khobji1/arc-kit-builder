"""Render given new formats (PDF, SVG, PPTX, IDML). Usage: python3 build_formats.py SRC SCRIPTS OUT which"""
import sys, os
SRC, SCR, OUT, which = sys.argv[1:5]
sys.path[:0] = [SRC, SCR]
import render, idml, kits2, layouts
fmts = {"a2a0": kits2.a2a0_formats, "site": lambda: [kits2.site_analysis()], "cv": lambda: [layouts.a4_cv()]}[which]()
for fmt in fmts:
    d = os.path.join(OUT, fmt["id"]); os.makedirs(os.path.join(d, "svg"), exist_ok=True)
    render.render_pdf(fmt, os.path.join(d, f"{fmt['id']}-template.pdf"))
    for i, page in enumerate(fmt["pages"], 1):
        render.render_svg(fmt, page, os.path.join(d, "svg", f"{fmt['id']}-{i:02d}.svg"))
    render.render_pptx(fmt, os.path.join(d, f"{fmt['id']}-template.pptx"))
    idml.Builder(fmt).build(os.path.join(d, f"{fmt['id']}-template.idml"))
render.render_grid_pdf(fmts, os.path.join(OUT, f"layout-grids-{which}.pdf"))
print("\n".join(render.WARNINGS) or "no warnings", [f["id"] for f in fmts])
