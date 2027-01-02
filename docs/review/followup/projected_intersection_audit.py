"""Independent literal overlap audit, using full visible strings and Cartesian edge choices."""
from projected_intersection import *
from operator import itemgetter
ent,u=get_data()
end=End(B)
rhs=play(identity,u)
goal=frame+bytes(196)
def drop(x):return x[:24]+x[36:]
def edges(v):
    return {bytes(t[j] for j in v[24:36]) for t in end.trit}
common=edges(rhs)
assert len(common)==81
tgt={}
for i,w in enumerate(ent):
    s=play(frame,w)
    assert {bytes(s[t[rhs[j]]] for j in range(24,36)) for t in end.trit}=={bytes(frame[j] for j in row) for row in common}
    for core in end.core:
        state=rhs.translate(core+bytes(196)).translate(s+bytes(196))
        assert bytes(sel(state)[j] for j in side)==z
        k=drop(state)
        assert k not in tgt
        tgt[k]=i
assert len(tgt)==15*11520
covered=[0]*15
t=[r+bytes(196) for r in end.core]
n=0
for line in (here/'projected-pack.tsv').read_text().splitlines():
    e,k,w=line.split()
    h=play(identity,decode(w))
    if h[24:36] not in common:continue
    assert edges(h)==common
    n+=1
    for f in t:
        i=tgt.pop(drop(h.translate(f).translate(goal)),None)
        if i is not None:covered[i]+=81
r=json.loads((here/'projected-intersection.json').read_text())
assert n==1049 and covered==[v['matches'] for v in r['per_anchor']]
assert sum(covered)==r['intersection'] and 81*len(tgt)+r['prior']==r['union']
print('PASS independent direct reconstruction',n,'heads',n*11520,'strings')
print('overlap by entrance',covered)
print('intersection',sum(covered),'increment',81*len(tgt),'literal union',r['union'])
