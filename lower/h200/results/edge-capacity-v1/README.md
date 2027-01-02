# Capacity obstruction for the selected edge-factor architecture

Consider one chosen shortest outer edge-projection path per full edge
arrangement, one middle scramble fixing all edges, and one of the 225
corner paths. Also permit the separate frozen center-conjugate bank as
the middle scramble. These results bound the number of possible
fixed-frame states of this architecture, even if all outputs are
distinct.

A scramble of length ≤2d splits as x followed by the inverse of y,
with both halves of length ≤d. If the scramble fixes edges, x and y
have equal edge projections. Each half can be normalized without
increasing length using same-face reductions and ordered swaps of
commuting moves. The local identities are checked against all
60 labelled sites. Every rewrite decreases length or the face-first
lexicographic order, so normalization terminates. Thus the histogram of
equal-edge pairs of trace-normal halves overcounts the possible middle
scrambles at each cost. It includes identical halves and duplicate
endpoints. Convolving it with the edge-distance histogram and corner
cost histogram gives an optimistic bound. Add the separate frozen
center bank without subtracting overlaps.

| Middle bound | Fixed-frame capacity upper bound | Fraction of all full symmetry classes, at most |
|---|---:|---:|
| 12 | 109,371,154,792,031,806 | 0.01672% |
| 14 | 3,013,516,269,949,948,126 | 0.4606% |
| 16 | 18,587,459,104,305,564,142 | 2.8407% |

Each fixed-frame state intersects at most one full symmetry class.
The denominator in the last column is the separately computed
654,336,112,126,691,174,304 full classes. Even symmetry closure cannot
increase the number of classes represented by the selected set.
The bound does not apply to unrestricted 23-turn scrambles, multiple
outer witnesses per edge, or arbitrary corner corrections.

The depth-16 calculation stores the ≤7 half paths and a dense
239,500,800-entry uint32 histogram for depth 8, rather than storing all
970,804,224 depth-8 paths. The native count and legal-state census are
computational inputs. The arithmetic on the frozen histograms is
kernel-checked in `InvariantFactorCount.lean`.

```sh
python3 -B lower/h200/global_checker_edge_capacity.py --half-depth 8 --output /tmp/cap16.json
(cd lean && lake env lean Fto/Lower/InvariantFactorCount.lean)
```
