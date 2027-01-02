"""Unbounded fixed-frame saturation on the archive's positive overlap edge."""
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from global_checker_route import B, B_SITES
from model import moves,step,play,identity,group_actions,solved

def audit(core,trits,states,balls,routes,grid=False):
    edge=bytes.fromhex('1c18231f1e1d1b2021221a19')
    assert len({bytes(c[edge[h[i]-24]] for i in range(24,36)) for h,c in group_actions()})==576
    for p,_ in group_actions():
        inv=bytes(p.index(i) for i in identity)
        def swap(x):return step(step(inv,x),p)
        perm=[swap(m) for m in moves]
        if set(perm)==set(moves) and {moves.index(perm[f])%8 for f in B}==set(range(8))-set(B):break
    else:raise ValueError('side swap')
    A=list(map(swap,core))
    T=list(map(swap,trits))
    a=bytes(j for j in range(36,60) if j not in B_SITES)
    assert all(x[i]==i for x in A for i in list(a)+list(range(24,36)))
    assert all(x[i]==i for x in core for i in B_SITES)
    assert all(x[i]==i for x in T for i in list(B_SITES)+list(range(24)))
    assert len({step(solved,c)[:24] for c in A})==11520
    assert {c[:24] for c in A}=={c[:24] for c in core}
    ends={step(t,v)[24:36]:step(t,v) for t in trits for v in T}
    assert len(ends)==81**2
    coords={step(t,v)[24:36]:(i,j) for i,t in enumerate(trits) for j,v in enumerate(T)}
    selected=[];bt=[];at=[]
    for s in states:
        key=bytes(s[24:36].index(j)+24 for j in edge)
        x=step(s,ends[key])
        assert x[24:36]==edge
        # Remove the common FINAL A trit. It commutes with A core only.
        selected.append(step(s,trits[coords[key][0]]))
        i,j=coords[key];bt.append(i);at.append(j)
    assert len(set(at))==1
    # A distances in the conjugated move order equal B distances.
    dist=bytearray([255])*(81*len(core))
    for r in reversed(range(len(balls))):
        for c,row in enumerate(balls[r]):
            if r:row^=balls[r-1][c]
            while row:
                bit=row&-row
                dist[81*c+bit.bit_length()-1]=r
                row-=bit
    assert max(dist)==11
    if grid:
        from global_checker_grid import measure
        return measure(core,trits,states,routes,dist,A,T,a,bt[0])
    # For source x and x h the same B endpoint x b costs the lesser
    # of D(b) and D(h^-1 b). The final A action remains on the right.
    idx={x[:24]:i for i,x in enumerate(core)}
    ti={x[24:36]:i for i,x in enumerate(trits)}
    mapping={};bank={};single=[];both=[]
    for i,(path,t) in enumerate(zip(routes,bt)):
        h=play(identity,path)
        back=bytes(h.index(j) for j in identity)
        if path not in mapping:
            mapping[path]=[idx[step(back,c)[:24]] for c in core]
        alt=ti[step(back,trits[t])[24:36]]
        single.append(dist[t::81])
        if (path,t) not in bank:
            order=mapping[path];other=dist[alt::81]
            bank[path,t]=bytes(min(v,other[order[k]]) for k,v in enumerate(single[-1]))
        both.append(bank[path,t])
        for u in (0,1,713,i*19%11520):
            b=step(trits[t],core[u])
            v=mapping[path][u]
            assert step(h,step(trits[alt],core[v]))==b
            assert both[-1][u]==min(dist[81*u+t],dist[81*v+alt])
    assert len({x[24:36] for x in selected})==1
    assert all(step(x,T[at[0]])[24:36]==edge for x in selected)
    assert any(step(c,T[at[0]])!=step(T[at[0]],c) for c in core)
    src=Path(__file__).with_suffix('.cpp')
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/'count'
        run(['c++','-O3','-std=c++17',src,'-o',exe],check=True)
        def measure(prices,*args):
            costs=dist[at[0]::81]+b''.join(prices)+T[at[0]]+dist
            return run([exe,*args],input=a+bytes(B_SITES)+b''.join(core+A+selected)+costs,capture_output=True,check=True)
        result=measure(single)
        combined=measure(both)
        assert A[0]==identity
        comparison=measure(both,"unshifted")
        def trit_lines(res):
            return [line for line in res.stdout.splitlines() if line.startswith(b"trit ")]
        assert trit_lines(comparison)==trit_lines(combined)
        print('unshifted',comparison.stdout.decode().splitlines()[:2])
    lines=result.stdout.decode().splitlines()
    hist=dict(tuple(map(int,line.split())) for line in lines[1:] if line[0].isdigit())
    assert sum(m*f for m,f in hist.items())==len(states)*len(core)
    assert sum(hist.values())*len(A)==55400555520
    assert 'restricted 33086302 expanded 980517' in lines
    layers=[list(map(int,line.split()[1:])) for line in lines if line.startswith("layer ")]
    assert sum(f for d,r,f in layers)==40192964
    from collections import Counter
    da=Counter(dist[at[0]::81])
    db=Counter()
    for t,n in Counter(bt).items():
        for d,count in Counter(dist[t::81]).items():db[d]+=n*count
    assert all(sum(da[i]*db[d-i] for i in range(d+1))==r for d,r,f in layers)
    print('budgeted union',sum(f for d,r,f in layers),'overlap',sum(r-f for d,r,f in layers))
    def orbit(index):
        i,j=divmod(index,11520)
        x=step(selected[i],core[j])
        return {step(step(x,v),T[at[0]]) for v in A}
    x,y,z=map(orbit,map(int,result.stderr.split()))
    assert len(x)==len(y)==len(z)==11520 and x==y and x.isdisjoint(z)
    rows=[tuple(map(int,line.split()[1:])) for line in lines if line.startswith('trit ')]
    assert len(rows)==81 and rows[at[0]][1]-rows[at[0]][2]==40192964
    images=set();kept=[]
    slice_sizes=[[sum((m>>t)&1 for m in balls[10-i]) for i in range(11)] for t in range(81)]
    for t,n,loss in rows:
        row=step(selected[0],T[t])[24:36]
        expected=sum(db[i]*slice_sizes[t][i] for i in range(11))
        assert expected==n and 0<=loss<=n
        orbit={bytes(c[row[h[j]-24]] for j in range(24,36)) for h,c in group_actions()}
        if len(orbit)==576 and images.isdisjoint(orbit):
            kept.append(t);images.update(orbit)
    print(lines[:2],lines[-7], 'equal and disjoint controls passed')
    print('free',len(kept),'raw',sum(n for t,n,l in rows if t in kept),
          'loss',sum(l for t,n,l in rows if t in kept),
          'unique',sum(n-l for t,n,l in rows if t in kept),'original',at[0])
    assert len(kept)==81 and sum(n-l for t,n,l in rows)==2995761411
    out=combined.stdout.decode().splitlines()
    both_rows=[tuple(map(int,line.split()[1:])) for line in out if line.startswith('trit ')]
    assert len(both_rows)==81
    freq=Counter(b''.join(both))
    for (t,n,l),(u,new,dup) in zip(rows,both_rows):
        assert u==t and new-dup>=n-l
        assert new==sum(freq[i]*slice_sizes[t][i] for i in range(11))
    n=sum(y-z for t,y,z in both_rows)
    assert n==4569015267 and sum(l for t,r,l in both_rows)==217381
    assert sum(int(line.split()[-1]) for line in out if line.startswith('layer '))==both_rows[at[0]][1]-both_rows[at[0]][2]==59515277
    print(out[:2],out[-7])
    print('combined original',both_rows[at[0]],'combined',n,'added',n-2995761411,
          'gaps',81*369600**2*11520-n,'merged duplicate offers',sum(l for t,r,l in both_rows))
