"""Package the Revit Presentation Template and Photoshop Render Finishing kits. Usage: python3 assemble3.py SRC W OUT"""
import os, sys, shutil, subprocess
SRC, W, OUT = sys.argv[1:4]
sys.path.insert(0, SRC); import guide
P = "ARC-Platform0-"
FOOT = "\nLicence: see LICENCE.txt. Free for your own work; please don't resell or re-upload the files.\n\nMORE FREE KITS\nhttps://arcplatform0.com/library/\n"
def finish(d, title, readme):
    open(os.path.join(d, "README.txt"), "w", newline="\r\n").write(f"ARC Platform0 · {title} v1.0\nFree tools for architecture students.\n\n{readme}{FOOT}")
    lic = guide.LICENCE.replace(guide.LICENCE.splitlines()[0], f"ARC Platform0 {title} v1.0 - licence")
    lic = lic.split("FONT\n")[0] + "NO WARRANTY" + lic.split("NO WARRANTY")[1]
    open(os.path.join(d, "LICENCE.txt"), "w", newline="\r\n").write(lic)
    z = d + "-v1.0.zip"
    if os.path.exists(z): os.remove(z)
    subprocess.run(["zip", "-qrX9", os.path.basename(z), os.path.basename(d)], cwd=os.path.dirname(d), check=True)
    print(os.path.basename(z), os.path.getsize(z))
d = os.path.join(OUT, P + "Revit-Presentation-Settings-Guide"); shutil.rmtree(d, ignore_errors=True); shutil.copytree(os.path.join(W, "b5", "rpt"), d)
finish(d, "Revit Presentation Settings Guide", """Settings that make Revit plans, sections and elevations come out board-ready,
plus fill patterns. Set up once (30 to 45 minutes), then save as your own Revit template.

START HERE   HOW-TO-set-up-the-presentation-template.pdf
ARC-Platform0-Revit-presentation-settings.xlsx   every value, with a Done? column to tick
fill-patterns      ARC-Platform0-drafting.pat (5 patterns), ARC-Platform0-model.pat (3 patterns), previews
before-and-after.png

This is a settings guide, not a ready-made Revit file. Revit can't load view templates
from a file made outside Revit, so you create the six view templates yourself in your own
project, using the values given. All values are our suggested starting point.
""")
d = os.path.join(OUT, P + "Photoshop-Render-Finishing-Kit"); shutil.rmtree(d, ignore_errors=True); shutil.copytree(os.path.join(W, "b5", "psf"), d)
finish(d, "Photoshop Render Finishing Kit", """Colour looks, overlays and a layered file that turn a flat render into a finished image.
Every file was made by ARC Platform0, including the demo building.

START HERE   HOW-TO-finish-a-render.pdf
luts       5 colour looks (.cube): Layer > New Adjustment Layer > Color Lookup > Load 3D LUT
overlays   sky gradient, horizon haze, warm light, vignette (3000 x 2000 px), film grain tile
template   render-finishing-stack.psd, layered, with the blend modes already set
demo       the plain demo render and the finished version

The .cube files also work in Affinity Photo (LUT adjustment).
""")
