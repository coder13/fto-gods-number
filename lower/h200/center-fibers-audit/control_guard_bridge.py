"""Seek 21-turn selected-slice witnesses on shortest paths from control A."""
import argparse
import json
from pathlib import Path
import sys
import time

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from model import allow, identity, moves, play, solved, undo
from extend23 import check
from guard_cover_routes import tables
from guard_cover_smt import S


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('cover',type=Path)
    ap.add_argument('--depth',type=int,default=5)
    args=ap.parse_args()
    assert 1<=args.depth<=5
    start=time.monotonic()
    P,ix,selected,_=tables(json.loads(args.cover.read_text()))
    def hit(x):
        for s in range(2):
            part=tuple(sorted(tuple(sorted(i for i in S[s] if x[i]==c))
                              for c in {x[i] for i in S[s]}))
            if ix[s][part] in selected[s]:return True
        return False
    a=bytes.fromhex((HERE.parent/'results/single-target/A.tsv').read_text().split()[1])
    scramble=[int(c,16) for c in json.loads((HERE.parent/'results/single-target/A23.json').read_text())['result']['scramble']]
    path=undo(scramble)
    assert len(path)==23 and play(a,path)==solved
    assert not hit(a) and not any(hit(play(a,[m])) for m in range(16))
    # Enumerate actions of trace-normal words up to the given depth.
    actions=[(identity,())]
    frontier=[(identity,())]
    for _ in range(args.depth):
        nxt=[]
        for p,w in frontier:
            for m in range(16):
                if w and not allow[16*w[-1]+m]:continue
                nxt.append((moves[m].translate(p+bytes(196)),w+(m,)))
        actions.extend(nxt);frontier=nxt
    split=min(2+2*args.depth,23)
    z=play(a,path[:split])
    reverse={}
    for p,w in actions:
        x=p.translate(z+bytes(196))
        if x not in reverse:reverse[x]=w
    results=[]
    endpoints=set()
    for m in range(16):
        for n in range(16):
            prefix=(m,n)
            y=play(a,prefix)
            if y in endpoints or not hit(y):continue
            endpoints.add(y)
            for p,w in actions:
                x=p.translate(y+bytes(196))
                v=reverse.get(x)
                if v is None:continue
                tail=list(w)+undo(v)+path[split:]
                if len(tail)>21:continue
                assert play(y,tail)==solved
                assert check(y,tail,21)==solved
                assert check(a,list(prefix)+tail,23)==solved
                results.append(dict(prefix=list(prefix),state=y.hex(),
                                    solution=''.join(format(k,'x') for k in tail)))
                break
    print(json.dumps(dict(selected_two_move_endpoints=len(endpoints),
        reached_on_rewritten_control_paths=len(results),witnesses=results,
        seconds=round(time.monotonic()-start,3),
        scope='Positive 21-turn examples only. A has recorded distance 23 conditional on '
              'its native depth-22 exclusion. No full-slice coverage follows.'
    ),indent=2))


if __name__=='__main__':main()
