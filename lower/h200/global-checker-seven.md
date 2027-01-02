# Seven-body schedule integration

The seven frozen two-entry body certificates give 80,640 oriented
corner rows. After full paired-symmetry normalization these become
26,578 distinct scheduled keys, representing 15,068,160 raw framed
states or 1,255,680 rotation classes. Orbit sizes use the full
stabilizer, including nonfree bodies. The seven body orbits are
disjoint from the 123 pinned prior body orbits. A subsequent independent
audit found all seven in global-return-completed.tsv. They therefore add
zero new complete bodies against that inventory. Historical partial-position
overlap remains unreconciled.

The output in `results/global-checker-seven-v1` contains:

- `solutions.tsv.gz` — edge index, centre-pair rank, corner index,
  solving scramble.
- `provenance.tsv.gz` — the same first three coordinates, source
  body number, source corner index, native symmetry index.
- `report.json` and `audit.json` — counts and independent replay.
- `provenance-audit.json` — exact source/action/target checks.

All exported scrambles were replayed in both puzzle models. The
provenance audit checks source corner order, the source bodies,
the native transformations, move renaming and the target coordinates.
It also checks all 576 native symmetry tables against the Lean
symmetry tables exported by `ExportSymmetry.lean`.

The Lean wrapper `SevenOrbitCover` proves the 23-turn bound for
all symmetry images of the seven complete source bodies.
`SevenNativeSymmetry` kernel-checks the 30 action tables used in the
export, and `SevenNativeCover` proves the corresponding physical
image bounds. The native scheduler and TSV parsing remain outside
Lean. This is a finite union certificate, not a proof of the global
upper bound.

Reproduce from the repository root with a new scratch directory.
The project Lean dependencies must be built in `lean/.lake`.

```sh
D=lower/h200/results/global-checker-seven-v1
python3 -B lower/h200/global_checker_target_schedule.py /private/tmp/fto-edges-new.tsv --build
python3 -B lower/h200/global_checker_body_union.py \
  upper/construct23/body_pilot/two-entry-seven /private/tmp/fto-edges-new.tsv \
  --output /private/tmp/fto-sol-new.gz --provenance /private/tmp/fto-prov-new.gz
python3 -B lower/h200/global_checker_body_union_audit.py "$D" /private/tmp/fto-edges-new.tsv
python3 -B lower/h200/global_checker_seven_lean.py /private/tmp/fto-seven-lean-new --lean /path/to/lean
python3 -B lower/h200/global_checker_body_provenance.py \
  "$D" /private/tmp/fto-edges-new.tsv /private/tmp/fto-seven-lean-new/lean-symmetry.tsv
```

The 49 source modules were independently rebuilt in 164.1 seconds
on the local machine. The wrappers also compiled with only
`propext`, `Classical.choice` and `Quot.sound`. Runtime excludes
building the project's base Lean dependencies.
