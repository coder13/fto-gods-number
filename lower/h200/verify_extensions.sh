#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
python3 -B lower/h200/extend23_test.py
python3 -B lower/h200/extend23_lean.py | cmp - lean/Fto/Examples/Extend23.lean
python3 -B - <<'PY'
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
with TemporaryDirectory() as d:
    out=Path(d)/'queue'
    subprocess.run(['python3','-B','lower/h200/extend23.py','--out',out],check=True)
    example=Path(d)/'Pending.lean'
    with example.open('w') as f:
        subprocess.run(['python3','-B','lower/h200/extend23_candidate.py',
                        out/'pending.tsv','0'],stdout=f,check=True)
    subprocess.run(['lake','build','Fto.Examples.Extend23'],cwd='lean',check=True)
    subprocess.run(['lake','env','lean',example],cwd='lean',check=True)
PY
python3 -B lower/h200/extend23_aligned.py | cmp - lean/Fto/Examples/Aligned.lean
(cd lean && lake build Fto.Examples.Aligned Fto.Lower.FixedDepth)
python3 -B lower/h200/corner_layers.py | cmp - lower/h200/results/corner-layers.json
python3 -B lower/h200/extend23_audit.py | cmp - lower/h200/results/extend23/six-report.json
echo 'Corner layers, endpoint certificates and extension report verified.'
