# Shortened B09 heads

Replacing a four-move window of the B09 product heads with a shorter
physical word yields four guarded length-15 heads. The two independent
exchanges in `headWord` specify them. The selected sites are invariant
in frame 3 under the final B action. `family`, `six_tail` and
`point_injective` give the physical cost and per-head injectivity in Lean.

The bounded native audit enumerates B actions through six moves and
compares selected states under the full paired symmetry group, using
the literal palette to filter impossible matches. The 51,808 new
six-turn actions bring the B inventory to 63,777 per head.
The four heads have 255,094 distinct selected classes, with zero overlap
with B09Product, the earlier five, or the B03 orbit. Together with
B09Product this gives 367,414 selected classes, before any overlap with
other historical inventories. Cross-head and symmetry counts are native.
The shortest exhibited costs in this new family are
15:4, 16:32, 17:192, 18:1,152, 19:6,912, 20:39,584 and 21:207,218.
These are construction costs and do not establish optimal distances.

The full-slice gate still requires a proof that every legal state of
the named slice has a charged representation in the union, or another
certificate for its complement. Even allowing all 576 images per class,
the two B09 families supply at most 211,630,464 framed states, far below
the named-slice size. They cannot establish the full slice alone.

With the dependencies for B09Product already built, run from the repo root

```sh
export LEAN_PATH="/private/tmp/fto-check23:$PWD/lean/.lake/build/lib/lean"
LEAN=lean
"$LEAN" -j1 -o /private/tmp/fto-check23/B09ShortHeads.olean upper/construct23/B09ShortHeads.lean
python3 upper/construct23/audit_b09_short_heads.py
```

The audit uses the same reviewed native inputs as B09Product. The product
audit also checks the opposite-board tail as a negative control. For its
sixteen fixed heads and fixed selector, only the identity A action
passes the literal palette test within budget.
