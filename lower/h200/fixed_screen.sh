#!/usr/bin/env bash
# From a scratch directory with anchors built by build_screen.sh.
set -euo pipefail
jobs=${1:-16}
cap=${2:-300000}
depth=${3:-12}
input=${4:-starts}
out=${5:-screen}
bound=${6:-23}
[[ $bound =~ ^2[345]$ ]]
mkdir "$out"
printf '%s\n' '1025e212f333873a34c91467e1137b0da2ec420b97af439baf83a0f12b927bda  ranks.bin' '0ca6743dbbd0eb5f9e865701d5256fc03103b05c71a2425e25e917aefc8219e7  words.bin' | sha256sum -c -
split -n "r/$jobs" -d "$input" "$out/in-"
pids=()
for f in "$out"/in-*; do
  ./anchors --probe31 words.bin --all-file "$f" "$bound" "$depth" "$cap" flex >"$f.tsv" 2>"$f.log" &
  pids+=("$!")
done
rc=0
for p in "${pids[@]}"; do wait "$p" || rc=1; done
cat "$out"/in-*.tsv >"$out/solutions"
exit "$rc"
