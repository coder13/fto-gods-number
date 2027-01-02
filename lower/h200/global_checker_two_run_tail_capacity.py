"""Per-head capacity of a priced, alternating two-run stripe tail."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
from global_checker_two_run_tail import Join

ROOT=Path(__file__).resolve().parent
STRIPE=369600*11520

def main():
    join=Join()
    # Edge products of the two trits must determine at most one pair.
    assert all(max(sum(mask.bit_count() for mask in row.values())
                   for row in table.values())==1 for table in join.pairs)
    counts=[[Counter(d for d in e.depth[t::81] if d) for t in range(81)]
            for e in join.ends]
    rows=[]
    for cap in range(2,22):
        # One core acts on the fixed selected centers. At fixed trits,
        # its admissible cores form a transporter of size at most 18.
        # The other board's core is unrestricted. Maximize over trits
        # and board order, ignoring edge compatibility and collisions.
        upper=max(sum(min(18,active[d])*sum(passive[e] for e in range(1,cap-d+1))
                      for d in range(1,cap))
                  for a,b in ((0,1),(1,0))
                  for active in counts[a] for passive in counts[b])
        upper=min(upper,STRIPE)
        rows.append(dict(tail_budget=cap,states_per_head_order_upper=upper,
                         necessary_head_orders=(STRIPE+upper-1)//upper,
                         necessary_heads_if_both_orders=(STRIPE+2*upper-1)//(2*upper)))
    out=dict(stripe_population=STRIPE,center_transporter_max=18,
             edge_pair_keys=[len(t) for t in join.pairs],
             rows=rows,
             scope='Fixed edge and selected center palette, arbitrary charged '
                   'head, exactly two alternating nonempty terminal runs. '
                   'Upper bounds count action pairs before full-state dedup. '
                   'The native product census and center stabilizer bound '
                   'are premises. No unrestricted exclusion.')
    (ROOT/'results/global-checker-two-run-tail-capacity.json').write_text(
        json.dumps(out,indent=2)+'\n')
    print([(r['tail_budget'],r['states_per_head_order_upper'],
            r['necessary_head_orders']) for r in rows[:7]])

if __name__=='__main__':main()
