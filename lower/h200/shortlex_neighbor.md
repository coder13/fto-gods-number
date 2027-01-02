# Short-scramble identities as a positive-only neighbor search

This pilot tests whether a short extension of an already solved position can
be solved within 23 turns by rewriting the inverse extension followed by its
known solution. The depth-six rules equate labelled permutations, with both
the 60-site model and independent 72-sticker model checked. Every rule strictly
decreases shortlex order. A 200-rewrite limit bounds the experiment. Failure to
find a solution provides no lower bound.

On the frozen body-pilot-audit-v1 source, the experiment tried all 32,320
one-turn and 406,784 normalized two-turn extensions from eligible sources.
The adjacent-reduction baseline covered 51,380 canonical positions. Adding
the rewrite search raised the union to 51,827, an increment of 447 positions
in 146 bodies. All 447 witnesses were independently replayed in both models.
The increment has zero matches against the three frozen indexes checked by the
pilot. This is a scoped comparison, without exhaustive historical global dedup.
The local run took about 8 seconds. No GPU was used. This does not certify any
complete family or establish the global diameter.

The frozen report and witnesses are in
`results/family-wave/shortlex-neighbor-v1/`. Digests in the report refer to
decompressed bytes. The rules are in `results/family-wave/shortlex-rules-depth6.txt.gz`.
The Lean file `lean/Fto/Lower/ShortlexNeighborPilot.lean` checks the explicit
positive witnesses against the native model using kernel evaluation. The
separate Python audit checks the physical model and extension provenance.

From the repository root, run

```sh
python3 -B lower/h200/shortlex_neighbor_pilot.py \
  lower/h200/results/family-wave/body-pilot-audit-v1 /private/tmp/shortlex-neighbor-rerun --sample 10000
python3 -B lower/h200/shortlex_neighbor_audit.py \
  lower/h200/results/family-wave/body-pilot-audit-v1 /private/tmp/shortlex-neighbor-rerun
cd lean
lake env lean -j1 Fto/Lower/ShortlexNeighborPilot.lean
```

To regenerate the Lean source, run `shortlex_neighbor_lean.py` with the frozen
output directory and a new output filename. It refuses to overwrite files.
The rules and witnesses are finite positive certificates. The search does
not establish completeness of the rewrite system.
