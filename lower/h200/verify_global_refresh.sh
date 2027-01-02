#!/usr/bin/env bash
# Without arguments the packed 21-turn certificate is self-contained.
# Pass a verified ring directory to recompute the full native union.
set -euo pipefail
cd "$(dirname "$0")"/../..
if [[ -z "${LEAN_PATH:-}" ]]; then
    (cd lean && lake build Fto.Lower.GlobalRadius)
    export LEAN_PATH="$PWD/lean/.lake/build/lib/lean"
fi
(
    cd lower/h200
    python3 -B - <<'PY'
from global_gaps import ROOT, answers, selected
from model import corner_tree, require
groups = selected(ROOT/'global-refresh-anchor20.tsv',191)
targets, = groups.values()
bank = answers([ROOT/'global-refresh-hit20.tsv'])
row, = bank
require(len(targets)==191 and row in targets and len(bank[row])==20 and
        sorted(corner_tree())[444]==row[:24],'20-turn improvement')
PY
)
d=$(mktemp -d)
echo "Verification files are in $d"
if [[ $# -eq 0 ]]; then
    python3 -B lower/h200/global_refresh_audit.py "$d/root" --anchor-only
    exit
fi
source_dir=$(cd "$1" && pwd)
cd lower/h200
root=$PWD
for f in model complete.txt individual.tsv; do
    ln -s "$source_dir/$f" "$d/$f"
done
cmp "$source_dir/completed.tsv" results/global-ring-completed.tsv
ln -s "$root/results/global-splice-answers.tsv" "$d/splice.tsv"
c++ -O3 -std=c++17 family_wave_reach.cpp -o "$d/reach"
c++ -O3 -std=c++17 global_refresh.cpp -o "$d/refresh"
c++ -O3 -std=c++17 global_radius.cpp -o "$d/radius"
c++ -O3 -std=c++17 -DFTO_REFRESH -DFTO_EXTRA_RING global_trace.cpp -o "$d/reconstruct"
(
    cd "$d"
    ./reach "$root/results/family-wave/reach-graph.tsv" "$root/results/family-wave/reach-seeds.tsv"
    ./refresh > counts.txt
    for name in counts.txt completed.tsv gaps.tsv strata.tsv; do
        cmp "$name" "$root/results/global-refresh-$name"
    done
    cp roots21.txt wanted.txt
    ./reconstruct > trace.tsv
    ./radius "$(cat roots21.txt).txt" completed.tsv anchor20.tsv > radius.tsv
    cmp radius.tsv "$root/results/global-refresh-radius.tsv"
    cmp anchor20.tsv "$root/results/global-refresh-anchor20.tsv"
)
python3 -B global_refresh_audit.py "$d" > "$d/report.json"
cmp "$d/report.json" results/global-refresh-report.json
