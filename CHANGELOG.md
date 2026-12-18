# Source v1.1 (December 2026 kits)

Changes from source/:
- render.py: PowerPoint line breaks fixed (v1.0 PPTX files showed "_x000B_" where a line break should be).
- layouts.py: CV label no longer says "Part 1"; SITE_URL is now https://arcplatform0.com.
- symbols.py: footer link now arcplatform0.com.

New scripts (scripts/):
- kits2.py               A2/A0 formats (scaled from A1) and the A3 site analysis sheets
- build_formats.py       render a set of formats: python3 build_formats.py SRC SCRIPTS OUT a2a0|site|cv
- example_board.py       the finished A1 example board (The Shaded Yard, fictional)
- worked_example.py      4-page worked example (KIT_SRC=SRC python3 worked_example.py OUT.pdf BOARD.jpg)
- concept_guide.py       concept writing guide PDF + worksheet DOCX
- diagram_symbols.py     15 diagram symbols (SVG, PNG, PDF) + sheet
- cv_docx.py             Word CV template
- checklist.py           Crit and Submission Checklist (PDF + DOCX)
- clean_office.py        strip app metadata from DOCX files
- assemble.py            build the 3 new kit folders + ZIPs
- check_kits.py          open/parse every file and check metadata for personal data

Needs: Python 3, reportlab, python-pptx, python-docx, pillow, cairosvg, pypdf, poppler (pdftoppm, pdftocairo), zip.
