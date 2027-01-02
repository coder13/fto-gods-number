# Can short FTO solutions share a checkpoint?

## Which question matters?

To exclude a solution through 23, a checkpoint must catch **every**
possible solution through 23, or the search must check the other paths
separately. To prove an upper bound it suffices to find **one** successful
route per start. There can be many such routes.

A fixed list of complete positions is expensive. After combining turns
of the same face and sorting adjacent commuting opposite faces, there
are at most 29,393,241,312,033 words of length at most 12. Rotating a
position conjugates the moves, so this bounds the size of each ball
modulo rotations. Even with no overlap, a list within 12 moves of
**every** start needs at least 1,068,549,503 complete positions. This
does not bound a list intended only for the hardest starts.

## A checkpoint that really is required

Follow the twelve centres of each alternating face class separately.
For each, measure the minimum number of turns to match any one of the
twelve solved orientations, ignoring all other pieces. Write D for the
smaller distance. The two sides may choose different frames. Reaching
D = 0 only solves one centre set in some frame.

A turn changes D by at most one, since it can be undone in one turn.
If D starts above k, every solve has a first crossing from k+1 to k.
[GlobalGate.lean](../../lean/Fto/Lower/GlobalGate.lean) proves the
two-phase search equivalence on the native model for any budget and
threshold. It also checks that turns preserve the two palettes, and
that a cheaper arrival at the same full state can replace a longer one.
For a 23-turn search the crossing at turn t leaves at most 23−t turns.
Starts already inside the threshold need their own treatment.

[Native census](results/global-gate.json) counts the one-palette
shapes up to symmetry. A first crossing in the full puzzle requires
one **common inverse turn** taking both centre sets above k. For
each side and row, record the 16 possible turns as a mask. A pair
qualifies exactly when its masks intersect and its minimum distance
is k. Count these pairs by mask frequencies. Multiply by the number
of edge and corner arrangements and divide by 12 for rotations, using
the [state-space calculation](BODY_CENSUS.md).

| k | Shapes at k | Possible first-entry shapes | Median turn in the larger sample | First entries on turns 10–13 |
|---:|---:|---:|---:|---:|
| 1 | 1 | 1 | 21 | 155 / 49,437 |
| 2 | 4 | 4 | 19 | 1,641 / 49,437 |
| 3 | 39 | 39 | 15 | 7,240 / 49,437 |
| 4 | 274 | 272 | 3 | 839 / 18,265 |

Medians and denominators include only paths starting above k. The
one-shape threshold applies to about 99.94% of all starts, but its
boundary still contains 16,313,264,756,490,240,000 full positions
modulo rotations.

The larger sample consists of 49,437 recorded 23-turn solutions from
two asymmetric partitions. The second sample has 340 such words for
positions with six symmetries. These are selected solutions of unknown
optimality. For each path take the set of shapes visible on either
side after 10, 11, 12 or 13 turns. Greedy disjoint packing finds 162
mutually disjoint sets in the larger sample and 54 in the second.
Thus even a flexible window needs at least that many distinct centre
shapes to intersect those particular paths. This leaves open the
possibility of different solutions through a smaller set.

## Using the far end for candidates

Each side has 132 assignments at distance seven. All 17,424 ordered
pairs fall into [53 symmetry classes](results/global-gate-peaks.json).
Those pairs describe 4,006,139,461,632,000 positions modulo rotations.
The individual distances cannot be added because one turn can help both.

For each pair class, select one full position minimizing the existing
conditional sticker-match score through 23. Enumerate 40 corner classes,
all orientations of the pair, and optimize the even edge permutation
by a subset and parity dynamic program. The group action preserves the
score, as checked by the transported weight matrices. The minimizer is
a candidate only. Its solution says nothing about other edge and corner
arrangements in that class. No new distance exclusion follows.

The first one-second CPU pass found 17 solutions. A symmetry transfer
from order-six entry 11756 supplied another for pair 22, and a three-second
pass on the rest supplied 11. The [29 positive words](results/global-gate-peak-bank.tsv)
are replayable. The 24 remaining cases are a screening queue, without
a certified minimum distance. To export them by decreasing symmetry order
add `--handoff NEW.tsv` to the peak replay command. The exported paths
are legality witnesses and may be very long.

The common-turn test reduces the distance-six layer from
621,319,221,234,302,976,000 to 61,714,412,863,488,000 potential
first-entry positions. Even this reduced boundary has more positions
than the starts above six. This is a reduction of one intermediate
set, with no corresponding claim of end-to-end speedup.

## Repeat the checks

Run from the repository root with Python 3.10+, C++17 and the pinned
Lean toolchain. All searches below are local CPU checks.

```sh
(cd lean && lake build Fto.Lower.GlobalGate)
cd lower/h200
python3 -B global_gate_test.py
python3 -B global_gate.py
python3 -B global_gate_peaks.py
python3 -B global_gate_screen.py
python3 -B extend23.py --six --bank results/extend23/six-bank.tsv --out ../../data/gate-replay
python3 -B global_gate_screen.py --extensions ../../data/gate-replay/pending.tsv
```

The first Python check independently searches both 369,600-row graphs
without reducing by symmetry. The JSON-producing programs can be compared
with the saved files. The replay commands check supplied solutions on
60 native sites and 72 physical stickers. To run fresh timed searches
add `--cpu /path/to/target-cpu --ms 2000 --out NEW.tsv` to either
screen command. Timing affects the hits. A miss proves nothing.

The extension test took 40 end extensions with three symmetries outside
the 1,448 complete bodies, ordered by the two centre distances, then by
row number. Row zero had already been solved separately. The two-second
pass found [16 words](results/global-gate-bank.tsv) and handed off
[24 rows](results/global-gate-pending.tsv). This file records the initial
handoff only. Later work already found a 23-turn solution for ext1913.
