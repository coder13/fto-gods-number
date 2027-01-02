# Corner and edge projection

Forget all centres, retaining the 11,520 corner actions and the
239,500,800 even edge permutations. The resulting fixed-frame domain has
2,759,049,216,000 states under the existing legal-product census. The goal
set consists of the 12 frames. A full solution projects to a solution of
this problem, so projected distances are lower bounds.

The native BFS canonicalizes under the 576 checked goal-preserving paired
actions. It counts the size of each orbit using the stabilizer of the
corner and edge action. The independently enumerated unquotiented BFS
checks the first three layers. The full depth-eight layer has 17,818,056
orbits and mass 10,262,879,916. The cumulative mass is 11,179,831,068.
The Burnside count of the whole projection is 4,790,107,248 orbits.

A shortest path to any point at distance 9 or 10 has a prefix at
distance exactly 8. Choose a trace-normal shortest path. From its
eighth move there are at most 195 normal suffixes of length 0, 1 or 2,
including the empty suffix. Therefore the radius-ten mass is at most
2,002,178,534,772. At least 756,870,681,228 projected states (27.4323%)
require 11 or more projected turns. This does not show that any state
requires 24 full turns. The product census, native BFS and suffix counts
are computational; the coordinator independently checked the Burnside
and suffix arithmetic and reproduced the shallow layers.

The fixed-prefix sample has 117/128 roots outside the radius-eight
projection. The existing gates pass 26 of those roots at budget eight,
and the projection rejects 25 of those 26. On 1,024 four-turn
continuations it rejects 132 of 135 baseline passes. However, exact
8+4 projected membership accepts all 128 roots at budget 12. This gives
no new full-state solutions. The search value is limited to late gates,
and the depth-eight construction uses a large transient hash set.
All 72 planted paths and 72 symmetry images passed the extension control.

Reproduce from the repository root with fresh output paths

    python3 -B lower/h200/global_checker_corner_edge_quotient.py --depth 8 --output /tmp/corner-edge-ball.json
    python3 -B lower/h200/global_checker_corner_edge_capacity.py /tmp/corner-edge-ball.json > /tmp/corner-edge-capacity.json

For the optional comparison, prepare the baseline and ordinary descent
mask as described in results/cross-palette-v1/README.md, then run

    python3 -B lower/h200/global_checker_corner_edge_compare.py /tmp/corner-edge-ball.json /tmp/baseline-new /tmp/descent-new /tmp/descent-new.json /tmp/corner-edge-compare.json

The generic projection lower-bound theorem is in ProjectionDistance.lean.
The concrete native BFS and orbit accounting are not linked to that theorem
by a complete Lean proof. LayerExtensionCapacity.lean checks the generic
inventory bound and deficit argument and the numerical arithmetic, given
the native census inputs.
