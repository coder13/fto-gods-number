"""Run python3 -B lower/h200/trial_payload_test.py locally to test on bespin.

Send only the trial inputs and this test. Replace each launcher before staging.
No CUDA compilation or solver execution.
"""
import base64
import gzip
import hashlib
import json
import lzma
from pathlib import Path
import subprocess
import sys
import tempfile
import time


def check_remote():
    with tempfile.TemporaryDirectory(prefix='fto-payload-') as tmp:
        for profile, argv, expected, rows in json.load(sys.stdin):
            root = Path(tmp)/profile
            assert argv[:4] == ['python3', '-I', '-B', '-c']
            assert len(argv) <= 256 and max(map(len, argv)) <= 4096
            assert sum(len(x)+1 for x in argv) <= 65536
            packed = base64.b64decode(''.join(argv[6:]))
            assert hashlib.sha256(packed).hexdigest() == argv[5]
            command, files = json.loads(lzma.decompress(packed))
            assert {k: hashlib.sha256(v.encode()).hexdigest()
                    for k, v in files.items() if k != 'catalogue'} == expected
            assert {str(i+31): line for i, line in enumerate(files['catalogue'].splitlines())
                    if line != '1 1 -'} == rows
            small = profile == 'SMALL'
            assert command == (['lower/h200/price_trial.sh', '1.25'] if small else
                               ['lower/h200/midrange_trial.sh', profile, '1.25'])
            files[command[0]] = """#!/bin/bash
set -e
grep -q 'A singleton stabilizer contains only the identity' lower/h200/engine.cu
echo "mock $*"
echo diagnostic >&2
exit 37
"""
            mock = lzma.compress(json.dumps([command, files]).encode())
            assert argv[4].count('/tmp/fto-trial') == 1
            argv[4] = argv[4].replace('/tmp/fto-trial', str(root))
            bad = argv[:6]+[base64.b64encode(mock).decode()]
            failure = subprocess.run(bad, capture_output=True)
            assert failure.returncode and b'digest mismatch' in failure.stderr and not root.exists()
            good = argv[:5]+[hashlib.sha256(mock).hexdigest(), bad[-1]]
            subprocess.run(good, check=True, timeout=10)
            for _ in range(200):
                if (root/'exitcode').exists():
                    break
                time.sleep(.05)
            log = (root/'output.log').read_text()
            assert (root/'exitcode').read_text() == '37\n', log
            assert 'mock '+' '.join(command[1:])+'\ndiagnostic\n' in log, log
            failure = subprocess.run(good, capture_output=True)
            assert failure.returncode and b'FileExistsError' in failure.stderr
            if not small:
                with (root/'lower/h200/midrange.patch').open() as patch:
                    subprocess.run(['patch','-p1','--batch','-F0'], cwd=root, stdin=patch, check=True)
            subprocess.run(['python3','-IB','-c',
                "import sys; sys.path.insert(0,'lower/h200'); import fleet, check_openings, pilot_cost, test"],
                cwd=root, check=True)
            print(profile, 'passed', sum(len(x)+1 for x in argv), 'bytes')


def main():
    import trial_payload as t
    for profile, rate in [('other',1), ('SMALL',0), ('A100','nan'), ('A40','inf'), ('L40S',-1)]:
        try:
            t.proposal(profile,rate)
        except ValueError:
            continue
        raise AssertionError((profile,rate))
    pilot = t.HERE/'results/pilot24'
    with gzip.open(pilot/'catalogue.gz', 'rt') as f:
        lines = f.read().splitlines()
    rows = {i: lines[i-31] for i in (1120,1204,1103,1114)}
    cases = []
    for profile in ('SMALL','A40','A100','L40S'):
        names = ['upper/convert.py','upper/stickers32.py','lean/Fto/Data.lean',
                 'lean/Fto/Generators.lean','lean/Fto/Frames.lean']
        scripts = ['engine.cu','singleton-hash.patch'] + [m+'.py' for m in t.MODULES]
        scripts += (['build.sh','price_trial.sh'] if profile == 'SMALL' else
                    ['midrange_trial.sh','midrange.patch','midrange_test.cu'])
        names.extend('lower/h200/'+s for s in scripts)
        expected = {n: hashlib.sha256((t.ROOT/n).read_bytes()).hexdigest() for n in names}
        expected['reference.json'] = hashlib.sha256((pilot/'reference.json').read_bytes()).hexdigest()
        cases.append([profile,t.proposal(profile,1.25),expected,rows])
    import shlex
    program = Path(__file__).read_text().split("def main():")[0]+'check_remote()'
    subprocess.run(['ssh','bespin','python3 -IB -c '+shlex.quote(program)],
                   input=json.dumps(cases), text=True, check=True)


if __name__ == '__main__':
    main()
