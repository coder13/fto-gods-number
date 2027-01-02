#!/usr/bin/env bash
# Local only. All intermediate ledgers, proof sources, and logs are retained.
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p data/lower
work=$(mktemp -d "$PWD/data/lower/orbit-replay.XXXXXXXX")
echo "Keeping proof run in $work"
(cd lean && lake build Fto.Lower.OrbitMulti)
python3 -B lower/h200/orbit_feed.py "$work/feed"
python3 -B lower/h200/orbit_multi.py "$work/feed/feed.tsv" "$work/proofs"
args=(-j "${JOBS:-2}")
if [ -n "${UNTIL:-}" ]; then args+=(--until "$UNTIL"); fi
python3 -Bu lower/h200/orbit_check.py "$work/feed/feed.tsv" "$work/proofs" "${args[@]}" | tee "$work/run.log"
python3 -B lower/h200/orbit_report.py "$work/feed/feed.tsv" "$work/proofs" \
    --reference lower/h200/results/orbit-1448/report.json | tee "$work/report.json"
