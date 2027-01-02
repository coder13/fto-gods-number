# Symmetry-selective guard transport

The physical proof lives in `SymmetryLegalTransfer.lean` and
`Guard221Symmetry.lean`. The latter accepts any number of named slices,
including the 24 in the 223 plan. The earlier 32-slice instance and two
physical route controls remain in `Guard221Slices.lean` and
`Guard221Controls.lean`.

A slice fixes the twelve actual center sites on one side, with their
named colors. Its predicate leaves every other site unrestricted.
`route_sound` uses the physical move pullback and both paired actions.
Its premises check site and color agreement separately, allowing repeated
colors. `within_of_route` reverses both symmetries on a solution and charges
the actual word length. Legality and reverse cost transfer are proved for
the physical paired actions in `SymmetryLegalTransfer`.

For 223, the intended instantiation has 24 slices. Its two obligations are

1. Every legal state can reach one of the named slices after at most two
   moves and two paired symmetries.
2. Every **full legal state** matching any named slice has a solution in
   at most 21 moves.

Together these imply `upper 23`. The second obligation includes edges,
corners and the opposite center side. A route or color-partition receipt
alone cannot discharge it.

The coordinator reports 12 representative partitions, 24 slices,
8,870,400 named pairs and 24,473,870,165,606,400,000 full states before
further symmetry. These are native census claims conditional on the
pinned legal-product model. This checkout did not contain the reported
223 archive; no concrete 223 slice list or universal access proof is
claimed here. The source archive identifier reported by coordination is
SHA-256 `e5a61fa42e44d5e696c4f0311fc5d5193b39834b7e8aa9698bc02e4b13cf0514`.

## Checks

`export_symmetry.lean` exports all 576 physical position/color pairs.
`check_symmetry_export.py MODEL_JSON LEAN_EXPORT_TSV` checks exact set
equality against the native model. This finite comparison is a native
audit, not a Lean proof of the external file. It passed for the current
pinned `guard219/model.json`. The two earlier concrete controls check
their site/color premises by kernel reduction.

`emit_slices.py COLOR_ORBITS_JSON OUTPUT_LEAN [MODULE_NAME]` emits a
named slice list and the conditional upper theorem. Its output for the
earlier 32-slice plan is byte-identical to `Guard221Slices.lean`.
For 223, inspect the source schema and verify its 24 distinct rows
before compiling a new module. The emitter does not establish route
coverage or the full-state 21-turn premise.

Compile the physical files serially with the existing FTO Lean
dependencies on `LEAN_PATH`. The kernel checks of the transfer theorem,
the earlier slice instance and both controls passed. No additional axiom
beyond Lean's standard classical axioms was reported for the transfer
theorems.
