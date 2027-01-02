"""Recover charged full-site routes for frozen deep184/185 controls."""
import hashlib
import gzip
import json
import re
import sys
from pathlib import Path

root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'lower/h200'))
from model import solved, identity, frames, moves, play, undo
from global_checker_rectangle_data import A, B
from global_checker_rectangle_membership import bank,btrits,inv
from global_checker_all_stripes import shell

def mul(x,p):
    return p.translate(x+bytes(256-len(x)))
def edge(p):
    return p[24:36]

folder=Path(__file__).resolve().parent/'deep4-data'
bridge=(root/'lean/Fto/Lower/GlobalCheckerBBridge.lean').read_text()
flip=int(re.search(r'0x[0-9a-f]{120}',bridge).group(),16).to_bytes(60,'little')
assert mul(flip,flip)==identity
def swap(p): return mul(mul(flip,p),flip)
assert {swap(moves[m]) for m in B}=={moves[m] for m in A}
rows=shell()
tips=(0x130a07110e03170801150c05).to_bytes(12,'little')
def code(p):
    return sum(tips.index(p[j])<<(4*i) for i,j in enumerate(tips))
mask={x%(1<<48):x>>160 for x in rows}
rank={edge(play(identity,[m+8*(d-1) for j,m in enumerate(A) if (d:=k//3**j%3)])):k for k in range(81)}
def price(p):
    a=rank[edge(p)]
    return next(i for i in range(12) if i==11 or (mask[code(p)]>>(81*i+a))&1)
def recover(p):
    if p==identity: return []
    for m in (*A,*(a+8 for a in A)):
        nxt=mul(p,moves[m])
        if price(nxt)<price(p):
            return recover(nxt)+[m^8]
    raise AssertionError('no descending step')

bb=bank(B)
corners={p[:24]:p for p in bb}
assert len(corners)==11520
tr=[play(identity,btrits(k)) for k in range(81)]
results=[]
for wave in (184,185):
    path=folder/f'deep{wave}.tsv'
    for line in path.read_text().splitlines():
        draw,x,closed,frame,word,y,z=line.split()
        y,z=bytes.fromhex(y),bytes.fromhex(z)
        word=[int(c,16) for c in word]
        frame=int(frame)
        assert play(frames[frame],word)==y
        assert play(y,undo(word))==frames[frame]
        corner_back={mul(z,q)[:24]:inv(q) for q in bb}
        assert len(corner_back)==11520
        candidates=[]
        for t in tr:
            q=corner_back.get(mul(y,t)[:24])
            if q is None: continue
            p=mul(t,q)
            if mul(y,p)!=z: continue
            a=swap(p)
            try: cost=price(a)
            except KeyError: continue
            aw=recover(a)
            assert len(aw)==cost and play(identity,aw)==a
            # The bridge is a site permutation. Translate each move back.
            bw=[moves.index(swap(moves[m])) for m in aw]
            assert play(y,bw)==z
            candidates.append(bw)
        if not candidates:
            results.append(dict(wave=wave,draw=int(draw),key=x,status='normalizer-unrecovered'))
            continue
        tail=min(candidates,key=len)
        route=word+tail
        assert play(frames[frame],route)==z
        assert play(z,undo(route))==frames[frame]
        results.append(dict(wave=wave,draw=int(draw),key=x,frame=frame,
            head=''.join(format(m,'x') for m in word),
            normalizer=''.join(format(m,'x') for m in tail),
            route=''.join(format(m,'x') for m in route),
            cost=len(route),status='within23' if len(route)<=23 else 'over23',
            destination=z.hex()))
archive=root/'lower/h200/results/global-reverse3/solutions.tsv.gz'
with gzip.open(archive,'rt') as f:
    old={line.split()[0] for line in f}
assert len({r.get('destination') for r in results})==len(results)
for r in results:
    if r.get('destination') in old:
        r['reverse3_exact_overlap']=True
    else:
        r['reverse3_exact_overlap']=False
out={'scope':'frozen depth-four controls only; costs include normalization',
     'sources':{str(w):hashlib.sha256((folder/f'deep{w}.tsv').read_bytes()).hexdigest() for w in (184,185)},
     'results':results}
print(json.dumps(out,indent=2))
