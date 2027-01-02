"""Try one checked short identity in the known 23-turn control scramble.

After a rewrite, move commuting turns to the end. A 21-turn prefix
matching a boundary state gives a positive certificate, not an exclusion.
"""
from pathlib import Path
from itertools import combinations
import json
from global_checker_guard_slice_seeds import ROOT,inv,transform
from model import moves,group_actions,play,solved,identity,step,undo,frames
from family_wave_dual import check

def main():
    rows=json.loads((ROOT/'results/global-checker-guard-boundary.json').read_text())['rows']
    group=group_actions()
    targets={}
    for i,r in enumerate(rows):
        p,c=group[r['control_transport']]
        raw=transform(bytes.fromhex(r['state']),p,c)
        targets.setdefault(raw,[]).append(i)
    w=[int(c,16) for c in json.loads((ROOT/'results/single-target/A23.json').read_text())['result']['scramble']]
    a=play(solved,w);assert len(w)==23
    rules=json.loads((ROOT/'results/global-checker-shortlex-rules.json').read_text())
    at={}
    for x,y in rules.items():
        u=tuple(int(c,16) for c in x);v=tuple(int(c,16) for c in y)
        assert play(identity,u)==play(identity,v)
        if len(u)==len(v):
            at.setdefault(u,set()).add(v);at.setdefault(v,set()).add(u)
    variants={tuple(w)}
    for i in range(len(w)):
        for n in range(1,min(5,len(w)-i)+1):
            for v in at.get(tuple(w[i:i+n]),()):
                variants.add(tuple(w[:i])+v+tuple(w[i+n:]))
    # Include single commutations; terminal extraction below handles all
    # sequences of commuting swaps that only move the last two turns.
    for i in range(len(w)-1):
        if step(moves[w[i]],moves[w[i+1]])==step(moves[w[i+1]],moves[w[i]]):
            v=w.copy();v[i],v[i+1]=v[i+1],v[i];variants.add(tuple(v))
    commute=[[step(x,y)==step(y,x) for y in moves] for x in moves]
    found={}
    for v in sorted(variants):
        assert play(solved,v)==a
        for i,j in combinations(range(23),2):
            if not all(commute[v[i]][v[k]] for k in range(i+1,23) if k!=j):continue
            if not all(commute[v[j]][v[k]] for k in range(j+1,23)):continue
            prefix=tuple(v[k] for k in range(23) if k not in (i,j))
            raw=play(solved,prefix)
            for rindex in targets.get(raw,[]):
                if rindex in found:continue
                r=rows[rindex];p,c=group[r['control_transport']];pi,ci=inv(p),inv(c)
                cm=[moves.index(step(inv(pi),step(m,pi))) for m in moves]
                solution=[cm[m] for m in undo(prefix)]
                x=bytes.fromhex(r['state']);assert len(solution)==21
                check(x,solution,21)
                found[rindex]=dict(state=x.hex(),solution=''.join(format(m,'x') for m in solution))
    return dict(scope='One equal-length checked shortlex identity and commuting terminal turns. '
                      'No hit is an inconclusive restricted search.',
        variants=len(variants),targets=len(rows),solutions=found)
if __name__=='__main__':print(json.dumps(main(),indent=2))
