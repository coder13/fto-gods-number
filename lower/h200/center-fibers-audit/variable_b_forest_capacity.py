"""Capacity of all bounded-cost anchors followed by one whole checkerboard."""
from collections import Counter
from math import factorial
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from global_checker_route import A,B,End
from global_checker_checkpoint_capacity import shortlex_prefix_counts
from model import frames,group_actions,identity,moves,step


def main():
    # These are exactly the two face alphabets used in the physical model.
    alph=lambda fs:frozenset(m for f in fs for m in (f,f+8))
    aa,bb=alph(A),alph(B)
    images=Counter()
    goal_set=set(frames)
    for p,c in group_actions():
        assert bytes(sorted(p))==bytes(sorted(c))==identity
        pi=bytes(p.index(i) for i in range(60))
        conjugate=[moves.index(step(pi,step(m,p))) for m in moves]
        assert set(conjugate)==set(range(16))
        assert {bytes(c[f[p[i]]] for i in range(60)) for f in frames}==goal_set
        img=frozenset(conjugate[m] for m in bb)
        assert img in (aa,bb)
        images['A' if img==aa else 'B']+=1
    assert sum(images.values())==576 and set(images)=={'A','B'}
    a,b=End(A),End(B)
    assert Counter(a.depth)==Counter(b.depth) and len(b.depth)==933120
    assert max(b.depth)==11
    # W[d] counts surviving shortlex spellings of length at most d.
    # Every labelled action has a shortest shortlex-least spelling, so
    # this bounds the number of distinct actions from a goal.
    W=shortlex_prefix_counts(23)
    manifest=json.loads((HERE.parent/'results/global-checker-guard-selected-slices.json').read_text())
    named=[(r['side'],o['representative']) for r in manifest['rows'] for o in r['color_orbits']]
    counts=Counter(s for s,p in named)
    assert len(set(named))==len(named) and counts=={0:24}
    universe=11520*(factorial(12)//2)*369600**2
    slice_size=11520*(factorial(12)//2)*369600
    rows=[]
    for d in (0,7,8,9,10,11,12):
        anchors=12*W[d]
        upper=anchors*len(images)*933120
        rows.append(dict(anchor_budget=d,uniform_total=d+11,
            anchor_upper=anchors,forest_upper=upper,
            global_fraction_upper=upper/universe,
            complete_same_side_slices_at_most=upper//slice_size))
    hist=Counter(b.depth)
    splits=[]
    for budget in (21,23):
        for d in range(budget+1):
            r=budget-d
            suffix_actions=sum(n for k,n in hist.items() if k<=r)
            # Any longer B suffix can move its initial excess into the
            # arbitrary prefix, keeping that prefix within D.
            upper=12*2*W[d]*suffix_actions
            splits.append(dict(budget=budget,prefix_limit=d,suffix_limit=r,
                suffix_actions=suffix_actions,upper=upper,
                global_fraction_upper=upper/universe,
                complete_same_side_slices_at_most=upper//slice_size))
    assert all(x['upper']<=y['upper'] for budget in (21,23)
               for x,y in zip([z for z in splits if z['budget']==budget],
                              [z for z in splits if z['budget']==budget][1:]))
    print(json.dumps(dict(symmetry_board_images=dict(images),goal_frames=len(goal_set),
        orbit_size=933120,orbit_charge=11,universe=universe,slice_size=slice_size,
        named_slices_per_side=dict(counts),shortlex_cumulative=W,rows=rows,splits=splits,
        scope='All anchors within d of any goal, followed by one A or B orbit. '
              'Paired symmetries are absorbed because they preserve the goal set, '
              'moves and map B to A or B. Uniform charge only. Native census, '
              'shortlex identities and subgroup BFS are computational premises.'),indent=2))


if __name__=='__main__':
    main()
