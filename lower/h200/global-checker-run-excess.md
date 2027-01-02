# Charged obstruction for many short alternating runs

For an alternating route let d_i be the exact labelled subgroup distance
of its i-th nonidentity run. Write E = sum_i max(0, d_i - 3) and k for
the number of runs. Consider all routes of total turn cost at most T
with k + E ≤ 9, in either starting order and any of the 12 goal frames.
No individual run is required to have length ≤ 3.

At T=23 the number of fixed-frame legal states reachable by this language
is at most 230,409,110,560,493,338,265,076, or 61.13307970760611% of
376,897,600,550,338,560,000,000. Thus at least 38.86692029239389%
require k + E ≥ 10 in every ≤23 route, if such a route exists. At T=21
the corresponding upper bound is 24,728,193,736,604,760,835,572,
or 6.560984654849787%. These are upper bounds, not solved-state counts.
The latter comparison uses the same fixed-frame population, not a named
slice or the number of symmetry classes.

## Counting argument

For each e=0,...,8 consider the larger language with at most 9-e runs,
total excess at most e, and turn budget T. Every nonempty route in the
original language belongs to at least one such language. Assign each
reachable endpoint to the least e for which it belongs. Choose a
minimum-cost route in that language, then the fewest runs and then the
lexicographically smallest run-price vector. If the chosen route has
excess less than e, the endpoint belongs to an earlier language, since
9-e ≤ 9-e' for e' < e. Consequently its excess is exactly e.

For three consecutive actions p,q,r, a right descent of p that commutes
with q can be transferred to the front of r. This replaces the prices by
at most d_p-1 and d_r+1 before removing or combining any runs. The DP
forbids this slide only when the resulting excess upper bound is ≤ e
and no interior cancellation can merge neighboring runs. In particular,
p must have at least two moves or be the first run. For an interior
one-move r, require a commuting descent on a different face from r, so
the new r cannot be the identity. At a final r no successor can merge.
For a final one-move r commuting with q, also consider moving it into
p. If p is interior and has one move, require its face to differ from r's
face. The excess upper bound must again be ≤ e. A valid slide contradicts
minimum cost, fewest runs, or the lexicographically smallest price vector.
Combining or shortening runs cannot increase excess in the cases used
here. The DP counts all tuples surviving these necessary conditions,
including multiple tuples for the same state. Its exact-excess-e totals
for k ≤ 9-e upper-bound the endpoints assigned to e. Sum those totals,
then add the 12 empty routes. This sum is an upper bound even with
cross-bucket or cross-frame overlap.

The profiles use native exhaustive subgroup BFS and labelled permutation
commutation. The census assumes the native legal-product characterization.
The DP and census are computational evidence, not a Lean proof. The
shallow audit checks the slide conditions on labelled depth-four
endpoints. It does not independently verify all depth-23 counts.

Reproduce with `python3 -B global_checker_run_excess.py` and
`python3 -B global_checker_run_excess_audit.py`. Exact bucket totals
and alternative budgets are in `results/global-checker-run-excess.json`.
