# Cancellations in the FTO search for 31

**Keep the 33 verified replacement rules. Stop expanding this search.**
Across 585,624 reconstructed starts, ordinary entrances through ten
turns already covered every case. Shortening the finish itself supplied
58 new solutions of at most 22 turns for the archived frontier. The
global upper bound remains 32.

## What counted as new

The [earlier mixed trial](../MIXED31.md) solved all 475 positions that
missed its first four routes. Independent sticker replay confirmed
those solutions. They contribute zero new cases here. The
[older subgroup test](../README.md#longer-prefixes-and-orbit-coverage)
tried to shorten 11-turn shifts in isolation. The
[corner transfer study](../../lower/h200/family_wave_rewrite.md)
allows a changed starting corner arrangement. Here the start stays fixed.

We used the [73,203 unsolved rows](../results/long31/long31-cell.end.gz)
of label 23, shape 14, after the seven-turn detour search.
Each row specifies a **finish** with exact corners, edges and centre
colours. Those rows represent 36,792 symmetry orbits on 68,584 distinct
edge-and-centre bases. They have no known lower bound of 23. The
archived misses alone do not specify the original nine-turn entrance.

| Evidence on the same frontier | Count |
|---|---:|
| Finishes with a 31-turn plan for each eligible last turn | 2,876 |
| Finishes with a direct solution in at most 22 | 58 |
| In both sets | 6 |
| Covered for every eligible last turn | **2,928** |
| Still missing at least one last turn | 70,275 |
| Still missing a direct 22-turn solution in this experiment | 73,145 |

A direct solution applies after **any** entrance of at most nine turns.
A last-turn plan requires an entrance with the specified final move.
The combined result clears every recorded miss on 2,603 bases, including
44 additional bases beyond the last-turn method. Direct solutions alone
clear 48 bases. The largest remaining miss count per base drops from six
to five when using both methods. The [existing charge calculation](../LONG31.md)
already assigns zero excess to this cell at thresholds 172 and 191.
The conditional global ceiling of 4,298,412,371,232,276,723 possible
exceptions to 31 stays unchanged.

## Entrance cancellations

For each of the four edge patterns, eight physical turns can finish
a shortest entrance. Undoing any of the other eight would leave a
position already in the target set. The [templates](results/templates.tsv)
exhibit one entrance per pattern and eligible final turn. All 32 have
exactly one rank-decreasing move at each of nine steps on that side.
The rank table and this selection are external computations.

Write the entrance as eight moves followed by a turn `b`. From the
finish, test detours of at most five moves starting with `b` or its
inverse and returning to the pattern frame. Try stored depth-16
anchors in every normalization with a shortest four-face shift.
Keep one hit per finish and final turn. We order returns by cost
after cancellation, preferring first returns on ties. The test
allows intermediate visits, omits trailing subgroup moves and uses
a restricted ordering of commuting moves. It gives sufficient witnesses.

| Operation at the join | Raw length | Final length | Pairs |
|---|---:|---:|---:|
| Cancel inverse turns | 32 | 30 | 83,164 |
| Combine equal turns | 32 | 31 | 38,904 |
| Cancel inverse turns | 33 | 31 | 277,082 |
| **All credited repairs** | | | **399,150** |

These are pairs of a finish and a final turn. Each reduced solution
solves the predecessor in at most 23 moves, regardless of the eight
earlier moves. In [Boundary.lean](Boundary.lean), `alternate` shows
that each cancellation yields another entrance of at most 13 moves
to the same target with the same remaining witness. Reusing one
solution across many prefixes is the practical advantage.

## Comparison on full positions

Undoing one template per pair produced 585,624 distinct fixed-corner
starts. These are deliberately difficult on one side. They are
correlated, deterministic examples. Their hit rate does not estimate
a success probability on random FTO scrambles.

| Ordinary two-sided baseline | Starts | Also covered by entrance cancellation |
|---|---:|---:|
| Rank at most eight, published 23-turn finish | 276,979 | 188,643 |
| Solved with a nine-turn entrance on the other side | 304,647 | 207,760 |
| Still open after nine, ranks 9 and 9 | 81 | 56 |
| Still open after nine, ranks 9 and 10 | 3,917 | 2,691 |

The cancellation method covered **2,747 of 3,998** starts still open
after nine. The unchanged [probe](../probe31.rs) solved all 3,998
at ten, testing 10,028 endpoints including retries. All 3,998 baseline
words pass physical replay. Six direct window repairs also apply to
these hard starts and all six overlap the 2,747. **Zero additional
starts** survived the comparison with depth ten. This comparison says
nothing about every possible eight-move prefix leading to a given
predecessor. The ordinary baseline uses an external 23-turn guarantee
for ranks up to eight.

## Shortening the finish independently

We also tried to replace a segment of seven or eight moves by at most
six. The [matcher](windows.cpp) indexes 6,295,329 normal words through
six turns, aligns one edge by a free rotation, then checks the full
state at the splice. We test segments crossing a detour, subgroup or
anchor boundary first and stop at the first repair for that finish.
A pilot of 128 rows per pattern yielded one hit. It is included in
the full results.

Simple repeated-face cancellations, including across an opposite face,
produced no direct 22-turn finish in the saved words. Across 398,989
words examined before early exits, 13,719,316 window probes found 57
different finishes. Of these, 52 cross a boundary and five are internal.
Thirty-five replacements work even with all sites labelled. The other
22 require matching centre colours. The 35 universal successes use 33
distinct rules. Symmetry gives one more row. The 58 rows represent
29 symmetry orbits, with 18 solutions of length 21 and 40 of length 22.

For example, row 15576 used a nine-turn entrance and this 24-turn finish
in physical face notation.

```text
L' BL BR BL' L   F' BL' U' BL U F D F   D BL' D F BL' U L' U F BL' B
L' BL BR BL' L   D F U BR U' BR'        D BL' D F BL' U L' U F BL' B
```

The middle segment crosses the shift-to-anchor boundary and saves two
turns. Lean checks that it has the same effect on every state. The
second line works with any nine-turn arrival at that finish.

## Verification

From the repository root, with Python 3.10+ and the pinned Lean toolchain,
run the small replay.

```sh
bash upper/fmc31/reproduce.sh
```

This checks the compact evidence, builds `Fto.Sliced` and `Fto.Orbit`,
and generates a certificate in a fresh directory under `data/`. No
solver databases or GPU are required. All proof checks use the Lean
kernel. The main results in namespace `Fto.Fmc31` are

- `viaWindow` proves 31 after an entrance of length at most nine to
  any of the 58 recorded endpoints or its symmetry images.
- `applyRule` proves strict shortening and equality of the resulting
  state in arbitrary surrounding words for each of 33 replacements.
- `viaEntrance` proves 31 for each of the 2,876 recorded endpoints
  after any prefix of length at most eight followed by any of the eight
  specified last moves. The proof checks all 23,008 predecessor solutions.

The mapping of the binary frontier to physical states, the interpretation
of the ranks, the eligibility of those eight moves, the counts and the
coverage of other cells remain outside these Lean theorems.

To regenerate the search and baseline from the [pinned inputs](../results/long31/long31-inputs.sha256),
use the same command with the following arguments. The full run also
requires Cargo, the locked dependencies and a C++17 compiler.

```sh
bash upper/fmc31/reproduce.sh full /path/to/words.bin /path/to/ranks.bin
```

[Repairs](results/repairs.tsv) give the original 72 stickers, solution,
source row, symmetry and internal replacement. The source fields for the
transported row refer to the original witness. Words use hexadecimal
native move IDs from [convert.py](../convert.py), with direction reversed
by XOR 8. [Complete entrances](results/complete.tsv.gz) store the
eight nominal words per row. Each hit records the decimal last move,
detour length, shift length, first-return flag and hexadecimal word.
The [comparison](results/comparison.tsv.gz), [matched repairs](results/matched.tsv.gz)
and [depth-ten solutions](results/probe10.tsv.gz) retain the exact
hard starts and results. The [audit](results/audit.log) and
[digests](results/replay.sha256) provide the full run checks.
