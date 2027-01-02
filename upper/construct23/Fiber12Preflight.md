# Slice 12 center-pair preflight

The fiber fixes all 24 center readings of
`run (B03SupplyOutside.chosenTarget 16) [2,6,10]` in the native frame.
`Fiber12Scope.target_scope` checks legality and the selected palette.
`fiber_scope` links the whole fiber to the legal edge/corner index of size
239,500,800 × 11,520 = 2,759,049,216,000.

The original chosen target shared its center pair with a B03 symmetry image.
The three-turn modification preserves slice 12 and avoids all 576 B03 center
images. `Fiber12Scope.fiber_outside` kernel-checks this exclusion for every
state in the fiber using a finite center-mismatch certificate.

The preflight takes the union of all 15 `ProjectedPalette` full B orbits.
Each route charges at most 5 for the head, 5 for its source and 11 for B.
The encoded centers depend only on the decoded centers, checked from the
exported physical pullbacks. For each source the script traverses its colored
center orbit under the eight B generators. The orbit has 11,520 patterns,
except sources 1 and 6 with 5,760. On a transitive full B orbit of 933,120
states, equivariant center projection has equally sized fibers. A matching
center pattern therefore contributes 81 or 162 full states. Distinct sources
and distinct full B keys are disjoint by `ProjectedPalette.points_apart` and
`point_same_inj`.

Only sources 4 and 12 match, contributing 81 states each. The exact literal
union in this fiber has 162 states, leaving 2,759,049,215,838 outside this
bank. The encoder is checked against Lean on a full-state control and the
target decode/encode. The script also checks a positive center-match control.

This veto applies only to the pinned 15-source route. It supplies no upper
bound on target-dependent new anchors, alternate heads or other charged
routes. No full-fiber certificate follows. Stop the pinned-bank expansion
here. The count remains native evidence. `Fiber12Scope` checks the physical target,
fiber theorem and B03 exclusion in Lean.

From the repository root, with the imported project oleans already built

```sh
export LEAN_PATH="/private/tmp/fto-check23:$PWD/lean/.lake/build/lib/lean"
LEAN=lean
"$LEAN" -j1 -o /private/tmp/fto-check23/Fiber12Scope.olean upper/construct23/Fiber12Scope.lean
"$LEAN" -j1 upper/construct23/Fiber12Export.lean
python3 upper/construct23/fiber12_preflight.py
```

The exporter writes the two input files in `upper/construct23`. The script
prints the JSON snapshot. No GPU or exhaustive edge/corner traversal is used.

## Kernel-checked source filter

`Fiber12Sources.bank_filter` proves that only source 4 or 12 can intersect
this fiber, using six unordered center-site pairs preserved by each B
generator. Their color-pair multiset is invariant under every B word.
The finite comparison and the decoder's center transport are checked in
Lean. This proves the other thirteen source intersections empty.
The exact 81 + 81 count still uses the native orbit cardinalities reported
above. No broader supply follows.

Build after `Fiber12Scope` and `ProjectedTarget`

```sh
"$LEAN" -j1 -o /private/tmp/fto-check23/Fiber12Sources.olean upper/construct23/Fiber12Sources.lean
```

## Bounded target-dependent head preflight

The review's `followup/projected_fiber12.py` intersects the existing variable-head
catalogue with this exact center pair. It reports 7,386 matching signatures
and 7,219 distinct edge-coset/corner-action blocks after merging. Each block
has 81 states at charged cost at most 21. The resulting literal union is
584,739 states, including all 162 pinned-bank states. The residual is
2,759,048,631,261. This is about 0.0000212% of the fiber.

This is the review's native result, not an independently kernel-counted
union. Its JSON SHA-256 is
`2b7e0785a7ddf23af93eaaeed5173a450943606cc31218167296ab9581ec05da`.
The script SHA-256 is
`50ec44dc865d2cdc7046b85e7bb6e8aaef40dc95e048eae3d6cb863a303b13a8`.
The input catalogue `projected-pack.tsv` has SHA-256
`b72501b6a7117570c15f61a319f836602d073cab0b7bb498ce83cd4c1afb3f46`.
The review reconstructs the 81 states of each block and checks a witness
per block in both models. The script's scope is the fixed catalogue of
variable heads followed by the B action, not all target-dependent sources.

The complete-fiber gate fails for this catalogue. Stop expanding this same
catalogue as a full-fiber proof. A different generator must supply charged
physical witnesses for every remaining state, with overlap removed. The
residual is a catalogue complement and does not exclude a 21-turn solution.

## Kernel capacity veto for the pinned bank

`Fiber12Veto.pinned_bank_incomplete` proves that the fifteen-source
physical bank cannot contain the entire named fiber. The source filter leaves
only sources 4 and 12. Each has at most 11,520 × 81 = 933,120 keys, so
the union is at most 1,866,240 physical states. The proof uses an injection
of the physical fiber into a finite index set, then a finite pigeonhole
argument. It does not assume that the two source images are disjoint or
that each key is distinct. It does not prove the native exact count of 162.

The priced route charges 5 for the head, at most 5 for the source,
and at most 11 for the B action. The veto even permits every key at those
charges. The larger variable-head catalogue's 584,739-state union above
remains native evidence with its separate charged reconstruction checks.
Neither result excludes other routes or proves a complete 21-turn slice.
Stop the fixed-catalogue preflight here.

From the repository root, after building the imports as above

```sh
export LEAN_PATH="/private/tmp/fto-check23:$PWD/lean/.lake/build/lib/lean"
LEAN=lean
"$LEAN" -j1 -o /private/tmp/fto-check23/Fiber12Veto.olean upper/construct23/Fiber12Veto.lean
```

The theorem reports only `propext`, `Classical.choice` and `Quot.sound`
as axioms. A new proof requires a genuinely broader charged generator
covering the remaining states of this fiber. Even closure of this one
fiber would leave the rest of slice 12 open.

## All five-turn heads

The previous exact catalogue count is not an exhaustive five-turn-head
count. A separate kernel proof now rules out even that larger architecture
on this particular fiber. `Fiber12Capacity.no_five_head_fiber_supply`
permits every word of length ≤5 from frame 3, every B path of length ≤11,
and the fixed five-turn access and selector represented by `decode`.

The raw tuple bound is 1,118,481 heads × 933,120 B keys =
1,043,676,990,720 endpoints. The physical fiber contains
2,759,049,216,000 states. At least 1,715,372,225,280 therefore remain
outside this grammar, even before counting duplicate endpoints. The
proof uses the symbolic word inventory and physical fiber injection
without evaluating the giant lists. This is a capacity bound, not an
exact union count or an exclusion of 21-turn solutions.

Build after the imports above and `ProjectedTargetCapacity`

```sh
"$LEAN" -j1 -o /private/tmp/fto-check23/Fiber12Capacity.olean upper/construct23/Fiber12Capacity.lean
```

Longer heads, different access words and multiple priced segments are
outside this veto.
