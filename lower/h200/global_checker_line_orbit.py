"""Transport a single costed tile over side-preserving images."""
from global_checker_line_tile import *
from model import group_actions,frames
from extend23 import rename
def apply(s,p,c):return mul(s,p).translate(c+bytes(196))
def label(s):
    e=min(bytes(fixed(mul(s,t))) for t in h.trit)
    k=bytes(active(mul(s,inverse(h.core[h.visible[s[:24]]]))))
    return e,k
side=[]
for p,c in group_actions():
    w=rename(p,range(16))
    if {w[j]%8 for j in B}!=set(B):continue
    assert all(apply(f,p,c) in frames for f in frames)
    assert {w[j] for j in h.moves}==set(h.moves)
    side.append((p,c))
assert len(side)==288
from model import moves
rings=[tuple(j for j in range(24,36) if moves[m][j]!=j) for m in B]
assert sorted(sum(rings,()))==list(range(24,36))
T={tuple(t[r[0]] for r in rings):t for t in h.trit}
assert len(T)==81
def fast(y):
    k=tuple(min(r,key=y.__getitem__) for r in rings)
    return bytes(fixed(mul(y,T[k])))
seen=set()
def orbit(w):
    t0=perf_counter()
    _,keys,tags,heads,_=next(batch([w]))
    counts=[sum(mask>>i&1 for mask in keys.values()) for i in range(81)]
    # Keep source core index by active key for constructive lookup.
    source=defaultdict(list)
    u=play(identity,w)
    for a,mask in enumerate(masks[len(w)]):
        if mask:source[norm(mul(h.core[a],u))].append((a,mask))
    t1=perf_counter()
    images=defaultdict(list)
    reps=[colour(mul(t,u)) for t in h.trit]
    for p,c in side:
        for i,x in enumerate(reps):
            y=apply(x,p,c)
            tag=fast(y)
            images[tag].append((p,c,i))
    t2=perf_counter()
    hist=Counter(map(len,images.values()))
    assert max(hist)==1,hist
    overlap=len(seen.intersection(images))
    seen.update(images)
    def lookup(x):
        tag=min(bytes(fixed(mul(x,t))) for t in h.trit)
        if tag not in images:return None
        (p,c,t),=images[tag]
        z=apply(x,inverse(p),inverse(c))
        k=label(z)[1]
        for a,mask in source.get(k,[]):
            if not mask>>t&1:continue
            head=h.path(a*81+t)+list(w)
            b=play(solved,head)
            # Pull back target site colours through unique corner and edge labels.
            q=h.core[h.visible[b[:24]]]
            r=h.core[h.visible[z[:24]]]
            core=h.corner[mul(inverse(q),r)[:24]]
            trit,=[i for i,d in enumerate(h.trit) if mul(b,d)[24:36]==z[24:36]]
            sol=rename(p,undo(head+h.path(core*81+trit)))
            assert check(x,sol)==apply(solved,p,c)
            return sol
        return None
    misses=0
    for p,c in side:
        a=rng.randrange(11520)
        while not masks[len(w)][a]:a=rng.randrange(11520)
        t=rng.choice([i for i in range(81) if masks[len(w)][a]>>i&1])
        x=apply(play(solved,h.path(a*81+t)+list(w)+h.path(rng.randrange(933120))),p,c)
        assert fast(x)==label(x)[0] and lookup(x) is not None
        y=bytearray(x)
        sites=[j for j in range(36,60) if j not in B_SITES]
        cols=[x[j] for j in sites];rng.shuffle(cols)
        for j,v in zip(sites,cols):y[j]=v
        misses+=lookup(bytes(y)) is None
    blocks=sum(counts)*288
    return dict(word=w,overlap=overlap,keys=len(keys),cores=sum(map(len,source.values())),heads=heads,
        per_copy=sum(counts),tags=len(images),blocks=blocks,positions=blocks*933120,
        holes=len(images)*369600-blocks,replays=len(side),perturbed_misses=misses,
        tile=t1-t0,transport=t2-t1,controls=perf_counter()-t2)
cases=[orbit(tuple(a+8*((i>>j)&1) for j,a in enumerate(A))) for i in range(16)]
assert all(r["overlap"]==0 for r in cases)
one={fast(play(mul(f,t),w))[:12] for f in frames for t in h.trit
     for w in [[]]+[[m] for a in A for m in (a,a+8)]}
four={k[:12] for k in seen}
edge_test=dict(through_one=len(one),four=len(four),shared=len(one & four))
totals={k:sum(r[k] for r in cases) for k in ("heads","cores","keys","tags","blocks","positions","holes","replays","tile","transport","controls")}
assert totals["blocks"]+totals["holes"]==369600*len(seen)
assert totals["positions"]==totals["blocks"]*933120
print(json.dumps(dict(setup=setup,edge_test=edge_test,cases=cases,totals=totals,total=perf_counter()-start),indent=2))
