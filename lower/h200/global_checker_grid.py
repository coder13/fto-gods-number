"""Common device-free edge census for the two-run region."""
from global_checker_route import A,B,factor
from model import step,identity,group_actions
from collections import Counter
def trits(side):
    return factor(side,set(range(24,36))|{36+3*f+j for f in side for j in range(3)})[0]
def audit(k,bt,at,ref=0):
    tables=[(bytes(i-24 for i in p[24:36]),c+bytes(196)) for p,c in group_actions()]
    from operator import itemgetter
    transforms=[(itemgetter(*p),c) for p,c in tables]
    groups={}
    seen=set();mask=[None]*81
    for idx in [ref]+[i for i in range(81) if i!=ref]:
        t=bt[idx]
        row=[]
        for u in at:
            e=step(step(identity[:24]+bytes(k)+identity[36:],t),u)[24:36]
            images={bytes(g(e)).translate(c) for g,c in transforms}
            groups.setdefault(min(images),[]).append((idx,len(row),576//len(images)))
            if len(images)!=576:row.append(0)
            elif min(images) in seen:row.append(1)
            else:
                row.append(2);seen.add(min(images))
        mask[idx]=row
    print('edge census',Counter(i for r in mask for i in r))
    return mask,groups
if __name__=='__main__':
    audit(bytes.fromhex('181923201b1d211e221c1a1f'),trits(B),trits(A))

def measure(core,trits,states,routes,dist,A,T,a,ref):
    from model import solved,play
    from global_checker_route import B_SITES
    from pathlib import Path
    from subprocess import run
    from tempfile import TemporaryDirectory
    import struct
    mask,groups=audit(states[0][24:36],trits,T,ref)
    assert mask[ref]==[2]*81
    aligned={p[:24]:p for p in A}
    payload=solved+bytes(a)+bytes(B_SITES)+b''.join(
        list(core)+[aligned[p[:24]] for p in core]+list(trits)+states+
        [play(identity,path) for path in routes])+dist+b''.join(bytes(row) for row in mask)+struct.pack('=i',ref)
    assert trits[0]==identity
    rank={p[:24]:i for i,p in enumerate(A)}
    payload+=struct.pack('=11520i',*(rank[p[:24]] for p in core))
    with TemporaryDirectory() as folder:
        exe=Path(folder)/'grid'
        run(['c++','-std=c++17','-O3',Path(__file__).with_suffix('.cpp'),'-o',exe],check=True)
        from os import getenv
        if getenv("FTO_GRID_JOIN"):
            from global_checker_grid_overlap import overlaps
            if getenv("FTO_GRID_JOIN").startswith(("pairs:","merge:","shared:")):
                from global_checker_grid_overlap import pair_batch
                return pair_batch(exe,payload,groups,states[0][24:36],trits,T,ref,getenv("FTO_GRID_JOIN"))
            if getenv("FTO_GRID_JOIN")=="exceptional":
                from global_checker_grid_overlap import exceptional
                return exceptional(exe,payload,groups,states[0][24:36],trits,T)
            if getenv("FTO_GRID_JOIN")=="triples":
                from global_checker_grid_overlap import triples
                return triples(exe,payload,groups,states[0][24:36],trits,T,ref)
            sample={}
            for left,right,h,c in overlaps(states[0][24:36],trits,T,ref):
                sample.setdefault(h[B_SITES[0]] in B_SITES,(left,right,h,c))
            job=payload
            for left,right,h,c in sample.values():
                if getenv("FTO_GRID_JOIN")=="reverse":
                    left,right=right,left
                    h,c=(bytes(map(p.index,identity)) for p in (h,c))
                job+=struct.pack("=4i",*left,*right)+h+c
            frozen={((9,0),(57,35)):0,((7,0),(38,80)):22}
            hits=[frozen[left,right] for left,right,h,c in sample.values()]
            if getenv("FTO_GRID_JOIN")!="audit":
                result=run([exe,"join"],input=job,stdout=-1,check=True)
                assert hits==list(map(int,result.stdout.split()))
            matrix=run([exe,"both"],input=payload,stdout=-1,check=True).stdout.splitlines()[2:]
            matrix=[list(map(int,line.split())) for line in matrix]
            gain=0;seen=set()
            assert len(hits)==len(sample)==2
            for ((same,(left,right,h,c)),count) in zip(sample.items(),hits):
                group,=[g for g in groups.values() if (*left,1) in g]
                assert (*right,1) in group and tuple(group) not in seen
                seen.add(tuple(group))
                previous=max(matrix[i][j] for i,j,_ in group)
                print(group,previous)
                x,y=[matrix[i][j] for i,j in (left,right)]
                print(left,right,x,y,'intersection',count,'union',x+y-count)
                gain+=max(0,x+y-count-previous)
            print('gain',gain,'new lower',356565489999+gain,'new upper',367862243421-sum(hits))
            return
        totals=[];matrices=[]
        for mode in ('single','both','reverse'):
            out=run([exe,mode],input=payload,stdout=-1,check=True).stdout.decode()
            reference,summary,*rows=out.splitlines()
            print(mode,reference,summary)
            matrix=[list(map(int,row.split())) for row in rows]
            assert len(matrix)==81 and all(len(r)==81 for r in matrix)
            matrices.append(matrix)
            assert int(reference.split()[1])==(2995857877 if mode=='single' else 4569232648)
            totals.append(int(summary.split()[3]))
    first,union,reverse=totals
    assert union==reverse and first<=union
    n=sum(row.count(2) for row in mask)
    print('union',union,'increment',union-first,'gaps',n*369600**2*11520-union)

    assert matrices[1]==matrices[2]
    assert all(x<=y for r,s in zip(*matrices[:2]) for x,y in zip(r,s))
    for mat,base in zip(matrices[:2],totals):
        lo=hi=changes=free=upperfree=0
        for group in groups.values():
            h=group[0][2]
            assert all(z==h for i,j,z in group)
            values=[mat[i][j] for i,j,z in group]
            lower=(max(values)+h-1)//h
            lo+=lower
            hi+=sum(values)
            if h==1:
                changes+=values[0]<lower
                free+=lower
                upperfree+=sum(values)
        print('free replacements',changes,'gain',free-base,'free union bounds',free,upperfree,
              'all bounds',lo,hi,'nonfree lower contribution',lo-free)
    print('orbit counts',Counter((len(g),g[0][2]) for g in groups.values()))
