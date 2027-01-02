#!/usr/bin/env bash
# Diagnostic, with ordered traces and full physical replay for every hit.
# Run in data/upper with a new scratch directory. JOBS times THREADS
# counts active CPU workers, e.g. 3 x 3 on Bespin or 4 x 5 on an H200 host.
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
mkdir "${1:?supply a fresh output directory}"
out=$(cd "$1" && pwd)
words=${WORDS:-trace16/words.bin}
db=open-orbit9-repeat-away-counts16-96.bin
an=${ANCHORS:-$src/target/release/anchors}
[[ -x "$an" ]]
jobs=${JOBS:-3}
threads=${THREADS:-3}
(( jobs > 0 && jobs <= 15 && threads > 0 ))
for f in "$words" "$db" anchors.bin relative.bin near5.bin far5.bin orbit-jumps10.bin; do
    [[ -s "$f" ]]
done
grep -E '  (near5|far5|orbit-jumps10)\.bin$' "$src/results/long31/long31-detours.sha256" | sha256sum -c -
for name in long31_sample label_repair; do
    "${CXX:-c++}" -O3 -std=c++17 -march=native -fopenmp "$src/$name.cpp" -o "$out/$name"
done
OMP_NUM_THREADS=$((jobs * threads)) "$out/long31_sample" "$words" "$db" 4096 "$out" \
    >"$out/sample.log"
export OMP_NUM_THREADS=$threads RAYON_NUM_THREADS=$threads
shapes=(9 12 13 14 15 16 17 18 20 21 22 23 24 25 26)
worker() {
    local i x
    for ((i=$1; i<15; i+=jobs)); do
        x=$out/s${shapes[i]}
        "$out/label_repair" "$words" "$x.brf" 0 7 "$x.end" "$x.bin" >"$x.search"
        "$an" --repair-replay "$words" "$x.brf" "$x.end" "$x.bin" --ordered \
            >"$x.stdout" 2>"$x.replay"
        echo "${shapes[i]} $(tail -1 "$x.replay")"
    done
}
pids=()
for ((k=0; k<jobs; ++k)); do worker "$k" & pids+=("$!"); done
rc=0
for child in "${pids[@]}"; do wait "$child" || rc=1; done
(( rc == 0 ))
python3 -B "$src/long31_pilot.py" --collect "$out" --data "$src/results/long31"
