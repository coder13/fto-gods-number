# Multihead B-orbit certificates

The four certificates in `Multihead0.lean` through `Multihead3.lean`
use the bridges and shell words from the supplied motif snapshot. Each
certifies a 13-turn arrival and repairs all 32 exceptional B actions using
a second arrival and its charged suffix. The theorem `MultiheadBlocks.covered`
combines the existing sparse B theorem with the explicit repairs. The
physical endpoint comparisons are on all 60 sites in one frame.

The additional 26 13-turn-head certificates are listed in
`extra-manifest.tsv`. Their alternate words may differ per exception.
`coveredFrom` and `from_table` check these directly. Every generated file
has a `full_orbit` theorem, conditional on a B-only suffix from its
specified arrival. The checked paths have total cost at most 23.

The two 14-turn-head blocks, keys 10292937 and 7903032, are certified
by `RadiusNineResult.first` and `RadiusNineResult.second`. The shared
`RadiusNineCertificate` proof combines radius-nine witnesses with a
costed repair for every missing corner/edge coordinate. Twelve serial
kernel segments check the 2,489 coordinates and both physical repairs.
The cached states in `RadiusNineHeads` are themselves proved equal to
the original full-state move executions. The executable
`RadiusNineAudit` is a separate coordinate sanity check.

## Reproduction

From the repository root, with the project's Lean toolchain available:

```sh
cd lean
lake build Fto.HA Fto.Orbit Fto.Symmetry
cd ..
upper/construct23/multihead/check.sh
cd lean
lake env lean --run ../upper/construct23/multihead/RadiusNineAudit.lean ../upper/construct23/multihead/extra-shell.tsv
```

The generator scripts reproduce the concrete Lean files from the frozen
TSV inputs. The index permutation in the generators was obtained by
matching each supplied B action to `Shell.tails` in Lean. The generated
kernel checks independently verify the permutation and physical endpoints.
The scripts use the native move order `3476bcfe` for the B generators.

Input SHA-256 values:

- bridges.tsv: 6d153875a6116afb6a9622c147ed3a33817fb386aa558cf670740ae66c0c5fc8
- shell.tsv: 34ba8a1d71253e594446167c3a21043c07b13ce9e0b7f9e6b1122b5c6ff4ded9
- extra.tsv: 253c369fbc1f61057ef59c89ca5fe611ab05b92d8a057c078281d83a3cebc53e
- extra-shell.tsv: aa38a5a6f5471e79f1b4cd651fb58d025970e0ce77c19537aff918f9818de86a

The four original, 26 additional short-head, and two radius-nine long-head
proofs passed serial kernel checks with axioms `propext`, `Classical.choice`, and `Quot.sound`.
Distinctness and the size of the underlying physical B orbits are
separate native claims. These files do not establish global novelty,
coverage of the whole puzzle, or optimality.

The long-head generator uses the supplied `model.txt` only to propose
packed cache values. Kernel proofs check these values against the Lean
model. `radius-nine-coordinates.tsv` supplies candidate indices in
`extra-shell.tsv` order; the kernel checks both the action at each index
and completeness of the radius-nine hole set. Regenerate the generated
files with `python3 upper/construct23/multihead/generate_radius.py`.
The 12 parts can be checked serially with `check.sh`.
