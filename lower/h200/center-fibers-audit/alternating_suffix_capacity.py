"""Capacity of arbitrary prefix plus k alternating checkerboard runs."""
from collections import Counter
from math import factorial
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from global_checker_checkpoint_capacity import shortlex_prefix_counts
from global_checker_route import A,B,End


def main():
    W=shortlex_prefix_counts(23)
    a,b=End(A),End(B)
    h=Counter(a.depth)
    assert h==Counter(b.depth) and sum(h.values())==933120
    N=11520*(factorial(12)//2)*369600**2
    S=11520*(factorial(12)//2)*369600
    named=json.loads((HERE.parent/'results/global-checker-guard-selected-slices.json').read_text())
    palettes={(r['side'],o['representative']) for r in named['rows'] for o in r['color_orbits']}
    assert len(palettes)==24 and {s for s,_ in palettes}=={0}
    # Padded runs allow empty actions. The convolution counts tuples,
    # so distinct tuples giving the same state are deliberately overcounted.
    p=Counter({0:1})
    rows=[]
    thresholds=[]
    for k in range(1,4):
        p=Counter({d:sum(n*h.get(d-i,0) for i,n in p.items()) for d in range(24)})
        for T,target in ((21,24*S),(23,N)):
            values=[]
            for D in range(T+1):
                H=sum(n for d,n in p.items() if d<=T-D)
                U=12*2*W[D]*H
                values.append(U)
                rows.append(dict(runs=k,budget=T,prefix_limit=D,
                    suffix_limit=T-D,suffix_tuples=H,upper=U))
            first=next((d for d,u in enumerate(values) if u>=target),None)
            thresholds.append(dict(runs=k,budget=T,
                target='24 disjoint named slices' if T==21 else 'global fixed-frame census',
                first_prefix_limit_not_vetoed=first,
                best_earlier_fraction=max(values[:first])/target if first else None))
    print(json.dumps(dict(universe=N,slice_size=S,thresholds=thresholds,rows=rows,
        scope='Any prefix of at most D moves from a goal, followed by at most k '
              'alternating A/B runs, with total charge T. Excess initial suffix '
              'moves can be absorbed into the prefix. Counts tuples with duplicates. '
              'The 21 target is the union of 24 disjoint named same-side slices. '
              'Native census, subgroup BFS and verified shortlex identities are premises.'),
        indent=2))


if __name__=='__main__':
    main()
