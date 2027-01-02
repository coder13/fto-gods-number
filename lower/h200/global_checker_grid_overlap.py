"""Classify repeated grid destinations by relative palette action."""
from global_checker_grid import trits,A,B
from global_checker_route import B_SITES
from model import step,identity,group_actions
from collections import Counter,defaultdict
from operator import itemgetter

def overlaps(k,bt,at,ref=0):
    tables=[(itemgetter(*p[24:36]),c+bytes(196)) for p,c in group_actions()]
    groups=defaultdict(list)
    for i in [ref]+[i for i in range(81) if i!=ref]:
        x=step(identity[:24]+bytes(k)+identity[36:],bt[i])
        for j,u in enumerate(at):
            y=step(x,u)
            images=[bytes(g(y)).translate(c) for g,c in tables]
            if len(set(images))==576:
                groups[min(images)].append((i,j,images.index(min(images))))
    print(Counter(map(len,groups.values())))
    for entries in groups.values():
        for a,(i,j,r) in enumerate(entries):
            p,c=group_actions()[r]
            ip=bytes(map(p.index,identity))
            ic=bytes(map(c.index,identity))
            for l,m,s in entries[:a]:
                q,d=group_actions()[s]
                # Earlier row to later row, undo the final trit of the later row.
                h=step(step(step(at[m],q),ip),bytes(map(at[j].index,identity)))
                color=step(ic,d)
                root=identity[:24]+bytes(k)+identity[36:]
                before=step(root,bt[l])
                moved=step(color,step(before,h))
                assert moved[24:36]==step(root,bt[i])[24:36]
                assert step(c,step(step(moved,at[j]),p))==step(d,step(step(before,at[m]),q))
                assert len(set(map(h.__getitem__,B_SITES)) & set(B_SITES)) in (0,12)
                yield (l,m),(i,j),h,color

if __name__=='__main__':
    k=bytes.fromhex('181923201b1d211e221c1a1f')
    sides=Counter(h[B_SITES[0]] in B_SITES for _,_,h,c in overlaps(k,trits(B),trits(A)))
    assert sides=={True:80,False:126}
    print('palette preserving',sides[True],'swapping',sides[False])

def triples(exe,payload,groups,k,bt,at,ref):
    import os,struct,subprocess
    from itertools import combinations
    keys=[[g[:2] for g in group] for group in groups.values() if len(group)==3]
    assert len(keys)==3
    jobs=[pair for key in keys for pair in combinations(key,2)]
    maps={(l,r):(h,c) for l,r,h,c in overlaps(k,bt,at,ref)}
    job=bytearray(payload)
    for l,r in jobs:
        h,c=maps[l,r]
        job.extend(struct.pack('=4i',*l,*r)+h+c)
    lines=subprocess.check_output([exe,'join'],input=bytes(job),
        env=dict(os.environ,FTO_GRID_EXPORT='1')).decode().splitlines()
    assert len(lines)==9
    pairs={}
    for pair,line in zip(jobs,lines):
        n,*states=line.split()
        pairs[pair]={bytes.fromhex(x) for x in states}
        assert len(pairs[pair])==int(n)
    assert len(pairs[(7,0),(38,80)])==22
    rows=subprocess.check_output([exe,'both'],input=payload).splitlines()[2:]
    mat=[list(map(int,r.split())) for r in rows]
    gain=loss=0
    for key in keys:
        x,y,z=key
        h,c=maps[y,z]
        xy={step(c,step(s,h)) for s in pairs[x,y]}
        xz,yz=pairs[x,z],pairs[y,z]
        # All three pair intersections now expressed before z's last trit.
        assert xy&xz==xz&yz==xy&yz
        dup=len(xy)+len(xz)+len(yz)-len(xy&xz)
        sizes=[mat[i][j] for i,j in key]
        union=sum(sizes)-dup
        print(key,sizes,'pairs',len(xy),len(xz),len(yz),'triple',len(xy&xz),'union',union)
        gain+=union-max(sizes)
        loss+=dup
    # Prior two-way pilot's disjoint pair is outside all triples.
    print('updated bounds',356565489999+56830719+gain,367862243421-loss)

