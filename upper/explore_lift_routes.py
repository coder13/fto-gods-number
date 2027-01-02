"""Inspect linked lift normalizers on a few existing recorded routes."""
import struct
from collections import Counter
from route_page import bases, REL
from stabilize import GROUP
from join_data import A
from ring_targets import RINGS
from seed_graph import TRIPLES, MASKS
from route_inputs import EDGE_ORDER
from explore_lift import mul, I

root='data/upper/'
raw=open(root+'route-map.bin','rb').read()
assert raw[:4]==b'FTR1'
order=raw[4:16]; triples=raw[16:28]
centres=raw[28:28+1396*12]
off=28+1396*12
moves=[raw[off+48*i:off+48*i+24] for i in range(16)]
ae=bytes([*range(24,36),*A])
lookup=bases()
assert len(lookup)==27*81 and len(REL)==24

def start(slot):
    v=[0]*24
    v[12:]=centres[(slot//2956800)*12:(slot//2956800+1)*12]
    positions=list(order); rank=slot%2956800//8; odd=1
    for f,radix in enumerate((220,84,20,1)):
        rank,r=divmod(rank,radix)
        picks=[j for j in range(len(positions)) if MASKS[r]>>j&1]
        odd ^= sum(picks)-3 & 1
        flip=(slot>>f)&1 if f<3 else odd
        odd ^= flip
        for k,j in enumerate(picks): v[positions[j]-24]=TRIPLES[f][(-k if flip else k)%3]
        positions=[p for j,p in enumerate(positions) if j not in picks]
    assert not rank and not odd
    return bytes(v)

def endpoint(slot,word):
    x=start(slot)
    for i in range(9,-1,-1):
        p=moves[(word>>(4*i))&15]
        x=bytes(x[j] for j in p)
    v=bytearray(60)
    for i,j in enumerate(ae): v[j]=x[i]
    return v

def lift(v,e):
    ren={}
    for t in TRIPLES:
        for i,j in enumerate(t): ren[j]=t[(i+e%3)%3]
        e//=3
    return bytes(ren.get(j,j) for j in v)

def norms(v):
    hits=[]
    for (r,k),(p,c) in GROUP.items():
        t=bytes(p(v)).translate(c)
        x=tuple(t[i] for i in RINGS)
        if x in lookup:
            shape,d=lookup[x]
            hits.append((shape,(r,k),d))
    assert hits, 'no normalizer'
    assert len({a for a,_,_ in hits})==1
    return (hits[0][0],tuple(k for _,k,_ in hits))

with open(root+'uniform-runs/a0-2.plans','rb') as f, open(root+'a0-2.routes','rb') as w:
    magic,n,m=struct.unpack('<III',f.read(12)); f.seek(4*m+960*12,1)
    done=0
    for _ in range(n):
        slot,k=struct.unpack('<II',f.read(8))
        f.read(12*k)
        for i in range(k):
            word=int.from_bytes(w.read(5),'big')
            if done >= 5: continue
            v=endpoint(slot,word)
            ps=[norms(lift(v,e)) for e in range(81)]
            counts=Counter(ps)
            print('slot',slot,'route',i,'patterns',len(counts),'multiplicities',Counter(counts.values()),'shape counts',Counter(x[0] for x in ps),'normalizer counts',Counter(len(x[1]) for x in ps))
            done+=1
        if done>=5: break
