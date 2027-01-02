# Selected-slice eight-run supply

SelectedEightCore.lean constructs a family of actual physical routes of
18 turns. Its outward word is a zero-trit B core padded to 11 turns,
followed by one of four seven-turn alternating suffixes. The first six
suffix turns extend the head to 17 turns, and the final run is one turn.
The padding is a charged physical identity or an order-three replacement.
The route shape is a statement about the displayed word. It does not
certify that each run is shortest or that the state requires a long head.

The suffixes in native hexadecimal move notation are 138424d, ac1f5f2,
06ab0ed, 17df865. They are outward words from solved, obtained by reversing
the solving receipts in lower/h200/results/global-checker-guard-slice-witnesses.tsv.gz.
The corresponding named slice indices are 5, 12, 19, 19 in the flattened
order of global-checker-guard-selected-slices.json. The selected colors
use the ordered side-0 sites 45,46,47,48,49,50,54,55,56,57,58,59.

Each core ranges over Shell.Index (11,520 labelled corner actions).
The kernel proves physical legality, the selected colors, an 18-turn
solution, and injectivity across all four families. Distinct suffix
families have distinct edge readings. Within each family the labelled
tip-action injection and invertible suffix give distinct full states.
Thus the fixed-frame counts are 11,520, 11,520 and 23,040 respectively
for slices 5, 12 and 19. No symmetry multiplier is used.

These are supplied subfamilies only. The certificates do not prove
that these states lie outside the union of alternative low-head routes,
or that their shortest priced runs have the displayed charges. No
incremental novelty against other inventories or full-slice coverage is
claimed. Establishing either requires a separate overlap or reach proof.

With the imported modules built serially, set LEAN_PATH to their olean
directory and lean/.lake/build/lib/lean, then run

    lean -j1 -o /tmp/SelectedEightCore.olean upper/construct23/SelectedEightCore.lean
