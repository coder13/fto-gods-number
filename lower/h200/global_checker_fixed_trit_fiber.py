"""Test core freedom at fixed trits on saved positive words."""
from collections import Counter
from hashlib import sha256
from itertools import groupby, product
from math import prod
from pathlib import Path
from time import monotonic
import json
import sys
from extend23 import check
from global_checker_route import A, B, End
from model import identity, play, step, undo

ROOT=Path(__file__).resolve().parent
CAP=100_000

def main():
    start=monotonic()
    raw=Path(sys.argv[1]).read_bytes()
    ends=[End(A),End(B)]
    supports=[set(range(24,36))|{36+3*f+i for f in faces for i in range(3)}
              for faces in (A,B)]
    cores=[{p:i for i,p in enumerate(e.core)} for e in ends]
    trits=[{p:i for i,p in enumerate(e.trit)} for e in ends]
    board={f:s for s,faces in enumerate((A,B)) for f in faces}
    byprice={}
    for s,e in enumerate(ends):
        for t in range(81):
            for c in range(11520):
                d=e.depth[81*c+t]
                byprice.setdefault((s,t,d),[]).append(81*c+t)

    def rank(s,w):
        p=play(identity,w); support=supports[s]
        c=bytes(i if i in support else p[i] for i in range(60))
        t=bytes(p[i] if i in support else i for i in range(60))
        return 81*cores[s][c]+trits[s][t]

    def normalize(w):
        runs=[(s,list(g)) for s,g in groupby(w,key=lambda m:board[m%8])]
        while True:
            out=[]
            for s,v in runs:
                r=rank(s,v)
                if not r:continue
                v=ends[s].path(r)
                if out and out[-1][0]==s:
                    r=rank(s,out.pop()[1]+v)
                    if not r:continue
                    v=ends[s].path(r)
                out.append((s,v))
            if len(out)==len(runs):
                assert play(identity,w)==play(identity,[m for _,v in out for m in v])
                return [(s,rank(s,v)) for s,v in out]
            runs=out

    records=[]
    seen=set()
    for line in raw.decode().splitlines():
        label,key,state,word=line.split()
        if label in seen:continue
        seen.add(label)
        x=bytes.fromhex(state); w=[int(c,16) for c in word]
        goal=check(x,w,21)
        runs=normalize(undo(w))
        assert play(goal,[m for s,r in runs for m in ends[s].path(r)])==x
        choices=[byprice[s,r%81,ends[s].depth[r]] for s,r in runs]
        total=prod(map(len,choices))
        if total>CAP:
            records.append(dict(label=label,tuples=total,complete=False))
            continue
        # Every choice has the same edge trits and exact price. Keep each
        # full labelled action so equal edge products cannot erase corners.
        actions=[[(r,step(ends[s].core[r//81],ends[s].trit[r%81]))
                  for r in rs] for (s,_),rs in zip(runs,choices)]
        # Fixed trits make the two center constraints independent.
        # A cores affect B centers, and B cores affect A centers.
        center_sites=[[36+3*f+i for f in faces for i in range(3)] for faces in (A,B)]
        sides=[]
        for s in (0,1):
            positions=[i for i,(board,_) in enumerate(runs) if board==s]
            passing=[]
            for selected in product(*(actions[i] for i in positions)):
                candidate=[a[0] for a in actions]
                for i,a in zip(positions,selected):candidate[i]=a
                y=goal
                for _,p in candidate:y=step(y,p)
                if all(y[i]==x[i] for i in center_sites[1-s]):
                    passing.append(tuple(a[0] for a in selected))
            sides.append((positions,passing))
        joined={}
        for ca in sides[0][1]:
            for cb in sides[1][1]:
                rs=[0]*len(runs)
                for positions,values in ((sides[0][0],ca),(sides[1][0],cb)):
                    for i,r in zip(positions,values):rs[i]=r
                y=goal
                for (s,_),r in zip(runs,rs):
                    y=step(y,step(ends[s].core[r//81],ends[s].trit[r%81]))
                assert y[24:]==x[24:]
                joined.setdefault(y[:24],tuple(rs))
        corners={}
        for candidate in product(*actions):
            y=goal
            for _,p in candidate:y=step(y,p)
            if y[24:]==x[24:]:
                corners.setdefault(y[:24],tuple(r for r,_ in candidate))
        assert x[:24] in corners
        assert set(corners)==set(joined)
        # Dual-check each distinct full-state hit, retaining its word.
        words=[]
        for corner,rs in corners.items():
            path=[m for (s,_),r in zip(runs,rs) for m in ends[s].path(r)]
            target=corner+x[24:]
            assert play(goal,path)==target
            check(target,undo(path),21)
            words.append(dict(corner=corner.hex(),solution=''.join(format(m,'x') for m in undo(path))))
        records.append(dict(label=label,tuples=total,complete=True,
            runs=len(runs),choices_per_run=list(map(len,choices)),
            side_candidates=[prod(len(choices[i]) for i in side[0]) for side in sides],
            side_center_passes=[len(side[1]) for side in sides],
            joined_center_pairs=prod(len(side[1]) for side in sides),
            distinct_corners=len(corners),words=words))
    assert len(records)==5
    out=dict(source_sha256=sha256(raw).hexdigest(),cap=CAP,records=records,
             seconds=round(monotonic()-start,3),
             scope='Fixed observed trits, run prices, order and goal frame for one representative '
                   'per saved label. Counts are corners at that fixed edge and center body; '
                   'no global novelty or whole-slice claim.')
    (ROOT/'results/global-checker-fixed-trit-fiber.json').write_text(json.dumps(out,indent=2)+'\n')
    print([(r['label'],r['tuples'],r.get('distinct_corners')) for r in records],
          'seconds',out['seconds'])

if __name__=='__main__':
    main()
