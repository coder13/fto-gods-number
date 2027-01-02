#!/usr/bin/env bash
set -euo pipefail
u=lower/h200
rc=0
python3 -Bu "$u/fleet.py" data/search 1408 --extra catalogue \
  --merge --tight --radius 11 --batch 32768 \
  --engine /tmp/fto-trial/data/bin/engine --seconds 9000 >search.log 2>&1 || rc=$?
echo "$rc" >search.rc
if [[ "$rc" == 0 ]]; then
  python3 -Bu "$u/fleet_audit.py" data/search search.log >audit.log 2>&1 || rc=4
fi
echo "$rc" >exitcode
exit "$rc"
