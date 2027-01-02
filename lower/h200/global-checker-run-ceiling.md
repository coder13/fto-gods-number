# How many alternating checkerboard runs are necessary?

A run is a nonempty sequence of turns from one face class. A solution
with at most k runs can be represented as a product of at most k elements
from the alternating subgroups H_A and H_B. Replace each run by its shortest
scramble in that subgroup. This cannot increase the turn count.

Native breadth-first search on the corner and edge factors gives the same
subgroup distance histogram on both sides. At distances 0 through 11 it is
`1, 8, 48, 288, 1728, 9896, 51808, 220111, 480467, 166276, 2457, 32`.
The factorization and its full product are checked separately by
`family_wave_mixed_incidence_verify.components`. The solved-fixing symmetry
that exchanges the sides is checked by `global_checker_cross.swap_check`.

Let h_j be the number of subgroup elements at distance j. For exactly k
nonidentity factors, the coefficient of degree d in
`(sum_{j=1}^{11} h_j x^j)^k` counts tuples with total cost d. Each tuple
produces at most one position. Two choices of starting side suffice.
Summing coefficients through degree 23 and then over 1 through k, plus the
identity, gives an upper bound on the union. Repeated positions and
rotations can only lower it.

| Maximum runs | Upper bound on positions | Fraction of census |
|---|---:|---:|
| 3 | 815,484,247,886,983,459 | 0.00259642% |
| 4 | 251,272,863,672,712,877,219 | 0.80002483% |
| 5 | 6,783,024,195,561,284,519,843 | 21.59639389% |
| 6 | 75,597,565,275,082,077,816,739 | vacuous |

At least 78.40% of the census therefore cannot be reached in 23 turns
with five or fewer runs. This is a necessary condition for a solution of
that length. It does not establish that those positions have any 23-turn
solution. Arbitrary-turn phases are outside this bound.

Run `python3 -B lower/h200/global_checker_run_ceiling.py` to check the two
histograms and reproduce the convolution. The exact output is in the
adjacent JSON. `lean/Fto/Lower/GlobalCheckerRunCeiling.lean` independently
checks the arithmetic from the supplied histogram. The group histogram and
census remain native inputs to that Lean arithmetic check.
