"""Reconcile three-run endpoints against the pinned union."""
from hashlib import sha256
from pathlib import Path
import gzip
import json
import sys
from extend23 import check
from model import group_actions, step

ROOT=Path(__file__).resolve().parent

def main():
    source=Path(sys.argv[1])
    assert sha256(source.read_bytes()).hexdigest()==(
        'bd3076e6534f9a76703e8beb442b7b3a19e3dd831e4dd4e9557f8afb6e0f229c')
    baseline={bytes.fromhex(line.split()[2]) for line in source.read_text().splitlines()}
    b03=source.with_name('B03.tsv')
    baseline.add(bytes.fromhex(b03.read_text().split()[1]))
    files=[ROOT/f'results/global-checker-fixed-schedule-supply{s}.tsv.gz'
           for s in ('','-capped','-triple','-edge-pair')]
    for path in files:
        with gzip.open(path,'rt') as f:
            baseline.update(bytes.fromhex(line.split()[3]) for line in f)
    with gzip.open(ROOT/'results/global-checker-two-run-stripe.tsv.gz','rt') as f:
        baseline.update(bytes.fromhex(line.split()[1]) for line in f)
    group=group_actions()
    seen=set(); rows={}; additions=[]
    with gzip.open(ROOT/'results/global-checker-three-run-stripe.tsv.gz','rt') as f:
        for line in f:
            label,state,word=line.split()
            x=bytes.fromhex(state)
            check(x,[int(c,16) for c in word],21)
            orbit={step(c,step(x,p)) for p,c in group}
            key=min(orbit)
            row=rows.setdefault(label,dict(physical=0,baseline_overlap=0,new_orbits=0))
            row['physical']+=1
            if orbit & baseline:row['baseline_overlap']+=1
            elif key not in seen:
                row['new_orbits']+=1
                additions.append(dict(label=label,state=state,solution=word))
            seen.add(key)
    out=dict(source_sha256=sha256(source.read_bytes()).hexdigest(),
             baseline_raw_states=len(baseline),rows=rows,
             distinct_paired_orbits=len(seen),
             novel_paired_orbits=sum(r['new_orbits'] for r in rows.values()),
             additions=additions,
             scope='Native and geometric replay; overlap against pinned positives, '
                   'B03, four fixed schedules and the two-run stripe receipts. '
                   'Other historical inventories not reconciled.')
    (ROOT/'results/global-checker-three-run-stripe-audit.json').write_text(
        json.dumps(out,indent=2)+'\n')
    print(rows)

if __name__=='__main__':main()
