# Charged transfer of the diagonal atlas

The source is the recorded ABABAB atlas at fixed edge
`201b18231c1d1e1f1a212219`, named slice 12, frame 0. Its diagonal
recipe union contains 15,856,667 states at 21 and 118,001,676 at 23.
See `global-checker-six-diagonal.md` for the conditional native count.

For each of the 288 side-preserving paired symmetries, apply it to the
source projection, append each of the 241 words of length at most two
with no consecutive same-face moves, and canonicalize the fixed-side
palette to a named representative using a second paired symmetry. The
24 named palettes have disjoint orbits of size 288. The latter action
also transports the edge. Retain one cheapest route per literal
`(slice, edge)` bucket, excluding the original bucket. All symmetries
send goals to goals and conjugate all 16 moves. Thus a source word of
cost at most 21 yields a solving word of cost at most 23 in each bucket.
The transformation is injective on full states. Distinct buckets are
disjoint by their fixed physical edge or palette.

Six new buckets occur, one each on slices 6, 10 and 17 and three on
slice 12. Every retained route costs two. There are 95,140,002 distinct
transferred states and 213,141,678 including the original 23-turn atlas.
These are exact counts for the selected images, conditional on the native
source count and legal-state model. Other routes can reach additional
states, even in the same bucket. Overlap with other historical catalogues
has not been measured. No complete named slice is certified.

The JSON records all retained routes. Symmetry indices refer to the
side-preserving subsequence of `model.group_actions()` in its native
enumeration order. `pre` acts first, then `extension`, then the inverse
of `inverse_post_of`. The program checks goal and move conjugation for
all 288 actions and physically dual-replays four source words and all
24 corresponding transfers. Runtime was 2.222 seconds including setup,
projection enumeration and replays on the local machine. The script
does not enumerate the source state union again.

    python3 global_checker_six_transfer.py

The short-extension route is not a credible whole-slice strategy at this
yield. It does not exclude longer charged extensions, other source atlases
or adaptive full-state constructions.

## Upper bound for the same source and charged short transfers

The projection scan also found 1,728 matching side-preserving routes of
cost two, no routes of cost one, and 288 of cost zero. The named palettes
have trivial side-preserving stabilizers, so the post-canonicalization is
unique. All zero-cost routes return the original source bucket and act as
the identity after canonicalization. Counting every cost-two image
separately gives at most

    118001676 + 1728 * 15856667 = 27518322252

states across the named slices. This is an upper bound on the union, even
if different routes in one bucket cover disjoint states. The six retained
images above give a lower bound.

For side-swapping transfers, allow all 288 swapping actions, 241 charged
extensions and 24 target palettes. For a fixed action, extension and
target palette, the source opposite palette is uniquely determined, since
the moves preserve the two center site sets. The source edge is fixed,
and there are at most 11,520 corner actions. A final side-preserving
canonicalization can be absorbed into the initial paired action and
conjugated extension. Thus the side-swapping contribution is at most
`288 * 241 * 24 * 11520 = 19189923840` states, even granting all prices.
The combined upper bound is 46,708,246,092 states across all named slices,
less than 0.00000459% of one named slice. This bound applies to explicit
additive charging of up to two extra moves from this one atlas. It does
not cover seam shortening or variable source atlases.
