"""Scan order-six monochromatic targets for exact lift quotient groups.

Run python3 -B lower/h200/six_group_scan.py from the repository root.
P is the subgroup of 12 frame relabelings. K fixes solved. Each eligible
target acts on 24 corner sites, 12 edges and 8 center colors. The other
11,574 targets lack this unique center relabeling.

For a target set L, any quotient H used on both sides must stabilize L
by left and right multiplication. stable() enumerates all possibilities
for each element, testing both stabilizers and their intersection.
Keeping K gives 2 one-lift and 16 two-lift rows among 302. Restricting
to K0 preserving P t P doubles the generic shell size relative to K.
The smaller target set allows 50 one-lift rows, plus 12 through a
post-composed symmetry taking the left group to the right group. Of
these 62, 50 allow reverse orientation. These are algebraic reductions,
not distance results.

Use info = half(perm(q[i])). For a one-lift test on the right quotient,
info[4] has size 48 and post_rotation returns (reversible, kmap).
Recover its full action as the unique (p,c) in K with kmap(p,c) equal
to that value. Apply F_t then (p,c). For unshifted cases use the identity.
Different corner fields with the same body maps require separate corner
tracking. Some H actions on edges have a kernel, so retain every tie.
"""
from collections import Counter,defaultdict
from model import solved,step,require,identity
from six_lifts import K,G,pure
from order_six import targets
from order_six_followup import combined
from inverse_six_test import partners
from six_supergroup import validate

ID=identity[:44]
def mul(a,b):
    return b.translate(a+bytes(212))

def inv(x):
    return bytes(x.index(i) for i in range(44))

blocks={solved[i:i+4][j:]+solved[i:i+4][:j]:bytes(i+(j+k)%4 for k in range(4))
        for i in range(0,24,4) for j in range(4)}

def perm(x):
    p=b''.join(blocks[x[i:i+4]] for i in range(0,24,4))+x[24:36]
    c=dict(zip(solved[36:],x[36:]))
    require(all(c[a]==b for a,b in zip(solved[36:],x[36:])),'non-monochromatic')
    y=p+bytes(c[j] for j in range(36,44))
    require(sorted(y)==list(ID),'not a permutation')
    return y

def orbit(x):
    a=frozenset(perm(step(c,step(x,p))) for p,c in G)
    require(len(a)==96,'not order six')
    return a

def kmap(p,c):
    return bytes(p.index(i) for i in range(36))+c[36:44]

KK=[(u,inv(u)) for p,c in K for u in (kmap(p,c),)]
P=frozenset(perm(step(c,solved)) for c in pure)

def stable(L,k=None):
    if k is None:k=frozenset(p for p,r in KK)
    require(all(mul(p,mul(x,r)) in L for p,r in KK if p in k for x in L),"target normalization")
    # Every candidate a of the right stabilizer has ta in L. The left
    # stabilizer analog has at in L. Both must be normalized by K.
    t=inv(min(L))
    l=frozenset(x for y in L for x in [mul(y,t)] if all(mul(x,z) in L for z in L))
    r=frozenset(x for y in L for x in [mul(t,y)] if all(mul(z,x) in L for z in L))
    h=l&r
    for a in {l,r,h}:
        require(P<=a and all(mul(x,y) in a for x in a for y in a),'closure')
        require(all(mul(p,mul(x,q)) in a for p,q in KK if p in k for x in a),'normalization')
    return h,l,r

def half(t):
    # Restrict the target orbit to P t P. Every element is equivalent to
    # t under ordinary frame changes, since right multiplication by a pure
    # recoloring corresponds to a site rotation on the original state.
    L=frozenset(mul(x,mul(t,y)) for x in P for y in P)
    k=frozenset(p for p,r in KK if mul(p,mul(t,r)) in L)
    require(len(L)==48 and len(k)==24,'double coset size')
    require(all(mul(x,y) in k for x in k for y in k),'K0 subgroup')
    h,l,r=stable(L,k)
    require(len(l)==len(r),'different stabilizer sizes')
    return L,k,h,l,r


def census(k,h):
    from body_census import fixed_edges
    count=sum(fixed_edges(p,identity[:24]+bytes(x[c[i]] for i in range(24,36))+identity[36:])
              for p,c in K if kmap(p,c) in k for x in h)
    total=len(k)*len(h)
    require(count%total==0,'Burnside denominator')
    return count//total


