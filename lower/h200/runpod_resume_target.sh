#!/usr/bin/env bash
set -euo pipefail
u=lower/h200
read -r -a families < families.txt
(( ${#families[@]} > 0 )) || exit 2
set --
if [[ -n ${FTO_CPU_HELPER:-} ]]; then
  set -- --cpu-helper "$FTO_CPU_HELPER" --cpu-tables "${FTO_CPU_TABLES:?}" \
       --cpu-threads "${FTO_CPU_THREADS:-2}" --cpu-ms "${FTO_CPU_MS:-30000}" \
       --cpu-left "${FTO_CPU_LEFT:-1}"
elif [[ -x data/bin/target-cpu ]]; then
  set -- --cpu-helper data/bin/target-cpu --cpu-in-memory \
       --cpu-threads 2 --cpu-ms 30000 --cpu-left 1
fi
python3 -Bu "$u/target_audit.py" data search.log search.rc >audit.log 2>&1 &
audit_pid=$!
rc=0
python3 -Bu "$u/fleet.py" data/search "${families[@]}" \
  --extra catalogue --seed data/pilot --merge --tight --radius 11 --batch 32768 \
  --engine data/bin/engine --seconds "${SEARCH_SECONDS:-9600}" --target-23 --adaptive-openings "$@" \
  >search.log 2>&1 || rc=$?
echo "$rc" >search.rc
wait "$audit_pid" || exit 4
exit "$rc"
