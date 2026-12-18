# ARC Platform0 kit builder

Free, open Python scripts that build presentation kits for architecture students:
A1 / A2 / A0 panel templates, an A3 portfolio template, a CV template, drawing and
diagram symbols, a crit and submission checklist, a Revit presentation settings
guide and Photoshop finishing / collage kits.

Every template is drawn from one set of measurements (`layouts.py`), then written
out as PDF, SVG, PowerPoint and InDesign (IDML), so the formats stay identical.

The finished kits are free to download at https://arcplatform0.com.

## Build

Needs Python 3, `reportlab python-pptx python-docx pillow cairosvg pypdf`,
poppler (`pdftoppm`, `pdftocairo`) and `zip`.

```sh
pip install reportlab python-pptx python-docx pillow cairosvg pypdf
sh build_all.sh out/        # main kit, symbols kit, A1 / A3 / CV kits
```

The extra kits in `scripts/` each have a usage line at the top of the file;
see `CHANGELOG.md` for a list. Some of them write working files to `/tmp/w`.

`scripts/check_kits.py` opens every built file and checks that no app metadata or
personal strings ended up inside. Set `PRIVATE_PATTERN` to your own regex (for
example your username) before running it.

## Licence

Code: MIT (see `LICENSE`). Fonts in `fonts/`: Inter, SIL Open Font Licence
(see `fonts/LICENSE.txt`).

Ideas, bugs and fixes are welcome as issues or pull requests.
