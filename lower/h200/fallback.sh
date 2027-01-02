#!/usr/bin/env bash
# From the repo root on an unmetered sm_86 machine. Run only after the
# first body has finished. Require a verified positive for every row.
set -euo pipefail
engine=${1:?compact binary}
depth22=${2:?previous depth 22 directory}
depth23=${3:?previous depth 23 directory or dash if not needed}
inputs=${4:?axis targets}
dest=${5:?fresh job prefix}
u=lower/h200
axis=${6:-21}
case "$axis" in 21|6) ;; *) exit 2 ;; esac
prior=("$depth22")
if [[ "$depth23" != "-" ]]; then prior+=("$depth23"); fi
python3 -B "$u/open_rows.py" "${prior[@]}" >"$dest.remaining"
if test -s "$dest.remaining"; then
    echo 'Original body still has survivors. No fallback launched.'
    exit 0
fi
python3 -B "$u/axis_plan.py" "$inputs" "$axis" "$dest.22" --engine "$engine" --compact --depth 22
timeout --kill-after=30s 13200s python3 -B "$u/campaign.py" "$dest.22" \
  --engine "$engine" --canonical >"$dest.22.log" 2>&1
if ! tail -1 "$dest.22.log" | python3 -c '
import sys,json
line=sys.stdin.read()
if line.startswith("All rows have witnesses."):
    sys.exit(1)
r=json.loads(line)
sys.exit(0 if r["status"]=="audited_prefix_search" and r["missing"]>0 else 1)
'; then
    echo 'No confirmed depth-22 survivors. Check log.'
    exit 0
fi
python3 -B "$u/axis_plan.py" "$inputs" "$axis" "$dest.23" --engine "$engine" --compact
timeout --kill-after=30s 57600s python3 -B "$u/campaign.py" "$dest.23" \
  --engine "$engine" --canonical --local-compact --seconds 57000 \
  --prior "$dest.22" >"$dest.23.log" 2>&1
