# Ten turns to the short family

**We have 29-turn solutions for all 88,807,680 positions where neither
checkerboard can enter the short family before turn ten and each has
at most one ten-turn entrance.** The global upper bound in this
project remains [32](STATUS.md).

The [corner census](CORNER_TAIL.md) measures the actual number of misses
at the shorter budgets below and counts the gain from choosing either
face class on the way to shape 1.

## What changed

Let r be the ordinary distance from a one-sided projection to any of
the 27 trapezoid targets. Let s be the distance to just labels 1 through
10 and 19, the short family. These names refer to the two families in
[the earlier census](REPAIR.md). Membership alone gives no improved
guarantee for finishing.

Looking at all shortest paths to the full target set tells us whether
s = r. It gives no distance to the short family when s > r. A new
[multi-source search](short_rank.cu) starts from only the eleven selected
seeds. A path decreasing s may go sideways or uphill in r.

Of the 56,215,569,576 rank-nine projections with no shortest entrance to
the short family, **56,215,565,388** reach it in ten turns and **4,188**
need eleven. These are projection counts before lifting the edges,
opposite centres and corners.

| s | Compressed slots | One-side projections |
|---:|---:|---:|
| 0 | 11 | 2,592 |
| 1 | 81 | 19,260 |
| 2 | 873 | 227,664 |
| 3 | 9,301 | 2,460,564 |
| 4 | 101,361 | 26,908,488 |
| 5 | 1,105,719 | 292,569,888 |
| 6 | 11,878,270 | 3,143,480,040 |
| 7 | 122,483,721 | 32,413,430,364 |
| 8 | 1,012,536,361 | 268,017,331,068 |
| 9 | 2,700,223,703 | 715,014,740,676 |
| 10 | 279,353,274 | 73,922,100,012 |
| 11 | 125 | 9,384 |
| **Total** | **4,127,692,800** | **1,092,833,280,000** |

The [GPU run](results/repair/short-rank.log) used the existing transition
table. The [native verifier](native_descent.cpp) instead reads the move,
frame, centre and edge data from Lean source files. It checked both
[ordinary](results/repair/all-native.log) and [short](results/repair/short-native.log)
distances. Each check inspects all 66,043,084,800 directed arcs. The zeros
are exactly the specified seeds, each positive entry has a descent and
adjacent entries differ by at most one. The first two properties give an
upper bound and the last excludes a shorter path to any seed.

## Both checkerboards

For each shared edge permutation, count the qualifying centre assignments
on the two sides. Multiply those counts and the 960 possible corner
assignments. Sum over shared edges. The [implementation](uniform_mass.rs)
uses 10,568 edge orbits, checks 856,008 directed lifts, and verifies
invariance under the centre stabilizers. It also recovers the old
shortest-path totals. This multiplication applies to the projection
conditions alone. Finish failures on opposite sides can be correlated.

| Condition on both sides | Fixed-corner positions |
|---|---:|
| s ≥ 10 | 144,843,245,622,456,238,080 |
| s ≥ 10 and r ≥ 9 | 104,574,512,581,595,550,720 |
| s = 11 | 57,565,440 |
| s = 11 and r ≥ 9 | 46,920,960 |
| s = 11 and r ≥ 10 | 28,800,000 |
| r = 11 | 138,240 |

The rows overlap. See the [full matrix](results/repair/short-matrix.log).
In particular, 104,574,512,581,548,629,760 positions have both r ≥ 9
and a minimum s of exactly ten. This is a test population defined by
entrance distances. It is not a count of failures at 29 or 31.

## Direct check of both s = 11

The [physical enumeration](exceptions.rs) expands the 125 slots under the
projection symmetries, tries the 81 edge lifts and joins matching opposite
colourings. It obtains 59,964 distinct non-corner configurations. The
product with the 960 corners gives exactly 57,565,440 positions, matching
the independent orbit count. Reducing by symmetry gives 1,206,466 representatives.
The [native expansion](results/repair/far-native.log) separately marked
each of the 57,565,440 positions once, using the 60-site model.

The [solver](results/repair/far-words.log) tried both sides, all target
families, entrance lengths through eleven and up to 256 endpoints per
side and length. It found **1,206,466 solutions in at most 29 turns**.
Of those, 767,222 use exactly 29 turns. These are witness lengths and
make no optimality claim. Every solution passed both geometric sticker
and native [replay](results/repair/far-gen.log).

