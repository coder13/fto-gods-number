# Combining checkerboard finishes on the same edge arrangement

Two batches of real scrambles gave **321,305 complete blocks** and
299,816,121,600 distinct position orbits inside those blocks. Each block
consists of the 933,120 positions obtained by turning the four B faces
from a given position. A block cuts across the usual fixed-edge and
fixed-centre families. We do not add these counts to earlier coverage
because the same positions could already be included.

## A smaller lookup

The [checkerboard group](global-checker-cells.md) splits into 11,520
corner actions and 81 rotations of the four edge triples. The distance
in this product is tabulated by breadth-first search. It need not equal
the sum of two distances. A 14-turn scramble leaves room for nine
checkerboard turns, with just 2,489 possible misses. A 13-turn scramble
leaves room for ten, with 32 misses. Any scramble through 12 finishes its
whole block.

Suppose the first two entries in a block have the same edges. The
relative action from the second entry to the first is (d,0) because
the edge rotations are uniquely visible. Hence a position reached from
the first by (x,t) needs (dx,t) from the second. If their suffix budgets
are r and s, we only need to retain those (x,t) outside the first ball
such that (dx,t) lies outside the second ball.

The [general method](../../upper/key_thirteen.hpp) enumerates all
2,489² = 6,195,121 pairs of possible misses. Partition the misses by
their edge rotation t and only combine members of the same part.
This gives **109,125** pairs. For each pair (x,t), (y,t), append (x,t)
to the list for d = yx⁻¹. The same construction gives the mixed tables.
Test any further entries against just that list. Every comparison uses
the original edge rotation.

| Suffix budgets | Stored pairs | Differences with no shared misses, out of 11,520 |
|---|---:|---:|
| 9 and 9 | 109,125 | 660 |
| 10 and 9 | 904 | 10,864 |
| 10 and 10 | 32 | 11,519 |

In particular **any two distinct entries with identical edges in the
same block, each reached in at most 13 turns, finish that block**.
The 32 overlaps at radius ten occur only at the identity difference.
The counts are native results. The [Lean file](../../lean/Fto/Lower/FamilyWaveSlice.lean)
proves the lookup identity, the remaining coverage obligation and the
transfer from an entry to a target. The product representation, native
tables and particular scrambles still require external verification.

## Controls and timing

Take both solved-side lists from the [free-palette experiment](family_wave_free.md).
Append native move 0 to every scramble, charging one turn in all cases
even when cancellation would be possible. This supplies examples for
the mixed budgets with a common edge arrangement per list. Replay
forward and backward on 60 sites and 72 stickers. Undo the B corner
action at each endpoint and use both named centre rows as the block
key. For repeated identical endpoints use the shortest supplied cost,
capping the remaining budget at 11.

| Quantity | [248862](results/family-wave/slice/audit0) | [99549](results/family-wave/slice/audit1) |
|---|---:|---:|
| Input scrambles | 15,433,778 | 21,878,151 |
| Distinct endpoints | 12,855,170 | 17,135,684 |
| Blocks touched | 12,345,151 | 16,608,494 |
| Complete from a single short entry | 44,723 | 100,416 |
| Additional complete blocks from combining entries | 82,708 | 93,458 |
| Total complete blocks | 127,431 | 193,874 |
| Direct suffix checks | 666,550,579 | 676,729,771 |
| Suffix checks after indexing | 896,485 | 1,113,718 |
| General radius-nine table build, seconds | 1.247 | 1.348 |
| Fixed-edge tables, seconds | 0.008 | 0.030 |
| Indexed scan, seconds | 0.082 | 0.166 |
| Scalar replay, seconds | 20.20 | 18.60 |
| Vector replay, seconds | 6.15 | 10.61 |
| Setup, vector replay, grouping and indexed scan, seconds | 7.33 | 13.92 |

The [native program](family_wave_slice.cpp) checks all parent edges in
the subgroup against site composition. The general table agrees on
every zero-edge-offset difference. A separate direct scan of the first
entry's misses returned the same ordered residual lists, including the
later entries. The first trial replayed the vector version first and the
second reversed the order. Every packed start matched. The vector version
uses NEON on Apple Silicon, with portable replay elsewhere. Both trials
used two replay workers. The timed total sums the stages in the chosen
path. Compilation, factor generation, comparison runs and Lean are
excluded. A full search would also need to account for selecting new
routes, overlap across other batches and checking the output.

The [driver](family_wave_slice.py) reconstructs the common edge for each
list from its first scramble. Across both lists all 162 edge arrangements
after the 81 rotations are in different orbits of size 576. Thus two
counted positions related by symmetry would already have the same edge
and the symmetry would be the identity. At fixed edge the restored
centre row and corner factor uniquely recover a start. The total count
also including incomplete blocks is 26,951,673,476,963 position orbits.
This is a selected sample with unusually reusable inputs.

## Can a bigger rental finish this search?

The [census](BODY_CENSUS.md) contains 654,336,112,126,691,174,304
position orbits. Optimistically assume that every block contributes
933,120 new orbits. One A40 in 720 hours would need to supply over
270 million such blocks per second. At an assumed $0.60 per hour,
$1 million buys six billion GPU-seconds and requires about **116,872
blocks per second per GPU**. Local measured stages supplied about 15,117
complete blocks per second from existing files. This is a CPU measurement
with no demonstrated GPU conversion factor.

The stronger obstacle is coverage. From the [normalized prefix counts](global-checker-cells.md#counting-the-necessary-entries),
write P(d) for the cumulative number of candidate prefixes through d
turns for one final class. Even allowing partial blocks and either
final class, through 14 turns at most 2 P(14) blocks can be touched,
or 13.548% of the space rounded up. An acceleration of this exact
method cannot solve the entire puzzle.

For a construction counting only **complete blocks**, apply the
four-unit charge to the finished subset for each side. For a prefix
cap d of 14 or 15 the two sides together supply at most

    2 floor((P(d) + P(12) + P(13) + P(14)) / 4)

complete blocks, even if none overlap. Dividing by 33,659,265,024,000,000
gives at most 7.057% through 14 or 47.456% through 15, rounded up.
This uses the earlier finite pair and triple exclusions. Lean checks the
conditional arithmetic. Combining partial coverage from opposite sides
can evade the complete-block bound. No missing route proves a lower bound.

## Reproduce

Use Python 3.10+ and a little-endian C++17 host in `lower/h200`.
The first command recomputes the [saved summary](results/family-wave/slice/result.json)
and checks the edge orbits. The second takes a new output directory and
the path lists created by `family_wave_free.py --run`.

```sh
python3 -B family_wave_slice.py
python3 -B family_wave_slice.py --run ../../data/slice-repeat --factors ../../data/free-rebuild
cd ../../lean
lake build Fto.Lower.FamilyWaveSlice
```
