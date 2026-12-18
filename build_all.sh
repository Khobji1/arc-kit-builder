#!/bin/sh
# Rebuild every kit. Usage: sh build_all.sh OUTDIR
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
OUT=${1:?give an output folder}
mkdir -p "$OUT"
sh "$HERE/build.sh" "$OUT"
python3 "$HERE/symbols.py" "$OUT/symbols"
python3 "$HERE/kits.py" "$OUT/build" "$OUT/symbols" "$HERE/fonts" "$OUT"
