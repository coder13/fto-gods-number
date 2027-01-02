"""Exact short-suffix joins after a fixed prefix of the known A scramble.

This is a positive-only restricted search. No hit excludes only the
particular prefix and tested tail radius, not all 21-turn solutions.
"""
from time import monotonic
from pathlib import Path
import json
from global_checker_guard_slice_seeds import ROOT,inv,transform
from model import moves,group_actions,play,solved,step,undo,allow,frames
from family_wave_dual import check

def words(s,depth):
    yield s,()
    def visit(x,w,last):
        if len(w)==depth:return
        for m,p in enumerate(moves):
            if last is None or allow[16*last+m]:
                y=step(x,p);v=w+(m,)
                yield y,v
                yield from visit(y,v,m)
    yield from visit(s,(),None)

def main():
    rows=json.loads((ROOT/'results/global-checker-guard-boundary.json').read_text())['rows']
    group=group_actions()
    targets=[transform(bytes.fromhex(r['state']),*group[r['control_transport']]) for r in rows]
    w=tuple(int(c,16) for c in json.loads((ROOT/'results/single-target/A23.json').read_text())['result']['scramble'])
    a=play(solved,w);assert len(w)==23
    for r,t in zip(rows,targets):
        p,c=group[r['control_transport']]
        assert t==play(a,[moves.index(step(inv(p),step(moves[int(m,16)],p)))
                           for m in r['control_to_state']])
    found={};runs=[];start=monotonic()
    # Shallow planted control exercises the same two-sided join.
    def join(src,dst,limit):
        left=limit//2;right=limit-left
        front={};nl=nr=0
        for x,v in words(src,left):
            nl+=1
            if x not in front:front[x]=v
        ans=None
        for x,v in words(dst,right):
            nr+=1
            if x in front:
                ans=front[x]+tuple(undo(v));break
        if ans is not None:assert len(ans)<=limit and play(src,ans)==dst
        return ans,nl,nr,len(front)
    src=play(solved,w[:17]);dst=play(solved,w[:21])
    ans,*_=join(src,dst,4);assert ans is not None
    for k in range(20,10,-1):
        src=play(solved,w[:k]);limit=21-k
        for i,dst in enumerate(targets):
            if i in found:continue
            tail,nl,nr,unique=join(src,dst,limit)
            runs.append(dict(target=i,prefix=k,tail_budget=limit,
                forward_words=nl,reverse_words=nr,forward_states=unique,hit=tail is not None))
            if tail is None:continue
            scramble=w[:k]+tail;assert len(scramble)<=21 and play(solved,scramble)==dst
            r=rows[i];p,c=group[r['control_transport']];pi=inv(p)
            cm=[moves.index(step(inv(pi),step(m,pi))) for m in moves]
            sol=[cm[m] for m in undo(scramble)]
            check(bytes.fromhex(r['state']),sol,21)
            found[i]=dict(solution=''.join(format(m,'x') for m in sol),prefix=k)
    return dict(scope='Fixed-prefix exact joins to the two boundary states; '
        'no hit does not exclude unrestricted 21-turn solutions.',
        max_tail=10,planted_control=True,solutions=found,runs=runs,
        seconds=round(monotonic()-start,3))
if __name__=='__main__':print(json.dumps(main(),indent=2))
