"""Identify uncovered neighbours, and replay any short solution in both models."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import gzip
from functools import cache
from pathlib import Path
import subprocess
from cpu_assist import position, checked
from extend23 import check, inverse, representative
from model import corner_tree, identity, moves, play, require, solved, step, undo
from positive import convert, stickers32
from neighbor_certificate import rename_moves
from neighbor_seeds import ACTIONS, canonical, simplify_neighbor, transform_body
from run import fmt, parse

ROOT=Path(__file__).resolve().parent/'results'


def selected(path,limit):
    cs=sorted(corner_tree())
    ordered={}
    for line in path.read_text().splitlines():
        raw,h,missing,*indices=line.split()
        if len(indices)>limit:continue
        b=bytes.fromhex(raw)
        require(b==canonical(b)[0] and b not in ordered,'wrong family')
        group=[g for g in range(576) if transform_body(b,g)==b]
        require(len(group)==int(h),'wrong stabilizer')
        seen=set()
        out=[]
        for token in indices:
            i=int(token)
            require(0<=i<len(cs),'index')
            x=cs[i]+b
            orbit={step(c,step(x,p)) for g in group for p,c in [ACTIONS[g]]}
            require(min(orbit)==x and seen.isdisjoint(orbit),'noncanonical or repeated')
            seen.update(orbit)
            out.append(x)
        require(out and len(seen)==int(missing),'missing rows')
        ordered[b]=out
    return dict(sorted(ordered.items(),key=lambda t:(len(t[1]),t[0])))


@cache
def rename(g):
    return rename_moves(g)


def recover(folder,selected):
    cs=sorted(corner_tree())
    index={x:i for i,x in enumerate(cs)}
    paths={}
    # Each request is a target, a neighbouring body to solve, and the
    # conjugation needed to pull the answer back to the target.
    requests={}
    for b,xs in selected.items():
        requests.setdefault(b,[]).extend((x,x,[],None) for x in xs)
        for m in range(16):
            k,g=canonical(step(solved[:24]+b,moves[m])[24:])
            p,c=ACTIONS[g]
            for x in xs:
                y=step(c,step(step(x,moves[m]),p))
                require(y[24:]==k,'wrong intermediate')
                requests.setdefault(k,[]).append((x,y,[m],g))
    lines=(folder/'feed.tsv').read_text().splitlines()
    require(len(lines)==1449,'ledger count')
    for n,line in enumerate(lines[1:]):
        j,path,text=line.split()
        require(n==int(j) and path==f'{n}.txt.gz','ledger order')
        b=bytes.fromhex(text)
        raw=None
        for a,m in enumerate(moves):
            target,g=canonical(step(solved[:24]+b,m)[24:])
            if target not in requests:continue
            if raw is None:
                with gzip.open(folder/path,'rt') as f:
                    require(f.readline().strip()=='FTO1 '+text,'ledger identity')
                    raw=f.read().splitlines()
                    require(len(raw)==len(cs),'bad ledger')
            p,c=ACTIONS[g]
            for x,y,prefix,t in requests[target]:
                if x in paths and len(paths[x])<=23:continue
                src=step(step(inverse(c),step(y,inverse(p))),moves[a^8])
                require(src[24:]==b,'wrong parent')
                w=parse(raw[index[src[:24]]])
                require(len(w)<=23,'overlong parent')
                check(src,w)
                way=simplify_neighbor(a,w,True)
                if way is None:way=[a^8,*w]
                v=[rename(g)[z] for z in way]
                if t is not None:
                    v=prefix+[rename(t).index(z) for z in v]
                if x in paths and len(paths[x])<=len(v):continue
                # Transport the ending frame back to solved by a pure label
                # change. This preserves the solution turns and corner orbit.
                goal=check(x,v,25)
                u=undo(v)
                y=play(solved,u)
                require(any(t==identity and step(l,goal)==solved and step(l,x)==y
                            for t,l in ACTIONS),'wrong starting frame')
                paths[x]=u
    return paths


def prepare(folder,gaps,limit,dest):
    groups=selected(gaps,limit)
    paths=recover(folder,groups)
    wanted=[x for xs in groups.values() for x in xs]
    print('families',len(groups),'orbits',len(wanted),'scramble lengths',
          Counter(map(len,paths.values())),flush=True)
    require(set(paths)==set(wanted),'missing paths')
    with dest.open('x') as f:
        for x in wanted:
            print(x.hex(),fmt(paths[x]),sep='\t',file=f)


def starts(path):
    seen=set()
    for line in path.read_text().splitlines():
        h,scramble=line.split()
        u=parse(scramble)
        x=bytes.fromhex(h)
        y=play(solved,u)
        key=representative(x)[0]
        require(len(u)<=25 and key==representative(y)[0] and key not in seen,'bad target')
        seen.add(key)
        check(x,undo(u),25)
        check(y,undo(u),25)
        yield x,scramble,y


def solve(path,exe,tables,ms,jobs,threads,dest,prior):
    covered=answers(prior)
    tasks=[(x,u,y,position(u,y[:24].hex())) for x,u,y in starts(path) if x not in covered]
    require(ms>0 and jobs>0 and threads>0,'positive limits')
    def work(batch):
        p=subprocess.run([exe,tables,str(threads),str(ms)],input=''.join(t[3]+'\n' for t in batch),
                         capture_output=True,text=True,check=True)
        ready,*lines=p.stdout.splitlines()
        require(ready=='ready','helper startup')
        rows={}
        for (x,u,y,raw),line in zip(batch,lines,strict=True):
            s,result=line.split('\t')
            require(s==raw,'wrong start')
            if result:
                key=y[:24].hex()
                w=checked(u,key,s,result)[key]
                check(x,w)
                rows[x]=w
        return rows
    with ThreadPoolExecutor(jobs) as pool:
        hits={}
        for r in pool.map(work,[tasks[j::jobs] for j in range(min(len(tasks),jobs))]):
            hits.update(r)
    with dest.open('x') as out:
        for x,_,_,_ in tasks:
            if x in hits:print(x.hex(),fmt(hits[x]),sep='\t',file=out)
    print('attempted',len(tasks),'verified',len(hits),'unresolved',len(tasks)-len(hits))


def answers(paths):
    bank={}
    for path in paths:
        for line in path.read_text().splitlines():
            raw,solution=line.split()
            x,w=bytes.fromhex(raw),parse(solution)
            require(x not in bank,'duplicate')
            check(x,w)
            bank[x]=w
    return bank


def implied(cases,bank):
    # Transport a short solution to a pending representative via one move
    # or by reversing the solution from solved. Replay the result on both
    # the canonical state and the exact supplied scramble.
    todo={representative(x)[0]:x for x in cases if x not in bank}
    hits={}
    for x,w in bank.items():
        neighbors=[(play(solved,w),undo(w))]
        for m,t in enumerate(moves):
            v=simplify_neighbor(m,w,True)
            if v is not None and len(v)<=23:
                neighbors.append((step(x,t),v))
        for y,v in neighbors:
            key=representative(y)[0]
            if key not in todo:continue
            target=todo.pop(key)
            g=next(i for i,(p,c) in enumerate(ACTIONS) if step(c,step(y,p))==target)
            result=[rename(g)[m] for m in v]
            check(target,result)
            check(play(solved,parse(cases[target])),result)
            hits[target]=result
    return hits


def readable(path,dest):
    turns=stickers32.moves()
    names={convert.move(s):s for s in turns}
    rows=[]
    for line in path.read_text().splitlines():
        label,state,u=line.split()
        x=bytes.fromhex(state)
        raw=stickers32.SOLVED
        seq=[names[m] for m in parse(u)]
        for s in seq:
            raw=step(raw,turns[s])
        require(len(seq)==24 and convert.project(raw)==x==play(solved,parse(u)),
                'scramble mismatch')
        rows.append((canonical(x[24:])[0],label,' '.join(seq)))
    families=Counter(b for b,_,_ in rows)
    order=sorted(families,key=lambda b:(families[b],b))
    with dest.open('x') as f:
        print('id','local_family','remaining_in_family','scramble',sep='\t',file=f)
        for b,label,s in sorted(rows,key=lambda r:(order.index(r[0]),r[1])):
            print(label,order.index(b)+1,families[b],s,sep='\t',file=f)


def batch(path,exe,tables,ms,threads,dest,prior,orientation):
    # Symmetries fixing solved give other search orders for a capped attempt.
    syms=[g for g,(p,c) in enumerate(ACTIONS) if step(c,step(solved,p))==solved]
    require(0<=orientation<len(syms)==48 and ms>0 and threads>0,'batch settings')
    ren=rename(syms[orientation])
    names={convert.move(n):n for n in stickers32.moves()}
    covered=answers(prior)
    tasks=[(x,y,' '.join(names[ren[m]] for m in parse(u)))
           for x,u,y in starts(path) if x not in covered]
    require(tasks,'nothing to search')
    p=subprocess.run([exe,'solve','--tier','medium','--tables',tables,'--batch',
                      '-j',str(threads),'-l','23','-t',str(ms/1000)],
                     input=''.join(s+'\n' for _,_,s in tasks),text=True,
                     capture_output=True,check=True)
    lines=p.stdout.splitlines()
    hits={}
    for (x,y,raw),head,line in zip(tasks,lines[::2],lines[1::2],strict=True):
        require(head=='# '+raw,'wrong scramble')
        if line=='no solution found' or len(line.split())>23:continue
        require(line.strip(),'empty reply')
        w=[ren.index(convert.move(s)) for s in line.split()]
        check(y,w)
        check(x,w)
        hits[x]=w
    with dest.open('x') as out:
        for x,w in hits.items():print(x.hex(),fmt(w),sep='\t',file=out)
    print('attempted',len(tasks),'verified',len(hits),'unresolved',len(tasks)-len(hits))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('targets',type=Path)
    p.add_argument('--ledgers',type=Path)
    p.add_argument('--gaps',type=Path)
    p.add_argument('--limit',type=int,default=8)
    p.add_argument('--helper',type=Path)
    p.add_argument('--readable',type=Path,help='convert pending TSV to verified face notation')
    p.add_argument('--batch',type=Path)
    p.add_argument('--orientation',type=int,default=0)
    p.add_argument('--tables',default='--in-memory')
    p.add_argument('--ms',type=int,default=200)
    p.add_argument('--jobs',type=int,default=4)
    p.add_argument('--threads',type=int,default=2)
    p.add_argument('--out',type=Path)
    p.add_argument('--prior',nargs='*',type=Path,default=[])
    a=p.parse_args()
    if a.readable:readable(a.targets,a.readable)
    if a.ledgers:prepare(a.ledgers,a.gaps,a.limit,a.targets)
    if a.helper:solve(a.targets,a.helper,a.tables,a.ms,a.jobs,a.threads,a.out,a.prior)
    if a.batch:batch(a.targets,a.batch,a.tables,a.ms,a.threads,a.out,a.prior,a.orientation)
