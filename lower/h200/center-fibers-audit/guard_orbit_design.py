"""Enumerate symmetric monochrome guards and their centre-only lifting radius."""
from collections import deque
from itertools import combinations
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from model import group_actions, moves

B={3,4,6,7}
SIDES=[frozenset(i for f in fs for i in range(36+3*f,39+3*f))
       for fs in (B,set(range(8))-B)]


def image(p,t): return tuple(sorted(p[i] for i in t))


def partitions(s):
    if not s:
        yield ()
        return
    a=min(s)
    for b,c in combinations(sorted(s-{a}),2):
        t=(a,b,c)
        for rest in partitions(s-set(t)):
            yield (t,)+rest


def main():
    triples={t for s in SIDES for t in combinations(sorted(s),3)}
    actions=[p for p,c in group_actions()]
    assert any({p[i] for i in SIDES[0]}==SIDES[1] for p in actions)
    orbits=[]
    left=set(triples)
    while left:
        t=min(left)
        orbit={image(p,t) for p in actions}
        assert orbit<=left
        orbits.append(orbit)
        left-=orbit
    base=next(i for i,o in enumerate(orbits) if (41,43,51) in o)
    assert len(orbits[base])==24
    parts=[list(partitions(s)) for s in SIDES]
    assert list(map(len,parts))==[15400,15400]
    contains={t:0 for t in triples}
    for j,part in enumerate(parts[0]):
        for t in part:contains[t]|=1<<j
    masks=[]
    for orbit in orbits:
        dist={t:0 for t in orbit}
        queue=deque(orbit)
        while queue:
            t=queue.popleft()
            for p in moves:
                q=image(p,t)
                if q not in dist:
                    dist[q]=dist[t]+1
                    queue.append(q)
        assert set(dist)==triples
        row=[]
        for d in range(4):
            mask=0
            for t in combinations(sorted(SIDES[0]),3):
                if dist[t]<=d:mask|=contains[t]
            row.append(mask)
        masks.append(row)
    # The group swaps the two sides, so each orbit-union gives equal
    # partition counts on both sides. Colour labels multiply by 24.
    choices=[i for i in range(len(orbits)) if i!=base]
    unions=[None]*(1<<len(choices))
    unions[0]=masks[base]
    best={}
    for subset in range(len(unions)):
        if subset:
            bit=subset & -subset
            j=choices[bit.bit_length()-1]
            unions[subset]=[a|b for a,b in zip(unions[subset^bit],masks[j])]
        counts=[m.bit_count() for m in unions[subset]]
        assert counts[-1]==15400
        radius=next(d for d,n in enumerate(counts) if n==15400)
        ids=sorted([base]+[choices[j] for j in range(len(choices)) if subset>>j&1])
        key=(counts[0],sum(len(orbits[i]) for i in ids),len(ids),ids)
        for limit in (0,1,2,3):
            if radius<=limit and (limit not in best or key<best[limit][0]):
                best[limit]=(key,counts,ids)
    n=369600
    def describe(ids,counts):
        named=[24*c for c in counts]
        pair=[n*n-(n-c)**2 for c in named]
        return dict(orbit_ids=ids,triples=sum(len(orbits[i]) for i in ids),
                    side_partition_counts=counts,palette_pairs_within=pair,
                    guard_fraction=pair[0]/(n*n))
    # A nonsymmetric addition can be cheaper if the proof can handle
    # a guard that is not closed under the full paired group.
    base_masks=masks[base]
    missing=[part for j,part in enumerate(parts[0]) if not (base_masks[2]>>j)&1]
    assert len(missing)==1
    near=set(missing[0])
    for _ in range(2):
        near |= {image(p,t) for t in tuple(near) for p in moves}
    candidates=[]
    a0=base_masks[0].bit_count()
    for t in combinations(sorted(SIDES[0]),3):
        if t not in near:continue
        b0=(base_masks[0]|contains[t]).bit_count()
        mass=n*n-(n-24*a0)*(n-24*b0)
        candidates.append((mass,t,b0))
    mass,t,b0=min(candidates)
    per_orbit={}
    for m,t1,b1 in candidates:
        i=next(i for i,o in enumerate(orbits) if t1 in o)
        if i not in per_orbit or (m,t1)<per_orbit[i][:2]:
            per_orbit[i]=(m,t1,b1)
    asymmetric=dict(extra_triple=list(t),candidate_triples=len(candidates),
        original_side_guard_partitions=a0,extended_side_guard_partitions=b0,
        guard_palette_pairs=mass,guard_fraction=mass/(n*n),
        scope='One extra triple on one side. Not invariant under the full symmetry group.',
        best_by_orbit=[dict(orbit=i,extra_triple=list(t1),guard_palette_pairs=m,
            guard_fraction=m/(n*n)) for i,(m,t1,b1) in sorted(per_orbit.items())])
    result=dict(scope='All unions of paired-symmetry orbits of monochromatic '
                'center triples containing the original guard. Center projection only.',
                orbit_representatives=[list(min(o)) for o in orbits],
                orbit_sizes=[len(o) for o in orbits],base_orbit=base,
                base=describe([base],[m.bit_count() for m in masks[base]]),
                asymmetric_single_addition=asymmetric,
                optimal_by_max_radius={str(d):describe(ids,counts)
                    for d,(_,counts,ids) in best.items()},
                caveat='Minimizes guard size among symmetric orbit unions. '
                'No solution bound for the enlarged guard is established.')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
