#!/bin/zsh
# Rebuild the frozen bank in a new directory. No network or GPU required.
set -eu
HERE=${0:A:h}
ROOT=${HERE:h}
OUT=${1:A}
mkdir "$OUT"
python3 -B - "$ROOT" "$OUT/tables.bin" <<'PY'
import sys
sys.path.insert(0,sys.argv[1])
from model import solved,moves,allow
open(sys.argv[2],'wb').write(solved+b''.join(moves)+allow)
PY
c++ -O3 -std=c++17 "$HERE/corner_collision_sevenths.cpp" -o "$OUT/collisions"
"$OUT/collisions" "$OUT/tables.bin" "$OUT/sevenths.tsv" 7
python3 -B "$HERE/build_corner_symmetry_bank.py" "$HERE/merged-budget23.tsv" "$OUT/sym.tsv" "$OUT/sym.json"
python3 -B "$HERE/compose_corner_bank.py" "$OUT/sym.tsv" "$OUT/composed.tsv" "$OUT/composed.json"
python3 -B "$HERE/build_corner_symmetry_bank.py" "$OUT/composed.tsv" "$OUT/corner-trace-bank.tsv" "$OUT/final.json" --extra "$OUT/sevenths.tsv"
