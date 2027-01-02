# Named-color long-head projection

This refines global-checker-long-head-priced4.md by retaining the four
physical color names on the selected center side. The predicate is head
price at least 17, last run price at most 4, and at most k alternating
nonidentity runs, with total price at most T. Both starting boards and all
12 goal frames are included. This is a tuple upper bound on full-state
coverage, not a count of distinct full states.

## Quotient and accounting

The 288 side-preserving paired actions permute the named palettes and
conjugate each board's move generators to that same board's generators.
They permute the 12 initial goal frames. Thus the number of route tuples
at any fixed price and alternating-run schedule is constant on each
named-palette orbit when summed over the initial frames. For an orbit
representative, the transition row counts the labelled subgroup actions
by destination orbit and exact price. This row is independent of the
representative because conjugation preserves subgroup distance.

Initialize orbit masses with the number of goal frames in each orbit.
Advance by the priced rows for every head run. Append a final row of
price 1–4 and retain head price at least 17 and total price at most T.
The resulting orbit mass divided by orbit size is the exact number of
tuples to a particular named palette. Every full-state route projects to
one such tuple. Different tuples can produce the same full state, so
the projected count is an upper bound.

## Results

At T=21 the minimum and maximum upper bounds over the 24 named slices,
as percentages of the native legal slice population, are

| Maximum runs | Minimum | Maximum |
| --- | ---: | ---: |
| 6 | 3.998873% | 4.217189% |
| 7 | 23.844902% | 24.974065% |
| 8 | 95.568941% | 98.675143% |
| 9 | 283.739722% | 292.088785% |

Consequently even the eight-run long-head family alone cannot cover any
whole named slice at 21. Nine runs are not vetoed by this count.
At 23 the seven-run bound already exceeds 100%. These are separate
route-language bounds. The low-head plus one-run family can overlap
this family; its complement cannot be added to these percentages.
The coordinator's joint bound for the seven-run and low-head union
remains a separate stronger statement than the crude sum.

Run python3 -B global_checker_named_head_projection.py from lower/h200.
The script checks the group action and board conjugations, compares all
rows against the earlier unlabelled upper bounds, and compares 80 shallow
counts against direct labelled enumeration. The native subgroup prices,
legal-product census and physical model are computational premises.
There is no Lean formalization of this numerical DP.
