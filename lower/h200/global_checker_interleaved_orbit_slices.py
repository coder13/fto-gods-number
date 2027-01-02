"""Per-orbit fixed-slice veto using the side-preserving projection DP.

Only side zero is scanned: a side-swapping symmetry pairs its selected
orbits with side one, preserving the total costed tuple counts.
"""
from collections import Counter, defaultdict
from functools import reduce
from itertools import product
import json

from global_checker_guard_slice_seeds import ROOT, S
from global_checker_interleaved_fiber import hist, inv, mul, proj
from global_checker_interleaved_projection import advance, norm, quotient, transitions
from global_checker_route import A, B, End
from model import frames, group_actions, moves, play, solved, step


def validate_symmetries():
    for p,c in group_actions():
        pi = inv(p)
        conjugated = [moves.index(step(pi,step(m,p))) for m in moves]
        assert {conjugated[m]%8 for m in A} in (set(A),set(B))
        assert {step(c,step(f,p)) for f in frames}==set(frames)


def main():
    validate_symmetries()
    ends = [End(A),End(B)]
    reps,index,initial,chosen,_ = quotient(0)
    _,other_index,_,other_chosen,_ = quotient(1)
    group = group_actions()
    swaps = [(p,c) for p,c in group if {p[i] for i in S[1]}==set(S[0])]
    assert len(swaps)==288
    paired = {}
    for i in chosen:
        x = dict(zip(S[0],reps[i]))
        js = {other_index[norm(bytes(x[p[z]] for z in S[1]))] for p,_ in swaps}
        assert len(js)==1
        paired[i] = js.pop()
    assert set(paired.values())==other_chosen
    plan = json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    originals = defaultdict(list)
    palettes = [bytes.fromhex(o['representative']) for row in plan['rows']
                for o in row['color_orbits']]
    for rid,x in enumerate(palettes):
        originals[index[norm(x)]].append(rid)
    assert set(originals)==chosen and all(len(v)==2 for v in originals.values())
    for i,ids in originals.items():
        images = [set(),set()]
        for rid in ids:
            x = dict(zip(S[0],palettes[rid]))
            for p,c in group:
                side = next(s for s in range(2) if {p[z] for z in S[s]}==set(S[0]))
                images[side].add(bytes(c[x[p[z]]] for z in S[side]))
        assert all(len(v)==576 for v in images)
        assert len({frozenset(x) for x in images[0]})==1
        assert len({frozenset(x) for x in images[1]})==1
        assert not set(next(iter(images[0]))) & set(next(iter(images[1])))
        assert {index[norm(x)] for x in images[0]}=={i}
        assert {other_index[norm(x)] for x in images[1]}=={paired[i]}

    tables = [transitions(reps,index,hist(e,S[0])) for e in ends]
    seams = []
    for first,second in ((A,B),(B,A)):
        prices = {bytes(range(12)):[1,0,0]}
        for b in (m for f in second for m in (f,f+8)):
            for a in (m for f in first for m in (f,f+8)):
                p = proj(play(bytes(range(60)),[b,a]),S[0])
                prices.setdefault(p,[0,0,0])[2] += 1
        seams.append(transitions(reps,index,prices))
    start = norm(bytes(solved[i] for i in S[0]))
    turns = [proj(m,S[0]) for m in moves]
    rows = {i:{} for i in chosen}
    totals = Counter()
    for k in range(3):
        initial_counts = Counter()
        for word in product(turns,repeat=k):
            p = reduce(mul,word,bytes(range(12)))
            from global_checker_interleaved_fiber import act
            initial_counts[index[norm(act(start,p))]] += len(frames)
        for order in (0,1):
            v = [Counter() for _ in reps]
            for i,n in initial_counts.items():
                v[i][k] = n
            for r in range(1,7):
                which = (order+r-1)%2
                v = advance(v,tables[which],23)
                for d in (21,23):
                    for i in chosen:
                        n = sum(m for c,m in v[i].items() if c<=d)
                        rows[i][k,d,r] = rows[i].get((k,d,r),0)+n
                        totals[k,d,r] += n
                v = advance(v,seams[which],23)
    # Compare the sum of the individual orbit counts with the prior DP.
    previous = json.loads((ROOT/'results/global-checker-interleaved-projection.json').read_text())
    for k in range(3):
        for d in (21,23):
            for r in range(1,7):
                expected = previous['results_by_exact_prefix_length'][str(k)][str(d)][r-1]
                assert totals[k,d,r]==int(expected['tuples_ending_side0'])

    mass = (2*576*369600-576**2)*11520*239500800
    original_mass = 2*369600*11520*239500800
    out = []
    for i in sorted(chosen):
        bounds = []
        for d in (21,23):
            for r in range(2,7):
                for k in range(3):
                    upper = 2*sum(rows[i][j,d,r] for j in range(k+1))
                    holes = max(0,mass-upper)
                    original_holes = (holes+575)//576
                    bounds.append(dict(budget=d,runs=r,max_prefix=k,
                        saturated_tuple_upper=str(upper),
                        original_pair_holes_lower=str(original_holes),
                        original_pair_holes_fraction_lower=original_holes/original_mass))
        out.append(dict(original_slice_ids=originals[i],bounds=bounds))
    return dict(scope='Per pair of original named slices. Saturation under 576 '
        'paired actions gives 576 named palettes on each side. Each row bounds '
        'a union of the two original slices, not each slice separately. '
        'Different rows can overlap after saturation; do not sum their bounds.',
        saturated_pair_population=str(mass),original_pair_population=str(original_mass),
        results=out)


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
