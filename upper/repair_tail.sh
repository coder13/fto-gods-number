#!/usr/bin/env bash
# Re-run the experimental second pass on a small BRF1 file. The --long
# passes try one long excursion and may include several shorter ones.
# Run where anchors.bin, relative.bin, near5.bin, far5.bin and
# orbit-jumps10.bin live, with repair compiled using -DORBIT_LEN=10.
set -euo pipefail
export LC_ALL=C
gpu=$1 words=$2 start=$3 dir=$4
mkdir "$dir"
input=$start
run() {
    local name=$1 low=$2 high=$3
    shift 3
    FTO_REPAIR_TRACE="$dir/$name.trace" "$gpu" "$words" "$input" "$low" "$high" "$dir/$name.brf" 0 "$@"
    input=$dir/$name.brf
}
run c8 6 8 --long
for d in 9 10 11 12; do
    run "c${d}a" "$d" "$d" --long
    run "c$d" "$d" "$d"
done
cat "$dir"/*.trace >"$dir/all.txt"
(cd "$dir" && sha256sum *.brf all.txt)
