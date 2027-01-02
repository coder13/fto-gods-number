"""Positive controls for checkerboard intersection prefilters.

An opposite-side centre palette is invariant as a set, not pointwise.
This audit compares the old literal filter with a safe multiset filter and
checks the full-site group action on every constructed positive control.
"""
from collections import Counter
import json
from pathlib import Path
from random import Random
from family_wave_mixed_paired import Group
from family_wave_mixed_incidence_verify import AS, BS, mul
from global_checker_route import A, B
from model import identity, moves, play, require, solved


def main():
    rng=Random(239923)
    results=[]
    for name,side,sites in [('A',A,BS),('B',B,AS)]:
        generators=[m for f in side for m in (f,f+8)]
        require(all({moves[m][i] for i in sites}==set(sites) for m in generators),
                'palette site set is invariant')
        group=Group(side)
        missed=0
        example=None
        for _ in range(128):
            w=[rng.randrange(16) for _ in range(24)]
            x=play(solved,w)
            v=[rng.choice(generators) for _ in range(rng.randrange(1,12))]
            y=play(x,v)
            answer=group.action(x,y)
            require(answer is not None and mul(x,answer[2])==y,'full action control')
            require(Counter(x[i] for i in sites)==Counter(y[i] for i in sites),
                    'multiset invariant')
            if bytes(x[i] for i in sites)!=bytes(y[i] for i in sites):
                missed+=1
                if example is None:
                    example=dict(prefix=''.join(format(m,'x') for m in w),
                                 route=''.join(format(m,'x') for m in v))
        require(missed>0,'literal-filter failure not exercised')
        results.append(dict(side=name,controls=128,literal_false_negatives=missed,
                            multiset_false_negatives=0,example=example))
    out=dict(seed=239923,results=results,
             scope='Synthetic legal positive controls; not a corrected historical overlap count.')
    print(json.dumps(out,indent=2))
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