def exceptional(exe,payload,groups,k,bt,at):
    """Count quotient classes using all intra-row and inter-row maps."""
    import os,struct,subprocess
    root=identity[:24]+bytes(k)+identity[36:]
    def edge(row):
        i,j=row
        return step(step(root,bt[i]),at[j])[24:36]
    def maps(l,r):
        x=identity[:24]+edge(l)+identity[36:]
        target=edge(r)
        undo=bytes(map(at[r[1]].index,identity))
        for p,c in group_actions():
            if step(c,step(x,p))[24:36]==target:
                yield step(step(at[l[1]],p),undo),c
    job=bytearray(payload)
    tasks=[]
    for group in groups.values():
        if group[0][2]==1:continue
        assert all(z==2 for _,_,z in group)
        for i,(t,f,_) in enumerate(group):
            r=t,f
            for u,v,_ in group[:i+1]:
                l=u,v
                ways=list(maps(l,r))
                assert len(ways)==2
                for h,c in ways:
                    if (h,c)==(identity,identity):continue
                    tasks.append((l,r,h,c))
                    job.extend(struct.pack('=4i',*l,*r)+h+c)
    assert len(tasks)==13
    lines=subprocess.check_output([exe,'join'],input=bytes(job),
        env=dict(os.environ,FTO_GRID_EXPORT='1')).decode().splitlines()
    assert len(lines)==len(tasks)
    rows=subprocess.check_output([exe,'both'],input=payload).splitlines()[2:]
    mat=[list(map(int,r.split())) for r in rows]
    total=discount=0
    action={}
    cross=set()
    for (l,r,h,c),line in zip(tasks,lines):
        n,*states=line.split()
        both={bytes.fromhex(x) for x in states}
        assert len(both)==int(n)
        if l==r:
            def flip(x):return step(c,step(x,h))
            assert {flip(x) for x in both}==both
            fixed=sum(flip(x)==x for x in both)
            assert (len(both)-fixed)%2==0
            action[r]=h,c
            total+=mat[r[0]][r[1]]
            discount+=(len(both)-fixed)//2
            print('self',r,len(both),'fixed',fixed)
        else:
            cross.update(both)
            target=r
    h,c=action[target]
    common={min(x,step(c,step(x,h))) for x in cross}
    exact=total-discount-len(common)
    print('raw',total,'within discount',discount,'common',len(common),'exact',exact)
    print('with triple audit',356926679774-286587076+exact,367862243354-total+exact)

