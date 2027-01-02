# Packed checkerboard certificates

The packed certificate checks the aligned mixed sample using the
[batch adapter](../../lean/Fto/Lower/GlobalCheckerBatch.lean).
Each lane contains two entry scrambles of at most 13 turns, their solved
frames, and a shared B-only alignment route. The kernel checks equality
of the aligned endpoints at all 60 sites. The adapter then applies
`coverAligned` to prove that every B-only continuation of the first
entry is solvable within 23 turns. The route must have a nonexceptional
corner action.

The [generator](global_checker_batch_generate.py) groups receipts by
the two frames and alignment route. It packs up to 1,024 lanes into
byte columns. The [runner](global_checker_batch_run.py) records each
original receipt index exactly once, checks source hashes, and compiles
the modules sequentially. The aggregate imports every module.
The generated block adapter lifts each lane theorem through the
[block equivalence](../../lean/Fto/Lower/GlobalCheckerOrbit.lean).
The [generic packed adapter](../../lean/Fto/Lower/GlobalCheckerBatchOrbit.lean)
provides the same transfer for new batches.
The manifest and lane map are external provenance records. Rebuilding
from the original receipts checks the correspondence to the source.

## Measured sample

All 29,988 lanes passed in 111 modules. Sequential compilation and
aggregate import and block transfer took 65.809 seconds on the Mac,
with peak child RSS 647,659,520 bytes. The aggregate import took
0.237 seconds and the block adapter 0.249 seconds. Earlier runs without
the block adapter took 84.093 and 112.025 seconds. The
independent lane audit matched the original frames, routes and decoded
scrambles. An independent axiom audit reported only `propext`,
`Classical.choice` and `Quot.sound` for the covered theorems.
The [timings](results/global-checker-packed-report.json) include each
module. Generation, input preparation and archival time are excluded.

The local evidence archive is
`data/global-checker-packed-20261231.tar.gz`, SHA-256
`030ce9f144b3d2adbdd37f38f8174b7aeb54e0db9f532f70bf51a2ac2584710d`.
It contains the original inputs, generated sources, manifest, lane map
and timing report. Generated data is kept outside Git. Preserve the
archive with the verification artifacts when transferring the project.

From the repository root, extract into a new directory and build the
Lean dependencies with the pinned toolchain. Set `LEAN` to the Lean
executable from that toolchain.

```sh
mkdir -p /tmp/fto-packed-evidence
tar -xzf data/global-checker-packed-20261231.tar.gz -C /tmp/fto-packed-evidence
(cd lean && lake build Fto.Lower.GlobalCheckerBatchOrbit)
python3 -B lower/h200/global_checker_batch_run.py audit \
  /tmp/fto-packed-evidence/inputs/receipts.tsv \
  /tmp/fto-packed-evidence/inputs/receipts.tsv.paths \
  /tmp/fto-packed-evidence/packed
python3 -B lower/h200/global_checker_batch_run.py verify \
  /tmp/fto-packed-evidence/packed --lean "$LEAN" \
  --lib lean/.lake/build/lib/lean
```

This certifies the stated blocks of the sampled entries. The block
relation is proved reflexive, symmetric and transitive in Lean.
The transfer uses preservation of distance by free rotations.
It does not establish that these entries partition all FTO states.
The overlap with the full historical coverage set and the global
partition remain open. No new global coverage is credited from this run.
