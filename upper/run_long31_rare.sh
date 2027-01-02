#!/usr/bin/env bash
# Reproduce the late selected rows of the sample. Run in data/upper
# after run_long31_sample.sh, using anchors built with --rare-replay.
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
out=$(cd "${1:?supply a completed sample directory}" && pwd)
an=${ANCHORS:-$src/target/release/anchors}
w=${WORDS:-trace16/words.bin}
partial=open-orbit10-repeat-away-counts16-96.bin.partial
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-10}
test -x "$an"
sha256sum -c "$src/results/long31/long31-detours.sha256"
for pair in long31_rare:rare repair_bridge:bridge; do
    "${CXX:-c++}" -fopenmp -O3 -std=c++17 -march=native "$src/${pair%:*}.cpp" -o "$out/${pair#*:}"
done
py=(python3 -B "$src/long31_rare.py")
"${py[@]}" --select "$out" >"$out/long.in"
"$out/rare" "$w" 8 10 <"$out/long.in" >"$out/long.out" 2>"$out/long.log"
awk '$4==0{print $1,$2,$3}' "$out/long.out" >"$out/last.in"
"$out/rare" "$w" 11 11 <"$out/last.in" >"$out/last.out" 2>"$out/last.log"
awk '$4==0{print $1,$2,$3}' "$out/last.out" >"$out/extra.in"
"$out/rare" "$w" 0 8 "$partial" <"$out/extra.in" >"$out/extra.out" 2>"$out/extra.log"
while read -r q c b d word key score; do
    if [[ -n "$key" ]]; then
        "$out/bridge" "$w" "$key" "$score" >"$out/bridge$q.txt" 2>"$out/bridge$q.log"
    fi
done <"$out/extra.out"
"${py[@]}" --prepare "$out"
"$an" --rare-replay "$w" "$out/cert.in" >"$out/cert.out"
# The one extra setup was found with --one. Reuse the saved inner
# proposal by default. The verifier must reconstruct it on stickers,
# find the connecting face move and replay the complete 22 turns.
if [[ ${REDISCOVER:-0} = 1 ]]; then
    awk 'NF==3' "$out/cert.in" | "$out/rare" "$w" 12 12 --one >"$out/d13.out"
    awk '$1==14 && $6!="18446744073709551615"{print $2,$3,$4,$5,$6}' "$out/d13.out" >"$out/extra13.in"
else
    cp "$src/results/long31/long31-inner.txt" "$out/extra13.in"
fi
"$an" --rare-replay "$w" "$out/extra13.in" >"$out/inner.tsv"
"${py[@]}" --bundle "$out"
"${py[@]}" --data "$out" --lean "$out/Long31Late.lean"
cmp "$out/Long31Late.lean" "$src/../lean/Fto/Long31Late.lean"
