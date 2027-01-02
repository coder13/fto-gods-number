#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
python3 -B lower/h200/body_census.py
python3 -B lower/h200/palette_census.py | cmp - lower/h200/results/palette-census.json
python3 -B lower/h200/palette_ledger_test.py
python3 -B -m unittest discover -s lower/h200 -p neighbor_seeds_test.py
python3 -B lower/h200/neighbor_audit.py lower/h200/results/neighbors-20261231
python3 -B lower/h200/twist_complete.py
python3 -B lower/h200/coverage_account.py | cmp - lower/h200/results/coverage-account-20261231.json
python3 -B lower/h200/symmetry_census.py | cmp - lower/h200/results/symmetry-census.json
python3 -B lower/h200/symmetry_crosscheck.py
python3 -B -m unittest discover -s lower/h200 -p prefix_reduce_test.py
python3 -B - <<'PYTHON'
import subprocess, tempfile
from pathlib import Path
with tempfile.TemporaryDirectory() as out:
    subprocess.run(['python3','-B','lower/h200/solved_certificate.py','--lean',out],check=True)
    for f in Path(out).glob('SolvedRows*.lean'):
        subprocess.run(['cmp',f,Path('lean/Fto/Examples')/f.name],check=True)
PYTHON
python3 -B lower/h200/verify_six.py
python3 -B lower/h200/six_axis_inward_test.py
python3 -B lower/h200/six_lifted_shell.py
python3 -B lower/h200/conditional_verify.py | cmp - lean/Fto/Examples/ConditionalMin.lean
python3 -B lower/h200/twist_meet.py --six | grep -Fx 'verified 0579e38d9cf9421463854aeb 24 frame 0'
python3 -B lower/h200/twist_ball.py 3
python3 -B lower/h200/twist_ball.py 5
python3 -B lower/h200/twist_middle.py
python3 -B lower/h200/twist_ball_fast.py 7
python3 -B lower/h200/twist_radius_bound.py
python3 -B lower/h200/six_sample_test.py
python3 -B lower/h200/six_half.py
python3 -B lower/h200/six_half_prune.py
python3 -B lower/h200/six_verify_body.py
python3 -B lower/h200/six_supergroup.py
python3 -B lower/h200/six_graph.py
python3 -B lower/h200/six_shared.py --radius 6 --two-next
python3 -B lower/h200/six_shared.py --replay lower/h200/results/six-pair-22.paths
python3 -B lower/h200/twist_smaller_shell.py
python3 -B lower/h200/twist_packed.py --radius 7 --both --bridge
if [[ "${FTO_DEEP:-0}" == "1" ]]; then
  python3 -B lower/h200/six_lifted_shell.py --depth 8
  python3 -B lower/h200/six_shared.py --radius 8 --two-next | grep -F 'successor comparisons 2842025859 hits31 0 hits32 0 '
  python3 -B lower/h200/six_shared.py --radius 9 --even-next | grep -F 'successor comparisons 2141158128 hits31 0 hits32 0 '
  python3 -B lower/h200/twist_packed.py --radius 9 --both --even-next | grep -Fx 'verified 295ef4d1ad12d1c716ad 20 frame 0'
  python3 -B lower/h200/twist_packed.py --radius 8 --bridge --scalar | grep -Fx 'bridge candidates 5399546800 distinct 3550656046 hits 2'
fi
cd lean
lake build Fto.Lower.SampleJoin Fto.Lower.SharedCases Fto.Lower.SharedOdd Fto.Lower.SharedShell Fto.Lower.CosetMeet Fto.Lower.OrderSixBall Fto.Lower.TwoFronts Fto.Lower.TwistShell Fto.Lower.TwistPacked8 Fto.Lower.TwistPacked9 Fto.Lower.TwistPacked10
lake build Fto.Examples.LiftedZero Fto.Lower.UniversalJoin Fto.Lower.ThresholdCover
python3 -B ../lower/h200/palette_check.py | cmp - ../lower/h200/results/six-generic/lean-report.json
lake build Fto.Lower.OrderSixOrbit Fto.Lower.OrderSixLegal
lake build Fto.Lower.HalfPrune Fto.Lower.AxisInward Fto.Lower.Body33 Fto.Lower.OrbitMulti
lake build Fto.Lower.TwistPrefix Fto.Lower.TwistGate Fto.Examples.OrderSix Fto.Examples.ConditionalMin Fto.Examples.TwistCase
lake build Fto.Lower.BodyCensus Fto.Lower.Neighbor Fto.Lower.SharedOrbit Fto.Lower.SharedPositiveMap
python3 -B - <<'PY' | while IFS= read -r module; do
import json
from pathlib import Path
import re
manifest = json.loads(Path('../lower/h200/results/neighbors-20261231/manifest.json').read_text())
for row in manifest['certificates']:
    key = row['orbit_sha256'][:16]
    if not re.fullmatch('[0-9a-f]{16}', key):
        raise ValueError('invalid module key')
    print('Fto.Examples.Neighbor' + key)
PY
  lake build "$module"
done
