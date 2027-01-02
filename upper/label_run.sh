#!/usr/bin/env bash
# Rebuild the label-eight search and the ordered sticker replays. Run from
# data/upper after the repair inputs and the short-family census are ready.
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
mkdir "${1:?supply a fresh directory}"
out=$(cd "$1" && pwd)
w=${WORDS:-trace16/words.bin}
db=open-orbit9-repeat-away-counts16-96.bin
anchors=${ANCHORS:-$src/target/release/anchors}
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-8}
export RAYON_NUM_THREADS=${RAYON_NUM_THREADS:-6}
export OPENBLAS_NUM_THREADS=1

for tool in front repair; do
    "${CXX:-c++}" -O3 -march=native -std=c++17 -fopenmp "$src/label_$tool.cpp" -o "$out/$tool"
done
cp "$src/results/repair/third.log" "$out/"
./audit-lift --label-eight "$out/eight-patterns.bin" >"$out/eight-patterns.log"
"$out/front" "$w" "$db" 8 "$out" --zero-only >"$out/eight-zeros.log"
"$out/front" "$w" "$db" 8 "$out" >"$out/eight-front.log"
for s in 1 2 3 4 5 6 7 8 10 11 19; do
    echo "Checking solver shape $s"
    x=$out/s$s
    log=$out/eight-$s
    "$out/repair" "$w" "$x.brf" 0 7 "$x.end" "$x.bin" >"$log.log"
    "$anchors" --repair-replay "$w" "$x.brf" "$x.end" "$x.bin" --ordered 2>"$log.replay"
    inputs=("$x.brf" "$x.bin" "$x.end")
    final=$x.end
    # A BRF1 with no remaining rows has 24 header and 81 * 8 group bytes.
    if [[ $(wc -c <"$final") -gt 672 ]]; then
        "$out/repair" "$w" "$final" 8 9 "$x.pending" "$x.tailbin" >"$log.tail"
        inputs+=("$x.tailbin" "$x.pending")
        final=$x.pending
    fi
    if [[ $(wc -c <"$final") -gt 672 ]]; then
        "$out/repair" "$w" "$final" 10 10 "$x.p10" "$x.b10" >"$log.t10"
        inputs+=("$x.b10" "$x.p10")
        final=$x.p10
    fi
    [[ $(wc -c <"$final") -eq 672 ]]
    python3 -B "$src/label_tail.py" "$x" "${inputs[@]}" >"$log.cutlog"
    "$anchors" --repair-replay "$w" "$x.cut" "$final" "$x.trace" >"$log.tsv" 2>"$log.proof"
    (cd "$out" && sha256sum s"$s".{brf,bin,end,cut,trace}) >"$log.sha256"
done

"${CXX:-c++}" -O3 -march=native -std=c++17 -pthread "$src/shape_lifts.cpp" -o "$out/lifts"
repo=$(dirname "$src")
data=$PWD
(
    cd "$repo"
    "$out/lifts" "$data/shape-one.bin" --audit --label-eight "$out/eight-patterns.bin" >"$out/eight-audit.log"
    "$out/lifts" "$data/shape-one.bin" "$data/ranks.bin" "$data/short.bin" "$OMP_NUM_THREADS" \
        --join --label-eight "$out/eight-patterns.bin" >"$out/eight-join.log"
)
python3 -B "$src/label_verify.py" "$out" --collect --lean "$out/LabelEightTail.lean"
cmp "$out/LabelEightTail.lean" "$repo/lean/Fto/LabelEightTail.lean"
