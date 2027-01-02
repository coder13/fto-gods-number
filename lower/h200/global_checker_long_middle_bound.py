"""Optimistic charged capacity of one fixed-anchor H_A u H_B slice.

This bounds every middle word, including nonfree edge double cosets and
multiple representatives. No full-state enumeration is required.
"""
from collections import Counter
import json
from time import monotonic

from global_checker_guard_slice_seeds import ROOT, S
from global_checker_interleaved_fiber import act, proj
from global_checker_route import A, B, End
from model import allow, frames, moves, play


def main():
    started = monotonic()
    left,right = End(A),End(B)
    sites = S[0]
    assert len({proj(p,sites) for p in left.trit})==1
    assert len({proj(p,sites) for p in right.core})==1
    assert all(len(proj(p,sites))==12 for p in moves)
    # Each right action has one trit ib. For a fixed u and ib, the
    # named target determines at most one left core ca. Its price histogram
    # over the 81 left trits can depend on ca.
    lh = {tuple(sorted(Counter(left.depth[81*c+t] for t in range(81)).items()))
          for c in range(11520)}
    rh = [Counter(right.depth[81*c+t] for c in range(11520)) for t in range(81)]
    def capacity(budget):
        return sum(max(sum(n*sum(v for e,v in rh[t].items() if e<=budget-d)
                           for d,n in h) for h in lh) for t in range(81))
    # Any word can be reduced to the allowed adjacent-pair language by
    # same-face reduction and swapping commuting inverted neighbours.
    # Each rewrite decreases (length, lexicographic face order).
    n = [1]
    last = [1]*16
    for depth in range(1,25):
        n.append(sum(last))
        last = [sum(last[i] for i in range(16) if allow[16*i+j]) for j in range(16)]
    known = json.loads((ROOT/'results/global-checker-long-middle-05.json').read_text())
    for d in range(1,6):
        assert n[d]==sum(v for k,v in known['normalized_word_counts'].items()
                         if k.startswith(str(d)+'_'))
    survey = json.loads((ROOT/'center-fibers-audit/short-anchor-survey.json').read_text())['slices']
    full = 369600*11520*239500800
    lengths = sorted({len(r['anchor_word']) for r in survey})
    limits = {}
    for total in (21,23):
        for anchor in lengths:
            terms = [n[d]*capacity(total-anchor-d) for d in range(total+1)]
            cumulative = []
            for v in terms:
                cumulative.append(v+(cumulative[-1] if cumulative else 0))
            limits[f'{total}_anchor{anchor}'] = dict(
                middle5=cumulative[5],fraction5=cumulative[5]/full,
                minimum_depth_for_10pct=next((d for d,v in enumerate(cumulative) if 10*v>=full),None),
                minimum_depth_for_50pct=next((d for d,v in enumerate(cumulative) if 2*v>=full),None),
                minimum_depth_for_full=next((d for d,v in enumerate(cumulative) if v>=full),None),
                optimistic_anchor_count_for_10pct=(full+10*cumulative[5]-1)//(10*cumulative[5]),
                optimistic_anchor_count_for_full=(full+cumulative[5]-1)//cumulative[5])
    # Bound the union over every <=2-turn anchor, including nonfree palettes.
    # Cache the stabilizer on the whole core orbit at once.
    core = [proj(p,sites) for p in left.core]
    stabilizers = {}
    def stabilizer(palette):
        if palette not in stabilizers:
            orbit = Counter(act(palette,p) for p in core)
            assert len(set(orbit.values()))==1
            for image,k in orbit.items():
                stabilizers[image] = k
        return stabilizers[palette]
    anchors = {}
    for frame in frames:
        words = [()]+[(m,) for m in range(16)]+[
            (i,j) for i in range(16) for j in range(16) if allow[16*i+j]]
        for word in words:
            x = play(frame,word)
            anchors[x] = min(len(word),anchors.get(x,100))
    anchor_types = Counter((cost,stabilizer(bytes(x[i] for i in sites)))
                           for x,cost in anchors.items())
    short_union = {}
    for total in (21,23):
        upper = sum(multiplicity*k*sum(n[d]*capacity(total-cost-d)
                    for d in range(6)) for (cost,k),multiplicity in anchor_types.items())
        short_union[str(total)] = dict(states_upper=upper,fraction_upper=upper/full)
    return dict(scope='Upper bound with one fixed anchor per slice, either price 21 or 23. '
        'Counts all normalized middles, all trits and cores, with actual end distances. '
        'Overlaps and unreachable target palettes are ignored. Anchor counts assume '
        'ideal disjointness and anchors of the indicated cost.',full_slice=full,
        normalized_word_counts=n,distinct_left_price_histograms=len(lh),limits=limits,
        short_anchor_union=dict(scope='All goal frames and anchors through two turns, '
            'all normalized middles through five, A-middle-B order. Stabilizer '
            'multiplicity included. Union bounded by sum, without overlap discount.',
            anchors=len(anchors),anchor_cost_stabilizer_histogram={f'{c}_{k}':v
                for (c,k),v in sorted(anchor_types.items())},limits=short_union),
        seconds=round(monotonic()-started,3))


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
