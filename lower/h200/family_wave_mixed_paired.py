"""Find A certificates for packed B roots using existing short entries."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
from time import perf_counter

from extend23 import check, rename
from family_wave_mixed_incidence_verify import AS, BS, components, inv, mul
from global_checker_batch_generate import entry
from global_checker_route import A, B
from model import frames, play, require, rotations, solved, undo
from run import fmt

TIPS=[tuple(bytes.fromhex(h)[::-1]) for h in (
    '130a07110e03170801150c05','100b04120f00140902160d06',
    '3b3a393837363231302f2e2d')]
FLIP=tuple((0x840b132a6579>>(4*i))%16 for i in range(12))


def nonexceptional(p):
    maps=[]
    for sites in TIPS:
        lookup={s:i for i,s in enumerate(sites)}
        require(all(p[s] in lookup for s in sites),'A tips')
        maps.append(tuple(lookup[p[s]] for s in sites))
    require(maps[0]==maps[1]==maps[2],'A tip copies')
    return maps[0] not in (tuple(range(12)),FLIP)


def entries(receipts):
    rows=[]
    for line in receipts.read_text().splitlines():
        t,v,u,w,_=line.split()
        row=[]
        for token,variant in ((t,v),(u,w)):
            r,path=entry(token,variant)
            require(len(path)<=13,'entry depth')
            row.append((play(frames[r],path),r,path))
        rows.append(row)
    return rows


class Group:
    def __init__(self,faces):
        self.core,self.trit=components(faces)
        self.corner={p[:24]:i for i,p in enumerate(self.core)}
        self.visible={mul(solved,p)[:24]:i for i,p in enumerate(self.core)}
        self.edge={p[24:36]:i for i,p in enumerate(self.trit)}
        self.back=[inv(p) for p in self.core]
        require(len(self.visible)==11520 and len(self.edge)==81,'coordinates')

    def action(self,x,y):
        cx=self.visible[x[:24]];cy=self.visible[y[:24]]
        corner=mul(self.back[cx],self.core[cy])[:24]
        ci=self.corner.get(corner)
        pos={x[j]:j for j in range(24,36)}
        edge=bytes(pos[y[j]] for j in range(24,36))
        ti=self.edge.get(edge)
        if ci is None or ti is None:return None
        p=mul(self.core[ci],self.trit[ti])
        return (ci,ti,p) if mul(x,p)==y else None

    def key(self,x):
        # Edge labels make the minimizing trit/rotation unique.
        choices=[mul(t,r) for t in self.trit for r in rotations]
        p=min(choices,key=lambda p:mul(x,p)[24:36])
        y=mul(x,p);c=self.visible[y[:24]]
        return mul(y,self.back[c])[24:]


def run(receipts,limit,seed,output):
    start=perf_counter();rows=entries(receipts)
    ac=Group(A)
    require(all(nonexceptional(mul(ac.core[1],t)) in (False,True)
                for t in ac.trit[:1]),'criterion')
    bank={}
    for row,pair in enumerate(rows):
        for side,(x,r,w) in enumerate(pair):
            old=bank.get(x)
            if old is None or len(w)<len(old[3]):bank[x]=(row,side,r,w)
    by_fixed=defaultdict(list)
    for x,provenance in bank.items():
        by_fixed[bytes(x[i] for i in BS)].append((x,provenance))
    setup=perf_counter()-start
    chosen=sorted(Random(seed).sample(range(len(rows)),min(limit,len(rows))))
    stats=Counter();found=[];t=perf_counter()
    for row in chosen:
        x,r,w=rows[row][0]
        certificates=[]
        for qi,q in enumerate(rotations):
            xq=mul(x,q)
            for y,prov in by_fixed.get(bytes(xq[i] for i in BS),()):
                stats['palette_candidates']+=1
                answer=ac.action(xq,y)
                if answer is None:continue
                ci,ti,a=answer
                stats['A_aligned']+=1
                if not nonexceptional(a):continue
                stats['nonexceptional']+=1
                yr,yframe,yword=prov[2],prov[2],prov[3]
                # Both entries and the complete connecting action are replayed.
                require(check(x,undo(w))==frames[r],'root entry')
                require(check(y,undo(yword))==frames[yframe],'bank entry')
                require(mul(xq,a)==y,'alignment')
                certificates.append((qi,prov[0],prov[1],ci,ti))
        if certificates:
            found.append((row,certificates));stats['roots']+=1
    elapsed=perf_counter()-t
    with output.open('w') as f:
        for row,certs in found:
            for qi,brow,side,ci,ti in certs:
                print(row,qi,brow,side,ci,ti,file=f)
    return dict(rows=len(rows),unique_entries=len(bank),sample=len(chosen),seed=seed,
                **stats,setup_seconds=setup,query_seconds=elapsed,
                certificates=sum(len(c) for _,c in found))


if __name__=='__main__':
    import json
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('receipts',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--limit',type=int,default=1024);p.add_argument('--seed',type=int,default=63121)
    a=p.parse_args();require(a.limit>0,'limit')
    print(json.dumps(run(a.receipts,a.limit,a.seed,a.output),indent=2))
