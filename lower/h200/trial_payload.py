"""Build an exec-pod argv locally. No network access or cloud actions."""
import base64
import gzip
import hashlib
import json
import lzma
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
UNIT = 'lower/h200/'
FAMILIES = (1120, 1204, 1103, 1114)
MODULES = ('axis campaign check_openings compare fleet geometry_audit model '
           'orbit_prefix pilot_cost positive prefix23 run screen symmetric test').split()
DEST = '/tmp/fto-trial'

# Verify before creating anything. mkdir is exclusive, including for symlinks.
STAGE = r'''
import base64, hashlib, json, lzma, os, subprocess, sys
from pathlib import Path
packed = base64.b64decode(''.join(sys.argv[2:]), validate=True)
if hashlib.sha256(packed).hexdigest() != sys.argv[1]:
    raise SystemExit('trial digest mismatch')
command, files = json.loads(lzma.decompress(packed))
os.umask(0o077)
root = Path('/tmp/fto-trial')
root.mkdir()
os.chdir(root)
for name, text in files.items():
    p = Path(name)
    if p.is_absolute() or '..' in p.parts:
        raise ValueError(name)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('xb') as f:
        f.write(text.encode())
wrapper = """
set +e
(
    set -e
    patch -p1 --batch -F0 < lower/h200/singleton-hash.patch
    exec bash "$@"
)
rc=$?
echo "$rc" > exitcode.tmp && mv exitcode.tmp exitcode
exit "$rc"
"""
with open('output.log','xb') as log:
    proc = subprocess.Popen(['bash','-c',wrapper,'trial',*command],
        start_new_session=True, stdin=subprocess.DEVNULL,
        stdout=log, stderr=subprocess.STDOUT)
print('started', proc.pid, root, sys.argv[1])
'''


def proposal(profile, rate):
    """Return a JSON-compatible argument list for exactly one matched trial."""
    if profile not in ('SMALL', 'A40', 'A100', 'L40S'):
        raise ValueError('unknown profile')
    price = float(rate)
    if isinstance(rate, bool) or not math.isfinite(price) or price <= 0:
        raise ValueError('expected a finite positive hourly rate')
    names = ['upper/convert.py', 'upper/stickers32.py',
             'lean/Fto/Data.lean', 'lean/Fto/Generators.lean', 'lean/Fto/Frames.lean',
             UNIT+'engine.cu', UNIT+'singleton-hash.patch']
    names.extend(UNIT+m+'.py' for m in MODULES)
    if profile == 'SMALL':
        command = [UNIT+'price_trial.sh', str(price)]
        names.append(UNIT+'build.sh')
    else:
        command = [UNIT+'midrange_trial.sh', profile, str(price)]
        names.extend([UNIT+'midrange.patch', UNIT+'midrange_test.cu'])
    names.append(command[0])
    files = {name: (ROOT/name).read_bytes().decode() for name in names}
    pilot = HERE/'results/pilot24'
    reference = (pilot/'reference.json').read_text()
    if tuple(row[0] for row in json.loads(reference)['jobs']) != FAMILIES:
        raise ValueError('unexpected reference jobs')
    files['reference.json'] = reference
    with gzip.open(pilot/'catalogue.gz', 'rt') as f:
        rows = f.read().splitlines()
    # fleet.py appends these to the 31 built-in bodies before selecting indices.
    files['catalogue'] = ''.join(
        (rows[i-31] if i in FAMILIES else '1 1 -')+'\n'
        for i in range(31, max(FAMILIES)+1))
    packed = lzma.compress(json.dumps([command, files]).encode())
    data = base64.b64encode(packed).decode()
    argv = ['python3', '-I', '-B', '-c', STAGE, hashlib.sha256(packed).hexdigest()]
    argv.extend(data[i:i+4096] for i in range(0, len(data), 4096))
    if len(argv) > 256 or max(map(len, argv)) > 4096:
        raise ValueError('exec-pod argument limits exceeded')
    return argv
