"""Verify eight translated ball copies for the monochromatic order-six rows.

A pose lookup relabels complete corner pieces, including orientations.
All legal moves and goal rotations carry a four-site corner block to a
cyclic shift of another block, so such a relabeling commutes with them.
For each fixed target t let F_t be the relabeling sending solved to t.
The full group of 576 actions preserves distance to the goals.
"""
from collections import Counter,defaultdict
from functools import cache
from model import (corner_tree,frames,group_actions,identity,moves,play,
                   require,rotations,solved,stabilizer,step,tables)
from inverse_six_test import inverted,partners
from order_six import targets
from order_six_followup import combined

G=group_actions()
K=stabilizer('-')[0]
pure=[c for p,c in G if p==identity]
FIX=bytes(i^2 for i in range(24))


def rot(block,i):
    return block[i:]+block[:i]


@cache
def pose(t):
    d={rot(solved[j:j+4],k):rot(t[j:j+4],k)
       for j in range(0,24,4) for k in range(4)}
    require(len(d)==24 and set(d.values())==set(d),'corner bijection')
    return d


def translate(t,x):
    f=pose(t[:24])
    front=b''.join(f[x[j:j+4]] for j in range(0,24,4))
    d=dict(zip(solved[24:],t[24:]))
    return front+bytes(d[v] for v in x[24:])


def normal(t):
    # Pure colour transformations commute with all turns and preserve
    # solved-frame distance. Normalize the first edge label to 24.
    return step(next(c for c in pure if c[t[24]]==24),t)


def images(t):
    return sorted({normal(step(c,step(t,p))) for p,c in K})


def simple(t):
    for j,y in enumerate([solved[:24],step(solved,FIX)]):
        d=dict(zip(y,t[:24]))
        if len(set(d.values()))==8 and all(d[a]==b for a,b in zip(y,t[:24])):
            return ('colour','flip')[j]
    return 'piece'


def counts(t):
    roots=images(t)
    require(len(roots)==8,'wrong lift count')
    edges={min(step(c,u[24:36]) for c in pure) for u in roots}
    bodies={min(step(c,u[24:]) for c in pure) for u in roots}
    return len(edges),len(bodies)


def verify(t,cosets):
    H={p:c for p,c in G if step(c,step(t,p))==t}
    require(len(H)==6,'target stabilizer')
    lifts=Counter()
    for p,c,y,r,q in cosets:
        # g with g(solved)=solved r is in the intersection exactly when
        # a group element with the same site map sends t to t r. Two
        # mappings acting the same way on words and at solved agree on
        # every reachable state. Composition with r^-1 tests membership
        # in the stabilizer of t.
        if q in H:
            require(step(H[q],step(t,p))==step(t,r),'frame transporter')
            lifts[q]+=1
    require(len(lifts)==6 and set(lifts.values())=={12},'bad intersection')
    require(translate(t,solved)==t and translate(t,inverted(t))==solved,'inverse')
    for m in moves+rotations:
        require(translate(t,step(solved,m))==step(t,m),'piece action')
    require(len(images(t))==8,'eight distinct lifts')


def additional(t):
    # A further right relabeling h can safely merge all left orbit
    # representatives x and F_h(x) iff every translated image F_u F_h
    # still belongs to one of these eight lifts modulo pure recoloring.
    # Such an h must be F_(u0)^-1 F_(c v) for some v and pure c.
    roots=images(t)
    a=inverted(roots[0])
    candidates=(translate(a,step(c,u)) for u in roots for c in pure)
    keep=[h for h in candidates if all(normal(translate(u,h)) in roots for u in roots)]
    require(len(keep)%12==0 and len(keep)>=12,'relabel stabilizer')
    return len(keep)//12


def detail(t):
    print('target',t.hex(),'mode',simple(t),'distinct edge/body images',counts(t))
    print('inverse indices',[images(t).index(normal(inverted(u))) for u in images(t)])
    for i,u in enumerate(images(t)):
        print(i,u.hex(),'inverse in same eight',normal(inverted(u)) in images(t))
    # Independently check the eight translated copies on sample words
    # against the original 576 actions applied before translation.
    from twist_ball import key
    for w in [[],[0],[0,2,5,8,1,9,3,4,12]]:
        x=play(solved,w)
        raw={key(translate(t,step(c,step(x,p)))) for p,c in G}
        small={key(translate(u,x)) for u in images(t)}
        require(raw==small,'lost lift')
        print('word',w,'distinct lifts',len(raw))


def main():
    tables()
    require(all(len({p[i]//4 for i in range(j,j+4)})==1 and
                all(p[j+k]%4==(p[j]+k)%4 for k in range(4))
                for p in moves+rotations for j in range(0,24,4)),'non-cyclic corner action')
    queue=targets()
    from six_supergroup import CASES
    require(all(queue[i]==t for i,t in CASES.items()),'31/32 queue binding')
    done=combined(queue)
    links=partners(queue)
    cosets=[]
    for p,c in G:
        y=step(c,step(solved,p))
        r=rotations[frames.index(y)]
        q=step(p,bytes(r.index(i) for i in identity))
        require((q,c) in K,'factorization')
        cosets.append((p,c,y,r,q))
    remaining=defaultdict(list)
    for i,(j,_) in links.items():
        t=queue[i]
        verify(t,cosets)
        if i not in done:
            remaining[simple(t),'self' if i==j else 'paired',*counts(t)].append(i)
    print('eligible',len(links),'remaining',sum(map(len,remaining.values())))
    for k,L in sorted(remaining.items()):print(k,len(L),L)
    extras=defaultdict(list)
    for i in sorted(links.keys()-done.keys()):extras[additional(queue[i])].append(i)
    print('uniform additional relabelings',[(k,len(v),v[:16]) for k,v in sorted(extras.items())])
    one=[i for i in links.keys()-done.keys() if counts(queue[i])[0]==1]
    print('one edge map',[(i,queue[i][24:36]==identity[24:36]) for i in sorted(one)])
    detail(queue[1136])


if __name__=='__main__': main()
