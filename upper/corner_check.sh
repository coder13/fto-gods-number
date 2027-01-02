#!/usr/bin/env bash
# Verify the numerical summaries, physical tile and matched fallback words.
# No GPU, solver, downloaded references or search databases are required.
set -euo pipefail
cd "$(dirname "$0")/.."
here=upper/results/repair
python3 -B upper/peak_verify.py --check-logs "$here/peak.tsv.gz" | cmp - lean/Fto/Peak.lean
python3 -B - <<'PY'
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
import sys

with TemporaryDirectory() as folder:
    for script, name in [('corner_tail', 'Clipped31'), ('tail_budget', 'ShortLimits'),
                         ('matched_routes', 'Matched')]:
        rebuilt = Path(folder) / (name + '.lean')
        run([sys.executable, '-B', f'upper/{script}.py', '--lean', rebuilt], check=True)
        if rebuilt.read_bytes() != (Path('lean/Fto') / rebuilt.name).read_bytes():
            raise SystemExit(f'generated module differs: {name}')
        print(f'{name} matches the stored module')
PY
cd lean
LEAN_NUM_THREADS=${LEAN_NUM_THREADS:-4} lake build Fto.LiftEntry Fto.Peak Fto.Clipped31 Fto.ShortLimits Fto.Matched
