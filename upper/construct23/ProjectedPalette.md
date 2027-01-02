# Priced multi-orbit certificate

`ProjectedPalette.lean` uses 15 explicit source words, each of length at most
five, followed by the physical B orbit and the five-turn access word. The
source words preserve the coordinates used by the selected slice's access
test. `source_cost` supplies the inverse word, `selected_at` proves the slice
condition, and `cost_at` charges at most 5 + 11 + 5 = 21 moves.

The separating invariant is the multiset of 12 correlated sticker pairs in
`ProjectedDouble.pairSite`. Each B generator permutes the site pairs together.
`signature_apart` thus rules out a B-only path when the multisets differ.
`source_apart` checks this condition for every pair of the 15 sources.
`points_apart` transports it through the common access word and selector,
using physical injectivity on legal states. `all_nodup`, `all_length`, and
`all_spec` give 13,996,800 distinct literal legal slice-12 states at cost ≤21.
This is a framed count. It establishes neither distinct symmetry classes nor
novelty against other certificates. The comparison with the external
projected-pack union and historical inventories remains open. No full slice is
claimed. The invariant is sufficient for separation, not a complete B-orbit
classifier.

`baseline_eq` identifies source 0 with the original fixed-head inventory.
`extra_nodup`, `extra_length`, `extra_spec`, and `extra_disjoint_baseline`
certify exactly 13,063,680 additional literal states relative to that one
933,120-state baseline. This difference does not account for other heads or
other historical certificates.

Build `ProjectedDouble.lean` and `ProjectedPalette.lean` serially using the
repository Lean toolchain and a `LEAN_PATH` containing their output directory
and `lean/.lake/build/lib/lean`. The final file prints its theorem axioms.
