# Shorter center corrections from the existing three-cycle certificates

Each of Group Theory's 624 joint center actions (commit 3e1ee0ab) factors into two disjoint three-cycles. The earlier table in `lower/h200/center_three_cycles.json` (see 3d78d188 and Lean CenterThree) gives each cycle in at most 12 turns, fixing all other sites. I used both product orders, conjugated and inverse witnesses, and reduced adjacent blocks of commuting opposite turns. All 624 actions now have shorter words. The new costs are 16 for 96 actions, 19 for 160, 20 for 336, and 21 for 32. The 60-site actions agree exactly with the original bank. All words also replay in the sticker model. These are exhibited costs.

## Measured effect

For each goal frame, enumerate a prefix using either board, then one displayed correction. Join on the named side's required input colors before expanding the full 60-site state. The table counts distinct full states across the 24 literal side-0 palettes. A prefix may be empty. Prices add before any reductions at the join.

| Correction bank | Prefix cap | Total cap | Distinct states | Slices reached |
|---|---:|---:|---:|---:|
| Prior | 2 | 23 | 36 | 4 |
| Revised | 2 | 23 | 347 | 10 |
| Prior | 2 | 21 | 0 | 0 |
| Revised | 2 | 21 | 227 | 7 |
| Revised | 5 | 21 | 59,454 | 24 |

At 23 and prefix cap 2 all 36 original states remain. At 21, the prefix cap of five already allows every affordable prefix under these displayed prices. There are 15 states in common with the original 36. No state in the 59,454 coincides with a symmetry image of the A or B positive controls, or with the B03 exception. Every retained solution was checked in the native and sticker models. Overlap with the full research inventory is unknown.

After replacing individual runs by shortest labelled actions and merging adjacent runs on the same board, **58,817** of the 59,454 chosen words have at least eight runs, a head of at least 17 turns, and a terminal run costing at most four turns, with 159 price profiles. This describes these witnesses. A different word might place the same endpoint inside a shorter catalogue. The results are highly concentrated with 30,169 of the 59,454 in slice 7.

At 21 the free-anchor capacity is now 59–75 distinct opposite-palette permutations per fixed source and named target, counting the identity. This is the prior bank's 23-turn ceiling. The short prefix budget remains a severe constraint.

## Reproduce

Run in the review workspace with the local research checkout or set FTO_H200 to its lower/h200 directory.

```sh
python3 -B followup/center_bridge.py
python3 -B followup/center_coverage.py
python3 -B followup/center_shape.py
```

[Action ledger](center-bridge.json) · [Coverage summary](center-coverage.json) · [Witnesses · local file](../../research/local-data.tsv#L2) · [Run classification](center-shape.log)

The four tab-separated columns give the comparison group, zero-based slice, native start and solving word in native hexadecimal order. Filter to new5_21 for the final 21-turn union. The groups overlap.
