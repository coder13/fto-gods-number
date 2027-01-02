"""Count an optimistic 23-turn bound for the frozen head/B/tail route."""
from collections import Counter
from fractions import Fraction
from math import factorial
from pathlib import Path
import json
import random
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from global_checker_route import B,End
from global_checker_checkpoint_capacity import shortlex_prefix_counts
from model import allow,group_actions,identity,play,step


def main():
    b=End(B)
    h=Counter(b.depth)
    assert sum(h.values())==933120 and max(h)==11
    rng=random.Random(20270108)
    for i in [0,1,933119]+[rng.randrange(933120) for _ in range(64)]:
        c,t=divmod(i,81)
        w=b.path(i)
        assert len(w)==b.depth[i]
        assert play(identity,w)==step(b.core[c],b.trit[t])
    assert len(group_actions())==576
    # Local trace grammar is an upper bound on normalized access words.
    v=[1]*16
    words=[1,16]
    for d in range(2,19):
        v=[sum(v[i] for i in range(16) if allow[16*i+j]) for j in range(16)]
        words.append(sum(v))
    cumulative=[]
    for w in words:cumulative.append(w+(cumulative[-1] if cumulative else 0))
    # Frozen head has four turns and tail one. For a B action of
    # shortest labelled length d, access can use at most 18-d turns.
    rows=[dict(b_distance=d,actions=n,access_budget=18-d,
               upper=576*n*cumulative[18-d]) for d,n in sorted(h.items())]
    upper=sum(r['upper'] for r in rows)
    universe=11520*(factorial(12)//2)*369600**2
    assert universe==376897600550338560000000
    assert upper==169474673475792096804864
    ratio=Fraction(upper,universe)
    budgets=[]
    for budget in (20,21,22,23):
        n=576*sum(v*cumulative[budget-5-d] for d,v in h.items() if budget>=5+d)
        budgets.append(dict(budget=budget,upper=n,percent_upper=100*float(Fraction(n,universe))))
    assert budgets[-1]['upper']==upper
    # A shortest, then shortlex-least access spelling avoids every verified
    # decreasing labelled identity in the existing depth-six rule corpus.
    short=shortlex_prefix_counts(18)
    assert all(a<=b for a,b in zip(short,cumulative))
    filtered=[]
    for budget in (20,21,22,23):
        n=576*sum(v*short[budget-5-d] for d,v in h.items() if budget>=5+d)
        filtered.append(dict(budget=budget,upper=n,percent_upper=100*float(Fraction(n,universe))))
    assert filtered[-1]['upper']<=upper
    print(json.dumps(dict(universe=universe,symmetries=576,head_tail_cost=5,
        b_histogram=dict(sorted(h.items())),access_word_counts=words,
        rows=rows,budgets=budgets,shortlex_cumulative=short,shortlex_budgets=filtered,
        upper=upper,fraction_upper=str(ratio),
        percent_upper=100*float(ratio),uncovered_lower=universe-upper,
        scope='Fixed head + arbitrary B word + fixed tail, with literal total '
              'charge ≤23 including access, and 576 paired images. Counts '
              'representations, not distinct states. Native B BFS and legal-product '
              'census are computational premises. No veto on other routes.'),indent=2))


if __name__=='__main__':
    main()
