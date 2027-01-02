"""Group complete axis-block suffixes by labelled right checkerboard cosets."""
from collections import defaultdict,Counter
from family_wave_mixed_incidence_verify import components,mul,inv
from global_checker_route import A,B
from model import identity,moves
from global_checker_cells import HIST
from itertools import accumulate

def probe(depth,export=False):
    core,trit=components(B)
    back={p[:24]:inv(p) for p in core}
    triples=[tuple(j for j in range(24,36) if moves[f][j]!=j) for f in B]
    # Rotate each edge triple independently to put its minimum first.
    index={tuple(t[g[0]] for g in triples):t for t in trit}
    assert len(index)==81
    def key(p):
        q=mul(p,back[p[:24]])
        return mul(q,index[tuple(min(g,key=q.__getitem__) for g in triples)])
    blocks=[]
    for f in A:
        g,=[g for g in B if mul(moves[f],moves[g])==mul(moves[g],moves[f])]
        for x in [f,f+8]:
            blocks.append((f,(x,),True))
            for y in [g,g+8]:blocks.append((f,(x,y),False))
        for y in [g,g+8]:blocks.append((f,(y,),False))
    groups=defaultdict(list)
    def visit(p,n,last,first):
        for ax,w,terminal in blocks:
            d=n+len(w)
            if ax==last or d>depth:continue
            q=p
            for t in w:q=mul(q,moves[t])
            start=ax if n==0 else first
            if terminal:groups[key(q)].append((start,d,q))
            if d<depth:visit(q,d,ax,start)
    visit(identity,0,None,None)
    if export:
        multi=[row for row in groups.values() if len(row)>1]
        data=[len(multi)]
        for row in multi:
            data.append(len(row))
            for f,d,q in row:
                data.extend([f,d,*(x-24 for x in q[24:36])])
        return ' '.join(map(str,data)).encode()
    ball=list(accumulate(HIST))
    for prev in A[:1]:
        rows=[[v for v in row if v[0]!=prev] for row in groups.values()]
        counts=Counter(len(row) for row in rows if row)
        for radius in [8,9]:
            raw=cap=distinct=0
            for row in rows:
                raw+=sum(ball[min(11,radius+depth-d)] for _,d,q in row)
                size=sum(ball[min(11,radius+depth-d)] for q,d in {q:d for _,d,q in sorted(row,key=lambda x:-x[1])}.items())
                distinct+=size
                cap+=min(size,933120)
            print(depth,radius,counts,raw,distinct,cap,1-cap/raw)
if __name__=='__main__':
    import sys
    probe(int(sys.argv[1]))
