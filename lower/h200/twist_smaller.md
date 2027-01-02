# Probing from the smaller midpoint bucket

This experiment measures possible lookup savings. It does not change
the packed worker or certify any lower bound. The rule also works on
unrelated starts with a common symmetry-invariant goal set.

## Rule for two balls

Given left and right full-state balls, quotient each by the same group
of 576 move-preserving symmetries. A single start can be replaced by
its orbit because the solved-frame goals form an invariant set. A path
from any transformed start pulls back to the original start. Use
cumulative balls or handle shorter distances separately. When the
two sides differ, the side identifier belongs in the bucket key.

Project a canonical state onto its edge class E, or onto its edge and
corner class (E,C). The existing packed order minimizes edges, then
corners, then centers, so canonicalization of those projections needs
no center information. For a proposed move followed by an edge
transporter, minimize the resulting corner rank under the destination
edge stabilizer. For the six-twist single-ball test also apply the
central flip before that minimization. For two ordinary balls omit it.

Let n(A) count full representatives in projected bucket A and h(A)
be the stabilizer size of the projected row. For edges only use the
edge stabilizer. For edge and corner together count the edge
stabilizers fixing that corner rank. Skip a link if either bucket
is empty. For each remaining pair probe only from the smaller value of
h(A)n(A), breaking ties by a fixed bucket identifier. Retain all links
on a self-pair. For a zero-turn self-ball twist check, compare x with
its normalized flip and probe only if x is no larger.

Each directed crossing reverses by inverting the move, followed by
renaming into the reverse source's canonical coordinates. For the
twist the flip also commutes with moves and symmetries and squares to
the identity. Hence neither direction is privileged. Write d(A,B)
for the number of move letters taking one representative of A to B.
Counting directed crossings in both directions before quotienting gives

    (576 / h(A)) d(A,B) = (576 / h(B)) d(B,A).

This proves the chosen side minimizes d(A,B)n(A) versus d(B,A)n(B).
Any consistent total ordering is sound. The weighting is for cost.
When the source is not the twist there is no general way to get both
balls from a single ball.

## Measurements

Run `python3 -B lower/h200/twist_smaller_shell.py`. The instrumented
check computes both sides for comparison and exercises the packed
worker's two seeded positive controls. The counts represent downstream
full-key membership probes, excluding the cost of projection tests.

| Shell | Edge-index probes | Smaller edge | Smaller occupied edge + corner |
|---:|---:|---:|---:|
| 4 | 1,892 | 1,400 | 2 |
| 5 | 31,174 | 22,137 | 65 |
| 6 | 525,887 | 342,066 | 1,713 |

At radius six the separate zero-turn test goes from 120,275 to 106
after checking corner occupancy and ordering the flip. The observed
corner sparsity should not be extrapolated to radius 10 or 11. For
larger searches, sorting the packed rows by their high corner field
lets the worker skip whole source runs before transforming any centers.
A run offset table costs additional memory.

## Twist edge-only bound

Run `python3 -B lower/h200/twist_smaller.py`. The dynamic program counts
normal words ending in each edge orbit by alternating opposite-face
runs. It checks all directed edge multiplicities above. The 48 actions
fixing the solved frame act on normal words by renaming then ordering
the two letters of each double run. The program counts fixed words
of each nonidentity action by another run recurrence. If W(E) is the
number of normal words ending in E, the number of shell states there
is at most (W(E)+F(E))/48 by Burnside, where F(E) counts these extra
fixed words. This holds because every shortest state orbit has a
normal witness starting at solved.

Compare the two orientation rules on W(E)/48 as a proxy. For an upper
bound on the optimized probe count, choose the proxy's orientation,
then allow 16 extra probes per unit of the global correction sum F/48.
A zero proxy implies an empty shell bucket. Optimizing on actual shell
sizes can only do better. The figures omit zero-turn queries.

| Radius | Edge-index proxy | Smaller-edge proxy | Smaller-edge ceiling |
|---:|---:|---:|---:|
| 10 | 27,201,895,382 | 21,306,753,046 | 21,306,756,630 |
| 11 | 351,389,297,454 | 297,695,257,361 | 297,695,257,361 |

Proxy counts are rounded down and may exceed the actual probe counts
because of word collisions. The ceilings apply to the unmodified twist
shell populations, independently of such collisions.
