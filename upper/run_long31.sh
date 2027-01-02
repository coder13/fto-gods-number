#!/usr/bin/env bash
# Run from the repository root. The audit-lift executable must be built
# from upper/audit_lift.rs with the long shape histogram check.
set -euo pipefail
cd "$(dirname "$0")/.."
repo=$PWD
mkdir "${1:?supply a fresh output directory}"
out=$(cd "$1" && pwd)
data=$(cd "${DATA:-data/upper}" && pwd)
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-11}
export RAYON_NUM_THREADS=${RAYON_NUM_THREADS:-2}
while read -r digest name; do
    path="$data/$name"
    if [[ "$name" = words.bin && ! -f "$path" ]]; then path="$data/trace16/words.bin"; fi
    ln -s "$path" "$out/$name"
done <upper/results/long31/long31-inputs.sha256
(
    cd "$out"
    sha256sum -c "$repo/upper/results/long31/long31-inputs.sha256"
    "${AUDIT_LIFT:-$data/audit-lift}" --shape-counts >long31-lift.log
)
flags=(-O3 -std=c++17 -march=native)
"${CXX:-c++}" "${flags[@]}" -pthread upper/terminal_load.cpp -o "$out/terminal"
"${CXX:-c++}" "${flags[@]}" -pthread upper/shape_lifts.cpp -o "$out/widths"
"${CXX:-c++}" "${flags[@]}" -fopenmp upper/normalize_long.cpp -o "$out/normalize"
"$out/terminal" "$out/ranks.bin" "$OMP_NUM_THREADS" >"$out/long31-rank.log"
"$out/widths" --widths "$out/ranks.bin" "$out/short.bin" >"$out/long31-widths.log"
(
    cd "$out"
    ./normalize words.bin open-orbit9-repeat-away-counts16-96.bin centres.bin 22 \
        --labels 21 25 26 24 12 23 18 17 20 22 13 15 16 9 14 >long31-bases.log
)
python3 -B upper/long31.py --run "$out" --lean "$out/Long31.lean" | tee "$out/long31-result.log"
cmp "$out/Long31.lean" lean/Fto/Long31.lean
cmp "$out/long31-result.log" upper/results/long31/long31-result.log
bash upper/check_long31.sh
