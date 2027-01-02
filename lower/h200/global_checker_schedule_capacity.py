"""Capacity of priced trit schedules on a fixed body, with no state enumeration."""
from collections import Counter
from math import prod
from hashlib import sha256
from global_checker_stabilizer_rows import balanced
import json
from pathlib import Path
from global_checker_route import A, B, End

def main():
    ends = [End(A), End(B)]
    multiplicity = []
    for e in ends:
        counts = Counter((d, r % 81) for r, d in enumerate(e.depth))
        multiplicity.append([max(counts[d,t] for t in range(81))
                             for d in range(max(e.depth)+1)])
    assert multiplicity[0] == multiplicity[1]
    m = multiplicity[0]
    # Each core acts faithfully on the opposite twelve center sites.
    # Enumerate balanced-coloring orbits, not physical states.
    stab = []
    for e, opposite in zip(ends, (B,A)):
        zone = tuple(i for i in range(36,60) if (i-36)//3 in opposite)
        perms = {tuple(zone.index(p[i]) for i in zone) for p in e.core}
        assert len(zone) == 12 and len(perms) == 11520
        seen, sizes = set(), []
        for x in balanced():
            if x in seen: continue
            orbit = {bytes(x[i] for i in p) for p in perms}
            assert not (seen & orbit) and 11520 % len(orbit) == 0
            seen.update(orbit)
            sizes.append(11520 // len(orbit))
        assert len(seen) == 369600
        stab.append(max(sizes))
    assert stab == [18,18]
    # A schedule specifies frame, initial board, alternating run prices and trits.
    # Maximize action multiplicity over all prices summing to at most 21.
    dp = {(0,0): (1, [])}
    for k in range(1,22):
        for cost in range(1,22):
            candidates = [(dp[k-1,cost-d][0]*m[d], dp[k-1,cost-d][1]+[d])
                          for d in range(1,min(len(m)-1,cost)+1)
                          if (k-1,cost-d) in dp and m[d]]
            if candidates:
                dp[k,cost] = max(candidates, key=lambda z:z[0])
    rows = []
    for k in range(1,22):
        n, profile = max((dp[k,c] for c in range(22) if (k,c) in dp),
                         key=lambda z:z[0])
        rows.append(dict(runs=k, max_actions_per_schedule=n,
                         necessary_schedules=(11520+n-1)//n, profile=profile))
    # Small independent direct recurrence over price partitions for the high-run case.
    def brute(k, budget):
        if not k: return 1
        return max((m[d]*brute(k-1,budget-d)
                    for d in range(1,min(len(m)-1,budget-k+1)+1)), default=0)
    for k in range(17,22):
        assert brute(k,21) == rows[k-1]['max_actions_per_schedule']
    # Fix all but one core choice on each board. The remaining core must
    # transport a specified balanced center coloring to a specified coloring.
    # A faithful action makes the transporter a coset of its stabilizer.
    def priced_profiles(k, budget, prefix=()):
        if k == 0:
            yield prefix
            return
        for d in range(1,min(len(m)-1,budget-k+1)+1):
            yield from priced_profiles(k-1,budget-d,prefix+(d,))
    def center_bound(profile):
        n = 1
        for side in (0,1):
            factors = [m[d] for d in profile[side::2]]
            if factors:
                largest = max(factors)
                n *= prod(factors)//largest * min(largest,18)
        return n
    tightened = []
    for k in range(17,22):
        n, profile = max((center_bound(p), p) for p in priced_profiles(k,21))
        tightened.append(dict(runs=k, max_center_compatible_actions=n,
                              necessary_schedules=(11520+n-1)//n,
                              example_price_profile=profile))
    # A named slice fixes one center side but leaves the other free. The
    # selected side is affected by core choices on exactly one board.
    # Track the largest factor on that board, so it can be capped by the
    # center transporter bound. All other choices are optimistic.
    hard_rows = []
    for first in (0,1):
        head = {(0,0): (1, ())}  # (price, largest constrained factor)
        for nhead in range(1,21):
            board = (first+nhead-1)%2
            nxt = {}
            for (cost,largest),(n,profile) in head.items():
                for d in range(1,len(m)):
                    if cost+d > 20: break
                    key=(cost+d,max(largest,m[d]) if board==0 else largest)
                    val=(n*m[d],profile+(d,))
                    if key not in nxt or val[0]>nxt[key][0]: nxt[key]=val
            head=nxt
            k=nhead+1
            if k<8: continue
            best=(0, ())
            for (cost,largest),(n,profile) in head.items():
                if cost<17: continue
                for d in range(1,min(4,21-cost)+1):
                    top=max(largest,m[d]) if (first+nhead)%2==0 else largest
                    raw=n*m[d]
                    bound=raw if not top else raw//top*min(top,18)
                    if bound>best[0]: best=(bound,profile+(d,))
            if best[0]:
                hard_rows.append(dict(runs=k,first_board=first,
                    max_states_per_schedule=best[0],example_price_profile=best[1]))
    gate_path=Path(__file__).parent/'center-fibers-audit/boundary-b/revised-gate-bound.json'
    gate=json.loads(gate_path.read_text())
    hard_min=gate['minimum_after']
    for row in hard_rows:
        row['necessary_schedules_for_minimum_hard_region']=(hard_min+row['max_states_per_schedule']-1)//row['max_states_per_schedule']
    hard_max=max(r['max_states_per_schedule'] for r in hard_rows)
    # Independent looser recurrence ignores all center constraints. A
    # profile attaining the same maximum proves this DP's global maximum.
    raw_dp={(0,0):1}
    for k in range(1,21):
        for cost in range(k,21):
            raw_dp[k,cost]=max((raw_dp.get((k-1,cost-d),0)*m[d]
                                for d in range(1,min(len(m)-1,cost)+1)),default=0)
    raw_upper=max(raw_dp.get((k-1,cost),0)*m[d]
                  for k in range(8,22) for cost in range(17,21)
                  for d in range(1,5) if cost+d<=21)
    assert hard_max == raw_upper
    # The per-slice hard-region count is a lower bound after the joint O gate.
    # A trit schedule may choose its prices adaptively. Sum the optimistic
    # core bound over every admissible price profile instead of fixing one.
    flexible_rows=[]
    fixed_edge_cap=369600*11520
    for first in (0,1):
        head={(0,0):1}
        for nhead in range(1,21):
            board=(first+nhead-1)%2
            nxt={}
            for (cost,largest),n in head.items():
                for d in range(1,len(m)):
                    if cost+d>20:break
                    key=(cost+d,max(largest,m[d]) if board==0 else largest)
                    nxt[key]=nxt.get(key,0)+n*m[d]
            head=nxt
            if nhead+1<8:continue
            total=0
            for (cost,largest),n in head.items():
                if cost<17:continue
                for d in range(1,min(4,21-cost)+1):
                    top=max(largest,m[d]) if (first+nhead)%2==0 else largest
                    raw=n*m[d]
                    total+=raw if not top else raw//top*min(top,18)
            flexible_rows.append(dict(runs=nhead+1,first_board=first,
                price_sum_upper=total,
                states_per_trit_schedule_upper=min(total,fixed_edge_cap)))
    flexible_max=max(r['states_per_trit_schedule_upper'] for r in flexible_rows)
    flexible=dict(fixed_edge_state_cap=fixed_edge_cap,
                  states_per_trit_schedule_upper=flexible_max,
                  necessary_schedules_per_named_slice=(hard_min+flexible_max-1)//flexible_max,
                  rows=flexible_rows)
    hard=dict(gate_sha256=sha256(gate_path.read_bytes()).hexdigest(),
              minimum_states_per_named_slice=hard_min,
              max_states_per_schedule=hard_max,
              necessary_schedules_per_named_slice=(hard_min+hard_max-1)//hard_max,
              rows=hard_rows)
    out = dict(budget=21, corners=11520, multiplicity_by_price=m,
               maximum_center_stabilizers=stab, tightened=tightened, hard_region=hard,
               price_flexible_trits=flexible,
               rows=rows, scope='fixed body; schedules distinguish frame, initial board, exact prices and trits; no center filtering')
    path=Path(__file__).parent/'results/global-checker-schedule-capacity.json'
    path.write_text(json.dumps(out,indent=2)+'\n')
    print('multiplicity',m)
    for r in tightened: print(r)
    print('hard region', {k:v for k,v in hard.items() if k!='rows'})
    print('price flexible', {k:v for k,v in flexible.items() if k!='rows'})

if __name__ == '__main__':
    main()
