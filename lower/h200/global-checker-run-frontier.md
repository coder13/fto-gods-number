# Sliding-frontier bound on alternating runs

Consider a route of at most k nonempty alternating A/B runs, priced by
shortest labelled subgroup words. For any endpoint choose minimum total
cost, then minimum run count, then lexicographically minimum vector of
run lengths. These choices exist for a reachable endpoint.

Let p,q,r be consecutive runs, with p and r on the same board. If a
signed face move a is a right descent of p and commutes as a full
labelled permutation with q, write p=p'a. Then p q r = p' q (a r).
The new route costs at most the old cost. It either has lower cost,
fewer runs, or the same cost and run count with a shorter first changed
run. Every case contradicts the chosen representation. Thus every
internal transition p -> q (one followed by another run on p's board)
has R(p) intersect C(q) empty, where R is the set of right-descent
faces and C is the set of opposite-board faces commuting with q.
Commuting with one sign implies commuting with its inverse.

For each board the native profile counts actions by (price, R, C).
The DP appends runs subject to this condition, leaving the final
transition unconstrained by sliding. It sums tuples, so duplicates
only increase the upper bound. There are 12 frames and two starting
boards. The denominator is the native fixed-frame legal-product
census 376,897,600,550,338,560,000,000. The profile and census are
computational premises.

| Budget | At most runs | Upper bound |
| --- | --- | --- |
| 23 | 4 | 0.792414% |
| 23 | 5 | 20.257953% |
| 23 | 6 | 206.533556% (inconclusive) |
| 21 | 6 | 5.194888% |
| 21 | 7 | 23.587012% |

These are upper bounds on coverage by the specified run language,
not distance exclusions for unrestricted paths. At 23, more than
50% of the fixed-frame population requires at least six runs in
any <=23 solution, if such a solution exists. At 21, more than
50% requires at least eight runs in any <=21 solution.

The separate whole-action commutation experiment checks all
308,737 nonidentity commuting A/B action pairs by splitting the
60 sites into corners, edges and two center palettes. Adjacent
commuting full runs can be swapped and merged when there are at
least three runs. Counting only disjoint noncommuting pairs is weaker
than the sliding bound. Its price matrix remains available for reuse.
No global positive coverage is implied.

## Reproduce

From `lower/h200`:

```sh
python3 -B global_checker_run_frontier.py
python3 -B global_checker_run_frontier_audit.py
python3 -B global_checker_run_commuting_pairs.py
```

The depth-four audit independently enumerates full labelled actions
and checks the minimum-cost/minimum-run/lex choice. The commuting-pair
test checks shallow pairs directly in the 60-site model. Neither
calculation has a new Lean linkage.
