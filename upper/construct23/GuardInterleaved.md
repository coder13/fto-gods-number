# Interleaved anchor linkage

`GuardInterleaved.lean` supplies a separate soundness theorem for a charged
head, two checkerboard segments and an arbitrary middle. The existing
`GuardCostedTransport` single-tail interface does not directly price the
noncommuting middle. `priced_A_middle_B` and `priced_B_middle_A` price both
segments using shell witnesses. Each equality is evaluated on the complete
physical state at that segment's entrance. No interchange of the middle and
either segment is assumed. The resulting bound is
`head.length + d + mid.length + d' ≤ n`. The same-side versions are included.

For the short-anchor survey, instantiate the head with its actual solved-frame
word, the two segments with the left and right checkerboard actions and the
middle with the two native turns in execution order. Use the two shell hits at
their actual segment coordinates. The endpoint of this concatenation must
equal the intended full 60-site target. In the survey the head cost is zero
and the middle cost is two, so the two segment prices must sum to at most 19
for the 21-turn result. In the other direction, retain the complete head charge.

## Scope

The Lean theorem establishes physical soundness given shell hits and the
coordinate equalities. The survey's distinct-state count remains native:
its free-palette test, edge double-coset disjointness, and corner injectivity
are separate obligations. A kernel-linked count requires linking those
native identifiers and prices to the Lean coordinates, and proving the
product injective on each named slice. Counts from different anchors or
slices cannot be added without physical overlap accounting. The 24 named
families are not a full-slice or global proof.

Compile with the repository's Lean toolchain after building the imported
modules. The printed axioms for the new theorems are standard Lean axioms.

## Native physical control

`GuardInterleavedControl.lean` checks the frozen survey's slice-0 example
against the actual 60-site target, with the charged two-move anchor and
the A / two-turn middle / B split. It proves the target is within 21
by physical replay. Regenerate with
`python3 upper/construct23/make_interleaved_control.py` from the repo root.
The generator pins the survey SHA-256 and checks the unique split of the
recorded solution. The control proves one endpoint only. The general
priced theorem additionally permits replacing both segments by shell
witnesses; it does not certify the native census or supply its hits.
