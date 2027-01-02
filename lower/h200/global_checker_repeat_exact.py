"""Exact fixed-edge overlap between two tails, on archived physical arrivals."""
from collections import defaultdict
from time import perf_counter
from model import play,step,identity,solved,group_actions
from global_checker_route import B_SITES

def audit(core,trits,balls,k,states,query=None):
    start=perf_counter()
    u,v=(0,1),(1,0)
    p,q=[play(identity,w) for w in (u,v)]
    assert p[24:36]==q[24:36]
    # For a given destination edge there is exactly one trit per source.
    slices=defaultdict(list)
    for s in states:
        for t,h in enumerate(trits):
            x=step(s,h)
            slices[step(x,p)[24:36]].append((x,t))
    assert len(slices)==81 and all(len(L)==423 for L in slices.values())
    def colors(s,w):return bytes(s[w[j]] for j in B_SITES)
    def pairs(rows):
        idx=defaultdict(list)
        for j,(y,t) in enumerate(rows):idx[colors(y,q)].append(j)
        return [(i,j) for i,(x,t) in enumerate(rows) for j in idx[colors(x,p)]]
    def free(e):
        return sum(all(c[e[h[j]-24]]==e[j-24] for j in range(24,36))
                   for h,c in group_actions())==1
    options=[(len(pairs(rows)),e) for e,rows in slices.items() if free(e)]
    n,e=max(options)
    rows=slices[e]
    print('free',len(options),'edge',e.hex(),'palette ties',n,'setup',perf_counter()-start)
    # Single archived 13-turn entry per block, ≤8 B moves then two turns.
    before=perf_counter()
    sizes=[sum((m>>t)&1 for m in balls[8]) for t in range(81)]
    mass=sum(sizes[t] for x,t in rows)
    indices={step(solved,c)[:24]:j for j,c in enumerate(core)}
    assert len(indices)==len(core)==11520
    invq=bytes(q.index(j) for j in identity)
    r=step(p,invq)
    print('mass',mass,'index',perf_counter()-before)
    print('pairs',pairs(rows)[:12])
    # Normalize corners. x_i c R = x_j d forces d=c h by unique
    # corner action; the remaining centre test is x_i c R h^-1 c^-1=x_j.
    before=perf_counter()
    def inv(a):return bytes(a.index(j) for j in identity)
    normal=[indices[x[:24]] for x,t in rows]
    norm=[step(x,inv(core[normal[i]])) for i,(x,t) in enumerate(rows)]
    h=core[indices[step(solved,r)[:24]]]
    assert h[:24]==r[:24]
    correction=step(r,inv(h))
    sites=tuple(j for j in range(36,60) if j not in B_SITES)
    masks=defaultdict(int)
    for i,c in enumerate(core):
        z=step(step(c,correction),inv(c))
        masks[bytes(z[j] for j in sites)]|=1<<i
    print('distinct conjugates',len(masks),'build',perf_counter()-before)
    before=perf_counter()
    def allowed(j,t,right):
        # c is expressed in normalized coordinates on the left.
        a=inv(core[normal[j]])
        bits=0
        for i,c in enumerate(core):
            local=step(a,c)
            if right:local=step(local,h)
            if (balls[8][indices[step(solved,local)[:24]]]>>t)&1:bits|=1<<i
        assert bits.bit_count()==sizes[t]
        return bits
    assert len(options)==81
    assert len({bytes(e[h[j]-24] for j in range(24,36)).translate(c+bytes(range(60,256))) for e in slices for h,c in group_actions()})==81*576
    assert all(c[j]==j for c in core for j in B_SITES)
    assert all(t[j]==j for t in trits for j in sites)
    # Normalized A colours do not change when the trit changes.
    def match_mask(x,y):
        match=0
        for perm,bits in masks.items():
            if all(x[a]==y[b] for a,b in zip(perm,sites)):match|=bits
        return match
    pairs_all={e:pairs(rr) for e,rr in slices.items()}
    distinct=set(pair for ps in pairs_all.values() for pair in ps)
    hits={(i,j):match_mask(norm[i],norm[j]) for i,j in distinct}
    print('all edges',sum(map(len,pairs_all.values())),len(distinct),sum(bool(m) for m in hits.values()),'time',perf_counter()-before)
    before=perf_counter()
    overlap=total=discard=0
    checked=[]
    for edge,rr in slices.items():
        total+=sum(sizes[t] for x,t in rr)
        discard+=sum(sizes[rr[j][1]] for j in {j for _,j in pairs_all[edge]})
        for i,j in pairs_all[edge]:
            match=hits[i,j]
            common=match & allowed(i,rr[i][1],False) & allowed(j,rr[j][1],True) if match else 0
            if match:
                print('match',edge.hex(),i,j,match.bit_count(),common.bit_count())
            overlap+=common.bit_count()
            if edge==e or match:checked.append((rr,i,j,common))
    assert total==423*764355 and overlap==88 and discard-overlap==670155
    # Reverse membership in either tail. Supplied legal targets must be in
    # the selected physical frame. Each recovered source has a unique trit.
    lookup={}
    for i,s in enumerate(states):
        trit=min(trits,key=lambda t:step(s,t)[24:36])
        z=step(step(s,trit),inv(core[normal[i]]))
        assert z[24:36]==bytes(k) and z[:24]==solved[:24] and z not in lookup
        lookup[z]=i
    def membership(y):
        if y[24:36] not in slices:raise ValueError('outside the 81 selected physical edges')
        found=[]
        for tail in (p,q):
            x=step(y,inv(tail))
            c=core[indices[x[:24]]]
            z=step(x,inv(c))
            trit=min(trits,key=lambda t:step(z,t)[24:36])
            i=lookup.get(step(z,trit))
            if i is None:continue
            _,t=slices[y[24:36]][i]
            a=step(inv(core[normal[i]]),c)
            if balls[8][indices[step(solved,a)[:24]]]>>t&1:
                assert step(step(step(states[i],trits[t]),a),tail)==y
                found.append((tail==q,i,t))
        return found
    if query is not None:print('membership',membership(bytes.fromhex(query)))
    pop=369600**2*11520
    print('one',total,'overlap',overlap,'second',total-overlap,'union',2*total-overlap,
          'recovered over palette-only',discard-overlap,'missing',81*pop-2*total+overlap,
          'mask time',perf_counter()-before)
    before=perf_counter()
    def direct(rr,i,w):
        x,t=rr[i]
        return {play(step(x,c),w) for j,c in enumerate(core) if balls[8][j]>>t&1}
    for rr,i,j,common in checked:
        actual=direct(rr,i,u)&direct(rr,j,v)
        z=step(rr[i][0],inv(core[normal[i]]))
        predicted={play(step(z,c),u) for b,c in enumerate(core) if common>>b&1}
        assert actual==predicted
        assert all(len(membership(s))==2 for s in actual)
    for s in states[::35]:
        assert membership(step(s,p)) and membership(step(s,q))
    gap=bytearray(step(states[0],p))
    gap[36:39],gap[39:42]=gap[39:42],gap[36:39]
    assert not membership(bytes(gap))
    print('full controls',len(checked),'time',perf_counter()-before,'all after sources',perf_counter()-start)
