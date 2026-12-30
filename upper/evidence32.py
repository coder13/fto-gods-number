"""Assemble a compact report only for a complete external census.

Run from data/upper on Linux. The bundle includes checksums for the large
intermediates. A checksum is an integrity commitment, not a proof of coverage.
"""
from pathlib import Path
import re
import shutil
import subprocess as sp
from all_blocks import file, digest
from census32 import manifest
from deep_rows import exceptional
from prepare32 import REFERENCE
from rank_checkpoint import batches
from route_queue import names
from uniform_blocks import N

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
LOG = ROOT/'logs'
LEAN = ROOT/'formal/lean/Fto'


def require(test, why):
    if not test:
        raise ValueError(why)


def lines(name):
    return (LOG/name).read_text().splitlines()


def finish():
    require(__debug__ and Path.cwd() == ROOT/'data/upper', 'run unoptimized from data/upper')
    for stage in 'descent starts primitives map census secondary scalar rows headers routes orbit points lean pointlean'.split():
        require((LOG/(stage+'.ok')).is_file(),stage+' incomplete')
        status = LOG/(stage+'.exit')
        if status.exists():
            require(status.read_text() == '0\n', stage+' exit code')
    require(lines('plans.log')[-1] == '766 plan hashes matched', 'primary generation incomplete')
    require(lines('orbit.log')[-1]=='verified depth 16', 'incomplete depth-16 run')
    require('ORW1 verified depth 16 rows 9979200 witnesses 160324319' in lines('orbit.run'),
            'independent depth-16 word replay missing')
    require((LOG/'native.log').read_bytes()==(SRC/'results/native-rank.log').read_bytes(),
            'native downhill check')
    require((LOG/'actions.log').read_bytes()==(SRC/'results/check-actions.log').read_bytes(),
            'physical action check')
    require(lines('start-check.log') == [
        'rank-ten starts 25085166 centres matched, edge cycles matched, identical 25085166 translated 0'],
        'input representatives differ')
    require(lines('deep765.log')[-1]=='all ordinary rank-ten slots accounted for under external checks',
            'deep rows incomplete')
    require(lines('deep765.log')[1].startswith('complete rows 1396 matched 1396 '), 'high slots')
    require(lines('headers.log')[-1]=='verified headers 766 short 97 all-shape', 'plan headers')
    require(lines('checkpoint765.log')[-1].endswith(' remaining 0 difficult 1155720372584474880'),
            'nonzero two-sided remainder')
    groups = list(batches(766))
    old = (SRC/'results/checkpoint560.log').read_text().splitlines()
    require(lines('checkpoint765.log')[:71]==old[:71], 'previous 561 blocks')
    deferred = set(map(int,Path('checkpoint765.open').read_text().split()))
    ten, eleven = exceptional()
    require(deferred <= ten and len(eleven)==3, 'unlisted deferral')
    areas = lines('checkpoint765.log')[len(groups)]
    require(areas == f'blocks 766 passed {N-len(deferred)} open {len(deferred)} passed sha256 '
                     +digest(Path('checkpoint765.passed')), 'global slot tally')
    raw = []
    for lo,hi in groups:
        group = f'{lo}-{hi}'
        row = manifest(lo,hi)
        require(row == file(group,'checked').read_text(),'raw recheck '+group)
        raw.append(row)
    all_hashes = {name: h for h,name in (s.split() for s in ''.join(raw).splitlines())}
    require(len(REFERENCE)==3017 and REFERENCE.items() <= all_hashes.items(),'previous raw digests')
    routes = Path('certs/manifest.txt').read_text().splitlines()
    require([s.split()[0] for s in routes] == list(names(766)), 'route order')
    total = 0
    for line in routes:
        tag,plan,witness,n,moves = line.split()
        f = Path('certs')/(tag+'.routes')
        require(all_hashes[tag+'.plans']==plan and digest(f)==witness and f.stat().st_size==5*int(moves),
                'route receipt '+tag)
        total += int(moves)
    axioms = (LOG/'axioms.log').read_text()
    for name in ['Fto.Physical.Trapezoid.census32','Fto.Sliced.CensusPoints.certificates']:
        match = re.search(re.escape(name)+r"' depends on axioms:\s*\[([^\]]*)\]",axioms)
        require(match and set(re.split(r',\s*',match[1])) <= {'propext','Classical.choice','Quot.sound'},
                'axiom audit '+name)
    count = len(Path('points.tsv').read_text().splitlines())
    require(count>0 and len(Path('pointwise766.starts').read_text().splitlines())==count,
            'pointwise catalogue')
    require(f'(batches.map Batch.count).sum = {count} ' in (LEAN/'CensusPoints.lean').read_text(),
            'pointwise kernel count')
    sp.run(['sha256sum','-c',SRC/'results/run32-inputs.sha256'],check=True)
    directory = ROOT/'evidence32'
    directory.mkdir()
    (directory/'raw.sha256').write_text(''.join(raw))
    for name in ('descent.log native.log actions.log products.log lift.log selectors.log orbit.log '
                 'orbit.run orbit.sha256 plans.log checkpoint765.log deep765.log pointwise.log '
                 'point-cert.log secondary.log headers.log route-replay.log samples.log sample-replay.log '
                 'build.sha256 start-check.log regenerate.log axioms.log lean.run pointlean.run '
                 'census.run points.run').split():
        shutil.copyfile(LOG/name,directory/name)
    for name in ['checkpoint765.recheck','checkpoint765.open','pointwise766.starts','points.tsv']:
        shutil.copyfile(name,directory/name)
    shutil.copyfile('certs/manifest.txt',directory/'routes766.txt')
    shutil.copyfile(LEAN/'CensusPoints.lean',directory/'CensusPoints.lean')
    shutil.copytree(LEAN/'CensusPages',directory/'CensusPages')
    report = (f'External census 766 blocks, {N} rank-ten slots, {N-len(deferred)} passed, '
              f'{len(deferred)} deferred to the fixed rare join.\n'
              f'Entrance words {total}, individual starts {count}.\n'
              'All 1396 rows matched. No ordinary high slot remains.\n'
              'The 32-turn argument uses the published 23-turn trapezoid result and external '
              'rank and fibre checks. Lean verifies the conditional reduction and individual words.\n')
    (directory/'summary.txt').write_text(report)
    checks = ''.join(f'{digest(p)}  {p.relative_to(directory)}\n'
                     for p in sorted(directory.rglob('*')) if p.is_file())
    (directory/'SHA256SUMS').write_text(checks)
    sp.run(['tar','--zstd','-cf','evidence32.tar.zst','evidence32'],cwd=ROOT,check=True)
    print(report,end='')
    print(digest(ROOT/'evidence32.tar.zst'),' evidence32.tar.zst')


if __name__ == '__main__':
    finish()
