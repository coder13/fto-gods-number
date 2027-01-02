"""Transport a verified control geodesic via commuting turns and short relations.

Positive witnesses only. The bounded rewrite search never proves a missing path.
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import sys
import time

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from model import allow, identity, moves, play, solved, frames, undo
from guard_cover_routes import tables
from guard_cover_smt import S
from extend23 import check


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--steps',type=int,default=100)
    args=ap.parse_args()
    start=time.monotonic()
    _,ix,selected,_=tables(json.loads((HERE/'guard-cover-local12.json').read_text()))
    def hit(x):
        return any(ix[s][tuple(sorted(tuple(sorted(i for i in S[s] if x[i]==c))
                   for c in {x[i] for i in S[s]}))] in selected[s] for s in range(2))
    a=bytes.fromhex((HERE.parent/'results/single-target/A.tsv').read_text().split()[1])
    scramble=[int(c,16) for c in json.loads(
        (HERE.parent/'results/single-target/A23.json').read_text())['result']['scramble']]
    probe=json.loads((HERE/'guard-fullstate-60s.json').read_text())
    words=[undo(scramble)]
    for row in probe['rows']:
        if row['solution']: words.append(row['prefix']+row['solution'])
    assert all(len(w)==23 and play(a,w) in frames for w in words)
    for w in words: check(a,w,23)
    # Index equal length-five trace-normal words by their full 60-site action.
    # Only collisions are retained in the relation table.
    first={}; alternatives=defaultdict(list)
    def visit(p,w):
        if len(w)==5:
            old=first.setdefault(p,w)
            if old!=w:
                alternatives[old].append(w)
                alternatives[w].append(old)
            return
        for m in range(16):
            if w and not allow[16*w[-1]+m]:continue
            visit(moves[m].translate(p+bytes(196)),w+(m,))
    visit(identity,())
    rels=sum(len(v) for v in alternatives.values())//2
    del first
    comm=[[moves[j].translate(moves[i]+bytes(196)) ==
           moves[i].translate(moves[j]+bytes(196)) for j in range(16)] for i in range(16)]
    def front(w,i,j=None):
        indices=[i] if j is None else [i,j]
        return [w[k] for k in indices]+[v for k,v in enumerate(w) if k not in indices]
    endpoints={}
    def collect(w):
        # All two-turn prefixes obtainable by adjacent commuting swaps.
        for i,m in enumerate(w):
            if any(not comm[m][w[k]] for k in range(i)):continue
            w1=front(w,i)
            for j in range(1,len(w1)):
                n=w1[j]
                if any(not comm[n][w1[k]] for k in range(1,j)):continue
                w2=[w1[0],w1[j]]+[v for k,v in enumerate(w1) if k not in (0,j)]
                prefix=w2[:2]
                y=play(a,prefix)
                if y in endpoints or not hit(y):continue
                assert play(a,w2)==play(a,w)
                check(y,w2[2:],21)
                endpoints[y]=dict(prefix=prefix,solution=w2[2:],state=y.hex())
    for w in words:collect(w)
    initial=len(endpoints)
    def canonical(w):
        # Lexicographically least linear extension of the noncommutation order.
        left=list(range(len(w))); out=[]
        while left:
            ready=[i for t,i in enumerate(left)
                   if all(comm[w[i]][w[j]] for j in left[:t])]
            i=min(ready,key=lambda i:(w[i]%8,w[i]//8,i))
            out.append(w[i]); left.remove(i)
        return tuple(out)
    def substitutions(w):
        n=len(w)
        blockers=[sum(1<<j for j in range(i) if not comm[w[i]][w[j]])
                  for i in range(n)]
        for start in range(n-4):
            chosen=[start]
            def visit(pos, skipped):
                if len(chosen)==5:
                    sub=canonical([w[i] for i in chosen])
                    if sub not in alternatives:return
                    rest=[w[i] for i in range(start,n) if i not in chosen]
                    for alt in alternatives[sub]:
                        yield tuple(w[:start])+alt+tuple(rest)
                    return
                need=5-len(chosen)
                for i in range(pos,n-need+1):
                    if blockers[i]&skipped:continue
                    # Earlier unchosen letters become the ones crossed.
                    newskip=skipped
                    for j in range(pos,i):newskip|=1<<j
                    if blockers[i]&newskip:continue
                    chosen.append(i)
                    yield from visit(i+1,newskip)
                    chosen.pop()
            yield from visit(start+1,0)
    queue=[canonical(w) for w in words]
    seen=set(queue); changes=0; scanned=0
    while queue and scanned<args.steps:
        w=queue.pop(0); scanned+=1
        for alt in substitutions(w):
            v=canonical(alt)
            if v in seen:continue
            seen.add(v); changes+=1
            if play(a,v) not in frames:raise AssertionError('invalid relation')
            collect(v)
            queue.append(v)
    print(json.dumps(dict(steps=args.steps,scanned_words=scanned,remaining_words=len(queue),relations=rels,
                          changed_words=changes,initial_endpoints=initial,
                          total_endpoints=len(endpoints),
                          witnesses=list(endpoints.values()),
                          seconds=round(time.monotonic()-start,3),
                          scope='Distinct selected-slice two-turn neighbors of A only. '
                          'No assertion about unvisited endpoints or full slices.'),indent=2))


if __name__=='__main__':main()
