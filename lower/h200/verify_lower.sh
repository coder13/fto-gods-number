#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
shasum -a 256 -c lower/h200/results/audits/20261231-1427/SHA256SUMS
python3 -B lower/h200/paper_snapshot.py 20261231-1427 --check
python3 -B lower/h200/coverage_probe.py | diff - lower/h200/results/selected-coverage-probe-v2.json
python3 -B lower/h200/export_candidate_test.py
python3 -B lower/h200/evidence_test.py
python3 -B lower/h200/audit_positive_catalogue.py \
  --pilot-archive lower/h200/results/pilot24/ledger-handoff.tar.gz \
  --completed lower/h200/results/audits/20261231-1427/completed.tsv
cd lean
export LEAN_NUM_THREADS="${LEAN_NUM_THREADS:-2}"
lake build Fto.Examples.Body1161 Fto.Examples.Family1161 Fto.Examples.ExcludeSmoke Fto.Examples.GeneratedExclusionSmoke Fto.Examples.PhysicalExclusionSmoke Fto.Lower.Check
lake env lean Fto/Examples/Body1161.lean
