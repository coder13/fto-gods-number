"""Search regular FTO families together, audit positive results and check Lean certificates."""
import argparse
from collections import Counter
from functools import cache
import gzip
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from statistics import median
import subprocess
import tempfile
from time import perf_counter

from extend23 import check,rename,inverse
from family_wave_names import kernel
from model import corner_tree,frames,group_actions,moves,play,require,rotations,solved,step,undo
from neighbor_seeds import canonical
from six_mixed import action
from six_mixed_witnesses import rename_back,unpack
from twist_packed import model

HERE=Path(__file__).resolve().parent
SAVED=HERE/'results/family-wave/many'
CS=sorted(corner_tree())
A=group_actions()
MASK=(1<<60)-1


def panels(count=56):
    reached={solved[24:]}
    for _ in range(3):
        layer={canonical(step(solved[:24]+b,m)[24:])[0] for b in reached for m in moves}
        near=sorted(layer-reached)
        reached.update(near)
    random=Random(4219)
    far=[canonical(play(solved,[random.randrange(16) for _ in range(160)])[24:])[0]
         for _ in range(count)]
    require(len(near)==56 and len(set(far)-reached)==count,'test panels')
    return {'near':near,'far':far}


def encode(bodies):
    return ''.join(b.hex()+'\n' for b in bodies).encode()


def build(d):
    d.mkdir(parents=True)
    for tag,items in panels().items():
        (d/tag).write_bytes(encode(items))
    model(d)
    with (d/'model').open('ab') as f:
        f.write(b''.join(rotations)+b''.join(action(p,c) for p,c in A))
    subprocess.run(['c++','-std=c++17','-O3','-march=native','-pthread',
                    HERE/'family_wave_many.cpp','-o',d/'many'],check=True)


def execute(d,tag,panel,*args):
    print(tag,flush=True)
    with (d/tag).open('xb') as out,(d/(tag+'.log')).open('x') as err:
        subprocess.run([d/'many','model',panel,*map(str,args)],cwd=d,stdout=out,stderr=err,check=True)
    print((d/(tag+'.log')).read_text(),flush=True)


@cache
def pre(g,h,r):
    # V = A_h^-1 U p_h^-1. Move the two frame maps to the end.
    a=step(inverse(action(*A[h])),r)
    b=step(a,step(inverse(A[h][0]),A[g][0]))
    require(b in {step(rot,A[g][0]) for rot in rotations},'frame')
    return a,b


def recover(items,raw,left,right):
    rows={}
    for line in raw.splitlines():
        name,j,k,l,r,g,h=line.split()
        j,k,l,r,g,h=map(int,(j,k,l,r,g,h))
        require(name==b'hit' and 0<=j<len(items) and 0<=k<len(CS) and
                0<=g<len(A) and 0<=h<len(A),'receipt')
        require(0<=l>>60<=left and 0<=r>>60<=right,'split')
        rl,u=unpack(l&MASK,l>>60)
        rr,w=unpack(r&MASK,r>>60)
        x=CS[k]+items[j]
        a,b=pre(g,h,rl)
        answer=rename_back(a,u)+rename_back(b,undo(w))
        goal=check(x,answer,left+right)
        # Bind the right frame and both intermediate maps as well.
        require(step(A[g][1],step(goal,b))==step(solved,rr),'framed endpoint')
        require(x not in rows,'duplicate')
        rows[x]=answer
    return rows


def receipt(d,name,twice=False):
    rows=[x for x in (d/name).read_bytes().splitlines(keepends=True) if x.startswith(b'hit ')]
    records=[int(x.split()[x.split().index('hits')+1]) for x in
             (d/(name+'.log')).read_text().splitlines() if x.startswith('width ')]
    require(records and sum(records)==len(rows),'short log')
    if twice:
        require(len(records)==2 and records[0]==records[1] and
                rows[:records[0]]==rows[records[0]:],'batch disagreement')
        rows=rows[:records[0]]
    else:
        require(len(records)==1,'run count')
    return b''.join(rows)


def compare20(d):
    for tag,bodies in panels().items():
        execute(d,'audit-'+tag,tag,1,128 if tag=='near' else 256,2)
        execute(d,'control-'+tag,tag,56,8,2,7,49771,0,0)
        raw=receipt(d,'control-'+tag,True)
        rows=recover(bodies,raw,9,11)
        require(len(rows)==(461217 if tag=='near' else 57),'20-turn control')
        print(tag,len(rows),sha256(raw).hexdigest(),flush=True)
    execute(d,'initial','near',1,128,2,0,1,1,1)
    rows=recover(panels()['near'][:1],receipt(d,'initial'),9,11)
    require(len(rows)==10679,'initial group')
    print('initial states',sha256(b''.join(sorted(rows))).hexdigest())


def put(bank,x,w):
    if x not in bank or (len(w),w)<(len(bank[x]),bank[x]):
        bank[x]=w


def wide_report(raw):
    bodies=panels(560)['far']
    require(bodies[:56]==panels()['far'],'panel prefix')
    t=perf_counter()
    rows=recover(bodies,raw,10,13)
    elapsed=perf_counter()-t
    sizes=Counter(x[24:] for x in rows)
    require(set(sizes)==set(bodies),'family set')
    report=dict(panel_sha256=sha256(encode(bodies)).hexdigest(),sha256=sha256(raw).hexdigest(),
                checked=len(rows),first=sum(sizes[b] for b in bodies[:56]),
                held_out=sum(sizes[b] for b in bodies[56:]),
                touched=len(sizes),minimum=min(sizes[b] for b in bodies),
                maximum=max(sizes.values()))
    print('wide native replay',elapsed,flush=True)
    report['lean']=certify(rows,reverse_of([rows]))
    return report


