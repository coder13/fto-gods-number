"""Costed tuple upper bounds on the selected union via centre partitions.

The 288 side-preserving symmetries quotient the 15,400 unlabelled
partitions. They preserve each checkerboard and its internal costs.
The final predicate is invariant under arbitrary renaming of the four
colours on a side. Counts are route tuples, never distinct full states.
"""
from collections import Counter
from itertools import product
from functools import reduce
from time import monotonic
import json

from global_checker_guard_slice_seeds import ROOT, S
from global_checker_interleaved_fiber import act, hist, inv, mul, proj
from global_checker_interleaved_capacity import convolution
from global_checker_cells import HIST
from global_checker_route import A, B, End
from model import moves, solved, frames, group_actions, play, step


def norm(x):
    labels = {}
    return bytes(labels.setdefault(c,len(labels)) for c in x)


def partitions():
    def rec(s, blocks):
        if not s:
            x = bytearray(12)
            for n,block in enumerate(blocks):
                for j in block:
                    x[j] = n
            yield bytes(x)
            return
        a = s[0]
        for i in range(1,len(s)):
            for j in range(i+1,len(s)):
                block = (a,s[i],s[j])
                yield from rec(tuple(t for t in s if t not in block),blocks+[block])
    yield from rec(tuple(range(12)),[])


def quotient(side):
    group = group_actions()
    gs = [(proj(p,S[side]),p,c) for p,c in group
          if {p[i] for i in S[side]}==set(S[side])]
    assert len(gs)==288
    for _,p,_ in gs:
        pi = inv(p)
        conjugated = [moves.index(step(pi,step(m,p))) for m in moves]
        assert {conjugated[m]%8 for m in A}==set(A)
        assert {conjugated[m]%8 for m in B}==set(B)
    perms = [p for p,_,_ in gs]
    allparts = set(partitions())
    assert len(allparts)==15400
    index, reps = {}, []
    for x in sorted(allparts):
        if x in index:
            continue
        orbit = {norm(act(x,p)) for p in perms}
        assert orbit<=allparts and not orbit & index.keys()
        k = len(reps)
        reps.append(x)
        index.update((y,k) for y in orbit)
    assert index.keys()==allparts
    initial = norm(bytes(solved[i] for i in S[side]))
    assert all(norm(bytes(f[i] for i in S[side]))==initial for f in frames)
    assert all(norm(act(initial,p))==initial for p in perms)
    plan = json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    selected, named = set(), set()
    for row in plan['rows']:
        src = row['side']
        for orbit in row['color_orbits']:
            labels = dict(zip(S[src],bytes.fromhex(orbit['representative'])))
            for p,c in group:
                if {p[i] for i in S[side]}==set(S[src]):
                    x = bytes(c[labels[p[i]]] for i in S[side])
                    named.add(x)
                    selected.add(norm(x))
    assert len(named)==24*len(selected), 'selected set is not colour-name complete'
    chosen = {index[x] for x in selected}
    assert set().union(*({x for x,k in index.items() if k==j} for j in chosen))==selected
    return reps,index,index[initial],chosen,len(selected)


def transitions(reps,index,prices):
    out = []
    for x in reps:
        row = Counter()
        for p,h in prices.items():
            dest = index[norm(act(x,p))]
            for d,n in enumerate(h):
                if n:
                    row[dest,d] += n
        out.append(row)
    return out


def advance(v, table, limit):
    out = [Counter() for _ in table]
    for i,costs in enumerate(v):
        for (j,d),n in table[i].items():
            for c,m in costs.items():
                if c+d<=limit:
                    out[j][c+d] += m*n
    return out


