# Uniform corner-bank anchor obstruction

The shared-bank criterion in `WholeSliceCornerBank.lean` asks for a
corner-zero anchor at each canonical palette/edge base. The physical
inventory of these anchors is 88,519,495,680,000 distinct states.
`UniformAnchorCapacity.lean` proves their distinctness using
`base_coordinates` and constructs the inventory without evaluating it.

Every state within ten turns has a reverse path from one of twelve
goal frames. The checked reduced-word capacity is at most
4,272,068,750,412 frame/word pairs at depth ten. This is less than the
inventory. Hence `no_ten_turn_anchors` rules out a ten-turn anchor
supply for every base.

Consequently `no_long_uniform_word` rules out the particular
corner-zero anchor interface at budget 23 whenever any shared bank
word costs at least 13 turns. A single such word forces every anchor
to have price at most 10. This applies to the shared uniform or
guarded bank interfaces, irrespective of their separation proofs.

The result does not rule out different anchors for different corner
indices, variable priced words, paired transports, or an alternative
choice of base representatives and budgets. It also does not prove
that a bank with maximum word length 12 is sufficient.

## Check

With the project library and the dependencies of
`WholeSliceCornerBank` on `LEAN_PATH`, compile these serially using
Lean 4.37.1.

```sh
lean -j1 -o /tmp/SerialCapacity.olean upper/construct23/SerialCapacity.lean
lean -j1 -o /tmp/UniformAnchorCapacity.olean upper/construct23/UniformAnchorCapacity.lean
```

Include the output directory on `LEAN_PATH`. Both obstruction theorems
use only propext, Classical.choice and Quot.sound.

## Arbitrary representatives

`no_ten_turn_base_representatives` proves the same obstruction even
when each base may choose any physical representative, including any
corner. `no_long_shared_bank` therefore rules out long shared words
even with that freedom. Distinct bases force distinct representatives.
Different anchors for different corner indices remain possible.

## Variable tails

`no_small_tail_catalogue` allows a different physical anchor and a
different catalogue tail for each canonical base. Even granting every
anchor reachable within ten turns and arbitrary tails of at most twenty
distinct catalogue entries, the resulting capacity is at most
85,441,375,008,240 states. This falls short of the
88,519,495,680,000 distinct bases. At least 21 catalogue entries are
necessary under this model. The bound ignores collisions and tail costs,
so 21 is not a sufficiency result. The theorem allows arbitrary corner
choices. Paired transports or other operations must be included and
charged separately in any application.

## Priced tails and base preservation

`priced_catalogue_obstruction` uses the actual length of each tail.
Its optimistic capacity is the sum, over catalogue entries w, of
12 × capacity(23 − length(w)). Repeated endpoints are overcounted.
If that sum is below the number of canonical bases, the catalogue
cannot supply one representative per base.

`no_base_fixed_long_tails` gives a stronger obstruction for tails
that preserve every physical base. If each tail costs at least 13,
the prefix must be within 10 turns. Such tails cannot change the
base, regardless of how many are available. This is a conditional
physical theorem. Applying it to a concrete bank requires proving
the bank's base-preservation premise.
