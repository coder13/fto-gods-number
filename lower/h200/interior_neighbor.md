# Interior insertion pilot

For a known solution scramble `w = u ++ v` ending at goal `g`, inserting
one turn `m` creates a new starting position by applying the inverse of
`u ++ [m] ++ v` to `g`. The augmented scramble solves that position
whenever its length is at most 23. This is a constructive source of positive
witnesses, with no claim of exhaustive coverage.

The frozen pilot used all 766 eligible solutions of length at most 22 from
body-pilot-audit-v1. It tested 253,424 interior insertions and retained
189,867 distinct canonical positions beyond the local boundary-extension
and shortlex baseline. These lie in 153,259 bodies. An independent audit
reconstructed each insertion and replayed all witnesses in both puzzle
models. It found no overlap with the three frozen pilot indexes. Historical
global overlap and complete-family coverage remain unmeasured.

The producer took about 17 seconds locally including dual replay. The
independent full-key overlap audit took about 82 seconds. These timings include
local setup and are not GPU performance estimates. The generic native
insertion lemma is kernel checked in `lean/Fto/Lower/InteriorNeighbor.lean`.
It does not prove that the exported dataset or the physical model is identical
to the Lean data. The Python audit checks the exported witnesses and
provenance separately.

Frozen outputs are in `results/family-wave/interior-neighbor-v1/`. Digests
refer to decompressed data. The exported columns are canonical key, physical
native state, solution scramble, source row, insertion position, and inserted
move. Positions are zero-based. The audit checks canonical uniqueness and
overlap against the scoped frozen indexes.

From the repository root, run

```sh
python3 -B lower/h200/interior_neighbor_pilot.py \
  lower/h200/results/family-wave/body-pilot-audit-v1 \
  lower/h200/results/family-wave/shortlex-neighbor-v1 \
  /private/tmp/interior-neighbor-rerun --sample 766
python3 -B lower/h200/interior_neighbor_audit.py \
  lower/h200/results/family-wave/body-pilot-audit-v1 \
  /private/tmp/interior-neighbor-rerun
cd lean
lake env lean -j1 Fto/Lower/InteriorNeighbor.lean
```

The output directory must be new. The standalone overlap audit is deliberately
more expensive than generation and should be included in any cost comparison.

A separate target-mask intersection found zero matches in each of the
8,192-body independent and producer-conditioned frozen panels. The panel
files were the local frozen `fto-shards-audit` export. The target-overlap
report records their decompressed hashes. This is evidence against scaling
untargeted insertion as a way to close those panels.
