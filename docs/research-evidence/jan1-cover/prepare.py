"""Export model facts to the fixed-edge capacity DP."""
from global_checker_route import End, A, B
from model import solved, moves, rotations, step, group_actions, identity
from model import parity
def inv(p):return bytes(map(p.index,range(len(p))))
def edge(p):return bytes(i-24 for i in p[24:36])
assert edge(solved)==bytes(range(12))
assert sorted(edge(r)[0] for r in rotations)==list(range(12))
sides=A,B
axis=lambda i: next(j for j,a in enumerate(A) if i%8==a or step(moves[a],moves[i])==step(moves[i],moves[a]))
assert all(len({axis(i) for i in side})==4 for side in sides)
assert all(parity(edge(m)) == 0 for m in moves + rotations)
for r in rotations:
    assert all(moves.index(step(inv(r),step(moves[m],r)))%8 in A for m in A)
    assert all(step(q,r) in rotations for q in rotations)
groups={}
for p,c in group_actions():
    assert parity(edge(p))==parity(edge(c))
    assert all(step(c,step(step(solved,q),p)) in [step(solved,r) for r in rotations] for q in rotations)
    groups.setdefault(p,{})[c.index(24)-24]=edge(c)
assert len(groups)==48 and all(len(v)==12 for v in groups.values())
assert set(groups[identity].values()) == set(map(edge,rotations))
for p in sorted(groups):
    images=[moves.index(step(p,step(m,inv(p)))) for m in moves]
    axes=[axis(images[i]) for i in A]
    swap=int(images[A[0]]%8 in B)
    assert all(axes[axis(i)]==axis(images[i]) and ((i%8 in B)^swap)==(images[i]%8 in B) for i in range(16))
    print(*edge(p),*axes,swap)
    for x in range(12):print(*groups[p][x])
for j,a in enumerate(A):
    b=next(x for x in B if axis(x)==j)
    assert step(moves[a],moves[b])==step(moves[b],moves[a])
    for m in (a,a+8,b,b+8): print(*edge(moves[m]))
    for m in (a,a+8):
        for n in (b,b+8): print(*edge(step(moves[m],moves[n])))
extras=[]
for side in sides:
    h=End(side)
    for t,p in enumerate(h.trit):
        arr=h.depth[t::81]
        extras.append([arr.count(k) for k in range(1,12)])
        print(*inv(edge(p)),*(sum(x<=23-d for x in arr) for d in range(12,16)))

for row in extras:print(*row)
