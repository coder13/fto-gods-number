"""Check alternative 10+10 solutions and reuse prefixes on two-turn bodies."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
from itertools import product
from functools import cache
import json
import subprocess
from time import perf_counter

from extend23 import check,inverse,rename
from model import corner_tree, frames, group_actions, play, require, rotations, solved, step, undo
from run import fmt,parse
from twist_packed import decode,trace,model
from family_wave_reach import HERE,R
from neighbor_seeds import COMMUTES

DATA=R.parent
CS=sorted(corner_tree())
A=group_actions()
SYM=[(p,c) for p,c in A if step(c,step(solved,p))==solved]


def groups():
    return json.loads((DATA/'global-return-shared.json').read_text())


def wanted():
    return sorted(CS.index(bytes.fromhex(q['parent'])[:24]) for q in groups()[1]['groups'])


def residual():
    def read(name):
        return {bytes.fromhex(x):parse(w) for x,w in map(str.split,(DATA/name).read_text().splitlines())}
    pilot=read('global-return-pilot.tsv')
    pilot.update(read('global-return-extra.tsv'))
    gaps={x for x,w in pilot.items() if len(w)>20}
    require(len(pilot)==815 and len(gaps)==212,'pilot')
    require(gaps=={bytes.fromhex(x) for q in groups()[1]['groups'] for x in q['requests']},'requests')
    return sorted(gaps)


def generate(folder,threads):
    folder.mkdir(parents=True,exist_ok=False)
    model(folder)
    (folder/'wanted').write_text(''.join(str(i)+'\n' for i in wanted()))
    subprocess.run(['c++','-O3','-std=c++17','-march=native','-pthread',
                    HERE/'family_wave_seams.cpp','-o',folder/'seams'],check=True)
    subprocess.run([folder/'seams','10',str(threads)],cwd=folder,check=True)


def recover(folder):
    raw=(folder/'model').read_bytes()
    offset=60*19+24*len(CS)+120*len(A)
    require(len(raw)==offset+13*416888+240 and raw[:60]==solved,'model layout')
    edges=[(raw[j:j+12],raw[j+12]) for j in range(offset,offset+13*416888,13)]
    for d in (8,9,10):
        for line in (folder/f'seams{d}').read_text().splitlines():
            i,g,a,b,*data=map(int,line.split())
            require(0<=g<len(A) and max(a,b)==d and min(a,b)>=d-1 and len(data)==2*(a+b+2),'pair')
            rows=[decode(e,v,edges,CS) for e,v in zip(data[::2],data[1::2],strict=True)]
            x=rows[0]
            p,c=A[g]
            y=step(c,step(rows[a+1],p))
            require(x[24:]==y[24:],'body mismatch')
            f,u=trace(x,rows[:a+1])
            _,v=trace(y,rows[a+1:])
            r=inverse(rotations[frames.index(f)])
            z=step(play(y,u),r)
            w=rename(r,undo(u)+v)
            check(z,w,20)
            require(z[24:]==solved[24:] and min(step(c,step(z,p)) for p,c in SYM)==CS[i]+solved[24:],
                    'wrong corner class')
            yield i,z,w


def reduce(v):
    a=[]
    for m in v:
        j=len(a)-1
        while j>=0 and a[j]%8!=m%8 and COMMUTES[m][a[j]]:
            j-=1
        if j<0 or a[j]%8!=m%8:a.append(m)
        elif m==a[j]:a[j]^=8
        else:a.pop(j)
    return a


@cache
def routes(body,n):
    table={}
    for p,c in A:
        table.setdefault(step(inverse(c),step(solved,inverse(p)))[24:],(p,c))
    return [(list(u),*table[y]) for u in product(range(16),repeat=n)
            if (y:=play(solved[:24]+body,u)[24:]) in table]


def apply(bank):
    for depth,xs in [(1,[bytes.fromhex(g['parent']) for g in groups()[0]['groups']]),(2,residual())]:
        result={}
        for x in xs:
            for u,p,c in routes(x[24:],depth):
                y=step(c,step(play(x,u),p))
                require(y[24:]==solved[24:],'route')
                for v in bank[y]:
                    w=reduce(u+rename(inverse(p),list(v)))
                    if len(w)>18+depth:continue
                    if x not in result or (len(w),w)<(len(result[x]),result[x]):
                        check(x,w,18+depth)
                        result[x]=w
        print('depth',depth,'solved',len(result),'remaining',Counter(x[24:32].hex() for x in xs if x not in result))
        yield depth,result


def run(folder):
    bank=defaultdict(set)
    counts=Counter()
    for i,z,w in recover(folder):
        counts[i]+=1
        for p,c in SYM:
            y=step(c,step(z,p))
            bank[y].add(tuple(rename(p,w)))
    require(sorted(counts)==wanted(),'missing classes')
    print('pairs',sorted(counts.items()),'distinct images',sum(map(len,bank.values())),flush=True)
    print('one shortest solution per corner, lexicographic ties')
    list(apply({y:[min(vs,key=lambda v:(len(v),v))] for y,vs in bank.items()}))
    print('all recovered solutions')
    for depth,result in apply(bank):
        (folder/f'answers{depth}.tsv').write_text(''.join(x.hex()+'\t'+fmt(v)+'\n' for x,v in sorted(result.items())))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--build',action='store_true')
    parser.add_argument('--threads',type=int,default=3)
    args=parser.parse_args()
    folder=args.folder.resolve()
    t=perf_counter()
    if args.build:generate(folder,args.threads)
    run(folder)
    print('elapsed',perf_counter()-t)
