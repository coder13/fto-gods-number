"""Real 423-block repeated-edge trial with mixed budgets, forward/reverse and duplicate."""
from array import array
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run
from time import perf_counter
from global_checker_route import A,B_SITES
from model import identity,moves,step,play,group_actions,solved
from os import getenv

def audit(core,trits,balls,states,query=None):
    start=perf_counter()
    original=bytes.fromhex('1c18231f1e1d1b2021221a19')
    if getenv('FTO_EDGE_PANEL'):
        dest=sorted({play(step(states[0],t),(0,1))[24:36] for t in trits}-{original})
        assert len(dest)==80
        edges=[dest[0],dest[39],dest[79]]
        images={bytes(c[e[h[i]-24]] for i in range(24,36)) for h,c in group_actions() for e in edges+[original]}
        assert len(images)==4*576
    else: edges=[original]
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/'merge'
        run(['c++','-O3','-std=c++17',Path(__file__).with_suffix('.cpp'),'-o',exe],check=True)
        total=sum(one(core,trits,balls,states,query,exe,e,e==original) for e in edges)
    print('panel',len(edges),'union',total,'gaps',len(edges)*369600**2*11520-total,'seconds',perf_counter()-start)

def one(core,trits,balls,states,query,exe,edge,original):
    start=perf_counter()
    print('edge',edge.hex())
    assert len({bytes(c[edge[h[i]-24]] for i in range(24,36)) for h,c in group_actions()})==576
    p=play(identity,(0,1))
    rows=[]
    for s in states:
        (entry,)=((x,t) for t,h in enumerate(trits) for x in [step(s,h)] if step(x,p)[24:36]==edge)
        rows.append(entry)
    front=[((),identity)]
    keep=[]
    for d in range(1,7):
        front=[(w+(i,),step(x,moves[i])) for w,x in front for i in (*A,*(f+8 for f in A)) if not w or w[-1]%8!=i%8]
        keep.extend((w,x) for w,x in front if x[24:36]==p[24:36])
    assert len(keep)==934 and [w for w,x in keep[:2]]==[(0,1),(1,0)]
    assert all(c[i]==i for c in core for i in B_SITES)
    assert all(set(x[i] for i in B_SITES)==set(B_SITES) for w,x in keep)
    keep.append(keep[0])
    def pack(seq):
        buf=array('i',seq)
        assert buf.itemsize==4
        return buf.tobytes()
    payload=bytearray(pack([len(rows),len(keep)]))
    payload+=bytes(i for i in range(36,60) if i not in B_SITES)+bytes(B_SITES)
    payload+=b''.join(x for x,t in rows)+bytes(t for x,t in rows)
    payload+=b''.join(x for w,x in keep)+bytes(len(w) for w,x in keep)
    payload+=b''.join(core)
    for d in range(2,7):
        for t in range(81):
            ids=[i for i,m in enumerate(balls[10-d]) if m>>t&1]
            payload+=pack([len(ids),*ids])
    payload+=solved
    print('prepared',perf_counter()-start)
    results={}
    for mode in ([2,1] if getenv("FTO_FAST_FIRST") else [1,2]):
        args=[exe] if mode==1 and not original else [exe,'orbit','nested']+(['conjugators'] if mode==2 else [])
        if mode==2 and getenv("FTO_CHECK_COLLISIONS"):args.append("physical")
        results[mode]=run(args,input=payload,capture_output=True,check=True)
        print(results[mode].stderr.decode())
    base,out=results[1],results[2]
    assert base.stdout==out.stdout
    import hashlib
    digest=hashlib.sha256(out.stdout).hexdigest()
    print('owners',digest)
    def metrics(r):
        return r.stderr.split(b'duplicates ')[1].split(b' index')[0]
    assert metrics(base)==metrics(out)
    if not original:
        assert digest=={
            "1820191d1f1e1b1c2122231a":"da88386e126cd0d0424be5bbbc77f0b80ac9042b13f270b4402f54cc693ef8d9",
            "1c181a1e1d1f1b2021221923":"9e3fead18bd1bb69d2eedfb36ecb329639b912d83d06d32f77d2c0bd2cb3ffda",
            "201c231f1e1d22181b211a19":"9a9235f002a7398082d86ed125e25e4168415266b1ccf57b4a3a2ce359c3f063",
        }[edge.hex()]
    if original:
        assert digest=="88248eee707d47d8e9fb10c9a9fe11b807b9d2c3080a7caeff33f6a9dc721ad3"
        assert metrics(out)==b'2055138 pairwise 2337760 triple-or-more 239100'
    counts=[tuple(map(int,line.split())) for line in out.stdout.splitlines()]
    assert len(counts)==len(keep) and counts[-1][1]==counts[0][2]==0
    if original:assert counts[1][0]-counts[1][1]==88
    union=sum(f for _,f,_ in counts)
    assert union==sum(l for _,_,l in counts)
    for d in range(2,7):
        batch=[(r,f) for ((w,x),(r,f,l)) in zip(keep[:-1],counts) if len(w)==d]
        print(d,len(batch),sum(r for r,f in batch),sum(f for r,f in batch))
    if original:assert union==33086302
    # A physical membership oracle independent of the mixed-bucket sorting.
    # All tails have the same edge action, hence a fixed forced trit per
    # source. Undo each tail and normalize the visible corner coordinate.
    def inverse(x):return bytes(x.index(j) for j in identity)
    cidx={step(solved,x)[:24]:i for i,x in enumerate(core)}
    cinv=[inverse(x) for x in core]
    normalized={step(x,cinv[cidx[x[:24]]]):i for i,(x,t) in enumerate(rows)}
    assert len(normalized)==len(rows)
    def owners(y):
        assert y[24:36]==edge
        for j,(w,tail) in enumerate(keep[:-1]):
            x=step(y,inverse(tail))
            a=core[cidx[x[:24]]]
            i=normalized.get(step(x,inverse(a)))
            if i is None:continue
            s,t=rows[i]
            local=step(cinv[cidx[s[:24]]],a)
            if balls[10-len(w)][cidx[step(solved,local)[:24]]]>>t&1:
                assert play(step(s,local),w)==y
                yield j,i
    for j in (0,1,2,4,30,140,381,702,933):
        w,tail=keep[j]
        i=17*j%len(rows)
        x,t=rows[i]
        c=next(c for c,mask in enumerate(balls[10-len(w)]) if mask>>t&1)
        assert (j,i) in set(owners(play(step(x,core[c]),w)))
    if query and bytes.fromhex(query)[24:36]==edge: print('owners',list(owners(bytes.fromhex(query))))
    print('union',union,'gaps',369600**2*11520-union,'elapsed',perf_counter()-start)
    return union
