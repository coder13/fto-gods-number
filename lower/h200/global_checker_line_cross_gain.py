"""Test simultaneous nonfree AB and BA via individual edge triples."""
from global_checker_line_tile import *
from model import moves
def rings(faces):
    return [tuple(i for i in range(24,36) if moves[m][i]!=i) for m in faces]
def image(p,r):
    return sum(1<<(p[j]-24) for j in r)
aa,bb=rings(A),rings(B)
a,b=({image(identity,r) for r in rs} for rs in (aa,bb))
def ab(p):return any(image(p,r) in a for r in bb)
def ba(p):return any(image(p,r) in b for r in aa)
from model import rotations,group_actions
from pathlib import Path
from itertools import product
from hashlib import sha256
E=slice(24,36)
def ep(p):return bytes(i-24 for i in p[E])
def compose(x,y):return y.translate(x+bytes(244))
def subgroup(faces):
    v={ep(play(identity,[m+8*(d-1) for m,d in zip(faces,digits) if d]))
       for digits in product(range(3),repeat=4)}
    ext={compose(t,ep(r)) for t in v for r in rotations}
    assert len(v)==81 and len(ext)==972
    return {x+bytes(244) for x in v if x!=bytes(range(12))},ext
L,R=subgroup(A),subgroup(B)
def ambiguous(e,left,right):
    iv=bytes(e.index(i) for i in range(12))+bytes(244)
    return any(e.translate(g).translate(iv) in right[1] for g in left[0])
def both(e):return ambiguous(e,L,R) and ambiguous(e,R,L)
# Every paired symmetry preserving sides preserves this test by conjugation.
for p,c in group_actions():
    if set(p[i] for i in B_SITES)!=set(B_SITES):continue
    for g in (L,R):
        for m in (A if g==L else B):
            assert ep(mul(inverse(c),mul(moves[m],c)))+bytes(244) in g[0]
            assert ep(mul(inverse(p),mul(moves[m],p)))+bytes(244) in g[0]
        for r in rotations:assert ep(mul(inverse(p),mul(r,p))) in g[1]
cum=[[0]*81 for _ in range(12)]
for i,d in enumerate(h.depth):
    for j in range(d,12):cum[j][i%81]+=1
base=Path('results/global-checker-line-orbit.json')
ref=json.loads(base.read_bytes())
cert=[]
def witness(y,first,last):
    for m in first:
        for f in last:
            for n in (f,f+8):
                if mul(moves[m],y)[E]==mul(y,moves[n])[E]:
                    return [m,n]
    raise ValueError("no singleton")
def trial(case):
    w=case['word'];u=play(identity,w)
    assert case['overlap']==0 and case['tags']==288*81
    heads=[{} for _ in h.trit];selected={}
    triples=0
    for t,x in enumerate(h.trit):
        y=mul(x,u)
        keep=[]
        for z,v in enumerate(h.trit):
            e=mul(y,v)
            ok=both(ep(e))
            if ab(e) and ba(e):
                assert ok
                triples+=1
            if ok:
                assert ab(e) and ba(e)
                cert.append([int.from_bytes(e[E],"little"),*witness(e,A,B),*witness(e,B,A)])
                keep.append(z)
        if keep:selected[t]=keep
    # Charge one cheapest head per normalized palette and initial trit.
    for c,p in enumerate(h.core):
        k=norm(mul(p,u))
        for t in selected:
            heads[t][k]=min(heads[t].get(k,16),4+h.depth[81*c+t])
    by_cost=Counter();controls=0
    for t,keep in selected.items():
        for d,n in Counter(heads[t].values()).items():
            by_cost[d]+=n*sum(cum[min(11,23-d)][z] for z in keep)
        for z in keep[:2]:
            c=rng.randrange(11520)
            budget=19-h.depth[c*81+t]
            j=rng.randrange(11520)
            while h.depth[j*81+z]>budget:j=rng.randrange(11520)
            path=h.path(c*81+t)+w+h.path(j*81+z)
            y=play(solved,path)
            assert check(y,undo(path))==solved and both(ep(y))
            controls+=1
    return dict(w=w,triple_hits=triples,eligible=sum(map(len,selected.values())),
                charges=dict(sorted(by_cost.items())),one_copy=sum(by_cost.values()),controls=controls)
cases=[trial(r) for r in ref['cases']]
prior=json.loads(Path('results/global-checker-cross.json').read_text())['positions_at_least']
gain=sum(r['one_copy'] for r in cases)*24
print(json.dumps(dict(source=sha256(base.read_bytes()).hexdigest(),cases=cases,prior=prior,
    cert=cert,gain=gain,combined=prior+gain,controls=sum(r['controls'] for r in cases),
    seconds=perf_counter()-start),indent=2))
