"""Independently check the keys, normalized orbit formulas, selected palette and sample witnesses."""
from projected_count import *
from itertools import product
from collections import defaultdict,Counter
from operator import itemgetter
import random,gzip
from extend23 import check,rename
from model import moves as actual
assert moves==list(actual)
def inv(x):return bytes(x.index(i) for i in identity)
def encode(x):return int(''.join(format(t,'x') for t in x),16)
def decode(w):return tuple(int(i,16) for i in w)
def unpack(v):return tuple(int(i,16) for i in f'{v:012x}')
def sel(x):return step(c,step(x,p))
def unsel(x):return step(step(inv(c),x),inv(p))
end=End(B)
def fast(p,w):
 for m in w:p=moves[m].translate(p+bytes(196))
 return p
ec=[bytes([i-24 for i in t[24:36]])+bytes(244) for t in end.trit]
def edge_key(e):return encode(min(e.translate(t) for t in ec))
def signature(w):
    v=fast(identity,w)
    ec=edge_key(bytes(i-24 for i in v[24:36]))
    b=end.core[end.corner[inv(v)[:24]]]
    o=v.translate(b+bytes(196))
    assert o[:24]==identity[:24]
    return ec,encode([other.index(o[j]) for j in other]),v
def small_color(t,p):return tuple(t[i] for i in p)
def colors(q):return tuple(frame[q[i]] for i in other)
assert len(set(colors(q) for q in end.core))==11520
def matches(x):
    if bytes(x[j] for j in side)!=z:return False
    y=unsel(x)
    indices=bytes(frame.index(j,24,36)-24 for j in y[24:36])
    e=edge_key(indices)
    if e not in seen:return False
    # Corner labels in frame 3 determine the relative corner permutation.
    r=by_corner[y[:24]]
    return any(small_color(colors(r),unpack(u))==tuple(y[j] for j in other) for u in seen[e])
by_corner={bytes(frame[t[i]] for i in range(24)):t for t in end.core}
assert len(by_corner)==11520
random.seed(20270102)
seen=defaultdict(dict);short=defaultdict(list)
for i,line in enumerate((here/'projected-pack.tsv').open()):
    e,k,w=line.split();w=decode(w)
    a,r,v=signature(w)
    assert a==int(e,16) and r==int(k,16) and r not in seen[a]
    assert bytes(frame[v[i]] for i in side)==bytes(want)
    seen[a][r]=w
    if len(w)<=7:short[a].append((v,w))
    if i%499==0 or len(w)==5:
        ix=random.randrange(933120)
        t=end.path(ix)
        x=step(play(frame,t),v)
        assert matches(sel(x))
        assert play(sel(x),rename(p,undo(t+list(w))))==sel(frame)
        check(sel(x),rename(p,undo(t+list(w))),21)
        by=by_corner[x[:24]]
        assert small_color(colors(by),unpack(r))==tuple(x[j] for j in other)
assert len(seen)==67501 and sum(map(len,seen.values()))==236023
print('PASS all physical heads, edge cosets, inverse-corner signatures and sampled 21-turn replays',flush=True)
# For short heads compute literal unions per edge coset directly, ignoring only independent edge trits.
total=Counter()
for a,vs in short.items():
    rows={}
    for v,w in vs:
        for core in end.core:
            x=v.translate(core+bytes(196)).translate(frame+bytes(196))
            key=x[:24]+x[36:]
            rows[key]=min(rows.get(key,22),len(w))
    total.update(rows.values())
counts=[int(l.split()[1]) for l in (here/'projected-count.tsv').read_text().splitlines()]
assert [total[i]*81 for i in range(5,8)]==counts[:3]
print('PASS direct visible unions through length 7',dict(total),flush=True)
# Overlap with the B09 families and the scope of the earlier bank.
base=bytes.fromhex((here/'B09.tsv').read_text().split()[1])
assert play(base,decode(json.loads((here/'B-positive.json').read_text())['B09']))==frame
h=(6,5,6,8,11,5,12,7,0,6,11,8,12,6,12,10,0)
previous=[h[:6]+a+h[8:9]+b+h[11:12]+d+h[15:] for a,b,d in product(((7,12),(12,7)),((6,11),(11,6)),((4,6),(6,4),(12,6,12),(14,4,14)))]
previous += [(6,5,6,8,11,5)+a+(0,)+b+(8,4,10,0) for a,b in product(((7,12),(12,7)),((6,3),(3,6)))]
common=set()
for head in previous:
    a,r,v=signature(undo(head))
    if a not in seen:continue
    for ix,b in enumerate(end.depth):
        if b+len(head)>21:continue
        x=sel(step(play(frame,end.path(ix)),v))
        if matches(x):common.add(x)
n=sum(matches(bytes.fromhex(l.split()[2])) for l in gzip.open(here/'center-coverage.tsv.gz','rt') if l.startswith('new5_21\t12\t'))
assert not matches(bytes.fromhex(json.loads((here/'B03-forced.json').read_text())[0]['destination']))
print('literal intersection B09Product and ShortHeads',len(common),'center corrections',n,'B03 excluded')
