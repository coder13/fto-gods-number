#!/usr/bin/env bash
set -euo pipefail
u=lower/h200
read -r -a families < families.txt
(( ${#families[@]} > 0 )) || exit 2
rc=0
extra=(--distance-counts)
python3 -Bu "$u/fleet.py" data/search "${families[@]}" \
  --extra catalogue --seed data/pilot --merge --tight --radius 11 --batch 32768 \
  --engine data/bin/engine --seconds "${SEARCH_SECONDS:-9600}" "${extra[@]}" >search.log 2>&1 || rc=$?
echo "$rc" >search.rc
audit_extra=(--completed-only)
python3 -Bu "$u/fleet_audit.py" data/search search.log --seed data/pilot \
  "${audit_extra[@]}" >audit.log 2>&1 || exit 4
  : > distances.jsonl
  awk '$1=="completed" || $1=="witnessed" { if ($3>depth[$2]) depth[$2]=$3 }
       END { for (i in depth) print i,depth[i] }' search.log | sort -n |
  while read -r family depth; do
    python3 -Bu "$u/distance_histogram.py" "data/search/axis$family.$depth" >> distances.jsonl
  done
exit "$rc"
