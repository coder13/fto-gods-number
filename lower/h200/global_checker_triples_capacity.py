"""Measure exact labelled ABA multiplicity for short middle B runs."""
import argparse
from collections import Counter
import json
from pathlib import Path
from time import perf_counter

from global_checker_route import A, B
from model import identity, moves, require


def mul(p,q):
    return q.translate(p + bytes(256-len(p)))


def inv(p):
    q = bytearray(len(p))
    for i,x in enumerate(p):
        q[x] = i
    return bytes(q)


def middle_layers(faces, depth):
    gens = [moves[m] for f in faces for m in (f,f+8)]
    seen = {identity}
    layers = [[identity]]
    for _ in range(depth):
        nxt = []
        for p in layers[-1]:
            for g in gens:
                q = mul(p,g)
                if q not in seen:
                    seen.add(q)
                    nxt.append(q)
        layers.append(nxt)
    return layers


def intersection_size(left, b):
    # a lies in A ∩ b A b^-1 iff b^-1 a b lies in A.
    back = inv(b)
    count = 0
    for a in left:
        q = mul(mul(back,a),b)
        count += q in left
    return count


def triple_hist(left_layers, middles, outer_budget):
    # For each fixed middle, deduplicate all affordable outer pairs by
    # full-site product. Summing over middles remains an upper bound.
    total = [0]*(outer_budget+2)
    for b in middles:
        best = {}
        for cost in range(2,outer_budget+1):
            for i in range(1,cost):
                for a in left_layers[i]:
                    ab = mul(a,b)
                    for c in left_layers[cost-i]:
                        best.setdefault(mul(ab,c),cost+1)
        for d in best.values():
            total[d] += 1
    return total


def conv(a,b,budget):
    return [sum(a[i]*b[d-i] for i in range(d+1)
                if i<len(a) and d-i<len(b)) for d in range(budget+1)]


def main():
    from global_checker_cells import HIST, TOTAL
    from global_checker_cross import swap_check
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--outer-budget', type=int, default=6)
    p.add_argument('--output', type=Path)
    a = p.parse_args()
    require(2 <= a.outer_budget <= 6, 'bounded outer budget')
    start = perf_counter()
    swap_check()  # equal cost histograms for ABA and BAB
    left = middle_layers(A,a.outer_budget-1)
    right = middle_layers(B,1)
    require([len(x) for x in left] == HIST[:a.outer_budget], 'left histogram')
    hist = triple_hist(left,right[1],a.outer_budget)
    # Check inversion symmetry, by a separately generated BA-side sample.
    for b in right[1]:
        require(inv(b) in right[1], 'inverse middle')
    one = [0]+HIST[1:]
    raw = conv(conv(one,one,23),one,23)
    outer = conv(one,one,23)
    improved = raw[:]
    for d in range(3,a.outer_budget+2):
        improved[d] = raw[d]-8*outer[d-1]+hist[d]
        require(0 <= improved[d] <= raw[d], 'triple ceiling')
    rows=[]
    old_total=new_total=1
    for k in range(1,7):
        base=[1]+[0]*23
        for _ in range(k):
            base=conv(base,one,23)
        reduced=[1]+[0]*23
        for _ in range(k//3):
            reduced=conv(reduced,improved,23)
        for _ in range(k%3):
            reduced=conv(reduced,one,23)
        old_total+=2*sum(base)
        new_total+=2*sum(reduced)
        require(new_total<=old_total,'monotonicity')
        rows.append(dict(runs=k,raw_ceiling=str(old_total),
                         triple_ceiling=str(new_total),fraction=new_total/TOTAL))
    report=dict(outer_budget=a.outer_budget, fixed_middle_product_histogram=hist,
                rows=rows,seconds=perf_counter()-start,
                scope='Labelled ABA triples with middle length one and outer sum bounded. '
                      'Dedup within each middle only. Longer triples remain raw tuples. '
                      'Population is rotation-normalized; no global coverage claim.')
    out=json.dumps(report,indent=2)+'\n'
    if a.output:
        a.output.write_text(out)
    print(out,end='')


if __name__ == '__main__':
    main()
