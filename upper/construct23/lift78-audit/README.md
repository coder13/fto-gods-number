# Pi five-interruption witness reconciliation

The frozen `lift78.json` has SHA-256
`cfae28442f2b4754d87768e612ffc6801d4f9b22eb470e409411c6857d49dbf1`.
All 78 full states and words passed native and geometric replay. The
length histogram is 21:1, 22:10, 23:67. All 78 also have Lean full-state
receipts in `lean/`, checked sequentially with one thread.

Of the 78, 63 were in the earlier lift63 snapshot. Two match explicit
round197 receipts after full-state symmetry transport, one of them
already in lift63. Thus 14 are new relative to the union of lift63 and
the named existing inventories checked here. All 78 are in the later
lift93 union, so there is zero additional credit against that union.
The audit found no matches in the named complete-body, known-state or
residual-final inventories. Other historical partial inventories have
not been excluded. These results are upper witnesses only.

From the repository root run
`python3 upper/construct23/audit_lift78.py`.
The audit reads the pinned workspace paths recorded in `audit.json`.
Run `python3 upper/construct23/emit_lift78.py` to regenerate the Lean
sources, then `python3 upper/construct23/check_lift78.py` to check them.
The checker uses the existing Lean 4.37.1 toolchain at
`/private/tmp/fto-lean-4.37.1/bin`. The recorded inventory hashes
identify the snapshot used for the comparison.
