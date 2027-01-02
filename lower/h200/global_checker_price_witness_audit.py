"""Classify saved positive witnesses by the priced gate without searching."""
from collections import Counter
from hashlib import sha256
from itertools import groupby
from pathlib import Path
import json
import sys
from extend23 import check
from global_checker_route import A, B, End
from model import frames, group_actions, identity, play, step, undo


def main():
    source = Path(sys.argv[1])
    raw = source.read_bytes()
    ends = [End(A), End(B)]
    supports = [set(range(24,36)) | {36+3*f+i for f in faces for i in range(3)}
                for faces in (A,B)]
    cores = [{p:i for i,p in enumerate(end.core)} for end in ends]
    trits = [{p:i for i,p in enumerate(end.trit)} for end in ends]
    board = {f:s for s,faces in enumerate((A,B)) for f in faces}

    def price(side, word):
        p = play(identity,word)
        support = supports[side]
        c = bytes(i if i in support else p[i] for i in range(60))
        t = bytes(p[i] if i in support else i for i in range(60))
        rank = 81*cores[side][c]+trits[side][t]
        assert play(identity,ends[side].path(rank)) == p
        return ends[side].depth[rank], ends[side].path(rank)

    def normalize(word):
        runs = [(s,list(w)) for s,w in groupby(word,key=lambda m:board[m%8])]
        while True:
            out = []
            for side,w in runs:
                d,v = price(side,w)
                if not d:
                    continue
                if out and out[-1][0]==side:
                    d,v = price(side,out.pop()[1]+v)
                    if not d:
                        continue
                out.append((side,v))
            if len(out)==len(runs):
                assert play(identity,word)==play(identity,[m for _,w in out for m in w])
                return out
            runs=out

    rows=[]
    group=group_actions()
    orbits={}
    for line in raw.decode().splitlines():
        label,key,state,word = line.split()
        x=bytes.fromhex(state)
        canonical=min(step(c,step(x,p)) for p,c in group)
        orbit=orbits.setdefault(canonical,len(orbits))
        w=[int(c,16) for c in word]
        goal=check(x,w,21)
        runs=normalize(undo(w))
        costs=[len(v) for _,v in runs]
        boards=[sum(len(v) for s,v in runs if s==side) for side in (0,1)]
        n=len(costs)
        head=sum(costs[:-1])
        maxhead=max(costs[:-1],default=0)
        prior=n<=7 or head<=16
        gate8=8<=n<=9 and (min(boards)<=4 or maxhead<=3)
        gate10=10<=n<=11 and (min(boards)<=4 or maxhead<=2)
        category='prior' if prior else '8-9 gate' if gate8 else '10-11 gate' if gate10 else 'outside'
        rows.append(dict(label=label,key=key,orbit=orbit,frame=frames.index(goal),
                         original_turns=len(w),normalized_cost=sum(costs),runs=n,
                         prices=costs,board_prices=boards,category=category))
    assert len(rows)==80 and len({(r['label'],r['key']) for r in rows})==80
    out=dict(source_sha256=sha256(raw).hexdigest(),count=len(rows),paired_orbits=len(orbits),
             categories=dict(Counter(r['category'] for r in rows)),
             run_histogram=dict(Counter(r['runs'] for r in rows)),rows=rows,
             scope='Preselected positive receipts only. Classification is of these words, '
                   'not a proof of minimum run count or nonmembership in another class.')
    print(json.dumps({k:v for k,v in out.items() if k!='rows'},indent=2))
    (Path(__file__).resolve().parent/'results/global-checker-price-witness-audit.json').write_text(
        json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
