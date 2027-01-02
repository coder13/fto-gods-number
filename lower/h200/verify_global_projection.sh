#!/usr/bin/env bash
# First argument is DIRECTORY/ring produced by verify_global_gaps.sh.
set -euo pipefail
proof=$(cd "${1:?provide DIRECTORY/ring from verify_global_gaps.sh}" && pwd)
cd "$(dirname "$0")"/../..
(cd lean && lake build Fto.Lower.GlobalRoute Fto.Lower.GlobalTriangle)
cd lower/h200
root=$PWD
d=$(mktemp -d)
echo "Rebuilding in $d"
for f in complete.txt individual.tsv model; do
    ln -s "$proof/$f" "$d/$f"
done
python3 -B global_pair_edges.py > "$d/edges"
python3 -B global_projection.py --model > "$d/map"
for name in dominating route_probe pivot pivot_verify triangle; do
    c++ -O3 -std=c++17 "global_$name.cpp" -o "$d/$name"
done
"$d/dominating" "$d/edges" "$d" < "$d/map" > "$d/counts"
(cd "$d" && ./route_probe > all.tsv)
cmp "$d/all.tsv" results/global-projection-evidence.tsv
python3 -B global_projection.py --edges "$d/edges" --folder "$d" --verify-roots > "$d/report.json"
cmp "$d/report.json" results/global-projection.json
(cd "$d" && ./pivot edges 8192 > baseline && ./pivot edges 8192 repair > certificate)
cmp "$d/baseline" results/global-pivot-baseline.txt
cmp "$d/certificate" results/global-pivot-counts.txt
cmp "$d/selected.txt" results/global-pivot-pairs.txt
"$d/pivot_verify" "$root/results/global-pivot-pairs.txt" < "$d/map"
(cd "$d" && ./triangle edges > triangle-counts)
cmp "$d/triangle-counts" results/global-triangle.txt
"$d/pivot_verify" "$d/priced.txt" triangles < "$d/map"
python3 -B - "$d" <<'PY'
from pathlib import Path
from hashlib import sha256
from global_projection import jobs, load, read_plan, require
import sys
d = Path(sys.argv[1])
data = {e:(t,h,g) for e,t,h,g in load(d/'edges')}
plan = d/'priced.txt'
require(sha256(plan.read_bytes()).hexdigest() ==
        '19a7a2512ad3c6e7bc4beb2a1cc80c1f2c661188300109dc8871f00b5fc8f6f1', 'plan digest')
pairs = read_plan(plan, data)
require(sum(n for e,x,s,n in jobs(pairs,data)) == 1658700186, 'triangle jobs')
PY
