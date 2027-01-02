"""Small exhaustive controls independent of the worker's traversal and filters."""
from collections import Counter
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from global_palette_search import pairs, replay, scan
from model import allow, frames, group_actions, identity, moves, play, require, solved, step, undo
from palette_ledger import PaletteLedger
from run import fmt, parse


def exhaustive(body,depth):
    # Each first edge label has exactly one relabelling into the target.
    # Enumerate raw scrambles with no ordering, symmetry or suffix pruning.
    ledger=PaletteLedger(body)
    bases={ledger.body(k) for k in range(576)}
    colors=[c for p,c in group_actions() if p==identity]
    require({step(c,solved) for c in colors}==set(frames),'frames')
    maps={c.index(body[0]):(frames.index(step(c,solved)),c+bytes(196)) for c in colors}
    require(set(maps)==set(range(24,36)),'unique first edge')
    positions=set()
    hits=Counter()
    def walk(x,path):
        f,table=maps[x[24]]
        if x[24:].translate(table) in bases:
            start=x.translate(table)
            positions.add(start)
            w=undo(path)
            if all(allow[16*a+b] for a,b in zip(w,w[1:])):
                hits[f,fmt(w),start,play(solved,w)]+=1
        if len(path)<depth:
            for m,p in enumerate(moves):
                walk(step(x,p),path+(m,))
    walk(solved,())
    return positions,hits


def reject(lines,body,plan):
    try:
        list(pairs(iter(lines),PaletteLedger(body),plan))
    except ValueError:
        return
    raise AssertionError('accepted malformed receipt')


def test(exe,root,scramble,depth,radius):
    plan=dict(depth=depth,radius=radius,split=2,shards=13,start=0,end=13)
    body=play(solved,parse(scramble))[24:]
    expected,hits=exhaustive(body,depth)
    path=root/scramble
    result=scan(exe,body,plan,path,batch=7)
    require(replay(path,body,plan)==result,'replay')
    lines=path.read_text().splitlines()[1:]
    rows=list(pairs(iter(lines),PaletteLedger(body),plan))
    require({x for _,_,_,x,_,_,_ in rows}==expected,'missing raw position')
    require(Counter((f,fmt(w),x,y) for _,f,_,x,w,y,_ in rows)==hits,'normal hit mismatch')
    require(any(x==play(solved,parse(scramble)) for _,_,_,x,_,_,_ in rows),'control')
    reject(lines[1:],body,plan)
    reject(lines[:-1],body,plan)
    reject(lines+['done 0 0'],body,plan)
    j=next(j for j,line in enumerate(lines) if line.startswith('hit '))
    wrong=lines.copy()
    _,f,w=wrong[j].split()
    wrong[j]=f'hit {(int(f)+1)%12} {w}'
    reject(wrong,body,plan)
    reject(lines[:j]+lines[j+1:],body,plan)
    reject(lines[:j]+['hit 0 00']+lines[j:],body,plan)
    shard=rows[0][0]
    partial=dict(plan,start=shard,end=shard+1)
    out=root/(scramble+'.partial')
    scan(exe,body,partial,out,batch=16)
    sub=list(pairs(iter(out.read_text().splitlines()[1:]),PaletteLedger(body),partial))
    require(sorted(sub)==sorted(r for r in rows if r[0]==shard),'shard slice')
    return dict(scramble=scramble,depth=depth,radius=radius,
                unrestricted=sum(16**i for i in range(depth+1)),**result)


if __name__=='__main__':
    with TemporaryDirectory() as tmp:
        print(json.dumps([test(sys.argv[1],Path(tmp),*case)
                          for case in [('-',3,0),('1',4,2),('010ad',5,3)]],indent=2))
