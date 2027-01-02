# Union of charged routes and unrestricted short run counts

For a route with k nonidentity alternating checkerboard runs, let
E = Σ max(0, d_i − 3), where d_i is the exact labelled subgroup price
of run i. Include every goal frame and both starting boards.

At 23 turns, the union of routes with k + E ≤ 9 and routes with k ≤ 5
reaches at most 306,797,318,221,770,752,580,132 fixed-frame states,
or 81.4007087797299% of the legal-product census. Hence at least
70,100,282,328,567,807,419,868 states (18.5992912202701%) require
both k ≥ 6 and k + E ≥ 10 in every ≤23 route, if one exists.

At 21 turns the same union has upper bound 27,357,405,057,626,946,720,948
(7.258577666103524%). The broader union of k ≤ 5 and k + E ≤ 10 has
upper bound 199,172,062,958,568,938,210,484 (52.845139546588186%).
The corresponding score-10 bound at 23 exceeds the population and is
inconclusive.

## Accounting

First take the score ≤9 upper bound from
`global-checker-run-excess.md`. For endpoints not already in that
language, normalize a route in the unrestricted ≤5-run language by
minimum cost, then fewest runs, then lexicographic run prices. Its score
must exceed 9. Count only tuples with score >9 surviving the safe slide
tests. This contributes at most 76,388,207,661,277,414,315,056 additional
tuples at 23. The sum still allows duplicate endpoints across tuples and
frames. It is not an exact union of physical states.

For score ≤10, an endpoint outside the preceding union needs k ≥ 6
and k + E = 10. Its least attainable excess e is therefore in 0,...,4.
Normalize within k ≤ 10−e and excess ≤ e. If normalization lowers
excess, it belongs to an earlier bucket. If it lowers k while retaining
excess, it belongs to the score ≤9 language. Thus only the exact
(k,E) = (10−e,e) buckets need be counted. Their sum is added to the
preceding upper bound. At 21 this is useful; at 23 it is too large.
The slides and price assumptions are those of the run-excess bound.

The DP uses native exact subgroup prices, commutator masks and a
native legal-product census. These are computational premises. A shallow
full-labelled-permutation audit checks the union inequality through
four moves with a smaller price threshold. No global reachability or
distance-24 witness is established.

From `lower/h200` reproduce with

```sh
python3 -B global_checker_run_excess.py
python3 -B global_checker_run_union.py
python3 -B global_checker_run_union_extend.py
python3 -B global_checker_run_union_audit.py
```