The [compressed catalogue · local file](../docs/research/local-data.tsv#L3679) contains sorted
physical starts with their solutions. The [generator](short_eleven.py)
reconstructs 148 Lean pages. The [kernel checks](results/repair/far-lean.log)
and [combined theorem](results/repair/far-proof.log) establish 29 turns
for the stored states and their symmetry images. Generating the modules
from the catalogue avoids storing another 200 MB of hexadecimal source.

## What would prove a new bound?

[ShortCover.lean](../lean/Fto/ShortCover.lean) lifts decreasing paths in the
short table to actual face turns. The generated `Fto.Sliced.Far29.conditional`
theorem combines that result with the replayed list. Its hypotheses are
the distance descent, the identification and coverage of the physical
projections including the exceptional join, and a uniform finish from
the selected short targets. The first two still rely on external checks.
The third is open for all three budgets below.

| Global target | Sufficient finish after ten turns | Weighted entries missed at least by volume | Share |
|---:|---:|---:|---:|
| 31 | 21 | 714,445,736,136 | 0.96% |
| 30 | 20 | 13,875,391,506,336 | 18.63% |
| 29 | 19 | 45,613,059,756,200 | 61.23% |

The [capacity test](results/repair/short-profile.log) sums the sizes of
the subgroup balls for the references stored **within each key** of the
depth-16 database. For a key with 933,120 shifts the deficit is at least
max(0, 933120 − sum of ball sizes), even if all balls are disjoint.
The denominator is 74,494,328,832,000 weighted short entries. At 21
the measured missing count is 2,660,541,035,864 (3.57%). The test uses
one fixed key representation. Other normalizations, extra references,
different entrances and unrestricted solves can all improve coverage.
It does not show that any physical state requires more than a given budget.

The weaker theorem `Fto.Sliced.Far29.flexible` allows solutions from any
entrance of length at most ten. An additional argument is needed only
for starts with such an entrance but no affordable finish from any of
them. A uniform finish is sufficient, and may be unnecessarily strong.

## Matched trial on minimum s = 10 and both r ≥ 9

Of 8,388,608 seeded draws, 27,734 met the filter. Each had s = 10 on
both sides. The first three searches below are confined to ten-turn
short entrances. The last tries all families and permits a shorter or
longer entrance. Each used the same ordered inputs and a cap of 256
endpoints per side and depth. All solutions passed native replay.

| Search | First entrance succeeded | Endpoints tried | Solved |
|---|---:|---:|---:|
| [10 + 19 · local file](../docs/research/local-data.tsv#L3682) | 10,241 | 105,734 | 27,734 |
| [10 + 20 · local file](../docs/research/local-data.tsv#L3683) | 19,761 | 44,766 | 27,734 |
| [10 + 21 · local file](../docs/research/local-data.tsv#L3684) | 26,812 | 29,134 | 27,734 |
| [Flexible 29 · local file](../docs/research/local-data.tsv#L3680) | — | 59,520 | 27,734 |

The [trial log](results/repair/ten-more.log) records search order,
lengths, checksums and replay results. Endpoint visits can repeat.
The flexible search needs fewer attempts at 29 in this sample.

## Where the sample missed the difficulty

Count shortest paths to a short target by adding the counts of all
descending moves, starting with one empty path per seed. We cap each
sum at 255. That preserves every threshold below 255. Different words
can have the same effect. No independence of their outcomes is assumed.
This [native count](results/repair/short-paths.log) finds just 14,688
one-sided projections at s = 10 with one shortest path.

The [two-sided count](results/repair/paths-matrix.log) includes s = 11
as zero ten-turn paths. Both sides must have s ≥ 10.

| Maximum paths per side | Positions |
|---:|---:|
| 0 | 57,565,440 |
| 1 | 88,807,680 |
| 2 | 478,644,480 |
| 3 | 1,739,761,920 |
| 4 | 7,039,330,560 |
| 8 | 734,058,673,920 |

After removing the first catalogue, the second row contributes 31,242,240
positions. The [native audit](results/repair/one-native.log) checks that
the 32,544 new bases are disjoint from the old bases and that 651,488
symmetry representatives expand to exactly this set.

| Search on the same 651,488 representatives | Solved | Missed |
|---|---:|---:|
| Short only, 10 + 19 | 317,064 | 334,424 |
| Short only, 10 + 20 | 531,971 | 119,517 |
| Short only, 10 + 21 | 639,703 | 11,785 |
| Flexible 29 | 651,488 | 0 |

The [restricted trial](results/repair/sole.log) checks the exact
partition into solved and missed starts and replays the hits. Its last
line exhibits a miss at 31 that the flexible solver solved in 28 turns.
The fixed policy can fail even when ample shorter solutions exist.
Nothing here bounds an optimal solution from below. The [flexible
catalogue · local file](../docs/research/local-data.tsv#L3681) passed the [two replays](results/repair/one-gen.log)
and [Lean checks](results/repair/one-proof.log). The theorem
`Fto.Sliced.One29.union29` covers all symmetry images of both catalogues.

The [paired follow-up](CORNER_TAIL.md#when-spending-an-extra-move-helps)
tested ordinary nine-turn routes on the 11,785 misses at 31. It also
found 29-turn solutions via ten-turn entrances for every representative
left over after that test.

### Moving into the catalogues

The [neighbourhood check](results/repair/short-nearby.log) starts from
the union of non-corner bases. It checks that the twelve frame changes
preserve the union and that each of the 11,520 corner arrangements has
one frame restoring the reference corner. It then expands the bases
by inverse turns, dropping duplicates and earlier layers.

| Turns to a checked base | Cumulative bases | Fixed-corner positions | Bound |
|---:|---:|---:|---:|
| 0 | 92,508 | 88,807,680 | 29 |
| ≤ 1 | 1,572,540 | 1,509,638,400 | 30 |
| ≤ 2 | 20,794,284 | 19,962,512,640 | 31 |

Lean checks the implication from a route into a stored orbit to the
combined move bound. The counts and the mapping to physical positions
are external. The rows overlap and may also overlap earlier results.
For an H200 run we still need a way to certify groups with many entrances
and to repair failures at a measured cost. Individual replays alone
cannot justify a five-hour budget.

## Reproduction

Replay the catalogue without a GPU, the solver or the search databases.
Start at the repository root. The `--lean` option writes generated modules
under `lean/Fto`. Omit it to run only the two Python replays.

```sh
set -eu
python3 -B upper/short_eleven.py upper/results/repair/far29.tsv.gz --lean lean/Fto
python3 -B upper/short_eleven.py upper/results/repair/one29.tsv.gz --one --lean lean/Fto
(cd lean && LEAN_NUM_THREADS=8 lake build Fto.One29)
```

To regenerate the data, use the inputs from [the original workflow](REPRODUCE.md)
including `cover.bin`, `joint.bin`, `ranks.bin` and the ORW1 witnesses.
The two generators below require new output paths for their binary tables.

```sh
set -eu
cargo build --release --locked --manifest-path upper/Cargo.toml \
  --bin uniform-mass --bin anchors --bin exceptions
c++ -O3 -march=native -std=c++17 -pthread upper/native_descent.cpp -o data/upper/check-distance
c++ -O3 -march=native -std=c++17 -pthread upper/terminal_load.cpp -o data/upper/path-count
nvcc -std=c++17 -arch=sm_86 -O3 upper/short_rank.cu -o data/upper/short-rank
(cd data/upper && ./short-rank 526334 short.bin)
data/upper/check-distance data/upper/ranks.bin 10 134217727
data/upper/check-distance data/upper/short.bin 10 526334
data/upper/path-count --short-paths data/upper/short.bin 7 data/upper/paths10.bin
cd data/upper
u=../../upper
b="$u/target/release"
w=trace16/words.bin
"$b/uniform-mass" --short-matrix short.bin paths10.bin
"$b/exceptions" --short-eleven short.bin --bases >far-bases.txt
"$b/exceptions" --short-eleven short.bin --compact --enumerate >far.txt
python3 -B "$u/extended_check.py" short-eleven
"$b/anchors" --probe31 "$w" --all-file far.txt 29 11 256 flex >far.tsv
python3 -B "$u/short_eleven.py" far.tsv --input far.txt
"$b/exceptions" --short-one short.bin paths10.bin --bases >one-bases.txt
"$b/exceptions" --short-one short.bin paths10.bin --compact --enumerate >one.txt
python3 -B "$u/extended_check.py" short-one
"$b/anchors" --probe31 "$w" --all-file one.txt 29 11 256 flex >one29.tsv
python3 -B "$u/short_eleven.py" one29.tsv --one --input one.txt
python3 -B "$u/short_nearby.py"
for n in 29 30 31; do
  "$b/anchors" --probe31 "$w" --all-file one.txt "$n" 10 256 short10=short.bin \
    >"sole$n.tsv" 2>"sole$n.log"
done
python3 -B "$u/short_trial.py"
"$b/anchors" --probe31 "$w" 8388608 32117 29 10 256 short10=short.bin >ten29.tsv
for n in 30 31; do
  "$b/anchors" --probe31 "$w" --all-file ten29.tsv "$n" 10 256 short10=short.bin >"ten$n.tsv"
done
"$b/anchors" --probe31 "$w" --all-file ten29.tsv 29 11 256 flex >flex29.tsv
python3 -B "$u/check_probe31.py" ten29.tsv --count 27734 --bound 29
python3 -B "$u/check_probe31.py" ten30.tsv --input ten29.tsv --bound 30
python3 -B "$u/check_probe31.py" ten31.tsv --input ten29.tsv --bound 31
python3 -B "$u/check_probe31.py" flex29.tsv --input ten29.tsv --bound 29
```

For the capacity test use the `profile` command with `score21.bin` in
[the repair workflow](REPAIR.md). The optional path counts may be
omitted from `--short-matrix` when only the rank join is needed.
