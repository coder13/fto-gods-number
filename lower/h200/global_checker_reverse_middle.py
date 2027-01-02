"""Price B-middle-A on the weakest named slice without expanding cores.

The edge identifies the middle coset and both trits. The target palette
identifies the final A core; the other palette distinguishes initial B cores.
"""
from collections import Counter
import json
from time import monotonic

from global_checker_guard_slice_seeds import ROOT, S
from global_checker_interleaved_fiber import act, inv, proj
from global_checker_long_middle import catalogue
from global_checker_route import A, B, End
from family_wave_dual import check
from model import frames, play, undo


def main():
    started = monotonic()
    selection = json.loads((ROOT/'results/global-checker-middle-complement-candidate.json').read_text())
    rid = selection['slice']
    plan = json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    side,target = [(r['side'],bytes.fromhex(o['representative']))
                   for r in plan['rows'] for o in r['color_orbits']][rid]
    assert side==0
    anchor = selection['chosen']
    word = tuple(int(c,16) for c in anchor['word'])
    x = play(frames[anchor['frame']],word)
    assert x.hex()==anchor['state']
    left,right = End(B),End(A)
    selected,_,_ = catalogue(left,right,5)
    s,t = S
    assert len({proj(p,s) for p in left.core})==1
    assert len({proj(p,t) for p in right.core})==1
    initial = bytes(x[i] for i in s)
    assert len({act(bytes(x[i] for i in t),proj(p,t)) for p in left.core})==11520
    backward = {act(target,inv(proj(p,s))):c for c,p in enumerate(right.core)}
    assert len(backward)==11520
    lt = [proj(p,s) for p in left.trit]
    rt = [proj(p,s) for p in right.trit]
    first = [act(initial,p) for p in lt]
    lh = [Counter(left.depth[81*c+t] for c in range(11520)) for t in range(81)]
    best = [min(range(11520),key=lambda c:left.depth[81*c+t]) for t in range(81)]
    counts,tests,matches,controls = Counter(),0,0,[]
    for middle,u,_ in selected.values():
        us = proj(u,s)
        for ia,pa in enumerate(first):
            before = act(pa,us)
            for ib,pb in enumerate(rt):
                tests += 1
                cb = backward.get(act(before,pb))
                if cb is None:
                    continue
                matches += 1
                db = right.depth[81*cb+ib]
                for da,n in lh[ia].items():
                    cost = len(word)+len(middle)+da+db
                    if cost<=21:
                        counts[len(middle),cost] += n
                ca = best[ia]
                cost = len(word)+len(middle)+left.depth[81*ca+ia]+db
                if cost<=21 and len(controls)<8:
                    path = left.path(81*ca+ia)+list(middle)+right.path(81*cb+ib)
                    y = play(x,path)
                    solution = undo(path)+list(undo(word))
                    assert len(solution)==cost and bytes(y[i] for i in s)==target
                    check(y,solution,21)
                    controls.append(dict(state=y.hex(),solution=''.join(format(m,'x') for m in solution)))
    return dict(slice=rid,anchor=anchor['word'],order='B-middle-A',budget=21,
        middle_cosets=len(selected),palette_tests=tests,palette_matches=matches,
        states=sum(counts.values()),cost_histogram={f'{d}_{c}':n for (d,c),n in sorted(counts.items())},
        replay_controls=controls,seconds=round(monotonic()-started,3),
        scope='Exact for this anchor and the retained reverse-order cosets. '
        'Overlap with A-middle-B and the frozen bank is not measured.')


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
