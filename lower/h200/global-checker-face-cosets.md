# Edge-normalized search

The index-12 face subgroups in the [transversal study](global-checker-face-transversal.md)
have a concrete interpretation. In native site order, mask 61 fixes edge
site 28 and mask 95 fixes edge site 30. Mask 95 contains exactly the six
faces avoiding that edge. Mask 61 omits one more face that also avoids its
tracked edge.

The full labelled group G acts transitively on the 12 edges. The 12 free
rotations act regularly on them. The native Schreier certificates establish
that each subgroup H has index 12. Since H fixes its tracked edge e,
H is exactly the stabilizer G_e. The solved-colour stabilizer K fixes
every edge, because the edge labels are distinct. In particular K ≤ H.
The edge and rotation facts are checked in
[GlobalCheckerFaceCosets.lean](../../lean/Fto/Lower/GlobalCheckerFaceCosets.lean).
The index computation remains a native certificate.

Consequently G = H R, with a unique factorization h r for h in H and
r in the rotation group R. The map from K\\H to K\\G/R is a bijection.
Existence follows from G = H R. For uniqueness, if k h r = h' r',
then r and r' are in the same right rotation transversal class, since
k, h and h' lie in H. Hence r = r' and h' = k h.

## Exact move-budget equivalence

Choose a tracked edge label and rotate each state to put it at its home
site. The rotation is unique. For each physical move, rotate again to
restore the edge. The Lean theorem `normWithinIff` proves that reaching
a solved orientation within n normalized moves is equivalent to reaching
one within n ordinary moves. Its two directions construct scrambles of
the same length, using move conjugation by rotations. The normalization
therefore preserves the exact distance to the goal set.

For the native permutation model, a normalized generator is m r, where
r restores e. Twelve generators are ordinary turns of the six faces
avoiding e. The other four include a rotation. The checker verifies
inverse closure, order three, the usual opposite-face commutations, and
that changing the starting frame permutes the same 16 generators.
It also compares complete physical and normalized coloured balls through
depth three.

| Face subgroup | Ordinary generators of length 1 | Other generators with face-only distance >10 |
|---|---:|---:|
| 61 | 10 | 6 |
| 95 | 12 | 4 |

The distances in the last column are excluded through ten turns by
exhaustive 5+5 joins, both on full labelled permutations and on the solved
colouring. For mask 61, two of the six are ordinary turns of the omitted
edge-fixing face. A unit-cost conversion to the selected face moves is
therefore impossible for these generators.

The normalized and locally normal word volumes are still close at shallow
depth. Through depth five the exact normalized group and colour balls both
contain 486,001 elements, compared with 486,945 locally normal scrambles.
This reparameterization alone supplies no global speedup or diameter bound.

## First-return experiment

For mask 95, enumerate locally normal scrambles that leave the tracked
edge stabilizer and return to it for the first time. Compare the complete
permutation with the face-only ball through the same length. At lengths
3, 4, 5 and 6 there are respectively 40, 372, 4,028 and 44,144 such
scrambles. Of the length-six scrambles, 264 have a face-only replacement
of no greater length, and 120 have a shorter one. The length-five count
is 24 replacements and no strict shortenings. These are scramble counts,
not distinct positions or globally eliminated families.

This is too little evidence to justify building a global search around
short excursions. Longer excursions and interactions across returns
remain unmeasured.

## Reproduction and scope

```sh
python3 -B lower/h200/global_checker_face_cosets.py
python3 -B lower/h200/global_checker_face_cosets.py --excursions
(cd lean && lake build Fto.Lower.GlobalCheckerFaceCosets)
```

The JSON results are [normalization](results/global-checker-face-cosets.json)
and [excursions](results/global-checker-face-excursions.json). The Lean
proof establishes the normalization equivalence and finite edge geometry.
The permutation distances, subgroup indices and enumeration counts are
native checks. No new global coverage or lower bound is claimed.
