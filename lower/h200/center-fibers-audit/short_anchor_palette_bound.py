"""Bound the number of core actions compatible with any legal palette."""
from itertools import combinations
import json
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from global_checker_route import A,B,factor
from global_checker_guard_slice_seeds import S
from model import identity,moves,solved
from collections import Counter


def maximum_stabilizer(faces,sites,passive_sites):
    support=set(range(24,36))|{36+3*f+i for f in faces for i in range(3)}
    core,_=factor([m for f in faces for m in (f,f+8)],set(identity)-support)
    assert all(p[i]==i for p in core for i in passive_sites)
    ix={v:i for i,v in enumerate(sites)}
    perms=[tuple(ix[p[i]] for i in sites) for p in core]
    n=len(sites)
    assert len(set(perms))==len(core)==11520 and n==12
    # Every named slice has four colors occurring three times each.
    # Any source that matches it has the same multiplicities.
    subsets=list(combinations(range(n),3))
    masks={sum(1<<i for i in c):0 for c in subsets}
    for j,p in enumerate(perms):
        bit=1<<j
        for c in subsets:
            if all(p[i] in c for i in c):
                masks[sum(1<<i for i in c)] |= bit
    by_first={i:[] for i in range(n)}
    for c in subsets:
        by_first[c[0]].append(sum(1<<i for i in c))
    best=0; example=[]; visited=0
    def visit(left,stabilizer,blocks):
        nonlocal best,example,visited
        visited+=1
        count=stabilizer.bit_count()
        if count<=best:return
        if not left:
            best=count;example=blocks;return
        first=(left & -left).bit_length()-1
        for block in by_first[first]:
            if left & block == block:
                visit(left^block,stabilizer & masks[block],blocks+[block])
    visit((1<<n)-1,(1<<len(core))-1,[])
    return best,[[i for i in range(n) if b>>i&1] for b in example],visited


def main():
    start=time.monotonic()
    # Side 0 is fixed by the right core for order A,B. Side 1 reverses it.
    assert all({p[i] for i in side}==set(side) for p in moves for side in S)
    assert set(Counter(solved[36:]).values())=={3}
    manifest=json.loads((Path(__file__).resolve().parents[1] /
        'results/global-checker-guard-selected-slices.json').read_text())
    assert all(sorted(Counter(bytes.fromhex(o['representative'])).values())==[3]*4
               for r in manifest['rows'] for o in r['color_orbits'])
    a=maximum_stabilizer(A,S[0],S[1])
    b=maximum_stabilizer(B,S[1],S[0])
    pop=369600*11520*239500800
    rows=[]
    for k in range(6):
        # For each target palette, middle and trit pair, at most M left
        # core actions match. All 11520 right cores and 81 trits on each
        # side are allowed. Ignore cost restrictions for a safe upper bound.
        # In either order exactly one core acts on the selected side.
        # Fixing the other core, both trits and the middle leaves at most
        # M choices for the active core, by the orbit stabilizer bound.
        n=12*sum(16**j for j in range(k+1))*65*81**2*11520*2*max(a[0],b[0])
        rows.append(dict(max_prefix=k,upper_per_named_slice=str(n),ratio=n/pop))
    print(json.dumps(dict(max_stabilizers=[a[0],b[0]],abstract_partitions=[a[1],b[1]],
                          visited=[a[2],b[2]],full_slice=str(pop),bounds=rows,
                          seconds=round(time.monotonic()-start,3),
                          scope='Conditional on the native group factorization and at most '
                          'three occurrences of each center color. Counts all compatible '
                          'tuples, ignoring cost and full state collisions.'),indent=2))


if __name__=='__main__':main()
