#!/usr/bin/env bash
# Run in data/upper after the SHORT_ENTRANCES.md trial with a fresh output path.
set -euo pipefail
u=$(cd "$(dirname "$0")" && pwd)
d=${1:?provide a new directory for results}
words=${2:-trace16/words.bin}
anchors=${ANCHORS:-"$u/target/release/anchors"}
for input in ranks.bin ten29.tsv short.bin sole31.log "$words" "$anchors"; do
  [[ -r "$input" ]] || { echo "Missing input $input" >&2; exit 1; }
done
mkdir "$d"
gzip -cn ten29.tsv >"$d/ten29.tsv.gz"
probe() {
  local stem=$1
  shift
  "$anchors" --probe31 "$words" --all-file "$@" >"$d/$stem.tsv" 2>"$d/$stem.log"
}
for k in 29 30 31; do
  probe "k$k-9" ten29.tsv "$k" 9 1 flex
  probe "k$k-10" ten29.tsv "$k" 10 1 short10=short.bin
done
awk '$1=="uncovered" {print $4}' sole31.log >"$d/sole31-left.txt"
for cap in 1 256; do
  probe "hard$cap" "$d/sole31-left.txt" 31 9 "$cap" flex
done
awk '$1=="uncovered" {print $4}' "$d/hard256.log" >"$d/left.txt"
unlimited=18446744073709551615
for m in 9 10; do
  probe "free$m" "$d/left.txt" 31 "$m" "$unlimited" flex
done
for k in 30 29; do
  probe "left$k" "$d/left.txt" "$k" 10 "$unlimited" flex
done
python3 -B "$u/matched_routes.py" "$d" --runs "$d" --lean "$d/Matched.lean" 2>&1 | tee "$d/matched.log"
cmp "$d/Matched.lean" "$u/../lean/Fto/Matched.lean"
