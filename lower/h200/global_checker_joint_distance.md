# Coupled corner and edge projections

A multi-goal BFS retains all corners and the positions of the first k
named edges. The 12 goal frames are paired across the two projections.
It checks inverse arcs, visits every product vertex, and verifies the
distance inequality and a descending neighbour at every non-goal vertex.

| Named edges | Vertices | Maximum projected distance |
| --- | ---: | ---: |
| 3 | 15,206,400 | 8 |
| 4 | 136,857,600 | 9 |

Run from the repository root with
```sh
python3 -B lower/h200/global_checker_joint_distance.py --edges 3
python3 -B lower/h200/global_checker_joint_distance.py --edges 4
```
Histograms are saved in `results/family-wave/joint-corner-edge{3,4}.json`.
The four-edge run uses a distance byte and up to one four-byte queue entry
per vertex, plus graph and allocation overhead.

## Consequence for additive bounds

For this particular named four-edge subset, any nonnegative cost partition
between the joint corner/four-edge projection and the complementary
eight-edge projection has heuristic maximum at most 9 + 11 = 20 when the
combined cost per turn is at most one. The second ceiling follows by
extending any legal eight-edge placement to a legal full edge permutation
and projecting its ≤11-turn solution to the same frame. Each independently
minimized priced path costs no more than its unweighted length.

This limits that heuristic, even though the joint projection retains
corner/edge interactions. It does not bound full-state distance or establish
global coverage. The census is computational and has no new Lean
formalization.
