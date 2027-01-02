"""Conditional per-slice upper bound for the native Family218 inventory.

The histogram is the frozen native output. This does not independently prove
that the native enumeration is complete or that all entries have short words.
"""
from pathlib import Path
import hashlib,json,re
from model import group_actions,solved
from global_checker_guard_slice_seeds import ROOT,S

def main():
    hist=ROOT/'results/global-checker-fiber218-histogram.log'
    log=ROOT/'results/global-checker-fiber218-result.log'
    rows=[]
    for line in hist.read_text().splitlines():
        if not line.startswith('fiber_states '):continue
        m=re.fullmatch(r'fiber_states (\d+) named_pairs (\d+)',line)
        assert m,line
        rows.append(tuple(map(int,m.groups())))
    assert len(dict(rows))==len(rows)
    pairs=sum(n for v,n in rows);states=sum(v*n for v,n in rows)
    peak=max(v for v,n in rows)
    assert pairs==369600**2 and states==511962006159360 and peak==93312
    text=log.read_text()
    assert f'max_states_per_touched_fiber {peak}' in text
    assert f'states {states}' in text
    group=group_actions()
    # Under a paired action a named side colouring becomes a named side
    # colouring. Its inverse image has exactly 369600 possible other palettes.
    for p,c in group:
        for t in range(2):
            s=next(s for s in range(2) if p[S[t][0]] in S[s])
            assert {p[i] for i in S[t]}==set(S[s])
            assert {c[solved[i]] for i in S[s]}=={solved[i] for i in S[t]}
    fibre=11520*239500800
    full=369600*fibre
    bound=min(full,len(group)*369600*peak)
    assert full % bound==0 or bound<full
    return dict(histogram_sha256=hashlib.sha256(hist.read_bytes()).hexdigest(),
        native_named_pairs=pairs,native_states=states,native_max_per_named_pair=peak,
        symmetry_images=len(group),full_named_side_slice_states=full,
        maximum_states_from_all_images=bound,
        fraction_upper=bound/full,uncovered_lower=full-bound,
        shortfall_factor=full/bound,
        scope='Conditional on the native histogram and legal-product census. '
              'This only vetoes Family218 and its paired symmetry images as a '
              'whole-slice certificate; it is not a distance lower bound.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
