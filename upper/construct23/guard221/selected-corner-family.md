# Selected-slice corner certificates

Two four-turn entrances from solved, [8,9,8,1] and [9,0,1,0], land
in the same literal selected slice (223 row 6, color orbit 0).
The existing expanded corner bank contributes 161 words of length
at most 16, each fixing every labelled site 24 through 59.
Appending any such word therefore keeps the selected side unchanged.
Reversing the complete word solves the resulting full state in at
most 20 turns.

`GuardExpandedCornerFamily.lean` checks the words, both entrances,
full-state solutions and distinctness of all 322 literal states.
`images_covered` extends the certificate to every paired image using
the physical symmetry theorem. The native count in
`expanded-corner-count.json` finds 185,472 distinct 60-site states,
with trivial stabilizers for the 322 representatives and no overlap
between the two sets of images. Reproduce with

    python3 count_corner_family.py MODEL_JSON ../GuardExpandedCornerFamily.lean

Run from this directory. The native count is separate from the Lean
soundness proof. The image set may overlap earlier certificate
inventories. No net global novelty is claimed. This is a tiny subset
of the selected-slice obligation, and it does not prove a uniform
20- or 21-turn bound on any full slice.
