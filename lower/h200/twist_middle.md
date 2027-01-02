# Orienting the central turn of a 23-turn six-corner twist search

This is a counting experiment and a proposed search rule. It supplies
neither an exclusion nor a production worker. Run
`python3 -B lower/h200/twist_middle.py` to reproduce the counts.

## Rule

First test through 22 turns in the usual way. If a 23-turn solution is
needed, write a shortest one as X m Y with both halves of length 11.
Let E be the edge row immediately before m, and let Q be the nine
edge sites untouched by turn zero. Define K(E,m) as the lexicographically
least tuple on Q among images of E by the 36 symmetries taking turn m
to turn zero. Use the full group of 576 actions, including frame changes.

Keep m exactly when K(E,m) ≤ K(E,inverse(m)). On ties keep both.
Allow either ordering of commuting opposite faces immediately before
and immediately after m. Repeated faces at either boundary are still
impossible by shortestness. Use ordinary normal adjacency *within*
each half.

## Why this suffices

The symmetry maps used for K are permuted bijectively by changing
frame or coordinates, by group composition. Thus K is invariant under
simultaneously transforming the row and the turn. Either direction on
m's face leaves both keys unchanged, since the transformed move acts
only outside Q.

The six-corner twist flip commutes with every move and fixes every edge.
Reverse and invert the solution, apply the flip, and change the resulting
starting frame back to the twisted start. This gives another solution,
as in `Fto.Lower.Twist.reverse_solution`. Its central edge row is a
symmetry image of E after m. Its central turn is the corresponding
image of inverse(m). Hence the two keys exchange places. At least one
orientation passes the rule. This argument never rotates the word
cyclically.

After choosing the orientation, apply a symmetry fixing the twisted
start and sort commuting turns within each half. Neither operation
changes the comparison. The left half therefore admits the existing
six-pair and checked four-turn opening reductions. Normalizing the
whole word across the central boundaries could change m. The two
relaxations above avoid relying on such a normalization. Endpoint
pair ordering is another use of reversal, so blindly imposing both
tests could discard both orientations of a solution.

## Work bound

There are 416,888 edge classes. In 414,498 classes every face selects a
unique direction. Over uniformly weighted oriented edge rows the tie
rate per face is 0.08586%. To avoid assuming uniformity for search
prefixes, the program counts ties on actual normal words. Each maximal
run on one axis consists of one turn or one turn on each of its two
opposite faces, in normal order. Consecutive runs use different axes.
A dynamic program stores the canonical edge orbit and forbidden prior
axis, transporting the axis along with the edge row. Its terminal
weight is the number of tied faces. The program compares the first
four depths with a separate direct enumeration.

| Quantity | Count |
| --- | ---: |
| Normal 11-turn words N | 2,097,713,479,680 |
| Tied face incidences T over those words | 18,485,773,392 |
| Length-11 parents P in the 726 checked openings | 43,815,002,112 |
| Ordinary length-12 children | 566,449,251,840 |
| Upper bound on oriented length-12 children | 307,878,600,727 |

For clarity, normalize words by ordering each opposite-face run after
every symmetry. This is an action on normal words since the runs are
preserved. Every orbit under the starting stabilizer has at most 48
members and at least one representative in the checked plan. Indeed,
choose the lexicographically least normalized image. Any improvement
of its four-turn prefix by symmetry and commuting would improve the
whole image after normalization. The check through four verifies there
are no other equal-length normal site-action collisions. The number
of tied faces is invariant on each orbit.

Of the 14 turns on faces other than the previous face, at least seven
minus the number of tied faces are removed. This lower bound on
removals is nonnegative except at eight ties, where one may replace
it by zero. Summing over the checked parents removes at least
(7N − T)/48 turns. Consequently 14P − floor((7N − T)/48) bounds the
new child count, at least **45.64% fewer** than the ordinary plan.

A worker could precompute a 16-bit mask per edge orbit (833,776 bytes)
and use the existing edge transporter to map it to the current turn
indices. Equivariance means a tie in the edge transporter is harmless.
The bound is for depth-12 candidates before the Bloom test. It does not
include the through-22 test, lookup overhead, the relaxed depth-13
boundary, or later search. No runtime speedup is claimed.
