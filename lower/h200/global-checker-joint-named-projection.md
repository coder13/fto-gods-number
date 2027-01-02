# Joint priced projection

At total 21 consider the union of the at-most-seven-run language and the
language with head price at most 16 followed by one arbitrary priced
checkerboard run. A route in the former either has head price at most 16
or has head price at least 17 and final price at most 4. Thus the union is
bounded by the sum of the low-head one-run count below and the named
long-head seven-run count in global-checker-named-head-projection.md.

For the low head, reduce consecutive turns on the same pair of opposite
faces to a block of one or two signed turns. Repeat if a block vanishes.
Opposite faces commute, and same-face products cost at most one turn.
The resulting axis blocks have different adjacent axes and cost no more
than the original head. If the last block contains a turn on the final
board, move that turn into the final board run. In a two-turn block the
other turn can be put first. Repeat until the head is empty or ends in a
single turn on the opposite board. The total cost does not increase.
The final subgroup action has shortest price at most 11.

The DP retains the last axis and the named center colors, quotiented by
the 288 side-preserving paired symmetries. It records mass at each head
cost through 16, separately tracking the allowed final singleton board.
The final run is priced using the full labelled subgroup table. Both
orders and all 12 goal frames are included. Divide target-orbit mass by
its size to get the exact number of projected tuples for the named
palette. Duplicate full states only loosen the upper bound.

At 21 the low-head count ranges from 41.770171% to 43.883904% of one
native named slice. Adding the priced long-head seven-run bound gives
a per-slice complement lower bound of 31.142031–34.384927%. The
coordinator's 31.8543% uniform bound remains stronger. No 23-turn
joint bound follows because the high-head tail cap would be six.

Run python3 -B global_checker_joint_named_projection.py in lower/h200.
The shallow control checks 20 named target counts by direct enumeration
of axis blocks and priced subgroup projections. The quotient and native
legal-product census remain computational premises. No Lean proof of the
numeric DP or full-state reach is claimed.
