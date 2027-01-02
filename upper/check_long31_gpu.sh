#!/usr/bin/env bash
# One matched CPU / CUDA trial on the same previously generated sample.
# Run from data/upper with the scratch directory of run_long31_sample.sh.
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
in=$(cd "${1:?supply the CPU sample directory}" && pwd)
out="$in/gpu-${2:-21}"
s=${2:-21}
[[ -s "$in/s$s.brf" && -s "$in/s$s.end" ]]
mkdir "$out"
an=${ANCHORS:-$src/target/release/anchors}
w=${WORDS:-trace16/words.bin}
export RAYON_NUM_THREADS=${RAYON_NUM_THREADS:-6}
if [[ -z "${REPAIR:-}" ]]; then
    nvcc -std=c++17 -arch="${ARCH:-sm_90}" -O3 "$src/repair.cu" -o "$out/repair"
    REPAIR=$out/repair
fi
pass() {
    local name=$1 file=$2 lo=$3 hi=$4
    shift 4
    FTO_REPAIR_ORDERED="$out/$name.bin" "$REPAIR" "$w" "$file" "$lo" "$hi" \
        "$out/$name.end" 1 "$@" >"$out/$name.log"
    "$an" --repair-replay "$w" "$file" "$out/$name.end" "$out/$name.bin" --ordered \
        >"$out/$name.stdout" 2>"$out/$name.replay"
    grep -E '^(ring |including |depth |matched )' "$out/$name.log"
    tail -1 "$out/$name.replay"
}
pass early "$in/s$s.brf" 0 5
pass late "$out/early.end" 6 7 --both
cmp "$out/late.end" "$in/s$s.end"
(cd "$out" && sha256sum {early,late}.{bin,end})
echo "identical ordered CUDA and CPU survivors for shape $s"
