"""Uniform priced capacity for a three-run tail at fixed edge and centers."""
from collections import Counter
from itertools import product
from pathlib import Path
import json
from global_checker_route import A,B,End

ROOT=Path(__file__).resolve().parent
STRIPE=369600*11520

def main():
    tables=[]
    for board in (A,B):
        end=End(board)
        tables.append([tuple(Counter(d for d in end.depth[t::81] if d)[d]
                             for d in range(12)) for t in range(81)])
    assert sorted(tables[0])==sorted(tables[1])
    m=[max(row[d] for table in tables for row in table) for d in range(12)]
    rows=[]
    for cap in range(3,22):
        upper=[0,0]
        for t in tables[0]:
            for d,e,f in product(range(1,12),repeat=3):
                if d+e+f>cap:continue
                a,b,c=t[d],m[e],m[f]
                # The selected board is either the first/last board,
                # or the middle board. Fix the other actions and
                # constrain one active core to a center transporter.
                upper[0]+=a*min(18,b)*c
                upper[1]+=min(min(a,18)*b*c,a*b*min(c,18))
        u=min(STRIPE,max(upper))
        rows.append(dict(tail_budget=cap,selected_first_board_upper=upper[0],
                         selected_middle_board_upper=upper[1],
                         states_per_head_order_upper=u,
                         necessary_head_orders=(STRIPE+u-1)//u,
                         necessary_heads_if_both_orders=(STRIPE+2*u-1)//(2*u)))
    # Check the uniform bound against the target-owned gate on the
    # frozen five-prefix controls, including the staged eleven-turn cut.
    sample=json.loads((ROOT/'results/global-checker-three-run-stripe.json').read_text())
    lookup={r['tail_budget']:r['states_per_head_order_upper'] for r in rows}
    for r in sample['rows']:
        assert all(o['priced_upper']<=lookup[r['tail_budget']] for o in r['orders'])
    for r in sample['prefix_gates']:
        assert r['priced_upper']<=lookup[r['total_budget']-r['head_turns']]
    out=dict(stripe_population=STRIPE,center_transporter_max=18,
             edge_pair_multiplicity_max=1,rows=rows,
             scope='Exactly three alternating nonempty runs after a charged '
                   'head, fixed edge and selected center palette. For a '
                   'fixed first trit, the edge determines at most one last '
                   'trit pair. Price-wise maxima relax the actual pair. '
                   'Counts are upper bounds before endpoint deduplication.')
    (ROOT/'results/global-checker-three-run-stripe-capacity.json').write_text(
        json.dumps(out,indent=2)+'\n')
    print([(r['tail_budget'],r['states_per_head_order_upper'],
            r['necessary_heads_if_both_orders']) for r in rows if r['tail_budget'] in (6,10,12)])

if __name__=='__main__':main()
