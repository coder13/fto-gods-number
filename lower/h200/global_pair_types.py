"""Minimum number of whole palette templates needed to meet every inverse pair.

This is a scheduling theorem for labelled even permutations. A scan must
retain all solutions, including duplicates with different inverse endpoints.
"""
import argparse
from collections import Counter, defaultdict
from functools import cache
from itertools import permutations, product
import json
from pathlib import Path

from body_census import A,B
from global_pair_edges import HERE, records
from model import group_actions, moves, parity, require, solved
from palette_census import partitions
from six_inverse_count import actions, inverse, MATS

SIDES=tuple(tuple(sorted(s)) for s in (A,B))
FOUR=tuple(range(4))
PERMS=tuple(permutations(FOUR))
ACTIONS=group_actions()
PAIRS=tuple(product(range(12),repeat=2))


@cache
def shape(rows):
    return min(tuple(sorted(tuple(r[i] for i in p) for r in rows)) for p in PERMS)


def matrix(raw):
    return tuple(tuple(raw[4*i:4*i+4]) for i in FOUR)


SIMPLE=tuple(sorted(tuple(int(i!=j) for j in FOUR) for i in FOUR))
TYPES=sorted({shape(tuple(sorted(matrix(m)))) for m in MATS}-{SIMPLE})


def kind(part):
    # Columns are unnamed triples, rows are fixed home triples.
    cols=tuple(tuple(sum(x//3==i for x in t) for i in FOUR) for t in part)
    key=shape(tuple(sorted(cols)))
    return 11 if key==SIMPLE else TYPES.index(key)


def code(p):
    swaps=int(p[36] in B)
    for k,s in enumerate(SIDES):
        require(set(p[i] for i in s)==set(SIDES[k^swaps]),'side action')
    return swaps


CODES=tuple(code(p) for p,c in ACTIONS)


def change(t,op):
    return t[::-1] if op else t


def audit():
    require(len(MATS)==2008 and len(TYPES)==11,'matrix census')
    for raw in MATS:
        m=matrix(raw)
        require(shape(tuple(sorted(m)))==shape(tuple(sorted(zip(*m)))),'non-self-dual matrix')
    cells=[(i,j) for i in FOUR for j in FOUR if i!=j]
    # A simultaneous permutation of the row and missing-column names can
    # realize either parity, even with no repeated cell.
    require(Counter(parity([cells.index((p[j],p[i])) for i,j in cells]) for p in PERMS)
            =={0:12,1:12},'simple type parity')
    for s in SIDES:
        require([solved[i] for i in s]==sorted(solved[i] for i in s) and
                sorted(Counter(solved[i] for i in s).values())==[3]*4,'home triples')
        for m in moves:
            require(set(m[i] for i in s)==set(s) and not parity([m[i] for i in s]),
                    'centre moves')
    sym=actions()
    for (a,b),(p,c,*_) in sym.items():
        require(code(p)==code(sym[inverse(b),inverse(a)][0]),'inverse transporter')
    return Counter(kind(part) for part in partitions(tuple(range(12))))


@cache
def fixed(perm):
    # A partition fixed by the pullback is fixed by the direct map too.
    counts=Counter()
    for part in partitions(tuple(range(12))):
        if all(tuple(sorted(perm[x] for x in t)) in part for t in part):
            counts[kind(part)]+=1
    return counts


@cache
def fixed_pairs(p):
    op=code(p)
    # Under a palette exchange, choose the pattern on side 0. The other
    # pattern is forced, and two applications must fix the first one.
    if op&1:
        s=SIDES[0]
        counts=fixed(tuple(s.index(p[p[x]]) for x in s))
        return {(k,k):v for k,v in counts.items()}
    a,b=[fixed(tuple(s.index(p[x]) for x in s)) for s in SIDES]
    return {(i,j):m*n for i,m in a.items() for j,n in b.items()}


@cache
def signature_orbits(ops):
    return {t:min(change(t,g) for g in ops) for t in PAIRS}


@cache
def mass(H):
    ops=tuple(sorted(set(CODES[g] for g in H)))
    label=signature_orbits(ops)
    sums=Counter()
    for g in H:
        for t,n in fixed_pairs(ACTIONS[g][0]).items():
            require(change(t,CODES[g])==t,'fixed point changes signature')
            sums[label[t]]+=n
    require(all(n%len(H)==0 for n in sums.values()) and set(sums)==set(label.values()),
            'invalid signature orbit mass')
    return label,{k:v//len(H) for k,v in sums.items()}


@cache
def schedule(H,J,op,self_edge):
    left,m=mass(H)
    right,n=mass(J)
    target={t:right[change(t,op)] for t in m}
    require(all(target[left[t]]==right[change(t,op)] for t in PAIRS) and
            sorted(target.values())==sorted(n),'bad signature transport')
    if self_edge:
        require(H==J and all(target[target[t]]==t for t in m),'self-edge involution')
    # Input edges are in sorted order. A tie on distinct edges keeps the
    # smaller edge. A tie on a self-edge keeps the smaller signature.
    keep=set()
    for t,u in target.items():
        if m[t]<n[u] or (m[t]==n[u] and (not self_edge or t<=u)):keep.add(t)
    if self_edge:
        require(all((t in keep)+(target[t] in keep)==1+(t==target[t]) for t in m),
                'wrong self-edge cover')
    chosen=sum(m[t] if t in keep else (0 if self_edge else n[u]) for t,u in target.items())
    return min(sum(m.values()),sum(n.values())),chosen,keep


def load(path):
    if path is None:
        yield from records()
    else:
        for line in path.read_text().splitlines():
            e,t,by,*h=line.split()
            yield bytes.fromhex(e),bytes.fromhex(t),tuple(map(int,h)),int(by)


def census(path=None):
    sizes=audit()
    require(sum(sizes.values())==15400 and sizes[11]==1296,'type count')
    data={e:(t,h,CODES[g]) for e,t,h,g in load(path)}
    require(len(data)==416888,'edge count')
    sums=Counter()
    stats=defaultdict(Counter)
    checked=set()
    for e,(t,h,op) in data.items():
        back,j,other=data[t]
        require(e==back and len(h)==len(j),'inverse edge')
        sums['all']+=sum(mass(h)[1].values())
        if t<e:continue
        old,new,keep=schedule(h,j,op,e==t)
        if (h,op,other) not in checked:
            left,m=mass(h)
            require(all(left[change(change(x,op),other)]==x for x in m),'return transport')
            checked.add((h,op,other))
        require(new<=old,'worse than unsplit')
        cat='distinct' if e!=t else ['identity','swap'][op]
        stats[cat].update(pairs=1,old=old,new=new,saved=old-new,improved=int(new<old))
        sums.update(old=old,new=new,saved=old-new,improved=int(new<old))
    prior=json.loads((HERE/'results/global-edge-pairs.json').read_text())
    require(sums['all']==prior['all_palette_batches'] and sums['old']==prior['scan_palette_batches'],
            'reproduce previous counts')
    return dict(types=[sizes[i] for i in range(12)],totals=dict(sums),groups=dict(stats))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--edges',type=Path,help='optional saved output from global_pair_edges.py')
    print(json.dumps(census(p.parse_args().edges),indent=2,sort_keys=True))
