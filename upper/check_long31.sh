#!/usr/bin/env bash
# Offline check. No rank files, search executables or GPU are needed.
set -euo pipefail
cd "$(dirname "$0")/.."
for f in upper/run_long31*.sh upper/check_long31_gpu.sh; do bash -n "$f"; done
python3 -B - <<'PY'
from hashlib import sha256
import json
from pathlib import Path
from subprocess import run, STDOUT
import sys
from tempfile import TemporaryDirectory

logs = Path('upper/results/long31')
for row in (logs/'evidence.sha256').read_text().splitlines():
    expected, name = row.split()
    if sha256((logs/name).read_bytes()).hexdigest() != expected:
        raise SystemExit('digest mismatch for '+name)
with TemporaryDirectory() as tmp:
    path = Path(tmp)/'Long31.lean'
    output = run([sys.executable, '-B', 'upper/long31.py', '--lean', path],
                 check=True, stdout=-1)
    if output.stdout != (logs/'long31-result.log').read_bytes():
        raise SystemExit('numerical mismatch')
    if path.read_bytes() != Path('lean/Fto/Long31.lean').read_bytes():
        raise SystemExit('generated theorem mismatch')
    print('matched evidence, totals and generated theorem')
    print(output.stdout.decode().splitlines()[-2])
    sample = run([sys.executable, '-B', 'upper/long31_pilot.py'], check=True, stdout=-1)
    if sample.stdout != (logs/'long31-pilot.log').read_bytes():
        raise SystemExit('sample count mismatch')
    print(sample.stdout.decode().splitlines()[0])
    records = json.loads((logs/'long31-sample.json').read_text())
    trial, = [r for r in records if r['shape'] == 21]
    gpu = (logs/'long31-gpu.log').read_text().splitlines()
    counts = [x.split()[:6] for x in gpu if x.startswith('depth ')]
    if counts != [x.split()[:6] for x in trial['search'][1:]]:
        raise SystemExit('CPU and GPU stage counts differ')
    if trial['hashes']['end']+'  late.end' not in gpu:
        raise SystemExit('CPU and GPU survivor digests differ')
    replay = [x.split()[:6] for x in gpu if x.startswith('initial ')]
    if replay != [['initial', counts[0][5], 'verified', str(int(counts[0][5])-int(counts[5][5])),
                   'remaining', counts[5][5]],
                  ['initial', counts[5][5], 'verified', str(int(counts[5][5])-int(counts[7][5])),
                   'remaining', counts[7][5]]]:
        raise SystemExit('GPU replay totals differ')
    print('matched CPU and GPU counts and survivor digest for shape 21')
    late = Path(tmp)/'Long31Late.lean'
    verify = run([sys.executable, '-B', 'upper/long31_rare.py', '--lean', late],
                 check=True, stdout=-1, stderr=STDOUT)
    if verify.stdout != (logs/'long31-late.log').read_bytes():
        raise SystemExit('late replay mismatch')
    if late.read_bytes() != Path('lean/Fto/Long31Late.lean').read_bytes():
        raise SystemExit('late theorem mismatch')
    print(verify.stdout.decode().splitlines()[1])
PY
python3 -B upper/long31_compare.py
cd lean
LEAN_NUM_THREADS=${LEAN_NUM_THREADS:-4} lake build Fto.Long31 Fto.Long31Late