def side_counts(side, ends, limit):
    reps,index,initial,chosen,nparts = quotient(side)
    prices_h = [hist(end,S[side]) for end in ends]
    tables = [transitions(reps,index,h) for h in prices_h]
    assert all(sum(row.values())==933120 for table in tables for row in table)
    seams, prices_s = [], []
    for first,second in ((A,B),(B,A)):
        prices = {bytes(range(12)):[1,0,0]}
        for b in (m for f in second for m in (f,f+8)):
            for a in (m for f in first for m in (f,f+8)):
                p = proj(play(bytes(range(60)),[b,a]),S[side])
                prices.setdefault(p,[0,0,0])[2] += 1
        prices_s.append(prices)
        seams.append(transitions(reps,index,prices))
    assert all(sum(row.values())==65 for table in seams for row in table)
    counts = {k:{d:[] for d in (3,21,23)} for k in range(3)}
    # Check quotient DP against direct physical palette transitions at depth 3.
    # The unquotiented check does not use the orbit representatives.
    def small(h):
        return [(p,d,n) for p,costs in h.items() for d,n in enumerate(costs)
                if n and d<=3]
    small_h = list(map(small,prices_h))
    small_s = list(map(small,prices_s))
    initial_x = norm(bytes(solved[i] for i in S[side]))
    def direct(start,r):
        out = Counter()
        def walk(x,c,n,phase):
            if phase==2*r-1:
                out[index[norm(x)],c] += n*len(frames)
                return
            k = (start+phase//2)%2
            choices = small_h[k] if phase%2==0 else small_s[k]
            for p,d,m in choices:
                if c+d<=3:
                    walk(act(x,p),c+d,n*m,phase+1)
        walk(initial_x,0,1,0)
        return out
    projected_moves = [proj(m,S[side]) for m in moves]
    prefixes = []
    for k in range(3):
        prefixes.append(Counter(index[norm(act(initial_x,word))]
                                for word in (reduce(mul,ms,bytes(range(12)))
                                    for ms in product(projected_moves,repeat=k))))
        assert sum(prefixes[-1].values())==16**k
    for k in range(3):
      for start in (0,1):
        v = [Counter() for _ in reps]
        mass = [0]*(k+1)
        for i,n in prefixes[k].items():
            v[i][k] = len(frames)*n
        mass[k] = len(frames)*16**k
        for r in range(1,7):
            which = (start+r-1)%2
            v = advance(v,tables[which],limit)
            mass = convolution(mass,HIST,limit)
            observed = Counter()
            for cs in v:
                observed.update(cs)
            assert all(observed[c]==n for c,n in enumerate(mass)), 'tuple mass lost'
            for d in counts[k]:
                n = sum(sum(v[i].values()) if d==limit else
                        sum(m for c,m in v[i].items() if c<=d) for i in chosen)
                counts[k][d].append((start,r,n))
            if k==0 and r<=2:
                shallow = Counter({(i,c):n for i,cs in enumerate(v)
                                   for c,n in cs.items() if c<=3})
                assert shallow==direct(start,r), 'shallow quotient mismatch'
            v = advance(v,seams[which],limit)
            mass = convolution(mass,[1,0,64],limit)
    return dict(orbits=len(reps),selected_partitions=nparts,counts=counts)


def main():
    start = monotonic()
    ends = [End(A),End(B)]
    sides = [side_counts(s,ends,23) for s in range(2)]
    plan = json.loads((ROOT/'results/global-checker-interleaved-capacity.json').read_text())
    selected = int(plan['selected_saturated_population'])
    out = {}
    original = 24*369600*11520*239500800
    for k in range(3):
      out[str(k)] = {}
      for d in (21,23):
        rows = []
        for r in range(1,7):
            n = [sum(v for _,rr,v in s['counts'][k][d] if rr==r) for s in sides]
            upper = sum(n)
            missing = max(0,selected-upper)
            original_missing = (missing+575)//576
            rows.append(dict(runs=r,tuples_ending_side0=str(n[0]),
                tuples_ending_side1=str(n[1]),selected_union_upper=str(upper),
                selected_missing_lower=str(missing),missing_fraction_lower=missing/selected,
                original_missing_lower=str(original_missing),
                original_missing_fraction_lower=original_missing/original))
        out[str(k)][str(d)] = rows
    return dict(scope='Exact costed tuple counts on unlabelled centre partitions, '
        'then union upper bound for selected full states. Duplicates are retained. '
        'Conditional on native group factors and legal-product census.',
        quotient_orbits=[s['orbits'] for s in sides],
        selected_partitions=[s['selected_partitions'] for s in sides],
        selected_population=str(selected),original_population=str(original),
        results_by_exact_prefix_length=out,
        results_by_max_prefix_length=cumulative(out,selected,original),
        seconds=round(monotonic()-start,3))


def cumulative(exact, selected, original):
    out = {}
    for k in range(3):
        out[str(k)] = {}
        for d in (21,23):
            rows = []
            for r in range(6):
                upper = sum(int(exact[str(j)][str(d)][r]['selected_union_upper'])
                            for j in range(k+1))
                missing = max(0,selected-upper)
                orig = (missing+575)//576
                rows.append(dict(runs=r+1,selected_union_upper=str(upper),
                    selected_missing_lower=str(missing),missing_fraction_lower=missing/selected,
                    original_missing_lower=str(orig),original_missing_fraction_lower=orig/original))
            out[str(k)][str(d)] = rows
    return out


if __name__ == '__main__':
    print(json.dumps(main(),indent=2))
