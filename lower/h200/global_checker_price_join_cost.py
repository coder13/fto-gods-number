"""Price the edge meet-in-the-middle preflight for observed run profiles."""
from collections import Counter
from fractions import Fraction
from math import factorial, prod
from pathlib import Path
import json
from global_checker_route import A, B, End

ROOT=Path(__file__).resolve().parent

def main():
    ends=[End(A),End(B)]
    options=[]
    for end in ends:
        assert len({p[24:36] for p in end.trit})==81
        rows={}
        for d in range(1,5):
            cores=Counter(i%81 for i,price in enumerate(end.depth) if price==d)
            rows[d]=dict(trits=len(cores),actions=sum(cores.values()),
                         max_cores_per_trit=max(cores.values()))
        options.append(rows)
    audit=json.loads((ROOT/'results/global-checker-price-witness-audit.json').read_text())
    edge_states=factorial(12)//2
    rows=[]
    for label in sorted({r['label'] for r in audit['rows']}):
        prices=next(r['prices'] for r in audit['rows'] if r['label']==label)
        for first in (0,1):
            trits=[options[(first+i)%2][d]['trits'] for i,d in enumerate(prices)]
            actions=[options[(first+i)%2][d]['actions'] for i,d in enumerate(prices)]
            split=min(range(1,len(prices)),key=lambda k:prod(trits[:k])+prod(trits[k:]))
            left,right=prod(trits[:split]),prod(trits[split:])
            full_actions=prod(actions)
            trit_average=Fraction(prod(trits),edge_states)
            action_average=Fraction(full_actions,edge_states)
            rows.append(dict(label=label,first_board=first,prices=prices,split=split,
                left_trit_tuples=left,right_trit_tuples=right,
                raw_half_tuples=left+right,full_trit_tuples=prod(trits),
                full_action_tuples=full_actions,
                mean_edge_matching_trit_tuples=str(trit_average),
                mean_edge_matching_action_tuples=str(action_average),
                raw_half_tuples_per_corner_if_shared=str(Fraction(left+right,11520))))
    out=dict(options=options,edge_states=edge_states,rows=rows,scope='Raw enumeration sizes for a fixed ordered '
             'price profile and contiguous split. No edge joins or full solutions searched.')
    (ROOT/'results/global-checker-price-join-cost.json').write_text(json.dumps(out,indent=2)+'\n')
    print('trit options by board',[[options[s][d]['trits'] for d in range(1,5)] for s in (0,1)])
    for r in rows:
        print(r['label'],r['first_board'],r['split'],r['raw_half_tuples'])

if __name__=='__main__':
    main()
