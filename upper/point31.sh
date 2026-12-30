#!/usr/bin/env bash
# The variable entrance pilot is entirely separate from the 32-turn test.
# Run from the staging root with a completed pointwiseN.txt input.
set -euo pipefail
umask 077
until=${1:-766}
[[ $until =~ ^[0-9]+$ ]] && ((until>0 && until<=766)) || exit 2
export PATH="$PWD/cargo/bin:$PWD/lean-4.37.1-linux/bin:$PATH"
export RAYON_NUM_THREADS=1 CARGO_NET_OFFLINE=true
unset PYTHONOPTIMIZE
root=$PWD
u="$root/upper"
b="$root/build31/release/anchors"
cargo build --quiet --release --locked --offline -j 2 --manifest-path "$u/Cargo.toml" \
    --target-dir "$root/build31" --bin anchors
cd data/upper
if ((until < 766)); then
    python3 -B "$u/pointwise.py" --until "$until"
else
    test -f "$root/logs/points.ok"
fi
n="$(wc -l < "pointwise$until.starts")"
test "$n" -gt 0
"$b" --probe31 "$root/orbit/trace16/words.bin" --all-file "pointwise$until.txt" \
    > "direct31-$until.tsv" 2>"$root/logs/direct31-$until.log"
test "$(wc -l < "direct31-$until.tsv")" -eq "$n"
python3 -B "$u/check_probe31.py" "direct31-$until.tsv" --input "pointwise$until.txt"
python3 -B "$u/point_cert.py" "pointwise$until.starts" --tsv "direct31-$until.tsv"

if ((until==766)); then
    test -f "$root/logs/pointlean.ok"
    python3 -B "$u/census31.py" "$root/formal/lean/Fto" direct31-766.tsv
    cd "$root/formal/lean"
    LEAN_NUM_THREADS=6 lake build Fto.Census31
    printf '%s\n' 'import Fto.Census31' '#print axioms Fto.Sliced.CensusPoints.shorter' > Point31Axioms.lean
    lake env lean Point31Axioms.lean
fi
