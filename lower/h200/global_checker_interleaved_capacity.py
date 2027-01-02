"""Upper bound for arbitrary short prefixes and two mixed checkerboard ends.

For a prefix p, the family is p H_A u H_B or p H_B u H_A, |u| <= 2.
The histogram counts labelled H actions at their minimum internal cost.
This counts tuples, not distinct full states. It is therefore an upper
bound even when colors, frames, or different decompositions collide.
"""
import json
from global_checker_cells import HIST
from global_checker_guard_slice_seeds import ROOT, S
from model import allow, moves, rotations, step, group_actions, frames
from global_checker_route import A, B

POP = 11520 * 239500800 * 369600**2


def normal_counts(n):
    v = [1]*16
    out = [1,16]
    for d in range(2,n+1):
        v = [sum(v[i] for i in range(16) if allow[16*i+j]) for j in range(16)]
        out.append(sum(v))
    return out[:n+1]


def convolution(a,b,limit):
    c = [0]*(limit+1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):
            if i+j <= limit:
                c[i+j] += x*y
    return c


def alternating_runs(budget):
    # Each seam has zero turns or a genuine two-turn BA/AB interruption.
    # A single move, and the other two-turn patterns, absorb into H.
    p = [1]
    out = []
    for runs in range(1,9):
        p = convolution(p,HIST,budget)
        if runs > 1:
            # Add a seam before the most recently multiplied factor.
            p = convolution(p,[1,0,64],budget)
        upper = 24*sum(p)
        out.append(dict(runs=runs,tuple_upper=str(upper),
                        fraction_upper=min(1,upper/POP)))
    return out


def saturated_selected():
    plan = json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    group = group_actions()
    selected = [set(),set()]
    original = set()
    for row in plan['rows']:
        s = row['side']
        for orbit in row['color_orbits']:
            labels = dict(zip(S[s],bytes.fromhex(orbit['representative'])))
            original.add((s,bytes(labels[i] for i in S[s])))
            for p,c in group:
                t = next(t for t in range(2) if {p[i] for i in S[t]}==set(S[s]))
                selected[t].add(bytes(c[labels[p[i]]] for i in S[t]))
    for p,c in group:
        pi = bytes(p.index(i) for i in range(60))
        conjugated = [moves.index(step(pi,step(m,p))) for m in moves]
        assert {conjugated[m]%8 for m in A} in (set(A),set(B))
        assert {step(c,step(f,p)) for f in frames} == set(frames)
    a,b = map(len,selected)
    pairs = (a+b)*369600-a*b
    assert len(original)==24 and {s for s,_ in original}=={0}
    return [a,b],pairs,pairs*11520*239500800,len(original),len(group)


def slice_capacity(budget,normal,saturated,originals,group_size):
    # A prefix is normalized independently. A list of at most r alternating
    # factors can be padded with identities to exactly r.
    out = []
    p = [1]
    for r in range(1,9):
        p = convolution(p,HIST,budget)
        if r>1:
            p = convolution(p,[1,0,64],budget)
        cumulative, subtotal, first = [], 0, None
        for k in range(budget+1):
            subtotal += normal[k]*sum(p[:budget-k+1])
            upper = 24*subtotal
            if first is None and upper>=saturated:
                first = k
            cumulative.append(str(upper))
        bare = int(cumulative[0])
        missing = max(0,saturated-bare)
        original_missing = (missing+group_size-1)//group_size
        out.append(dict(runs=r,without_prefix_upper=str(bare),
            saturated_selected_missing_lower=str(max(0,saturated-bare)),
            original_selected_missing_lower=str(original_missing),
            original_selected_missing_fraction_lower=original_missing/
                (originals*369600*11520*239500800),
            first_inconclusive_prefix=first,
            prefix_upper=cumulative))
    return out


def report():
    # Check the local reductions underlying the independent prefix grammar.
    for i,p in enumerate(moves):
        assert step(p,moves[i^8]) == bytes(range(60))
        for j,q in enumerate(moves):
            assert bool(allow[16*i+j]) == (i%8 != j%8 and
                (i%8 < j%8 or step(p,q) != step(q,p)))
    for r in rotations:
        ri = bytes(r.index(i) for i in range(60))
        conjugated = [moves.index(step(ri,step(m,r))) for m in moves]
        assert {conjugated[m]%8 for m in A} in (set(A),set(B))
    assert sum(HIST)==933120
    normal = normal_counts(23)
    pairs = [sum(a*b for i,a in enumerate(HIST) for j,b in enumerate(HIST)
                 if i+j<=d) for d in range(24)]
    c = lambda d: pairs[d] if d>=0 else 0
    results = {}
    for budget in (21,23):
        rows, total = [], 0
        for k in range(budget+1):
            # Empty middle and BA (or AB) are the only necessary forms.
            # A/B single turns and AA, AB, BB absorb into adjacent H.
            total += 24*normal[k]*(c(budget-k)+64*c(budget-k-2))
            rows.append(dict(max_prefix=k,tuple_upper=str(total),
                             fraction_upper=min(1,total/POP)))
        thresholds = {str(p):next((r['max_prefix'] for r in rows
                                   if int(r['tuple_upper'])*100 >= p*POP),None)
                      for p in (10,50,100)}
        results[str(budget)] = dict(rows=rows,first_inconclusive_prefix=thresholds)
    runs = {str(d):alternating_runs(d) for d in (21,23)}
    side_counts, pairs, selected_mass, originals, group_size = saturated_selected()
    slices = {str(d):slice_capacity(d,normal,selected_mass,originals,group_size)
              for d in (21,23)}
    return dict(population=str(POP),histogram=HIST,normal_words=list(map(str,normal)),
        alternating_runs=runs,selected_side_counts=side_counts,
        selected_saturated_pairs=pairs,selected_saturated_population=str(selected_mass),
        selected_saturated_fraction=selected_mass/POP,selected_capacity=slices,
        results=results,scope='Conditional on the native legal-product census and '
        'checkerboard distance histograms. All 12 goal frames and both orders '
        'are counted. Prefix is an arbitrary word of at most k turns; the '
        'middle has at most two turns. Tuple counts overestimate distinct states. '
        'This does not bound unrestricted solutions.')


if __name__ == '__main__':
    print(json.dumps(report(),indent=2))
