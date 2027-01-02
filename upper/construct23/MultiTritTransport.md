# Transported all-trit families

The 96 new controls and 81 earlier controls each allow 11,520 corner
cores. `MultiTritSymmetry` proves physical legality, the 23-turn bound,
and injectivity when the transported edge readings separate the chosen
families. It also proves the exact edge transport formula used by the
native audit.

The native selector checks all 576 paired frames. It finds 81 old and
95 additional edge orbits, each of size 576. Selecting one complete
corner family per edge reading gives 1,167,851,520 fixed-frame states,
including 630,374,400 beyond the transported old edge bank. The selector
does not count other possible corner images at a shared edge reading.
The full selection is native evidence. Lean checks the general
injectivity implication and a two-family physical control, not the
101,376-row selection.

`MultiTritPriced` charges the original family price and every subsequent
move. Its edge formula and injection theorem allow different exits and
frames for each chosen family. The one-exit pilot uses the two
17-turn controls, all paired frames, and all 16 single moves. It finds
16,128 new edge readings beyond the previous selected edge bank, or
185,794,560 additional fixed-frame states at cost at most 18. The combined
selected count is 1,353,646,080. The finite selection remains native;
`MultiTritPricedControl` checks two actual transported exits in Lean.

`MultiTritSliceCriterion` gives a sufficient whole-slice supply condition
and proves that the fixed 177-family catalogue cannot meet it.
Already at one palette the 239,500,800 distinct physical edge rows
cannot inject into 576 × 177 = 101,952 placements. This obstruction
does not exclude variable exits, other families, or a union with other
methods. No whole-slice or global bound follows from the finite bank.

## Exact capacity obstruction and variable anchors

`MultiTritCapacity` symbolically lists every affordable exit for all
177 priced families, all frames, and all corners. It proves
`bank_contains`, `bank_sound`, and `bank_length`. The list may repeat
states. Its length is 2,139,028,781,875,200, obtained by charging the
family price and then allowing every word of length at most the remaining
budget. No huge list was evaluated.

`MultiTritSliceCapacity.not_whole_slice` constructs a distinct legal
target for each of 1,019,744,590,233,600,000 coordinates in any named
slice with a legal representative. It proves the fixed bank cannot
contain all those targets. Its optimistic capacity is 0.209762% of one
slice. The obstruction assumes the listed prices and charges the exit
in full. It does not bound routes with cheaper anchors, cancellations
across the boundary, or additional families.

`VariableAnchorSlice.whole_slice` is the next sufficient condition.
For each canonical palette and edge it requires a priced, legal,
injective 11,520-corner family and a charged word and paired frame.
Every transported corner must share the required physical base. The
existing corner-rank argument then fills the legal fibre. The family
index is arbitrary, so it can vary with the base. The supply premise is
unproved and the fixed bank above cannot supply it at 23.

`VariableCheckerAnchor` provides a concrete physical family on any
legal anchor priced at (d). The 11,520 corner actions × 81 trits
give 933,120 distinct states at cost at most (d+11).
`point_injective` uses the physical legal-key theorem, and
`point_cost` charges the checkerboard word. The full orbit does
not generally share one noncorner base. `solved_core_base_diff`
is a checked counterexample, even with the same trit. The more
flexible `whole_slice_mixed` permits a different anchor, corner
action, trit, exit and frame for each of 11,520 arrivals. Its
remaining obligations are full physical base alignment, distinct
corner projections and the charged cost at every canonical base.
No universal supply is proved.

## Reproduce

Build the imports serially with Lean 4.37.1 and include their oleans and
`lean/.lake/build/lib/lean` in `LEAN_PATH`. In order, check
`MultiTritSuffix.lean`, `MultiTritSymmetry.lean`,
`MultiTritTransportControl.lean`, `MultiTritSliceCriterion.lean`,
`MultiTritPriced.lean`, and `MultiTritPricedControl.lean` with
`lean -j1 -o "$OUT/NAME.olean" upper/construct23/NAME.lean`.
Also check `MultiTritCapacity.lean`, `MultiTritSliceCapacity.lean`, and
`VariableAnchorSlice.lean` in that order, followed by
`VariableCheckerAnchor.lean` (which also imports `BOrbitKey`).
Then run

```sh
python3 upper/construct23/multi_trit_suffix_probe.py --audit > /tmp/suffix-audit.json
lean -j1 upper/construct23/MultiTritTables.lean
python3 upper/construct23/multi_trit_symmetry_audit.py
python3 upper/construct23/multi_trit_one_exit.py
```

The two selection TSVs record the physical edge reading and the chosen
frame and source. Frame index `g` means `(g // 48, g % 48)`. The
one-exit TSV also records the move and price. The audit JSON files record
SHA-256 digests. These counts compare only the specified banks and do not
establish novelty against all historical certificates.
