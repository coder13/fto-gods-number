"""Build and cross-check symmetries for the two-hexagon phase coordinate."""
from scan import A, M, ORDER, moves, step, identity, project, require
from model import rotations, frames, group_actions
from structure import inv


def actions():
    relabel=set()
    pure=[]
    remaining=[]
    for p,c in group_actions():
        if {p[i] for i in ORDER[12:24]}!=set(ORDER[12:24]):continue
        if {c[36+A[j]] for j in (2,3)}!={36+A[j] for j in (2,3)}:continue
        require({c[i] for i in ORDER[6:12]}==set(ORDER[6:12]),'selected edges')
        ep=project(p)[:24]
        el=bytes(ORDER.index(c[x])-6 for x in ORDER[6:12])
        sw=c[36+A[2]]!=36+A[2]
        require(all((k//3)^sw==el[k]//3 for k in range(6)),'consistent relabelling')
        require({step(c,step(x,p)) for x in frames}==set(frames),'goals')
        require({step(p,m) for m in moves}=={step(m,p) for m in moves},'turn conjugation')
        relabel.add((p,c))
        (pure if c==identity else remaining).append(ep+el+bytes([sw]))
    require(len(pure)==12 and len(relabel)==48,'symmetry count')
    require({p for p,c in relabel if c==identity}==set(rotations),'rotations')
    for p,c in relabel:
        for t,d in relabel:require((step(p,t),step(d,c)) in relabel,'closure')
    return b''.join([m[:24]+bytes(range(6))+b'\0' for m in M]+pure+remaining)


def direct(depth=5):
    # Independent BFS on the original site numbers. No quotient by symmetries.
    def view(t):
        a,b,c,d=t
        def cyclic(x):
            i=x.index(min(x))
            return x[i:]+x[:i]
        return cyclic(a),cyclic(b),tuple(sorted(c)),tuple(sorted(d))
    def apply(t,g):
        return view(tuple(tuple(g[j] for j in block) for block in t))
    start=[tuple(ORDER[j:j+3]) for j in (6,9,18,21)]
    reached=layer={apply(start,inv(r)) for r in rotations}
    hist=[len(layer)]
    gens=[inv(m) for m in moves]
    for _ in range(depth):
        layer={apply(t,g) for t in layer for g in gens}-reached
        reached=reached|layer
        hist.append(len(layer))
    return hist

if __name__=='__main__':
    import sys
    sys.stdout.buffer.write(actions())