def pair_batch(exe,payload,groups,k,bt,at,ref,spec):
    """Run a bounded slice, or reconcile disjoint slices against frozen totals."""
    import struct,subprocess,json,hashlib
    from pathlib import Path
    pairs=[tuple(g[:2] for g in group) for group in groups.values()
           if len(group)==2 and group[0][2]==1]
    pairs.remove(((9,0),(57,35)))
    assert len(pairs)==196
    digest=hashlib.sha256(payload+repr(pairs).encode()).hexdigest()
    mode,*args=spec.split(':')
    if mode=='merge':
        if not __debug__:raise RuntimeError('enable verification assertions')
        seen={}
        for file in args:
            obj=json.loads(Path(file).read_text())
            assert obj['digest']==digest
            for i,l,r,x,y,n in obj['rows']:
                assert 0<=i<len(pairs) and (tuple(l),tuple(r))==pairs[i]
                assert 0<=n<=min(x,y)
                assert seen.setdefault(i,(x,y,n))==(x,y,n)
        print('pairs',len(seen),'remaining',196-len(seen),
              'lower',357261786147+sum(min(x,y)-n for x,y,n in seen.values()),
              'upper',367862243207-sum(n for x,y,n in seen.values()))
        if len(seen)==196:
            from global_checker_target_burnside import fixed_centres,fixed_corners
            mat=[list(map(int,row.split())) for row in subprocess.check_output(
                [exe,'both'],input=payload).splitlines()[2:]]
            assert len(mat)==81 and all(len(row)==81 for row in mat)
            for i,(x,y,n) in seen.items():
                assert [mat[t][f] for t,f in pairs[i]]==[x,y]
            # Rebuild directly from all raw destination counts. Prior
            # triple and nonfree discounts are frozen native inputs.
            raw=sum(map(sum,mat))
            dup=sum(n for _,_,n in seen.values())
            result=raw-dup-(24+21+22)-(127+20)
            assert raw==367862243421 and result==367862243207-dup
            assert result==357261786147+sum(min(x,y)-n for x,y,n in seen.values())
            mass=369600**2*11520
            region=0;fixed=Counter()
            for edge,g in groups.items():
                if g[0][2]==1:
                    region+=mass
                    continue
                root=identity[:24]+edge+identity[36:]
                stab=[(p,c) for p,c in group_actions() if step(c,step(root,p))[24:36]==edge]
                assert len(stab)==2 and stab[0]==(identity,identity)
                count=fixed_centres(*stab[1])*fixed_corners(stab[1:])[0]
                assert (mass+count)%2==0
                region+=(mass+count)//2
                fixed[count]+=1
            print('raw',raw,'ordinary duplicates',dup,'net',result,'fixed histogram',fixed,
                  'region',region,'uncovered',region-result)
        return
    if mode=='shared':
        classes=defaultdict(list)
        for l,r,h,c in overlaps(k,bt,at,ref):
            classes[l[0],r[0],h,c].append((l,r))
        t,u,h,c=max(classes,key=lambda key:len(classes[key]))
        cluster=classes[t,u,h,c]
        assert len(cluster)==80
        sequence=cluster
        if len(args)==2 and args[1]=='reverse':
            t,u=u,t
            h,c=(bytes(map(p.index,identity)) for p in (h,c))
            sequence=[(r,l) for l,r in cluster]
        job=payload+struct.pack('=4i',t,-len(cluster),u,0)+h+c
        job+=b''.join(struct.pack('=2i',l[1],r[1]) for l,r in sequence)
        counts=list(map(int,subprocess.check_output([exe,'join'],input=job).split()))
        assert len(counts)==len(cluster)
        control={((7,0),(38,80)):22,((7,40),(38,0)):20,((7,74),(38,43)):19}
        assert {p:n for p,n in zip(cluster,counts) if p not in pairs}==control
        ids=sorted((pairs.index(p),n) for p,n in zip(cluster,counts) if p in pairs)
        assert len(ids)==77
        print('shared',len(ids),'overlap',sum(n for i,n in ids))
        outpath=args[0]
    else:
        assert mode=='pairs'
        lo,hi=map(int,args[:2])
        assert 0<=lo<hi<=len(pairs)
        maps={(l,r):(h,c) for l,r,h,c in overlaps(k,bt,at,ref)}
        job=bytearray(payload)
        for l,r in pairs[lo:hi]:
            h,c=maps[l,r]
            job.extend(struct.pack('=4i',*l,*r)+h+c)
        hits=list(map(int,subprocess.check_output([exe,'join'],input=bytes(job)).split()))
        assert len(hits)==hi-lo
        ids=list(enumerate(hits,lo))
        outpath=args[2]
    matrix=subprocess.check_output([exe,'both'],input=payload).splitlines()[2:]
    mat=[list(map(int,r.split())) for r in matrix]
    rows=[]
    for i,n in ids:
        l,r=pairs[i]
        x,y=[mat[a][b] for a,b in (l,r)]
        assert 0<=n<=min(x,y)
        rows.append([i,l,r,x,y,n])
    with Path(outpath).open('x') as out:
        json.dump(dict(digest=digest,rows=rows),out)
