"""Independent corner/edge join and balanced-palette incidence census."""
from collections import Counter
from functools import cache
import json
from time import perf_counter

from global_checker_route import A, B, B_SITES, factor
from model import identity, moves, rotations, solved, require

PAD = bytes(196)
AS = tuple(i for f in A for i in range(36+3*f,39+3*f))
BS = B_SITES


def mul(p,q):
    return q.translate(p+PAD)


def inv(p):
    out=bytearray(60)
    for i,j in enumerate(p):out[j]=i
    return bytes(out)


def components(faces):
    generators=[m for f in faces for m in (f,f+8)]
    support=set(range(24,36))|{i for f in faces for i in range(36+3*f,39+3*f)}
    core,ca=factor(generators,set(identity)-support)
    trit,ta=factor(generators,support)
    require((len(core),len(trit))==(11520,81),'factor sizes')
    corners={p[:24] for p in core}
    require(len({mul(solved,p)[:24] for p in core})==11520 and
            all(m[:24] in corners for m in moves),'free corners')
    for j,m in enumerate(generators):
        require(mul(core[ca[0][j]],trit[ta[0][j]])==moves[m],'generator factor')
    seen=bytearray(11520*81);seen[0]=1;queue=[0]
    for x in queue:
        c,t=divmod(x,81)
        for u,v in zip(ca[c],ta[t]):
            y=81*u+v
            if not seen[y]:seen[y]=1;queue.append(y)
    require(len(queue)==11520*81,'full product')
    require(len({mul(t,r)[24:36] for t in trit for r in rotations})==81*12,
            'rotation quotient')
    return core,trit


def relative_actions():
    ac,at=components(A);bc,bt=components(B)
    corners={p[:24]:p for p in bc}
    edges={p[24:36]:p for p in bt}
    require(len(corners)==11520 and len(edges)==81,'projection ranks')
    relative=set()
    for c in ac:
        for t in at:
            a=mul(c,t)
            for r in rotations:
                ar=mul(a,r)
                cb=corners.get(ar[:24]);eb=edges.get(ar[24:36])
                if cb is None or eb is None:continue
                b=mul(cb,eb)
                require(b[:36]==ar[:36],'projection product')
                h=mul(ar,inv(b))
                require(h[:36]==identity[:36] and h not in relative,'relative uniqueness')
                relative.add(h)
    require(len(relative)==11520,'relative count')
    return sorted(relative)


@cache
def fixed(perm):
    cycles=[];seen=set()
    for i in range(12):
        if i in seen:continue
        cycle=[];j=i
        while j not in seen:
            seen.add(j);cycle.append(j);j=perm[j]
        require(j==i,'permutation cycle')
        if len(cycle)>3:return ()
        cycles.append(cycle)
    cycles.sort(key=len,reverse=True)
    colours=[];row=bytearray(12);capacity=[3]*4
    def visit(i):
        if i==len(cycles):
            colours.append(bytes(row));return
        cycle=cycles[i]
        for c in range(4):
            if capacity[c]<len(cycle):continue
            capacity[c]-=len(cycle)
            for j in cycle:row[j]=c
            visit(i+1)
            capacity[c]+=len(cycle)
    visit(0)
    require(len(colours)==len(set(colours)),'duplicate colouring')
    return tuple(colours)


def run():
    for sites in (AS,BS):
        require(all({p[i] for i in sites}==set(sites) for p in moves+rotations),
                'palette invariance')
        require(sorted(Counter(solved[i] for i in sites).values())==[3]*4,
                'palette multiplicities')
    actions=relative_actions()
    def perm(h,sites):
        return tuple(sites.index(h[i]) for i in sites)
    left,right={},{}
    viable=0
    for h in actions:
        a,b=fixed(perm(h,AS)),fixed(perm(h,BS))
        if not a or not b:continue
        flag=1<<viable;viable+=1
        for c in a:left[c]=left.get(c,0)|flag
        for c in b:right[c]=right.get(c,0)|flag
    require(viable==1491 and len(left)==len(right)==369600,'palette coverage')
    l,r=Counter(left.values()),Counter(right.values())
    hist=Counter()
    for a,n in l.items():
        for b,m in r.items():hist[(a&b).bit_count()]+=n*m
    require(sum(hist.values())==369600**2 and min(hist)==1,'mass')
    require(sum(k*v for k,v in hist.items())*741125==369600**2*756234,'weighted mean')
    return dict(relative=len(actions),viable=viable,left_signatures=len(l),
                right_signatures=len(r),mass=sum(hist.values()),maximum=max(hist),
                distribution=dict(sorted(hist.items())))


if __name__=='__main__':
    t=perf_counter();print(json.dumps(run(),indent=2));print('seconds',round(perf_counter()-t,3))
