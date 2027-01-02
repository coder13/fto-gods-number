"""Reprice the joint-side bank using archived 3-cycles and cancellations."""
import os,sys,json
from pathlib import Path
from collections import Counter,defaultdict
here=Path(__file__).resolve().parent
H=Path(os.getenv('FTO_H200',str(Path(__file__).resolve().parents[3]/'lower/h200')))
sys.path.insert(0,str(H))
from model import moves,identity,play,step,undo,group_actions
from extend23 import check
from model import solved
def inv(z):return bytes(z.index(i) for i in range(60))
def enc(w):return ''.join(format(i,'x') for i in w)
def dec(s):return tuple(int(i,16) for i in s)
sym=[]
for p in set(p for p,c in group_actions()):
    q=inv(p)
    sym.append((p,q,[moves.index(step(q,step(m,p))) for m in moves]))
sym.sort()
opp={}
for i in range(8):
    j,=[j for j in range(8) if j!=i and step(moves[i],moves[j])==step(moves[j],moves[i])]
    opp[i]=j
def norm(w):
    blocks=[]
    for m in w:
        f=m%8;a=min(f,opp[f])
        if not blocks or blocks[-1][0]!=a:blocks.append((a,{}))
        b=blocks[-1][1]
        z=(b.get(f,0)+(2 if m>=8 else 1))%3
        if z:b[f]=z
        else:
            del b[f]
            if not b:blocks.pop()
    return tuple(k+(8 if b[k]==2 else 0) for _,b in blocks for k in sorted(b))
pool=defaultdict(set)
for i,j,k,w in json.loads((H/'center_three_cycles.json').read_text()):
    s=bytearray(identity);s[i]=j;s[j]=k;s[k]=i
    s=bytes(s)
    assert play(identity,dec(w))==s
    for p,q,a in sym:
        t=step(q,step(s,p))
        v=tuple(a[c] for c in dec(w))
        pool[t].add(norm(v));pool[inv(t)].add(norm(undo(v)))
assert len(pool)==880
print('single-cycle words',sum(map(len,pool.values())),'best length counts',Counter(min(map(len,v)) for v in pool.values()),'symmetries',len(sym))
rows=json.loads((H/'center-fibers-audit/side-center-cycles/result.json').read_text())['pure_center_bank']
old={identity[:36]+bytes.fromhex(r['centers']):dec(r['word']) for r in rows}
assert len(old)==624
assert all(play(identity,w)==s for s,w in old.items())
def split(s):
    support={i for i,x in enumerate(s) if x!=i}
    assert len(support)==6
    i=min(support);j=s[i];k=s[j]
    assert s[k]==i
    a=bytearray(identity);a[i]=j;a[j]=k;a[k]=i
    a=bytes(a);b=step(inv(a),s)
    assert a in pool and b in pool
    return a,b
best={};n=0
for s in sorted(old):
    if s in best:continue
    n+=1
    a,b=split(s);w=old[s]
    # Either order of disjoint cycles. Preserve full site action.
    for x in sorted(pool[a]):
        for y in sorted(pool[b]):
            w=min(w,norm(x+y),norm(y+x),key=lambda z:(len(z),z))
    for p,q,mm in sym:
        t=step(q,step(s,p))
        v=tuple(mm[i] for i in w)
        for u,word in [(t,v),(inv(t),tuple(undo(v)))]:
            assert u in old
            best[u]=min(best.get(u,old[u]),word,key=lambda z:(len(z),z))
assert set(best)==set(old)
for s,w in best.items():
    assert play(identity,w)==s
    check(step(solved,s),undo(w),23)
print('inverse and symmetry classes',n)
print('previous length, new length',sorted(Counter((len(old[s]),len(best[s])) for s in old).items()))
print('strictly shorter',sum(len(best[s])<len(old[s]) for s in old),'of',len(old),'at most 21',sum(len(w)<=21 for w in best.values()))
(here/'center-bridge.json').write_text(json.dumps([dict(centers=s[36:].hex(),word=enc(best[s]),prior=enc(old[s])) for s in sorted(old)],indent=1)+'\n')
