#!/usr/bin/env bash
# Recheck the stored summaries, late sticker solutions and generated Lean.
# The large searches and reference database are separate external inputs.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -B - <<'PY'
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
import sys

data = Path('upper/results/repair')
with TemporaryDirectory() as temp:
    for tool, flags, name, log in [
        ('label_verify', [], 'LabelEightTail', 'eight-check'),
        ('corner_tail', ['--label-eight'], 'ClippedEight', 'eight-mass'),
        ('label_choice', ['--with-21'], 'ClippedChoice', 'choice-result'),
        ('tail_budget', ['--normalized'], 'Normalized', 'choice-limits'),
    ]:
        rebuilt = Path(temp)/(name + '.lean')
        result = run([sys.executable, '-B', 'upper/'+tool+'.py', *flags, '--lean', rebuilt],
                     stdout=-1, check=True)
        if result.stdout != (data/(log+'.log')).read_bytes():
            raise SystemExit(f'{log} differs')
        if rebuilt.read_bytes() != (Path('lean/Fto')/rebuilt.name).read_bytes():
            raise SystemExit(f'{name} differs')
        print(f'{log} and {name} match')
PY
cd lean
LEAN_NUM_THREADS=${LEAN_NUM_THREADS:-4} lake build Fto.LabelEight Fto.ClippedEight Fto.ClippedChoice Fto.Normalized
