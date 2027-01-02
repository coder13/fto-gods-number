# Projected head and full B orbit

The selected twelve-center projection admits a five-turn head
`[13,9,13,9,10]`. In frame 3, the B generators preserve the colors on
the relevant sites. The head transports these readings to named slice 12
under selector (11,37). The physical proof checks site closure, colors,
legality, actual word costs and symmetry transfer.

`ProjectedHead.inventory_spec` works for any head satisfying the finite
`fits` predicate. Its inventory has 933,120 distinct legal framed states
by `inventory_nodup` and `inventory_length`. For the five-turn control,
`control` establishes membership in slice 12 and cost at most 16.
No list of 933,120 full states is materialized by the proof.
The native projected BFS discovers the head and checks its projection.
The Lean certificate independently checks the concrete head.

The full-slice supply gate would require every legal member of the slice
to be represented by some accepted head of length at most 10 followed by
a B orbit, or by a separately certified complementary route. The
fixed-frame, fixed-selector architecture alone cannot fill the slice.
`ProjectedCapacity.capacity` normalizes the actual head action at the
physical anchor and counts at most 356,005,729,201 normal spellings
through length 10, times 933,120 B keys. This gives at most
332,196,066,032,037,120 literal states, below the separately established
native named-slice size 1,019,744,590,233,600,000. The bound ignores
the fit restriction and duplicates, so it is optimistic. It does not
cover additional selectors, other frames, variable-price routes, or
unions with other architectures.

The single full orbit may overlap earlier B09 families. The earlier
B09Product and B09ShortHeads native union contains 367,414 selected
literal states, so at least 565,706 of the 933,120 framed states are
outside that literal union, conditional on that census. A full
paired-symmetry or historical union has not been reconciled.

With dependencies in `/private/tmp/fto-check23`, run from the repo root

```sh
export LEAN_PATH="/private/tmp/fto-check23:$PWD/lean/.lake/build/lib/lean"
LEAN=lean
"$LEAN" -j1 -o /private/tmp/fto-check23/ProjectedHead.olean upper/construct23/ProjectedHead.lean
"$LEAN" -j1 -o /private/tmp/fto-check23/ProjectedCapacity.olean upper/construct23/ProjectedCapacity.lean
python3 upper/construct23/audit_projected_head.py
```

The native audit uses `FTO_B03_AUDIT` as documented in B09Product.md.

## Element-priced extension and binary bound

`ProjectedHead.priced_selected` accepts a physical B key with a supplied
word of cost `d`, charging `head.length + d`. The head can itself contain
any number of alternating runs. This does not infer shortest costs.
`fits_read` links the physical fit to the exact raw twelve-site palette.
Consequently `fits_coarsened` holds for any two-color projection.

`ProjectedCoarseCapacity.capacity` reduces a fixed-frame, fixed-selector
full-B union bound to the number of words of length at most ten passing
a binary projection. The physical theorem is kernel checked. The numeric
premise is native. `audit_projected_binary_bound.py` counts all words,
including adjacent same-face spellings, by a 12-bit projected walk.
For the partition {39,43} versus {40,42}, the total through ten is
1,153,448,988 words. The corresponding optimistic capacity is
1,076,306,319,682,560 literal states, before any deduplication.
The word count is not kernel-evaluated. Inverse/reversal bijects the
native forward walks with the heads read backwards in `coarse`.
This bound applies only to heads of length ≤10 and the uniform full
B orbit. It does not bound the variable-priced extension with longer
heads or other selectors.
