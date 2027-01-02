"""Intersect two existing catalogs at Constructive's one literal center target."""
from projected_intersection import *
rows=[bytes(ast.literal_eval(x)) for x in re.findall(r'\[[^\]]+\]',(repo/'upper/construct23/fiber12-input.txt').read_text())]
target=rows[0]
y=step(inv(c),step(target,inv(p)))
assert sel(y)==target and bytes(y[i] for i in side)==bytes(want)
o=bytes(y[j] for j in other)
end=End(B)
assert max(end.depth)==11
cores={bytes(frame[t[i]] for i in other):i for i,t in enumerate(end.core)}
assert len(cores)==11520
assert all(step(frame,t)[36:]==frame[36:] for t in end.trit)
g=packdata()
hits=Counter()
blocks={}
def reverse_colors(perm):
    a=bytearray(12)
    for i,j in enumerate(perm):a[j]=o[i]
    return bytes(a)
def block(e,h):return e,h[:24]
for e,bank in g.items():
    for k,w in bank.items():
        r=cores.get(reverse_colors(unpack(k)))
        u=list(decode(w))
        v=play(identity,u)
        needed=step(y,inv(v))
        a=cores.get(bytes(needed[j] for j in other))
        assert (r is None)==(a is None)
        if r is None:continue
        h=step(end.core[a],v)
        assert h[:24]==end.core[r][:24] and edge_key(h[24:36],end.trit)==e
        assert step(frame,h)[36:]==y[36:]
        hits[len(w)]+=1
        tag=block(e,h)
        if tag not in blocks or len(w)<len(blocks[tag][1]):blocks[tag]=(a,u)
ent,u=get_data()
fixed=set()
for i,anchor in enumerate(ent):
    found=0
    for j,core in enumerate(end.core):
        h=step(step(play(identity,anchor),core),play(identity,u))
        if step(frame,h)[36:]!=y[36:]:continue
        found+=1
        assert i in (4,12)
        for t in range(81):
            path=anchor+end.path(81*j+t)+list(u)
            x=sel(play(frame,path))
            assert x[36:]==target[36:]
            check(x,rename(p,undo(path)),21)
            fixed.add(x)
    assert found==(i in (4,12))
assert len(fixed)==162
allstates=set()
for (e,corn),(a,u) in blocks.items():
    for t in range(81):
        path=end.path(a*81+t)+u
        x=sel(play(frame,path))
        assert len(path)<=21 and x[36:]==target[36:]
        if not t:check(x,rename(p,undo(path)),21)
        allstates.add(x)
assert len(allstates)==81*len(blocks)
result=dict(literal_center_target=target[36:].hex(),pack_hits_by_head_length=dict(sorted(hits.items())),
            blocks=len(blocks),pack_states=len(allstates),fixed_states=len(fixed),
            intersection=len(allstates & fixed),union=len(allstates | fixed),
            uncovered_by_these_banks=239500800*11520-len(allstates | fixed))
print(result)
(here/'projected-fiber12.json').write_text(json.dumps(result,indent=2)+'\n')
