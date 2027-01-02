# Union obstruction for short alternating runs

This bound ranges over all edge trits, all physical actions on each
checkerboard, both starting boards and 12 goal frames. A run is a
nonidentity checkerboard action priced by its exact subgroup distance.
The route language caps each run at L turns and at most k runs.

Choose a minimum-cost route in this language for a given endpoint, then
the fewest runs, then lexicographically smallest run-length vector.
For consecutive p,q,r, write R(p) for the right-descent face mask and
C(q) for the opposite faces commuting with q as labelled permutations.
If |r| < L and either |p| ≥ 2 or p is the first run, a commuting
descent can slide from p into r when it cannot cancel an interior
one-move r. For an interior r of length one, require the descent face
to differ from r's face. At the final r this restriction is unnecessary.
The cap remains valid. Cost decreases, run count decreases, or the
length vector decreases.

At the final triple, if |r|=1 and |p|<L, the face of r cannot commute
with q. Moving it left into p removes the final run. If p has one move and a predecessor, also require its face to
differ from r's face, to avoid a cancellation merging neighbors. This
test is applied only when counting an endpoint, not when extending a
partial route.

The DP records total price, the last two run prices, the previous
right-descent mask, and the last run's commuting and right-descent masks.
It counts surviving tuples, so multiple tuples for a state only enlarge
the bound. The input profiles come from exact native subgroup BFS and
full labelled commutation tests. The population is
376,897,600,550,338,560,000,000 fixed-frame states under the native
legal-product premise.

| Budget | Run cap | At most runs | Upper bound |
| --- | --- | --- | --- |
| 23 | 3 | 9 | 40.302760% |
| 23 | 3 | 10 | inconclusive |
| 23 | 2 | 13 | 90.247073% |
| 23 | 2 | 14 | inconclusive |
| 21 | 3 | 11 | 82.812058% |
| 21 | 3 | 12 | inconclusive |
| 21 | 2 | 15 | 65.164355% |
| 21 | 2 | 16 | inconclusive |

For instance, a state outside the ≤9-run, ≤3-per-run language needs
either more runs or a longer run in a 23-turn solution, if it has one.
This is not an exclusion of unrestricted solutions. The upper bounds
cannot be added across overlapping route languages. No new solves or
Lean linkage are claimed.

The figures supersede the earlier commit, whose slide test allowed an interior one-move run to cancel and merge its neighbors.

Reproduce from `lower/h200` with
`python3 -B global_checker_all_short.py` and
`python3 -B global_checker_all_short_audit.py`. The latter independently
checks the slides on minimum-cost/fewest-run representatives of all
labelled depth-four endpoints in each capped language.
