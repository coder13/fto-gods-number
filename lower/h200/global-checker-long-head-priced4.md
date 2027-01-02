# Priced short tails on long heads

A head is the route before the final nonidentity checkerboard run. The
family here has head price at least 17, final run price 1–4, and at most
k alternating nonidentity runs. Each run is charged its exact labelled
subgroup distance. Both starting boards and all 12 goal frames are included.

The projection and its assumptions are the same as in
global-checker-long-head-projection.md. Reuse the saved price-1/2 counts
through seven runs. The new DP retains head price and alternates priced
transitions on unlabelled center partitions. It adds exact final prices 3
and 4, then extends all four final prices to longer run counts. Divide
the all-frame mass by the target's 288-element named-palette orbit.
This gives an upper bound on distinct states, since tuples can collide.

At budget 21 the per-slice upper bounds for at most 6 and 7 runs range
from 8.020442–8.254837% and 47.821706–48.910926%, respectively.
At 8 runs the bound is already 191.536232–194.763666%, so it is
inconclusive. At 23 the seven-run bound is also inconclusive.

The earlier terminal bound leaves at least 56.1134% outside the
head-at-most-16 plus one-run family at budget 21. The sum of the
long-head seven-run upper and that family's upper leaves at least
7.2024% outside the union, conditional on the earlier bound. This is
weaker than the coordinator's newer 31.8543% joint complement bound.
Use the stronger bound; do not add the two complements. The projection
does not certify any full-state solve or exclude other 21-turn routes.

Reproduce in lower/h200 with python3 -B
global_checker_long_head_priced4.py and python3 -B
global_checker_long_head_priced4_audit.py. The audit compares shallow
full-labelled subgroup enumeration with the projected counts, including
final prices 3 and 4. The numeric census and subgroup tables remain
native computational premises.
