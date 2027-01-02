"""Replay B03 bypass certificate and check the finite entrance-loss reduction."""
from pathlib import Path
from collections import Counter
from itertools import islice
import sys
here=Path(__file__).resolve().parent
rows=iter(bytes(map(int,line.split())) for line in (here/'model.txt').read_text().splitlines())
moves=list(islice(rows,16))
goals=list(islice(rows,12))
A,B,S=next(rows),next(rows),next(rows)
sites=[list(S),sorted(set(range(36,60))-set(S))]
group=[(r[:60],r[60:]) for r in islice(rows,576)]
chosen=list(rows)
physical_check=None
if '--repo-physical' in sys.argv:
    sys.path.insert(0,str(here.parents[1]))
    import model
    from extend23 import check as physical_check
    assert moves==list(model.moves) and set(goals)==set(model.frames)
    assert set(group)==set(model.group_actions())
def replay(x,w):
    assert play(x,w) in goals
    if physical_check is not None: physical_check(x,[int(m,16) for m in w])
def act(x,p): return bytes(x[i] for i in p)
def transform(x,p,c): return act(c,act(x,p))
def inverse(p):
    q=bytearray(len(p))
    for i,j in enumerate(p): q[j]=i
    return bytes(q)
def play(x,w):
    for m in w: x=act(x,moves[int(m,16)])
    return x
def side(x,s): return bytes(x[i] for i in sites[s])
pal=[set(),set()]
for p,c in group:
    for s in range(2):
        if set(p[i] for i in sites[s])==set(sites[0]):
            for z in chosen:
                pal[s].add(bytes(c[z[sites[0].index(p[i])]] for i in sites[s]))
assert list(map(len,pal))==[6912,6912]
def inside(x,s): return side(x,s) in pal[s]
for p,c in group:
    assert {transform(g,p,c) for g in goals}==set(goals)
    assert {act(inverse(p),act(m,p)) for m in moves}==set(moves)
    assert {frozenset(p[i] for i in sites[s]) for s in range(2)}==set(map(frozenset,sites))
_,state,scramble=(here/'B03.tsv').read_text().split()
x=bytes.fromhex(state)
assert play(goals[0],scramble)==x
assert len('b4734f2f1c2d09ca46a5a30')==23
replay(x,'b4734f2f1c2d09ca46a5a30')
orbit={transform(x,p,c) for p,c in group}
assert len(orbit)==576
assert all(sum(inside(y,s) for s in range(2))==1 for y in orbit)
actions={bytes(range(60)),*moves,*(act(a,b) for a in moves for b in moves)}
assert len(actions)==225
# The paired maps form a group and preserve moves, goals and side sets.
gs=set(group)
assert len(gs)==576
assert all((act(p,q),act(c,d)) in gs for p,c in group for q,d in group)
# Verify universal entrance independently on each side's balanced palettes.
# Each action preserves each side, and inverses are in the <=2 action set.
assert all(inverse(a) in actions for a in actions)
for s in range(2):
    local=[bytes(sites[s].index(a[i]) for i in sites[s]) for a in actions]
    reached={act(z,a) for z in pal[s] for a in local}
    assert len(reached)==369600
    colors=set(next(iter(pal[s])))
    assert all(set(z)==colors and all(z.count(c)==3 for c in colors) for z in reached)
    print('side',s,'balanced palettes reaching selection in <=2',len(reached))
y=next(z for z in orbit if inside(z,0))
starts={act(y,inverse(a)) for a in actions}
assert len(starts)==225
lost=set()
for z in starts:
    ends={act(z,a) for a in actions}
    assert y in ends
    if not any(inside(v,0) and v not in orbit for v in ends):
        assert any(inside(v,1) and v not in orbit for v in ends)
        lost.add(z)
assert len(lost)==6
transported=[set(),set()]
for p,c in group:
    yy=transform(y,p,c)
    s=0 if inside(yy,0) else 1
    for z in lost: transported[s].add(transform(z,p,c))
assert list(map(len,transported))==[1728,1728]
assert transported[0].isdisjoint(transported[1])
for s in range(2):
    entries={}
    for line in (here/f'B03-bypass-side{s}.tsv').read_text().splitlines():
        a,w=line.split()
        z=bytes.fromhex(a)
        assert z not in entries and len(w)<=23
        replay(z,w)
        entries[z]=len(w)
    assert set(entries)==transported[s]
    print('side',s,'bypass starts',len(entries),'prices',dict(Counter(entries.values())))
print('PASS: B03 23 witness, 576 transports, 225 actions, six representative losses and all bypasses')