def scale(d):
    (d/'wide').write_bytes(encode(panels(560)['far']))
    data=[]
    for bucket,name in [(248862,'wide'),(99549,'second')]:
        execute(d,'search-'+name,'wide',560,1,2,bucket,1,560,0,10,13,'screen')
        raw=receipt(d,'search-'+name)
        report=wide_report(raw)
        (d/(name+'.gz')).write_bytes(gzip.compress(raw,mtime=0))
        (d/(name+'.json')).write_text(json.dumps(report,indent=2)+'\n')
        print(report,flush=True)
        data.append(raw)
    print(residual(*data,560))


def residual(a,b,n):
    """Require identical panel order for both sets. Use original corner indices."""
    def cells(raw):
        return {(int(s[1]),int(s[2])) for s in map(bytes.split,raw.splitlines())}
    def summary(items):
        counts=Counter(i for i,j in items)
        holes=[11520-counts[i] for i in range(n)]
        return dict(hits=len(items),missing=sum(holes),minimum=min(holes),
                    median=median(holes),maximum=max(holes),complete=holes.count(0))
    x,y=cells(a),cells(b)
    require(all(0<=i<n and 0<=j<11520 for i,j in x|y),'panel indices')
    return dict(first=summary(x),second=summary(y),intersection_of_misses=summary(x|y),
                common=len(x&y),added=len(y-x))


def reverse_of(banks):
    reverse={}
    for bank in banks:
        for x,w in bank.items():
            g=frames.index(play(x,w))
            a=inverse(rotations[g])
            y=step(play(solved,w),a)
            v=rename(a,undo(w))
            check(y,v)
            put(reverse,y,v)
    return reverse


def certify(forward,reverse):
    # Split large examples so each packed column fits the kernel's exponent setting.
    with tempfile.TemporaryDirectory() as tmp:
        def half(bank,parity):
            return {x:bank[x] for x in sorted(bank)[parity::2]}
        return [kernel(Path(tmp),half(forward,i),half(reverse,i)) for i in (0,1)]


def verify(inputs):
    far=panels()['far']
    twelve,thirteen,regular=inputs
    t=perf_counter()
    first=recover(far,twelve,11,12)
    second=recover(far,thirteen,10,13)
    other=recover(far,regular,10,13)
    require(second.keys()==other.keys(),'filter disagreement')
    forward={}
    reverse=reverse_of([first,second,other])
    for bank in [first,second,other]:
        for x,w in bank.items():
            put(forward,x,w)
    print('positive replay',len(forward),len(reverse),perf_counter()-t,flush=True)
    lengths=Counter(map(len,forward.values()))
    families=Counter(x[24:] for x in forward)
    require(set(families)==set(far),'untouched family')
    info=dict(panel_sha256=sha256(encode(far)).hexdigest(),sources=[sha256(x).hexdigest() for x in inputs],
              first=len(first),second=len(second),overlap=len(first.keys()&second.keys()),
              forward=len(forward),reverse=len(reverse),different_paths=sum(second[x]!=other[x] for x in second),
              counts=[families[b] for b in far],lengths={str(i):n for i,n in sorted(lengths.items())})
    info['lean']=certify(forward,reverse)
    return info


FILES=['split12.gz','split13.gz','reference.gz']


def bundle(d):
    data=[receipt(d,'test-12',True),receipt(d,'test-screen'),receipt(d,'test-raw')]
    info=verify(data)
    print(residual(*data[:2],56))
    dst=d/'checked'
    dst.mkdir()
    for name,raw in zip(FILES,data,strict=True):
        (dst/name).write_bytes(gzip.compress(raw,mtime=0))
    (dst/'verified.json').write_text(json.dumps(info,indent=2)+'\n')
    print(info,flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run',type=Path,help='fresh scratch directory')
    p.add_argument('--controls',action='store_true',help='also run the 20-turn controls')
    p.add_argument('--scale',action='store_true',help='run only the 560-family panel')
    p.add_argument('--saved',type=Path,default=SAVED)
    args=p.parse_args()
    if args.run:
        d=args.run.resolve()
        build(d)
        if args.scale:
            require(not args.controls,'separate scale and control runs')
            scale(d)
            return
        for tag,width,l,r,extra in [('test-screen',56,10,13,['screen']),
                                    ('test-raw',56,10,13,[]),('test-12',0,11,12,['screen'])]:
            execute(d,tag,'far',56,4,2,49778,99542,width,0,l,r,*extra)
        bundle(d)
        if args.controls:compare20(d)
    else:
        require(not args.controls,'controls need --run')
        if args.scale:
            data=[]
            for name in ['wide','second']:
                raw=gzip.decompress((args.saved/(name+'.gz')).read_bytes())
                result=wide_report(raw)
                require(result==json.loads((args.saved/(name+'.json')).read_text()),'wide manifest')
                data.append(raw)
            print(residual(*data,560))
            return
        else:
            data=[gzip.decompress((args.saved/f).read_bytes()) for f in FILES]
            result=verify(data)
            print(residual(*data[:2],56))
            manifest='verified.json'
        require(result==json.loads((args.saved/manifest).read_text()),'manifest')
        print(result)


if __name__=='__main__':
    main()
