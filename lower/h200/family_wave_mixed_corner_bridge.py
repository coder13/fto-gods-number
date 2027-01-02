"""Check the physical B-action to Lean corner-criterion convention."""
import argparse
from collections import Counter
from pathlib import Path
from model import identity, moves, play, require, ROOT

p=argparse.ArgumentParser()
p.add_argument("receipts",type=Path)
p.add_argument("paths",type=Path)
args=p.parse_args()
import re
bridge=(ROOT/"lean/Fto/Lower/GlobalCheckerBBridge.lean").read_text()
perm=bytes.fromhex(re.search(r"0x([0-9a-f]+) i",bridge).group(1))[::-1]
require(len(perm)==60 and all(perm[perm[i]]==i for i in range(60)),"bridge involution")
tips=[tuple(bytes.fromhex(h)[::-1]) for h in (
    "130a07110e03170801150c05","100b04120f00140902160d06",
    "3b3a393837363231302f2e2d")]
flip=tuple((0x840b132a6579>>(4*i))%16 for i in range(12))
# These are the native move indices of the Lean shift and B bridge.
am=(0,1,2,5,8,9,10,13)
bm=(3,4,7,6,11,12,15,14)
require(all(moves[bm[m]][perm[i]]==perm[moves[am[m]][i]]
            for m in range(8) for i in range(60)),"conjugation")
def classify(h,tipsets):
    maps=[]
    for sites in tipsets:
        lookup={s:i for i,s in enumerate(sites)}
        if any(h[s] not in lookup for s in sites):return None
        maps.append(tuple(lookup[h[s]] for s in sites))
    if not all(c==maps[0] for c in maps):return None
    return maps[0]
counts=Counter();raw=Counter()
with args.receipts.open() as rs,args.paths.open() as ps:
    for line,route in zip(rs,ps,strict=True):
        t,v,u,w,h=line.split()
        tt,vv,uu,ww,path=route.split()
        require((t,v,u,w)==(tt,vv,uu,ww),"route row")
        h=bytes.fromhex(h); ms=[int(c,16) for c in path]
        require(all(m in bm for m in ms),"B moves")
        require(play(identity,ms)==h,"physical route")
        c=classify(h,[tuple(perm[i] for i in row) for row in tips])
        require(c is not None,"transported tips")
        # cWord of the B path equals the native pullback on transported tips.
        cword=tuple(range(12))
        for m in reversed(ms):
            shift=bm.index(m)
            turn=classify(moves[am[shift]],tips)
            require(turn is not None,"A tips")
            cword=tuple(turn[i] for i in cword)
        require(c==cword,"cWord")
        depth=max(int(t)>>60,int(u)>>60)
        counts[("exceptional" if c in (tuple(range(12)),flip) else "nonexceptional",depth)]+=1
        d=classify(h,tips)
        raw["not preserved" if d is None else "exceptional" if d in (tuple(range(12)),flip)
            else "nonexceptional"]+=1
print("transported",dict(counts))
print("untransported",dict(raw))
