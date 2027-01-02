"""Replay stripe receipts and reconcile with the pinned named inventory."""
from pathlib import Path
from hashlib import sha256
from collections import defaultdict
import gzip
import json
import sys
from model import group_actions, step
from extend23 import check
from global_checker_guard_slice_seeds import S

ROOT=Path(__file__).resolve().parent
SOURCE=Path(sys.argv[1])
assert sha256(SOURCE.read_bytes()).hexdigest()==(
    'bd3076e6534f9a76703e8beb442b7b3a19e3dd831e4dd4e9557f8afb6e0f229c')

def main():
    baseline={bytes.fromhex(line.split()[2]) for line in SOURCE.read_text().splitlines()}
    b03=SOURCE.with_name('B03.tsv')
    baseline.add(bytes.fromhex(b03.read_text().split()[1]))
    files=[ROOT/f'results/global-checker-fixed-schedule-supply{s}.tsv.gz'
           for s in ('','-capped','-triple','-edge-pair')]
    for path in files:
        with gzip.open(path,'rt') as f:
            for line in f:baseline.add(bytes.fromhex(line.split()[3]))
    group=group_actions()
    def images(x):return {step(c,step(x,p)) for p,c in group}
    orbits={}
    rows=defaultdict(lambda:dict(physical=0,overlap=0,new_orbits=0))
    receipts=ROOT/'results/global-checker-two-run-stripe.tsv.gz'
    with gzip.open(receipts,'rt') as f:
        for line in f:
            label,state,word=line.split()
            x=bytes.fromhex(state)
            check(x,[int(c,16) for c in word],21)
            orbit=images(x)
            key=min(orbit)
            row=rows[label]
            row['physical']+=1
            if orbit & baseline:row['overlap']+=1
            elif key not in orbits:row['new_orbits']+=1
            orbits.setdefault(key,label)
    out=dict(source_sha256=sha256(SOURCE.read_bytes()).hexdigest(),
             baseline_sha256={p.name:sha256(p.read_bytes()).hexdigest()
                              for p in [b03,*files]},
             baseline_raw_states=len(baseline),receipts=len(orbits),
             rows=dict(rows),distinct_paired_orbits=len(orbits),
             novel_paired_orbits=sum(r['new_orbits'] for r in rows.values()),
             scope='Native and geometric replay of all receipts. Orbit overlap '
                   'against the named positive file, B03 and four schedule '
                   'catalogues only. Other historical inventories are excluded.')
    (ROOT/'results/global-checker-two-run-stripe-audit.json').write_text(
        json.dumps(out,indent=2)+'\n')
    print(dict(rows), 'distinct paired orbits',len(orbits))

if __name__=='__main__':main()
