# Individual named-slice bounds for charged interleavings

This refines the unlabelled selected-union bound in
`global-checker-interleaved-projection.md`. It distinguishes named colors
that have the same unlabelled partition. It is a route-language veto,
not a claim about unrestricted distance.

For each side, the program enumerates the 369,600 named four-triple
palettes and quotients them by the 288 side-preserving paired actions.
There are 1,396 orbits. A paired action permutes both sites and colors;
its conjugation permutes the moves and preserves each checkerboard
distance. The transition histogram from any member to each destination
orbit is therefore the same. The program checks all 576 actions on
the move and frame sets. It prices H actions by their internal BFS
distances, and a normalized seam at zero or two turns. It starts at all
12 frames, includes all prefix words of the chosen length, and sums both
starting orders. The DP counts route tuples, retaining full-state
collisions. Summing the named orbits for the old selection reproduces
the earlier unlabelled DP exactly.

For each original named slice, its side-preserving palette orbit has
288 elements. The other 288 paired actions exchange sides. The resulting
two palette sets use complementary four-color sets. Under the native
legal-product census, the saturated population for one slice is
`(2*288*369600 - 288^2) * 11520 * 239500800`.
Side exchange, both starting orders and all frames give equal tuple
counts on the two sides. Twice the side-0 orbit count is thus an upper
bound on distinct covered states of that saturation. Subtract from the
saturated population, clamp at zero, then divide by 576 and round up:
the invariant route language transports every hole back to the
original slice, and its 576 images can account for at most 576 times
as many holes. This is a bound on each original slice separately.

At 21 turns, five alternating factors with seams of at most two turns
and no arbitrary prefix leave at least **29.1404%** uncovered in every
selected slice (slice 7 is the weakest bound). The 24 per-slice lower
bounds sum to 9,186,630,370,923,558,439 states, or 37.5365% of the
original 24 slices. With four factors and up to two arbitrary prefix
turns, every slice has at least 70.3954% uncovered (slice 12).
At 23 turns, four factors without a prefix leave at least 36.7921%
uncovered in every slice (slice 12). Five factors at 23, or five at 21
with one prefix turn, are inconclusive. The bounds do not measure
actual solved states or overlap with the historical witness inventory.

Reproduce from `lower/h200` with
`python3 -B global_checker_named_projection.py`. The run took 109 s
locally. `global_checker_interleaved_orbit_slices.py` provides the
coarser paired-slice check. All census and DP counts are native; the
legal-product census and physical group inventory are premises here.