def post_rotation(t,info):
    # F_t takes the right quotient into the left quotient. Since K0 has
    # index two, any k in K preserves it. Post-compose with k carrying
    # the left group back to the right. Test the square of k F_t as a
    # semidirect product, (k(t) k²(t), k²).
    L,k,h,l,r=info
    require({mul(t,x) for x in r}==L=={mul(x,t) for x in l},'coset')
    choices=[]
    for p,q in KK:
        if {mul(p,mul(x,q)) for x in l}!=r:continue
        a=mul(p,mul(t,q))
        require(mul(p,p) in k,'K0 index')
        choices.append((mul(a,mul(p,mul(a,q))) in r,p))
    require(choices,'no return transporter')
    return max(choices,key=lambda v:(v[0],v[1]==ID))


def main():
    q=targets()
    done=combined(q)
    links=partners(q)
    for i in links:validate(q[i])
    sets={i:orbit(q[i]) for i in links}
    require(all(perm(step(c,step(q[i],p)))==mul(k,mul(perm(q[i]),inv(k)))
                for p,c in K for k in [kmap(p,c)] for i in links),'K action')
    require(all(frozenset(map(inv,L))==sets[links[i][0]] for i,L in sets.items()),'inverse orbit')
    ids=sorted(sets.keys()-done.keys())
    print('all',len(links),'open',len(ids),flush=True)
    full={}
    reduced={}
    for i,L in sets.items():
        h,l,r=stable(L)
        require(h==l==r,'different left/right stabilizers')
        full[i]=h
        z,k,h0,l0,r0=half(perm(q[i]))
        require(z<=L and len(z)*2==len(L),'double coset outside target orbit')
        reduced[i]=(z,k,h0,l0,r0)
    for name,rows in [('all',sorted(sets)),('open',ids)]:
        print(name,'full K lifts',sorted(Counter(96//len(full[i]) for i in rows).items()))
        print(name,'K0 (lifts, inverse-closed)',sorted(Counter(
            (48//len(h),frozenset(map(inv,z))==z)
            for i in rows for z,k,h,l,r in [reduced[i]]).items()))
    require(Counter(96//len(x) for x in full.values())=={1:2,2:16,8:284},'full distribution')
    require(Counter(48//len(h) for z,k,h,l,r in reduced.values())=={1:50,4:252},'split distribution')
    print('one lift with post rotation',sum(len(v[4])==48 for v in reduced.values()),
          'open',sum(len(reduced[i][4])==48 for i in ids))
    require(Counter(post_rotation(perm(q[i]),v)[0] for i,v in reduced.items()
                    if len(v[4])==48)=={True:50,False:12},'post-rotation census')
    groups=defaultdict(list)
    doubles=defaultdict(list)
    pairs=defaultdict(list)
    for i in ids:
        if len(full[i])>12:groups[full[i]].append(i)
        j=links[i][0]
        if j>i:
            L=sets[i]|sets[j]
            h,l,r=stable(L)
            if len(L)//len(h)<8:pairs[h].append((i,j))
        z,k,h,l,r=reduced[i]
        if len(r)==48:doubles[k,r].append(i)
    for h,rows in groups.items():print('full K lifts',96//len(h),'shared H',rows)
    for h,rows in pairs.items():print('inverse union lifts',192//len(h),'pairs',rows)
    edges=defaultdict(list)
    bodies=defaultdict(list)
    for (k,h),rows in doubles.items():
        reps={x[24:36] for x in h}
        edges[k,frozenset(reps)].extend(rows)
        bodies[k,frozenset(x[24:] for x in h)].extend(rows)
        post=[post_rotation(perm(q[i]),reduced[i]) for i in rows]
        require(all(b==(links[i][0]==i) for i,(b,p) in zip(rows,post)),'inverse class mismatch')
        reversible=[i for i,(b,p) in zip(rows,post) if b]
        shifted=[i for i,(b,p) in zip(rows,post) if p!=ID]
        stat=[census(k,reduced[i][0]) for i in reversible if i not in shifted]
        print('one K0 lift',rows,'edge images',len(reps),'buckets',census(k,h),
              'reversible',reversible,'post rotation',shifted,'unshifted fixed',stat)
    print('common edge maps',list(edges.values()))
    print('common body maps',list(bodies.values()))


if __name__=='__main__':main()
