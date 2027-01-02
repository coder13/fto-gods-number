# Ownership at an anchor trit

`TritAnchorOwner.lean` transports full physical anchor slices to any of the
81 trits. `shift_emit` identifies the transported endpoint with the original
normalized state followed by the destination trit. `layers_nd` proves that
different trits are disjoint when the anchor rows share the same physical
edge and the base has distinct edge labels. `layers_count` counts physical
states, before any symmetry quotient.

`owner_lift` and `owner_holes` reuse the first owner of each key for all
trits when equal keys have equal full anchor slices. A key alone does not
justify dropping a partially overlapping slice. Use `TritMerged` for those
cases. `priced_union` requires independently priced destination endpoints.
`priced_by_walk` charges both the inverse anchor and destination words if
using the literal transport as a solution extension. A tighter price needs
a separate endpoint certificate. Stabilizer pricing remains a separate step.

Check with the existing `TritOwnership` and `ArrivalUnion` oleans on
`LEAN_PATH` using Lean 4.37.1. The proof was checked with one Lean thread.
This theorem alone establishes no numerical coverage or global bound.

## Pi177 shell cross-check

`pi177_shell_audit.py` checks the 2,304 combinations of the 16 frozen
families, 16 hole ranks and nine arrivals against the existing Lean shell
data after the side swap. All 2,304 radius-eight lookups are absent.
The script verifies the full 60-site action for each lookup, checks eight
generator controls and 128 truncated positive controls. The results are
recorded in `pi177/shell-audit.json`. This is a computational consistency
check of the hole list, not a Lean proof of nonmembership or completeness of
the list. The independent Pi census and the 2,176 kernel-checked repair
equalities remain separate evidence.
