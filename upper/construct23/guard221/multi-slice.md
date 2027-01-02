# Shared corner bank across selected slices

The bounded search of solved-frame words through length five, excluding
adjacent same-face moves, found 26 distinct bodies matching literal
selected side slices. Their target rows are 3, 6, 7, 8, 9 and 10.
Each entrance is followed by one of the 161 body-fixed words of length
at most 16 in `GuardExpandedCornerFamily`.

`GuardMultiSliceCorners.covered` verifies the physical entry, unchanged
selected side, full-state reversal and cost at most 21 for every such
combination. `images_covered` transports the certificate under every
paired action. These are explicit constructive certificates for a small
subset, not a uniform bound on any entire slice.

The native count reports 4,186 distinct literal states. It also checks
that all 26 × 576 body images are distinct and every action is a site
and color permutation. Thus there are 2,411,136 distinct full-state
images under the pinned model. The numerical image census is native;
the physical soundness theorem is Lean checked. Overlap with other
research inventories is unmeasured, so this is not net global credit.

Reproduce with

    python3 count_multi_slice.py MODEL_JSON ../GuardMultiSliceCorners.lean ../GuardExpandedCornerFamily.lean

## Costed scope

The 26 entrances comprise two length-four and 24 length-five words.
The bank comprises the empty word and 160 length-sixteen words. The
literal concatenation histogram is 4:2, 5:24, 20:320, 21:3840.
Consequently 346 literal states have a certificate of at most 20 turns.
Their 199,296 distinct paired images are a subset of the 2,411,136
images certified within 21 turns. These are upper bounds on certificate
cost, not exact distances.

`covered_at` charges the actual entrance and bank word lengths. Its
premises require membership in the explicit entries and bank, and the
sum-of-lengths budget. The paired-image theorem uses the existing
physical symmetry transport. There is no premise that every state of a
selected slice arises from an entry. Extending this to a full slice
requires a constructive witness for each remaining body and corner,
or a proven covering criterion with charged transport. The image count
assumes the pinned native model agrees with the Lean site and color
actions; it has not been reconciled against other workers' inventories.
