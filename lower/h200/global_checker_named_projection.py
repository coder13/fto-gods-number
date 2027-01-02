"""Named-color quotient for costed interleaved slice capacity.

Unlike the unlabelled projection, this distinguishes the two named slices
that can have the same partition shape. It counts tuples, not full states.
"""
from collections import Counter
from functools import reduce
from itertools import permutations, product
import json
from time import monotonic

from global_checker_guard_slice_seeds import ROOT, S
from global_checker_interleaved_fiber import act, hist, inv, mul, proj
from global_checker_interleaved_projection import advance, partitions, norm, quotient as unlabelled_quotient
from global_checker_route import A, B, End
from model import frames, group_actions, moves, play, solved, step


def quotient(side):
    sites = S[side]
    colors = sorted({solved[i] for i in sites})
    assert all({f[i] for i in sites}==set(colors) for f in frames)
    gs = []
    for p,c in group_actions():
        if {p[i] for i in sites}!=set(sites):
            continue
        assert {c[i] for i in colors}==set(colors)
        gs.append((proj(p,sites),c+bytes(range(60,256))))
    assert len(gs)==288
    index, reps, sizes = {}, [], []
    for part in partitions():
        for cs in permutations(colors):
            x = bytes(cs[i] for i in part)
            if x in index:
                continue
            orbit = {act(x,p).translate(c) for p,c in gs}
            assert not orbit & index.keys()
            j = len(reps)
            reps.append(x)
            sizes.append(len(orbit))
            index.update((y,j) for y in orbit)
    assert len(index)==369600
    return reps,index,sizes


def main():
    start_time = monotonic()
    reps,index,sizes = quotient(0)
    other,other_index,other_sizes = quotient(1)
    for p,c in group_actions():
        pi = inv(p)
        conjugated = [moves.index(step(pi,step(m,p))) for m in moves]
        assert {conjugated[m]%8 for m in A} in (set(A),set(B))
        assert {step(c,step(f,p)) for f in frames}==set(frames)
    swaps = [(p,c) for p,c in group_actions() if {p[i] for i in S[1]}==set(S[0])]
    paired = {}
    for i,x in enumerate(reps):
        labels = dict(zip(S[0],x))
        js = {other_index[bytes(c[labels[p[z]]] for z in S[1])] for p,c in swaps}
        assert len(js)==1
        paired[i] = js.pop()
        assert sizes[i]==other_sizes[paired[i]]
    plan = json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    palettes = [bytes.fromhex(o['representative']) for row in plan['rows']
                for o in row['color_orbits']]
    assert all(set(x)=={solved[z] for z in S[0]} for x in palettes)
    ids = [index[x] for x in palettes]
    chosen = set(ids)
    _,unlabelled_index,_,unlabelled_selected,_ = unlabelled_quotient(0)
    all_selected = {i for i,x in enumerate(reps)
                    if unlabelled_index[norm(x)] in unlabelled_selected}
    assert chosen <= all_selected
    assert sum(sizes[i] for i in all_selected)==6912
    tables = []
    for end in (End(A),End(B)):
        prices = hist(end,S[0])
        table = []
        for x in reps:
            row = Counter()
            for p,h in prices.items():
                j = index[act(x,p)]
                for d,n in enumerate(h):
                    if n:
                        row[j,d] += n
            assert sum(row.values())==933120
            table.append(row)
        tables.append(table)
    seams = []
    for first,second in ((A,B),(B,A)):
        prices = {bytes(range(12)):[1,0,0]}
        for b in (m for f in second for m in (f,f+8)):
            for a in (m for f in first for m in (f,f+8)):
                p = proj(play(bytes(range(60)),[b,a]),S[0])
                prices.setdefault(p,[0,0,0])[2] += 1
        table = []
        for x in reps:
            row = Counter()
            for p,h in prices.items():
                j = index[act(x,p)]
                for d,n in enumerate(h):
                    if n:
                        row[j,d] += n
            assert sum(row.values())==65
            table.append(row)
        seams.append(table)
    turns = [proj(m,S[0]) for m in moves]
    counts = {(k,d,r):Counter() for k in range(3) for d in (21,23) for r in range(1,7)}
    for k in range(3):
        initial = Counter()
        for f in frames:
            x = bytes(f[i] for i in S[0])
            for word in product(turns,repeat=k):
                p = reduce(mul,word,bytes(range(12)))
                initial[index[act(x,p)]] += 1
        for order in (0,1):
            v = [Counter() for _ in reps]
            for i,n in initial.items():
                v[i][k] = n
            for r in range(1,7):
                side = (order+r-1)%2
                v = advance(v,tables[side],23)
                for d in (21,23):
                    for i in all_selected:
                        counts[k,d,r][i] += sum(n for c,n in v[i].items() if c<=d)
                v = advance(v,seams[side],23)

    previous = json.loads((ROOT/'results/global-checker-interleaved-projection.json').read_text())
    for (k,d,r),histogram in counts.items():
        expected = previous['results_by_exact_prefix_length'][str(k)][str(d)][r-1]
        assert sum(histogram.values())==int(expected['tuples_ending_side0'])

    # The two sides of a named orbit have equal counts after swapping
    # orders and summing all frames and prefixes. A single original slice
    # saturates to these two orbits, so divide by its orbit size to transfer
    # the hole bound back to that slice.
    pop = 369600*11520*239500800
    out = []
    for rid,i in enumerate(ids):
        n = sizes[i]
        assert n==288 and other_sizes[paired[i]]==288
        mass = (2*n*369600-n*n)*11520*239500800
        bounds = []
        for d in (21,23):
            for r in range(2,7):
                for k in range(3):
                    upper = 2*sum(counts[j,d,r][i] for j in range(k+1))
                    missing = max(0,mass-upper)
                    original = (missing+575)//576
                    bounds.append(dict(budget=d,runs=r,max_prefix=k,
                        saturated_tuple_upper=str(upper),
                        original_holes_lower=str(original),
                        original_holes_fraction_lower=original/pop))
        out.append(dict(slice=rid,side_orbit_size=n,bounds=bounds))
    return dict(scope='Native costed tuple upper bounds for each named slice. '
        'The side-swapping symmetry pairs named side orbits. Full-state '
        'collisions and side intersections are retained in the upper bound.',
        quotient_sizes=[len(reps),len(other)],slice_population=str(pop),
        results=out,seconds=round(monotonic()-start_time,3))


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
