#!/usr/bin/env bash
# Use the ring directory from verify_global_gaps.sh. Leave the ledger alone.
set -euo pipefail
source_dir=$(cd "${1:?provide DIRECTORY/ring from verify_global_gaps.sh}" && pwd)
cd "$(dirname "$0")"/../..
if [[ -z "${LEAN_PATH:-}" ]]; then
    (cd lean && lake build Fto.Lower.GlobalFamily Fto.Lower.GlobalSplice)
    export LEAN_PATH="$PWD/lean/.lake/build/lib/lean"
else
    (cd lean && lean -j1 Fto/Lower/GlobalSplice.lean)
fi
cd lower/h200
root=$PWD
d=$(mktemp -d)
echo "Rebuilding in $d"
for f in model complete.txt individual.tsv gaps.tsv; do
    ln -s "$source_dir/$f" "$d/$f"
done
cmp "$d/gaps.tsv" results/global-ring-gaps.tsv
c++ -O3 -std=c++17 -DFTO_EXTRA_RING global_trace.cpp -o "$d/trace"
if [[ "${2:-}" == "--search" ]]; then
    c++ -O3 -std=c++17 global_splice.cpp -o "$d/search"
    (
        cd "$d"
        ./search gaps.tsv 128 3 3 0 > forward3
        ./search gaps.tsv 128 4 4 0 > forward4
        ./search gaps.tsv 128 3 3 2 > reverse3
        ./search gaps.tsv 128 3 3 1 forward3 forward4 reverse3 > recycled3
        ./search gaps.tsv 128 4 4 2 > reverse4
        ./search gaps.tsv 128 3 5 1 recycled3 reverse4 > recycled5
    )
    python3 -B global_splice_audit.py "$d/rebuilt" "$d"/{forward3,forward4,reverse3,recycled3,reverse4,recycled5} > "$d/report.json"
    cmp "$d/report.json" results/global-splice-counts.json
else
    python3 -B global_splice_audit.py "$d/rebuilt" results/global-splice-answers.tsv > "$d/report.json"
    python3 -B - "$d/report.json" <<'PY'
import json,sys
from pathlib import Path
from model import require
a,b = [json.loads(Path(f).read_text()) for f in (sys.argv[1],'results/global-splice-counts.json')]
# The compact bank has one shortest recorded answer per hit. Reproducing
# the individual search passes and hashes requires --search.
a.pop('passes')
b.pop('passes')
require(a==b,'coverage mismatch')
PY
fi
cmp "$d/rebuilt/extra.tsv" results/global-splice-answers.tsv
cmp "$d/rebuilt/pending.tsv" results/global-splice-pending.tsv
cmp "$d/rebuilt/shortened.tsv" results/global-splice-shortened.tsv
(
    cd "$d/rebuilt"
    for f in model complete.txt individual.tsv; do ln -s "../$f" "$f"; done
    ../trace > trace.tsv
    awk 'NF!=2 || $2!=0 {exit 1}' trace.tsv
    (cd "$root/../../lean" && lean -j1 --stdin) < Splice.lean | tee lean.log
    grep -Fx "'Fto.Examples.Splice.covered' depends on axioms: [propext, Classical.choice, Quot.sound]" lean.log
)
python3 -B global_family_verify.py "$d/rebuilt" --jobs "${JOBS:-1}" > "$d/proofs.jsonl"
cmp "$d/proofs.jsonl" "$root/results/global-splice-proofs.jsonl"
