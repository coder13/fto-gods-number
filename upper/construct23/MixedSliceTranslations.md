# Mixed continuations of the literal slice

The frozen B-family uses a 4-turn entrance, an 11-turn B certificate
and a 1-turn exit. `MixedSliceTranslations` appends one of 81 short
physical words. Each preserves the literal twelve-site slice, as checked
from its pullback on the actual repeated colors. Their edge readings
separate the families, even when the corner core varies.

## Kernel-checked scope

* `family` constructs 933,120 distinct legal states in this slice,
  all within 23 turns. This includes the original 11,520 states.
* `point_priced` charges each suffix separately. The 80 nonempty
  suffixes have lengths 3, 4, 5, 6, 7 in counts 2, 10, 28, 32, 8.
  Their respective bounds are 19, 20, 21, 22, 23.
* `outside_fullB` proves the 921,600 added states are outside the
  entire frozen B orbit in the same physical frame, including all
  81 trits. The proof uses the exact slice intersection theorem.
* `access_23` permits a paired symmetry and charges actual access
  length plus suffix length plus 16. It requires full physical equality
  to a family member and a total access/suffix cost of at most seven.

The 81 edge codes are checked against the actual physical model.
The code comparison proves fixed-frame distinctness. The selection
does not claim novelty against other mixed-piece banks.

## Native symmetry audit

The bounded search considers suffixes of lengths 1–5, rejects adjacent
inverse turns, and keeps only literal-slice-preserving words. It takes
the first word per edge reading and greedily retains disjoint paired
edge orbits, excluding all 81 B edge rows and their images. The depth
counts are

| Suffix depth | Distinct raw edge rows | New symmetry-disjoint edge orbits |
|---:|---:|---:|
| 1 | 2 | 0 |
| 2 | 2 | 0 |
| 3 | 5 | 2 |
| 4 | 15 | 10 |
| 5 | 43 | 28 |

A second pass extends the selected words by up to two turns and adds
32 length-six words. A final pass tests up to three extra turns from
the earlier parents and adds eight length-seven words. This is a
bounded candidate construction, not an exhaustive seven-turn search.

The native audit finds 576 distinct edge images per selected orbit,
with no pairwise overlap and no overlap with the 46,656 transformed
B edge rows. Under that native symmetry model the 80 additions
therefore give 530,841,600 framed images before comparison with other
banks. This symmetry count is a native audit, not a kernel-checked
union theorem. It is not a global novelty count.

## Reproduction

From the repository root, with the project model available:

```sh
python3 -B upper/construct23/mixed_slice_translations.py
```

This regenerates `MixedSliceTranslations.json`. For the kernel check,
build the project's Lean dependencies and local imports
`FullBPhysical` and `NativeSliceBody` serially. With their oleans and
`lean/.lake/build/lib/lean` on `LEAN_PATH`, run

```sh
lean -j1 -o /tmp/MixedSliceTranslations.olean upper/construct23/MixedSliceTranslations.lean
```

The printed theorem axioms are propext, Classical.choice and Quot.sound.
