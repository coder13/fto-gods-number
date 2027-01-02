# B09 priced product

Three head choices (2 × 2 × 4) preserve the selected twelve-site palette
under the fixed paired selector. The final B word is freely chosen up to
the remaining budget. `B09Product.family` proves legality, literal slice 12
membership and the 21-turn bound for every short key satisfying the
displayed head-plus-tail budget. The physical proof uses the B-invariant
color set in frame 3. `point_injective` proves distinctness for each fixed
head. `overlap_exists` exhibits one overlap with the earlier five targets.

The native audit enumerates B site actions through depth 5, retaining
shortest spellings within this alphabet. Eight heads have length 16 and
eight length 17. It replays every admitted word and compares all selected
states under the 576 paired symmetries. The indexed symmetry lookup only
discards actions that cannot send the literal palette back to itself.
The native union has 112,320 distinct classes, 112,319 beyond the earlier
five. The four-head depth-4 result contributes 8,292 classes, and the
fifth tail turn adds 79,154 beyond all sixteen depth-4 heads. The minimum
exhibited costs are 16:8, 17:72, 18:448, 19:2,688, 20:16,126 and 21:92,978.
These are word charges, not global shortest distances.

The cross-head and symmetry counts are native results. Lean proves
injectivity within each head, not the numerical cross-head union. Other
historical inventories have not been reconciled. No full-slice result
follows.

From the repository root with the existing dependencies built in
`/private/tmp/fto-check23`:

```sh
export LEAN_PATH="/private/tmp/fto-check23:$PWD/lean/.lake/build/lib/lean"
LEAN=lean
"$LEAN" -j1 -o /private/tmp/fto-check23/B09Product.olean upper/construct23/B09Product.lean
python3 upper/construct23/audit_b09_product.py
```

The audit reads the reviewed native model and B09 receipts from
`FTO_B03_AUDIT`, defaulting to
`docs/review`.
