# Overlapping arrivals in one B orbit

`OrbitUnion` handles a case excluded by the distinct-orbit
separator in `PricedSeamForest`. If several anchors are
B-connected to one legal root, reindex each endpoint in the root's
physical B inventory. The reindexer is a bijection.
`rekey_eq_iff` proves that equal keys are exactly equal physical
states. This remains true with repeated center colors.

The merged list removes duplicate root keys. `states_mem` gives
exact membership in the union of the supplied arrivals.
`certified` transfers each original price to the physical state
and proves legality, the requested bound, and no double counting.
`count_bound` bounds its length by the sum of input list lengths.
`complete_count` shows that one full arrival fixes the union size
at 933,120 even if arbitrarily many other arrivals overlap.

The choice-based `rekey` is a logical specification. It does not
provide a cheap implementation or a new short path in the root
frame. `supplied_rekey` allows an independently implemented
reindexer once full physical equality is proved. Original arrival
prices remain attached to their receipts. The connected-root
hypothesis is essential. Distinct B orbits can instead be separated
using the invariant in `PricedSeamForest`.

Build after `CostedPrefixBall` and its dependencies, serially

    lean -j1 -o "$OUT/OrbitUnion.olean" upper/construct23/OrbitUnion.lean

The reported theorems use standard axioms only.
