"""Whole-slice veto for arbitrary suffixes of one priced diagonal atlas.

The atlas is the frame-zero, fixed-edge/fixed-S[0] source in
global_checker_normalizer_source.py. Extend any endpoint by arbitrary turns
with additive cost <=23, then apply any paired symmetry. Only outputs in the
24 named literal S[0] slices are counted. This is a tuple upper bound.
"""
from collections import Counter
import json
from pathlib import Path
from time import monotonic

from global_checker_guard_slice_seeds import S, inv
from model import allow, frames, group_actions, identity, moves, solved, step

D=Path(__file__).resolve().parent/'results'


def main():
    start=monotonic()
    source=json.loads((D/'global-checker-normalizer-source.json').read_text())
    h=source['minimum_price_histogram_through_17']
    assert sum(h)==source['budgets']['17']['states']
    assert next(i for i,n in enumerate(h) if n)==source['minimum_diagonal_price']
    assert len(h)==18
    plan=json.loads((D/'global-checker-guard-selected-slices.json').read_text())
    reps=[bytes.fromhex(o['representative']) for r in plan['rows']
          for o in r['color_orbits']]
    assert len(reps)==24 and all(r['side']==0 for r in plan['rows'])
    # For each paired action and named representative, record the unique
    # input palette that it maps to that representative. Distinctness
    # proves at most one admissible action for each input side.
    preimages={}
    actions=group_actions()
    for gi,(p,c) in enumerate(actions):
        ci=inv(c)
        t=next(t for t in range(2) if {p[i] for i in S[0]}==set(S[t]))
        for sid,r in enumerate(reps):
            d={p[i]:ci[v] for i,v in zip(S[0],r)}
            key=t,bytes(d[i] for i in S[t])
            assert key not in preimages, 'nonfree named palette or overlapping orbit'
            preimages[key]=sid,gi
        pi=inv(p)
        assert {bytes(c[f[p[i]]] for i in range(60)) for f in frames}==set(frames)
        assert all(step(pi,step(m,p)) in moves for m in moves)
    assert Counter(t for t,r in preimages)=={0:6912,1:6912}
    # Same-face products shorten. Inverted commuting pairs can be swapped
    # to decrease face-first shortlex. Every suffix has a representative
    # obeying this local grammar, with no greater length.
    for i,a in enumerate(moves):
        for j,b in enumerate(moves):
            if i%8==j%8:
                assert step(a,b)==identity or step(a,b) in moves
                assert not allow[16*i+j]
            elif not allow[16*i+j]:
                assert step(a,b)==step(b,a) and i%8>j%8
            else:
                assert i%8!=j%8
    maxlen=23-source['minimum_diagonal_price']
    ways=[1,16]
    end=[1]*16
    for k in range(2,maxlen+1):
        end=[sum(end[i] for i in range(16) if allow[16*i+j])
             for j in range(16)]
        ways.append(sum(end))
    rows=[]
    for k in range(maxlen+1):
        d=23-k
        # The stored histogram is exact through 17. For higher budgets use
        # the looser <=23 count, still an upper bound.
        n=sum(h[:d+1]) if d<=17 else source['budgets']['23']['states']
        rows.append(dict(suffix=k,source_budget=d,word_upper=ways[k],
                         source_upper=n,tuple_upper=ways[k]*n))
    raw=sum(r['tuple_upper'] for r in rows)
    bound=2*raw
    population=239500800*369600*11520
    result=dict(source_minimum=source['minimum_diagonal_price'],
        named_slices=24,paired_actions=len(actions),palette_preimages_by_side={0:6912,1:6912},
        max_suffix=maxlen,rows=rows,raw_tuple_upper=raw,
        named_union_upper=bound,one_slice_population=population,
        upper_fraction_of_one_slice=bound/population,
        seconds=round(monotonic()-start,3),
        scope='One frozen frame-zero diagonal source, arbitrary additive right suffix, '
              'then any paired symmetry. Upper over all named slices together, not a '
              'distance lower bound. No seam discounts or other source atlases.')
    (D/'global-checker-right-atlas-capacity.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='rows'},indent=2))


if __name__=='__main__':main()
