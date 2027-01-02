"""Rank short anchors for the weakest five-middle slice, then price one.

The ranking relaxes the left-core price to its minimum over all cores.
The selected family's final count uses actual endpoint distances.
"""
from collections import Counter
import json
from time import monotonic

from global_checker_guard_slice_seeds import ROOT, S
from global_checker_interleaved_fiber import act, inv, proj
from global_checker_long_middle import catalogue
from global_checker_route import A, B, End
from model import allow, frames, play


def main():
    started = monotonic()
    left,right = End(A),End(B)
    selected,_,_ = catalogue(left,right,5)
    five = json.loads((ROOT/'results/global-checker-long-middle-05.json').read_text())
    rid = min(five['slices'],key=lambda r:r['by_max_middle'][-1])['slice']
    plan = json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    targets = [(r['side'],bytes.fromhex(o['representative']))
               for r in plan['rows'] for o in r['color_orbits']]
    side,target = targets[rid]
    assert side==0
    survey = json.loads((ROOT/'center-fibers-audit/short-anchor-survey.json').read_text())['slices'][rid]
    original = play(frames[survey['anchor_frame']],tuple(int(c,16) for c in survey['anchor_word']))
    sites = S[0]
    core = [proj(p,sites) for p in left.core]
    assert len(set(core))==11520
    orbits,stabilizers = {},[]
    def orbit(palette):
        if palette not in orbits:
            images = Counter(act(palette,p) for p in core)
            assert len(set(images.values()))==1
            oid = len(stabilizers)
            stabilizers.append(next(iter(images.values())))
            for image in images:
                orbits[image] = oid
        return orbits[palette]
    words = [()]+[(m,) for m in range(16)]+[
        (i,j) for i in range(16) for j in range(16) if allow[16*i+j]]
    anchors = {}
    for fi,frame in enumerate(frames):
        for word in words:
            x = play(frame,word)
            record = (len(word),fi,word)
            if x not in anchors or record<anchors[x]:
                anchors[x] = record
    anchor_orbits = {x:orbit(bytes(x[i] for i in sites)) for x in anchors}
    right_inv = [inv(proj(p,sites)) for p in right.trit]
    min_left = [min(left.depth[81*c+t] for c in range(11520)) for t in range(81)]
    rcum = [[sum(right.depth[81*c+t]<=d for c in range(11520)) for d in range(12)]
            for t in range(81)]
    weights = {}
    for length in range(2,6):
        for cost in range(3):
            weights[length,cost] = [sum(rcum[t][min(11,21-cost-length-d)]
                for d in min_left if 21-cost-length-d>=0) for t in range(81)]
    scores = Counter()
    for middle,u,_ in selected.values():
        ui = inv(proj(u,sites))
        for ib,ti in enumerate(right_inv):
            p = act(act(target,ti),ui)
            if p in orbits:
                oid = orbits[p]
                for cost in range(3):
                    scores[oid,cost] += stabilizers[oid]*weights[len(middle),cost][ib]
    candidates = sorted(((scores[anchor_orbits[x],rec[0]],rec,x)
        for x,rec in anchors.items() if x!=original),reverse=True)
    score,(cost,fi,word),x = candidates[0]
    ci = {act(bytes(x[i] for i in sites),p):c for c,p in enumerate(core)}
    assert len(ci)==11520
    lhist = [Counter(left.depth[81*c+t] for t in range(81)) for c in range(11520)]
    exact = Counter()
    for middle,u,_ in selected.values():
        ui = inv(proj(u,sites))
        for ib,ti in enumerate(right_inv):
            ca = ci.get(act(act(target,ti),ui))
            if ca is None:
                continue
            budget = 21-cost-len(middle)
            exact[len(middle)] += sum(n*rcum[ib][min(11,budget-d)]
                for d,n in lhist[ca].items() if d<=budget)
    count = sum(exact.values())
    assert count<=score
    return dict(slice=rid,selection='Maximum relaxed priced supply among all <=2-turn '
        'anchors except the original, ties by deterministic descending record.',
        anchors=len(anchors),palette_orbits=len(stabilizers),
        chosen=dict(frame=fi,word=''.join(format(m,'x') for m in word),state=x.hex(),
                    cost=cost,stabilizer=stabilizers[anchor_orbits[x]],
                    relaxed_score=score,states=count,by_middle=dict(sorted(exact.items()))),
        original=dict(frame=survey['anchor_frame'],word=survey['anchor_word'],
                      state=original.hex(),states=min(five['slices'],
                          key=lambda r:r['by_max_middle'][-1])['by_max_middle'][-1]),
        seconds=round(monotonic()-started,3),
        scope='Single complementary anchor, one middle per free edge double coset. '
        'Counts for each family separately; cross-anchor overlap requires a full-state join.')


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
