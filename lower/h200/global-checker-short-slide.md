# Capped short-run obstruction

For a route with at most k alternating checkerboard runs, each of priced
length at most 7, choose minimum cost, then fewest runs, then the
lexicographically smallest run-length vector, **within this capped
language**. A run has its exact labelled subgroup distance as price.

For three successive runs p,q,r, let R(p) be the right-descent faces of p
and C(q) the opposite-board faces commuting with q as labelled actions.
If |p| >= 2 and |r| < 7, then a descent in R(p) ∩ C(q)
can be slid across q unless r is an interior one-move run on the
same face. That case can cancel r and merge its neighbors. Otherwise slide
a descending final move of p across q to the start of r. The first run
remains nonempty, the last has capacity for the extra move, and no run
cap is violated. A shorter route contradicts minimum cost; at equal cost
the run count cannot rise and the length vector decreases. The conditions
|p| >= 2 and |r| < 7 are essential to this argument.

The DP counts compatible action tuples, not distinct states. It includes
12 goal frames and both initial boards. Its denominator is the native
fixed-frame legal-product census 376,897,600,550,338,560,000,000.
For budget 23, at most five such runs cover at most 15.716322% by this
count. For budget 21, at most seven cover at most 24.052883%. These
bounds concern this capped grammar alone. The previous unrestricted-run-
length slide bound is stronger for some rows. Neither is a distance
exclusion for unrestricted paths. At eight short runs for budget 21 the
tuple bound is 82.916387%; by nine it is inconclusive. No new solved
states are claimed.

These figures supersede the earlier boundary-unsafe slide calculation.

Reproduce with `python3 -B global_checker_short_slide.py` and
`python3 -B global_checker_short_slide_audit.py`. The latter checks the
normalization condition on all 37,665 labelled depth-four endpoints.
Prices and legal-product census remain native computational premises.

A separate two-turn-suffix slide experiment
`python3 -B global_checker_run_slide2.py` gives exactly the same rows as
the earlier single-generator slide bound. The only opposite actions of
length at most two commuting with any run are signed individual faces,
as checked in its native profiles. It does not strengthen the bound.
