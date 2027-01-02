# Capacity of fixed 13 + checkerboard certificates

The [packed certificate](global-checker-packed.md) starts with two
scrambles of at most 13 turns, aligned by a nonexceptional checkerboard
route. It then covers every continuation in that checkerboard subgroup.
Even ideal use of this particular certificate cannot cover the puzzle.

## Count the possible roots

Work modulo the 12 free site rotations. Every rotation preserves each
of the two checkerboards. An entry from any solved frame can therefore
be rotated back to a scramble from the fixed solved frame, with the
same length. Let P be the number of normal scrambles through depth 13.
Same-face turns can be combined or deleted, and commuting opposite
faces can be put in increasing face order. Choosing the shortlex least
scramble gives a normal representative of every reachable state.

The counts at depths 0, 1 and 2 are 1, 16 and 208. At each depth
from 3 onward the count is 12 times the sum of the preceding two.
The [native checker](global_checker_fixed13_ceiling.py) independently
counts the grammar using last-move transitions. It obtains
P = 380,001,797,278,497.

The full-site B subgroup has 933,120 elements. The A subgroup is
conjugate to B. An orbit under either subgroup contains at most
933,120 positions modulo free rotations. Counting both sides and
allowing every prefix gives at most

    2 P × 933,120 = 709,174,554,153,022,241,280

positions, or 2.257932828% of the 31,408,133,379,194,880,000,000
positions modulo rotations. This is an upper bound on this method's
coverage, with all overlap ignored.

## Charge two roots per certified orbit

The two-entry criterion requires two distinct normalized roots in
each certified side orbit. To see why, write the original entries as
x' = frame(r) followed by u and y' = frame(t) followed by v.
The aligned B route d satisfies x' followed by d = y'. Normalize each
entry by its own inverse frame rotation, obtaining x and y. They
belong to the same orbit under B and free rotations. If x = y, the
conjugated route on the edges must equal the relative frame rotation:
the edge labels are distinct. The B edge subgroup has order 81 and
meets the frame rotations only at the identity. The relative frame
is therefore the identity. The route must now fix x.

The B corner projection has 11,520 elements, with 11,520 distinct
images of the solved corner colours. All native turns have their
corner projections in this group. Its action on the legal corner
orbit is free. A nonexceptional corner action is nonidentity on the
corner sites by the [Lean tip linkage](../../lean/Fto/Algebra.lean).
It cannot fix x. The same argument applies to A, using its own
projection. Thus x and y are distinct.

There are at most 2P side-labelled root incidences. Each certified
side orbit uses at least two, and each incidence belongs to only one
such orbit. At most P side orbits can be certified. Their union is
bounded by

    P × 933,120 = 354,587,277,076,511,120,640

or **1.128966414%** of the position census. The [Lean incidence
lemma](../../lean/Fto/Lower/GlobalCheckerFixed13.lean) checks the
two-incidences-per-orbit count and the arithmetic. The group and
orbit facts are checked by the native program, including a full-site
subgroup BFS when requested. The geometric interpretation of the
native census remains a separate proof obligation.

The 576 puzzle symmetries split into 288 preserving the two sides
and 288 exchanging them. Both sides are already included above, and
the full set of prefixes is closed under these actions. Symmetry
cannot multiply this global bound. This is a bound on fixed 13-turn
entries with one checkerboard continuation. It does not rule out
variable splits or alternating continuations.

## Exact sample deduplication

The [deduplication driver](global_checker_block_dedup.py) and
[native join](global_checker_block_dedup.cpp) test full 60-site
equality after a subgroup action, a frame rotation and a
B-preserving symmetry. The edge projection finds candidate
transports. The corner projection identifies the unique possible
subgroup action for each edge choice. The full state is then checked.
The driver independently replays each component-joining transport.

The 29,988 aligned sample blocks have 29,988 distinct native frame
classes and 29,987 classes under B-preserving symmetries. The
[result](results/global-checker-block-dedup.json) includes 359,880
matching transports. The [joining witness](results/global-checker-block-joins.tsv)
identifies the one merged pair by zero-based input row. A synthetic
control containing a subgroup move, a rotation and a symmetry
correctly merges all four roots. No comparison with the full
historical coverage union has been made.

From `lower/h200`:

```sh
python3 -B global_checker_fixed13_ceiling.py --full-subgroup
python3 -B global_checker_block_dedup.py \
  results/family-wave/mixed-aligned/receipts.tsv --control
python3 -B global_checker_block_dedup.py \
  results/family-wave/mixed-aligned/receipts.tsv --witnesses NEW_JOIN_FILE.tsv
```
