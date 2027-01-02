"""Transport full-state 21-turn witnesses to selected neighbors of control A."""
import argparse
import json
from pathlib import Path
import sys
import time

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from model import group_actions, play, step
from inverse_six_test import conjugate
from extend23 import check
from guard_cover_routes import tables
from guard_cover_smt import S


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('probes',type=Path,nargs='+')
    args=ap.parse_args()
    start=time.monotonic()
    _,ix,selected,_=tables(json.loads((HERE/'guard-cover-local12.json').read_text()))
    def hit(x):
        return any(ix[s][tuple(sorted(tuple(sorted(i for i in S[s] if x[i]==c))
                   for c in {x[i] for i in S[s]}))] in selected[s] for s in range(2))
    a=bytes.fromhex((HERE.parent/'results/single-target/A.tsv').read_text().split()[1])
    neighbors={}
    for m in range(16):
        for n in range(16):
            y=play(a,[m,n])
            if hit(y):neighbors.setdefault(y,[m,n])
    assert len(neighbors)==96
    found={}
    for path in args.probes:
        for row in json.loads(path.read_text())['rows']:
            if not row['solution']:continue
            x=bytes.fromhex(row['state'])
            assert x==play(a,row['prefix']) and x in neighbors
            check(x,row['solution'],21)
            for p,c in group_actions():
                y=step(c,step(x,p))
                if y not in neighbors or y in found:continue
                turns=conjugate(p)
                w=[turns[m] for m in row['solution']]
                goal=check(y,w,21)
                found[y]=dict(prefix=neighbors[y],solution=w,state=y.hex(),goal=goal.hex())
    print(json.dumps(dict(neighbors=len(neighbors),verified=len(found),
                          remaining=len(neighbors)-len(found),
                          witnesses=sorted(found.values(),key=lambda x:x['prefix']),
                          seconds=round(time.monotonic()-start,3),
                          scope='Transported full-state solutions for neighbors of A only. '
                          'Exact distance 21 is conditional on the depth-22 exclusion for A.'
                          ),indent=2))


if __name__=='__main__':main()
