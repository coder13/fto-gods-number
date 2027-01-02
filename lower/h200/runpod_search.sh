#!/usr/bin/env bash
# Run one family in the staged A40 tree. The staging wrapper applies
# singleton-hash.patch before invoking this script.
set -euo pipefail
u=lower/h200
patch -p1 --batch -F0 < "$u/midrange.patch"
mkdir -p data/bin
nvcc -std=c++17 -O3 -DFTO_L40S -arch=sm_86 "$u/engine.cu" -o data/bin/engine
nvcc -std=c++17 -O3 -DFTO_L40S -arch=sm_86 "$u/midrange_test.cu" -o data/bin/check
timeout -k 5 30 data/bin/check
timeout -k 5 90 python3 -B "$u/test.py" data/bin/engine --fast
rc=0
python3 -Bu "$u/fleet.py" data/search 1245 --extra catalogue --seed data/pilot \
  --merge --tight --radius 11 --batch 32768 --engine data/bin/engine \
  --seconds 9900 >search.log 2>&1 || rc=$?
echo "$rc" > search.rc
if [[ "$rc" == 0 ]]; then
  python3 -Bu "$u/fleet_audit.py" data/search search.log --seed data/pilot >audit.log 2>&1 || exit 4
fi
exit "$rc"
