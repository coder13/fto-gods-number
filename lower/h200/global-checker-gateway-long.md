# Costed capacity of longer gateway templates

Run `python3 -B global_checker_gateway_long.py` from lower/h200 with a
C++17 compiler. The frozen input is `results/gateway-lift-mask/cover2.json`,
from the balanced radius-two transfer. Its SHA-256 is
`38d4b50f87d51c914f8fd0379c2fb12e1a2f51b7b2c79f22670f84befab8db51`.
The output is `results/global-checker-gateway-long.json`.

## What is bounded

For each of the 262 selected *physical* unordered center partitions,
consider all legal full states with that partition. The native product
census gives equal fiber size
24,473,870,165,606,400,000 in the oriented state space. There are
15,400 partitions. These are physical partitions, not symmetry orbits.

Consider scrambles in H_i W H_j, where i and j can independently be A
or B, W has length at most d, and the full cost is at most 21. Each
outer factor is a full checkerboard group element charged its shortest
native cost. All twelve solved frames are allowed. The program counts
products with multiplicity. This is an upper bound on distinct states,
and supplies no full-state solutions by itself.

Absorb a first move in H_i into the left factor or a last move in H_j
into the right factor. Neither increases total cost. Among choices
with minimum middle length, choose the lexicographically first middle.
Its adjacent same-face moves and descending adjacent commuting opposite
moves can be removed. A nonempty middle starts outside H_i and ends
outside H_j. These reductions give at least one counted representative
for any reachable state in the original language.

The projected dynamic program retains the center partition and the
last face of the middle. The outer-group histograms retain the exact
full-site shortest cost for every projected action. It sums all locally
normalized middle spellings, allowing other collisions. The projection
of every solved frame is the same unordered partition, so the
per-root count is multiplied by twelve. The program checks the sum of
individual partition counts against the aggregate at four depths.
Physical transition controls and direct enumeration of short middle
spellings are included.

## Veto and limitation

With d=14, the aggregate upper bound is 95.3708% of the selected
full states. Individually, 261 of 262 partitions have upper bounds
below their full fiber size. The weakest partition is
`138.069.47a.25b` in the input's site notation. Its upper bound is
22,964,917,069,344,073,824 products, or 93.8344% of its fiber.
Thus the four-template family cannot cover the entire radius-two
selected region at cost 21 with middles of length at most 14.

At d=15 the weakest upper bound is 2.04335 products per required
state. This removes the counting veto. It gives no lower bound on
distinct coverage and does not certify any full fiber. Longer
middles, unrestricted extra runs, or a new construction remain open.
The balanced transfer can lift an independently certified fraction of
the selected physical states. None is newly credited here.

This is a native computational upper bound conditional on the physical
model, the checkerboard BFS and product census. No Lean theorem yet
links the full numerical computation to all legal puzzle states.
