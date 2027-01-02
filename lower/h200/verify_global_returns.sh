#!/usr/bin/env bash
# Check saved evidence without a GPU. --search regenerates the 285 seeds.
# --union DIRECTORY accepts the directory produced by verify_global_refresh.sh.
set -euo pipefail
ulimit -c 0
cd "$(dirname "$0")"/../..
if [[ -z "${LEAN_PATH:-}" ]]; then
    (cd lean && lake build Fto.Lower.GlobalFour)
    export LEAN_PATH="$PWD/lean/.lake/build/lib/lean"
fi
root=$PWD/lower/h200
r=$root/results
d=$(mktemp -d)
echo "Verification files are in $d"
python3 -B "$root/global_return_proof.py" "$d" > "$d/proof.json"
cmp "$d/proof.json" "$r/global-return-proof.json"
cmp "$d/Returns.lean" lean/Fto/Lower/GlobalReturns20.lean
python3 -B "$root/global_return_seam.py" "$d"
python3 -B "$root/global_return_proof.py" "$d" --neighbor > "$d/neighbor.json"
cmp "$d/neighbor.json" "$r/global-return-neighbor.json"
cmp "$d/Neighbor.lean" lean/Fto/Lower/GlobalNeighbor20.lean
# Check both declarations in one kernel session, including the fresh table.
grep -qx 'import Fto.Lower.GlobalNeighbor20' lean/Fto/Lower/GlobalFour.lean
(cd lean && { cat "$d/Neighbor.lean"; tail -n +2 Fto/Lower/GlobalFour.lean; } | lean -j1 --stdin)
echo "Verified both families and the four-turn theorem."
case "${1:-}" in
    "") exit 0 ;;
    --search)
        cd "$root"
        python3 -B -c 'from twist_packed import model,Path; import sys; model(Path(sys.argv[1]))' "$d"
        c++ -std=c++17 -O3 -pthread global_returns.cpp -o "$d/search"
        cd "$d"
        ./search 10
        python3 -B "$root/global_returns.py" . 10
        cmp seeds10.tsv "$r/global-return-seeds.tsv"
        cmp ledger10.txt returns.txt
        exit 0 ;;
    --control|--union) ;;
    *) echo "Use --search, --control or --union DIRECTORY" >&2; exit 2 ;;
esac
c++ -O3 -std=c++17 "$root/global_return_union.cpp" -o "$d/census"
gzip -dc "$r/global-refresh-anchor.gz" > "$d/anchor.txt"
if [[ $1 == --control ]]; then
    cd "$root"
    python3 -B - "$d" <<'PY'
from pathlib import Path
import sys
from model import solved,moves,frames,corner_tree,group_actions
(Path(sys.argv[1])/'model').write_bytes(b''.join([
    solved,*moves,*frames,*sorted(corner_tree()),*(p+c for p,c in group_actions())]))
PY
    for flag in 0 1; do
        mkdir "$d/$flag"
        (cd "$d/$flag" && ln -s ../model ../returns.txt ../neighbor.txt ../anchor.txt . &&
            ../census 5 "$flag" control > counts.txt)
    done
    cmp "$d/0/completed.tsv" "$d/1/completed.tsv"
    cmp "$d/0/gaps.tsv" "$d/1/gaps.tsv"
    python3 -B - "$d" <<'PY'
from pathlib import Path
import sys
def totals(folder):
    result = [0]*4
    for row in (folder/'counts.txt').read_text().splitlines():
        label,*values = row.split()
        if label in ('union','disjoint'):
            result = [a+int(b) for a,b in zip(result,values,strict=True)]
    return result
a,b = [totals(Path(sys.argv[1])/name) for name in ('0','1')]
if a!=b or a[0]<40000:
    raise ValueError((a,b))
print('dense and compressed agree',a)
PY
    exit 0
fi
src=$(cd "$2" && pwd)
cmp "$src/completed.tsv" "$r/global-refresh-completed.tsv"
for name in model complete.txt individual.tsv new.txt splice.tsv; do
    ln -s "$src/$name" "$d/$name"
done
(cd "$d" && ./census 7 0 > counts.txt)
python3 -B "$root/global_return_count.py" "$d" > "$d/report.json"
for name in counts.txt completed.tsv strata.tsv gaps.tsv report.json; do
    cmp "$d/$name" "$r/global-return-$name"
done
echo "Combined census reproduced."
c++ -O3 -std=c++17 "$root/global_return_transfer.cpp" -o "$d/transfer"
(cd "$d" && ./transfer > transfer.tsv)
cmp "$d/transfer.tsv" "$r/global-return-transfer.tsv"
python3 -B "$root/global_return_next.py" "$d"
cmp "$d/next.tsv" "$r/global-return-next.tsv"
c++ -O3 -std=c++17 "$root/global_splice.cpp" -o "$d/splice"
(cd "$d" && ./splice next.tsv 200 4 7 1 neighbor.tsv bank.tsv > pilot.tsv)
python3 -B "$root/global_return_next.py" "$d" --attempts "$d/pilot.tsv" > "$d/pilot-summary.tsv"
cmp "$d/pilot-summary.tsv" "$r/global-return-pilot-summary.tsv"
python3 -B "$root/global_return_next.py" "$d" --attempts "$r/global-return-pilot.tsv" > "$d/archive-summary.tsv"
cmp "$d/archive-summary.tsv" "$d/pilot-summary.tsv"
