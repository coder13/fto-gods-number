"""Complete the corner-only lookup with charged macro paths for remaining states."""
from collections import Counter
import gzip
import heapq
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from model import corner_tree, identity, play, solved, undo
from extend23 import check
from corner_reduce import reduce_word


def main():
    output=Path(sys.argv[1]) if len(sys.argv)>1 else None
    if output: assert not output.exists()
    with gzip.open(HERE/'corner-certificate.json.gz','rt') as f:
        solutions={bytes.fromhex(k):tuple(int(c,16) for c in w)
                   for k,w in json.load(f)['solutions'].items()}
    rows=json.loads((HERE/'corner-join-bank.json').read_text())
    bank=[]
    for row in rows:
        w=tuple(int(c,16) for c in row['word'])
        if w:
            assert play(solved,w)[24:]==solved[24:]
            bank.append((play(identity,w)[:24],w))
    dist={identity[:24]:0}
    parent={identity[:24]:None}
    heap=[(0,identity[:24])]
    while heap:
        d,p=heapq.heappop(heap)
        if d!=dist[p]:continue
        table=p+bytes(232)
        for i,(q,w) in enumerate(bank):
            r=q.translate(table)
            nd=d+len(w)
            if nd<dist.get(r,10**9):
                dist[r]=nd
                parent[r]=(p,i)
                heapq.heappush(heap,(nd,r))
    assert len(dist)==11520
    for p,d in dist.items():
        c=bytes(solved[i] for i in p)
        if c in solutions and len(solutions[c])<=d:continue
        q,chunks=p,[]
        while parent[q] is not None:
            q,i=parent[q]
            chunks.append(bank[i][1])
        w=tuple(m for part in reversed(chunks) for m in part)
        assert len(w)==d
        solutions[c]=tuple(undo(w))
    assert set(solutions)==set(corner_tree())
    # Try two certified corner actions for the expensive residual cases.
    # The lookup uses the labelled corner action of each inverse solution.
    actions={}
    for c,w in solutions.items():
        if len(w)>23: continue
        p=play(identity,undo(w))[:24]
        assert bytes(solved[i] for i in p)==c
        actions[p]=tuple(w)
    improved=0
    for c,w in list(solutions.items()):
        if len(w)<=23: continue
        r=play(identity,undo(w))[:24]
        best=tuple(w)
        for p,u in actions.items():
            inv=bytes(p.index(i) for i in range(24))
            q=r.translate(inv+bytes(232))
            if q not in actions:continue
            v=actions[q]
            if len(u)+len(v)>len(best)+3:continue
            candidate=reduce_word(v+u)
            if len(candidate)<len(best):
                assert play(c+solved[24:],candidate)==solved
                best=candidate
        if len(best)<len(w):
            solutions[c]=best
            improved+=1
    for c,w in solutions.items():
        x=c+solved[24:]
        assert len(w)<=33 and play(x,w)==solved
        assert check(x,w,33)==solved
    hist=Counter(map(len,solutions.values()))
    print(json.dumps(dict(corner_states=len(solutions),within_23=sum(n for d,n in hist.items() if d<=23),
        max_bound=max(hist),improved_by_pair_search=improved,histogram=dict(sorted(hist.items())),
        scope='All visible corner states with solved edges and centres; fully charged constructive upper bounds.'
    ),indent=2))
    if output:
        obj=dict(format='FTO complete corner-only correction v1',
                 solutions={c.hex():''.join(format(m,'x') for m in w) for c,w in sorted(solutions.items())})
        raw=(json.dumps(obj,separators=(',',':'))+'\n').encode()
        with output.open('xb') as f:
            with gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0) as z:z.write(raw)


if __name__=='__main__':
    main()
