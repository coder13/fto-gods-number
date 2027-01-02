# B09 variable priced tails

The four heads in `B09VariableTail.headWord` share a frame and a paired
selector. Each is followed, in the reverse construction, by an arbitrary
B action with a charged word of at most four moves. The selected twelve
sites remain in a color-preserving B-invariant set in frame 3. This is
checked by `step_good`, `selector_sites` and `selector_colors`.
The two heads of length 16 give cost at most 20; the two of length 17
give cost at most 21. The selector is reversed at zero move cost.

Lean proves `family`, `short_heads`, `point_injective` for each fixed
head, and `overlap_exists` with the earlier five representatives.
The native audit enumerates the distinct B actions through depth four
(1, 8, 48, 288, 1728 by depth), replays the construction and checks
the literal palette. It then canonicalizes all four families under all
576 paired symmetries. It finds 8,292 distinct classes, of which one
matches the earlier five and none matches the B03 orbit. Thus 8,291 are
additional relative to those five. Cross-head and symmetry distinctness
of this numerical census are native results. Lean's injectivity theorem
is per head. Other historical inventories have not been reconciled.
No full named-slice coverage follows.

From the repository root, with the existing dependencies built in
`/private/tmp/fto-check23`, run

```sh
export LEAN_PATH="/private/tmp/fto-check23:$PWD/lean/.lake/build/lib/lean"
LEAN=lean
"$LEAN" -j1 -o /private/tmp/fto-check23/B09VariableTail.olean upper/construct23/B09VariableTail.lean
python3 upper/construct23/audit_b09_variable_tail.py
```

The audit reads the reviewed native model and B09 receipts from
`FTO_B03_AUDIT`, defaulting to
`docs/review`.
The replayed heads and actual word charges establish upper bounds, not
shortest distances.
