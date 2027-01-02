#!/usr/bin/env bash
set -euo pipefail
u=lower/h200
read -r -a families < families.txt
(( ${#families[@]} > 0 )) || exit 2
patch -p1 --batch -F0 < "$u/midrange.patch"
mkdir -p data/bin
nvcc -std=c++17 -O3 -DFTO_L40S -arch=sm_86 "$u/engine.cu" -o data/bin/engine
nvcc -std=c++17 -O3 -DFTO_L40S -arch=sm_86 "$u/midrange_test.cu" -o data/bin/check
timeout -k 5 30 data/bin/check
timeout -k 5 90 python3 -B "$u/test.py" data/bin/engine --fast
rc=0
extra=()
if [[ "${HISTOGRAM:-0}" == 1 ]]; then extra+=(--distance-counts); fi
python3 -Bu "$u/fleet.py" data/search "${families[@]}" \
  --extra catalogue --seed data/pilot --merge --tight --radius 11 --batch 32768 \
  --engine data/bin/engine --seconds 9600 "${extra[@]}" >search.log 2>&1 || rc=$?
echo "$rc" >search.rc
audit_extra=()
if [[ "${HISTOGRAM:-0}" == 1 ]]; then audit_extra+=(--completed-only); fi
python3 -Bu "$u/fleet_audit.py" data/search search.log --seed data/pilot \
  "${audit_extra[@]}" >audit.log 2>&1 || exit 4
if [[ "${HISTOGRAM:-0}" == 1 ]]; then
  : > distances.jsonl
  awk '$1=="completed" || $1=="witnessed" { if ($3>depth[$2]) depth[$2]=$3 }
       END { for (i in depth) print i,depth[i] }' search.log | sort -n |
  while read -r family depth; do
    python3 -Bu "$u/distance_histogram.py" "data/search/axis$family.$depth" >> distances.jsonl
  done
fi
exit "$rc"
