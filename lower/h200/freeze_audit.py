"""Freeze and independently replay the currently completed positive evidence.

Run from any directory. This never modifies the live ledger or a worker.
The destination must be new. Failed audits retain their log for diagnosis.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RESULTS = HERE / 'results'
LIVE = RESULTS / 'runpod-a40'
PILOT = RESULTS / 'pilot24'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inputs(snapshot):
    paths = {snapshot / 'completed.tsv', PILOT / 'index-at-handoff.tsv',
             PILOT / 'ledger-handoff.tar.gz', PILOT / 'catalogue.gz',
             PILOT / 'positive23.tsv.gz', ROOT / 'lean/Fto/Data.lean',
             ROOT / 'lean/Fto/Generators.lean'}
    for name in ('batch1-replays.tar.gz', 'hist1112-depth22.tar.gz',
                 'target-prefix-1176-1157.tar.gz', 'next-batch-seeds.tar.gz',
                 'replay1120.tsv.gz', 'replay1245.tsv.gz', 'replay1408.tsv.gz'):
        paths.add(LIVE / name)
    for line in (snapshot / 'completed.tsv').read_text().splitlines()[1:]:
        evidence = line.split()[2]
        if evidence.startswith('target-ledgers/') or evidence == 'positive1179.txt.gz':
            paths.add(LIVE / evidence)
    for name in ('audit_positive_catalogue', 'ledger', 'target_ledger', 'model',
                 'run', 'positive_bank', 'audit_rows', 'axis', 'pilot_rows', 'positive'):
        paths.add(HERE / (name + '.py'))
    paths.update(ROOT / 'upper' / (name + '.py') for name in ('convert', 'stickers32'))
    return sorted(paths)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('name', help='new snapshot directory name')
    a = p.parse_args()
    if not a.name.replace('-', '').isdigit():
        p.error('use a numeric date or date-time name')
    dest = RESULTS / 'audits' / a.name
    dest.mkdir(parents=True, exist_ok=False)
    data = (LIVE / 'completed.tsv').read_bytes()
    if not data.endswith(b'\n'):
        raise ValueError('incomplete live ledger')
    (dest / 'completed.tsv').write_bytes(data)
    files = inputs(dest)
    before = {f: digest(f) for f in files}
    with (dest / 'replay.log').open('w') as log:
        subprocess.run([sys.executable, '-B', '-u', str(HERE / 'audit_positive_catalogue.py'),
                        '--pilot-archive', str(PILOT / 'ledger-handoff.tar.gz'),
                        '--completed', str(dest / 'completed.tsv')],
                       cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, check=True)
    if before != {f: digest(f) for f in files}:
        raise ValueError('an input changed during replay')
    before[dest / 'replay.log'] = digest(dest / 'replay.log')
    (dest / 'SHA256SUMS').write_text(''.join(
        f'{before[f]}  {f.relative_to(ROOT).as_posix()}\n' for f in sorted(before)))
    revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    (dest / 'provenance.json').write_text(json.dumps({
        'git_revision': revision, 'scope': 'positive solutions for selected families only',
        'manifest': 'SHA256SUMS', 'audit': 'audit_positive_catalogue.py'
    }, indent=2) + '\n')
    print('Frozen audit:', dest)
    print((dest / 'replay.log').read_text().splitlines()[-1])


if __name__ == '__main__':
    main()
