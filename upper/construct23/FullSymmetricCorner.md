# Kernel-checked transported corner family

`FullSymmetricCorner.concrete` proves 4,731,840 distinct legal full states
within 23 moves. It combines the 8,215 priced endpoint/corner pairs from
ExtendedCorner with 576 paired symmetries. The proof checks physical body
separation across all 29 endpoints and symmetries. It does not assume the
symmetry action is free. Sorted seven-site fingerprints and inverse indices
are checked against physical states in serial groups. The generated tables
are untrusted inputs to the kernel checks.

`EndpointSliceControl.transported_slice` gives the charged transport rule
for any aligned twelve-site noncorner slice. Its hypotheses require literal
physical colour alignment and a total cost of at most 23. The endpoint-12
identity control matches the literal sites and colours of
GuardBoundaryControl.selected. Its affordable bank contains just the empty
word, and its prefix costs 12. The literal match is checked in Lean; the
control does not import GuardBoundaryControl, so equality of the two named
definitions is not a kernel theorem. This is a selected control, not a
statistically held-out test.

The control establishes one intersection with the named slice. Other family
images require their own alignment hypotheses. No coverage of an entire slice,
global diameter, or novelty relative to other inventories is established. The standard axiom audit for the final theorems reports
propext, Classical.choice and Quot.sound.

## Recheck

Build the project's `lean/` package first. From the repository root run

```sh
LEAN_BIN=/path/to/lean-4.37.1/bin/lean python3 upper/construct23/check_full_symmetric_corner.py --out /private/tmp/fto-full-symmetric-check
```

The script builds the transitive local imports serially. Use `--list` to
inspect the order without building. The generated data can be regenerated
with `generate_endpoint_fingerprints.py` and `generate_endpoint_links.py`.
The first uses the frozen endpoint and symmetry tables. Regeneration alone
provides no proof.
