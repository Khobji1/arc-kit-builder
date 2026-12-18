#!/bin/sh
# Rebuild the whole kit and zip it. Usage: sh build.sh OUTDIR
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
OUT=${1:?give an output folder}
VER=$(python3 -c "import sys; sys.path.insert(0,'$HERE'); from layouts import KIT_VERSION; print(KIT_VERSION)")
NAME=ARC-Platform0-Panel-and-Portfolio-Kit
KIT="$OUT/$NAME"
mkdir -p "$OUT/build" "$KIT/fonts" "$KIT/previews"
python3 "$HERE/render.py" "$OUT/build"
python3 "$HERE/idml.py" "$OUT/build"
python3 "$HERE/guide.py" "$OUT/build"
cp -r "$OUT/build/A1-portrait" "$OUT/build/A1-landscape" "$OUT/build/A3-portfolio" \
      "$OUT/build/layout-grids.pdf" "$OUT/build/HOW-TO-GUIDE.pdf" "$OUT/build/README.txt" "$OUT/build/LICENCE.txt" "$KIT/"
cp "$HERE"/fonts/*.ttf "$HERE/fonts/LICENSE.txt" "$KIT/fonts/"
for f in A1-portrait A1-landscape A3-portfolio; do pdftoppm -r 18 -png "$KIT/$f/$f-template.pdf" "$KIT/previews/$f"; done
(cd "$OUT" && rm -f "$NAME-v$VER.zip" && zip -qrX "$NAME-v$VER.zip" "$NAME")
echo "built $OUT/$NAME-v$VER.zip"
