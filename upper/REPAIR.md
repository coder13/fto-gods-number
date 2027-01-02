# How much of FTO fits in 29, 30 or 31 turns?

**The global bound in this project remains [32](STATUS.md).** We checked
29-turn solutions for the entire two-sided exceptional case in Lean. We also
completed a 22-turn finish test for one shape, and counted where the method
can be used. Proving 31 requires covering the remaining starts, even if
their fraction is small.

[Ten turns to the short family](SHORT_ENTRANCES.md) extends the
shortest-path experiment below. It measures the cost of longer
entrances, covers all 57,565,440 positions at short distance eleven on
both sides and compares the remaining finish requirements for 29–31.

We use the regular puzzle with free rotations, a unit cost for a turn in
either direction and indistinguishable centres of each colour. There are
31,408,133,379,194,880,000,000 positions with a reference corner fixed.

## Which problem gets smaller?

The rank of a position on one checkerboard is its distance to a target
after forgetting the corners, the opposite centres and 81 ways to label
the edges within their four triples. For 31, a rank of eight or less on
either checkerboard is enough by the published 23-turn finish. A rank
of nine allows 22 more moves and a rank of ten allows 21. A longer entrance
is useful whenever it saves at least as many turns at the finish.

[RepairFrontier.reduce](../lean/Fto/RepairFrontier.lean) gives a sufficient
test. For each ordinary projection choose a common entrance word. Collect
the complete list of terminal positions for which a fast finish is still
missing. Rewind just those positions through the chosen word. A different
route, the other checkerboard or a direct solution may handle each resulting
start. Lean proves the cancellation and coverage steps. The theorem needs a
descending rank table, the published terminal bound, a sound test for a
missing finish, and all the required plans. We lack the full set of plans.

The [phase comparison](STRETCH29.md) gives reasons to keep the boundaries
flexible. In particular, the middle step of the fixed-frame TNoodle
variant needs at least 16 turns for an independent worst-case guarantee.
That argument leaves adaptive three-phase methods open.

## The two-sided exception is solved in 29

The 32-turn census deferred 18 projections. When **both** face classes
belong to that list, [RareJoin.both29](../lean/Fto/Rare29Join.lean) proves
29 for every legal completion. The join keeps 11 bases. For each one the
kernel replays words on all 11,520 spatial corner arrangements, then
uses symmetry. This result needs neither the terminal search nor any
external assumption about the rank table.

[RareJoin.nearby](../lean/Fto/Rare29Join.lean) also covers all legal
corner completions when the other 36 sites can be brought to a retained
base in one or two moves. The [external enumeration](results/repair/neighborhood.log)
counts distinct bases, then multiplies by 960 fixed-corner choices.

| Radius | Bound | Cumulative bases | Fixed-corner positions |
|---:|---:|---:|---:|
| 0 | 29 | 1,512 | 1,451,520 |
| 1 | 30 | 25,704 | 24,675,840 |
| 2 | 31 | 340,200 | 326,592,000 |

These counts can overlap the [earlier 29-turn catalogues](STRETCH29.md).
The [generator](rare29.py) uses the earlier physical words in
`stretch/thin.tsv`. The [Lean build](results/repair/lean.log) needs only
the committed certificates.

## How often can we choose the finish?

For each projection, [terminal_load.cpp](terminal_load.cpp) takes the union
of the destination labels of all decreasing moves, starting at the 27
targets. Weights expand centre representatives to their real multiplicities.
Label zero is unreachable by descent from a positive rank. The other
26 labels fall into two families. The short labels are 1 through 10 and
19. The names refer to the solver's historical classification.

| Rank | Projections | Just one reachable label | Short only | Long only | Both families |
|---:|---:|---:|---:|---:|---:|
| 7 | 66,027,701,124 | 59,886,544,728 | 27,962,571,924 | 34,760,384,016 | 3,304,745,184 |
| 8 | 449,491,646,892 | 291,618,435,708 | 151,406,940,684 | 201,089,779,452 | 96,994,926,756 |
| 9 | 563,400,143,844 | 25,733,793,408 | 27,497,013,048 | 56,215,569,576 | 479,687,561,220 |

The last three columns partition each row. A single label can still be
reached by several words. The [census](results/repair/terminal.log)
checks the centre partition, the weighted mass at every rank and the
absence of empty masks. It uses 64-bit counters for the size histogram.

### A conditional bound on the number of hard positions

Write H(k) for an upper bound on the number of target positions needing
more than k turns. We use the radius-one **trapezoid** column and the
replacement lengths for depths 24 and 25 in
[Arhan Chaudhary's computation, §§5–6](https://gist.github.com/ArhanChaudhary/726b0670d9fcb5a1eafb2578d8dd42b0).
The resulting H(22), H(21), H(20) and H(19) are 307,422,631,139,
6,196,315,270,258, 29,248,765,875,383 and 69,516,026,132,544.

For a set U of labels let w(U) count the target projections in it and let
n(U) count the rank-r projections whose entire mask lies in U. A subset
sum transform checks all 67,108,863 nonempty subsets. The maximum ratios
n(U)/w(U) are 906,801,504/72, 449,491,646,892/5,508 and
563,400,143,844/5,508 for ranks seven through nine. For rank ten we use
[6,617,546,556/5,508](MASS.md).

For each reachable label fix one decreasing word. It injects the hard
completions of the start into the hard completions of its destination,
with r fewer turns available. Sum over the 288 projection symmetries
as in the [original counting argument](README.md#counting-the-unresolved-positions).
At any load threshold, each start above the threshold has every destination
above it. Apply the ratio inequality to those labels and sum over all
thresholds. The factor 3,456 accounts for 288 symmetries and 12 spatial
frames. The calculation uses one side and charges the whole rank-eleven
layer. It never multiplies failure probabilities.

For a budget b, sum Q(r) H(b−r) for r from b−22 through ten, add
96 × 28,740,096,000 and round down once. Here Q(r) is the ratio just
given. The [Lean arithmetic](../lean/Fto/TerminalLoad.lean) is conditional
on the census inequalities, the physical transports, the terminal counts
and the partition of starts. The [independent arithmetic check](terminal_mass.py)
uses rational numbers and truncates percentages downwards.

| Budget | At most this many outside | At least within |
|---:|---:|---:|
| 29 | 3,584,840,671,066,648,474,746 | 88.58626640% |
| 30 | 694,034,841,033,298,123,696 | 97.79027033% |
| 31 | 38,890,046,219,688,212,131 | 99.87617842% |

These are worst-case counts under the stated inputs. They give no
estimate of the probability that the diameter is 31.

### Separating short and long destinations

We can spend a larger fraction of the allowed incoming load on short
destinations because they have fewer unverified finishes. Let S and L
be the short and long weights in U. Their totals across all positive
labels are 2,592 and 2,916. For a layer of size N, choose B such that

    n(U) ≤ (N − B) S / 2,592 + B L / 2,916

holds for **every** U. Each subset gives a linear constraint on B.
Intersecting the admissible integer intervals gives the following minima.
This bounds the sum without choosing routes for individual starts.

| Rank | Only long destinations | Smallest feasible B |
|---:|---:|---:|
| 7 | 34,760,384,016 | No feasible choice |
| 8 | 201,089,779,452 | 202,155,423,028 |
| 9 | 56,215,569,576 | 56,215,569,576 |
| 10 | 4,836 | 4,836 |

At rank eight, assigning every flexible case to the short family fails
on label mask 131463168. The adjusted amount is 1,065,643,576 larger.
Rank seven keeps its original ratio. See the [ranks 7–9 census](results/repair/terminal.log)
and the [rank-ten check](results/repair/r10.log).

Let α = (N − B)/2,592 and β = B/2,916. In the rows we use, α ≥ β.
At each threshold the right side becomes β times the full target weight
plus (α − β) times the short weight. Summing gives a bound on the number
of hard starts in this layer of

    β H(k) + (α − β) H_short(k),    k = budget − rank.

For 21 turns the [rescore](results/repair/score21.log) gives a short-family
upper count of 2,660,541,035,864 misses. For 22 turns the
[streaming test](short_pass.cu) revisits every incomplete short key, tests
all normalizations, and tries one or two extra turns before the stored
finish. Its [weighted count](results/repair/short.log) drops from
184,078,938,424 to 42,371,536,344. The complete shape 1 test below
removes its remaining 8 × 21,874,291, giving 42,196,542,016. These are
counts of missing witnesses. They can overstate the true hard sets.

| Budget | Refined maximum outside | Conditional minimum within |
|---:|---:|---:|
| 29 | 3,578,176,316,740,931,726,426 | 88.60748496% |
| 30 | 646,314,356,340,639,260,840 | 97.94220704% |
| 31 | 20,162,378,900,547,311,980 | 99.93580523% |

[Lean checked](results/repair/layer.log) the threshold argument and all
six numerical implications. [Python](results/repair/mass.log) separately
reconciles the histograms, marginal totals, subset ratios, shape weights
and final arithmetic. The refined figures additionally depend on the
ORW1 word and distance checks, the normalization and symmetry weights, and
the GPU searches. The short pass checked 151,474 individual results on
the CPU. Only shape 1 had every repaired entry replayed on stickers.
The reduction in the upper count for 31 is 48.15%. It does not establish
a new diameter or a runtime for resolving the rest.

## A complete 22-turn finish test on shape 1

A solver shape is a symmetry class of configurations modulo turns of one
face class. The 27 shapes have a different numbering and meaning from the
27 projection labels. A key fixes a shape and the opposite colouring relative
to the corner frame. It has 11,520 × 81 = 933,120 shifts. Shape 1 has
369,600 keys, so this test covers **344,881,152,000 indexed entries**
before applying its symmetry weight.

1. Recompute all 369,600 keys against the existing depth-16 ORW1 words
   and exact subgroup distances. The [full CPU check](results/repair/front.log)
   includes 355,812 keys reported complete and 13,788 with misses.
   The initial list contains 118,901,155 misses.
2. Try all normalizers and bounded detours from each miss. The first
   [GPU pass](results/repair/ordered.log) ends at depth eight. It can use
   short returns of length three to five. An [independent Rust replay](results/repair/physical.log)
   reconstructed and checked all 118,893,429 successful words on 72 stickers.
   Its exact set of 7,726 remaining entries matches the saved binary file.
3. Try longer returns of length six to ten, then both types of searches
   through total detour length twelve. This [second pass](results/repair/traced.log)
   leaves three entries. Clear the unused nibbles of every renamed return
   before packing the next move. Earlier exploratory counts obtained before
   that correction are discarded here.
4. The [bridge search](repair_bridge.cpp) finds two candidate scores
   covering all three entries and recovers one word of length 16 as
   3 + 10 + 3. The search table supplies suggestions only. The
   [saved reference](results/repair/anchor.txt) can be replayed directly.

| Detour length | Misses left after the short pass | Misses left after the additional passes |
|---:|---:|---:|
| 0 | 81,742,546 | |
| 1 | 58,554,805 | |
| 2 | 21,874,291 | |
| 3 | 6,001,313 | |
| 4 | 1,520,376 | |
| 5 | 252,141 | |
| 6 | 45,228 | 6,127 |
| 7 | 16,459 | 3,463 |
| 8 | 7,726 | 1,195 |
| 9 | | 164 |
| 10 | | 23 |
| 11 | | 5 |
| 12 | | 3 |
| Extra reference | | 0 |

The second column of results starts with the **output at depth eight**
from the first pass. These numbers measure a search procedure, not optimal
distances. [Rust](repair_replay.rs) checks the partition and builds full
solutions for the 7,723 detours and three extra starts. Python replays all
7,726 in geometric and native coordinates. [Lean](../lean/Fto/RepairTail.lean)
checks those words on the stored starts. The counts at lengths 19 through
22 are 6, 91, 912 and 6,717. The initial key coverage, the large physical
replay, and the mapping between tables and starts remain external to Lean.

The [lift audit](results/repair/fibres.log) checks the complete partition
of 447,120 target patterns. Every short target has three of its 81 edge
lifts in shape 1. Every other target has zero. For each of the
507,184,574,268 rank-nine projections with some short entrance choose one
such word. It transports the edge lifts bijectively. The checked family
therefore supplies a 9 + 22 route for at least
507,184,574,268 × 3 × 369,600 × 960 = 539,871,605,710,424,064,000
fixed-corner starts on that side, about 3.33% of rank nine, subject to the
mapping and search checks. This overlaps the counting bound.

## Where the method gets expensive

Across [all 9,979,200 keys](results/repair/score21.log), the same 160,324,319
words cover every shift of 8,298,487 keys with 22 turns available. With
21 turns that drops to 672,941 keys. The weighted missing count at 21 is
10,771,300,694,373 of 158,645,329,920,000. The [CPU cross-check](results/repair/profile.log)
agrees on all 4,096 sampled keys at both budgets.

Two [stress tests](results/repair/hard.log) used keys 184,768 through
184,831 on shapes 12 and 21. Out of 59,719,680 shifts per test, five
extra moves left 292,013 and 474,883 misses with a 22-turn budget. At
21 turns they left 11,092,450 and 12,539,290. These are selected ranges.
The time to close shape 1 cannot be extrapolated to a global GPU run.

## What if the short family were completely solved?

The [joint census](results/repair/family.log) uses the same edge orbits
as the [two-sided rank matrix](UNIFORM_MASS.md). For each orbit it counts
opposite centre choices conditional on the exact shared edges. It checks
the family flags under all centre stabilizers, the one-sided totals and
the 856,008 directed edge lifts. It reproduces the original rank matrix.
No assumption of independent finish success is involved.

As an experiment grant a 23-turn finish for all targets and a 22-turn
finish for every short target, leaving long ones at 23. Use either side,
and only decreasing entrances. Count a start as left if neither side has
a qualifying entrance. For the last column also grant a 21-turn finish for
all short targets. These are hypothetical tests. We do not apply the
individual word certificates or other ways to solve each start.

| Budget | Left with only the 23-turn guarantee | Left if short takes 22 | Left if short takes 21 |
|---:|---:|---:|---:|
| 29 | 30,990,152,880,908,771,443,200 | 29,230,990,673,964,313,294,080 | 17,085,381,489,158,731,672,320 |
| 30 | 27,335,126,070,407,543,097,600 | 15,643,204,410,019,044,084,480 | 1,835,568,393,263,014,118,400 |
| 31 | 8,546,949,121,628,460,337,920 | 104,574,512,581,595,550,720 | 83,743,699,649,158,759,680 |

Even if **every** target had a 22-turn guarantee, the rule for 29 would
still require at least one rank of seven or less. Both ranks are eight
or higher for 87.032% of the puzzle. Thus completing the 22-turn table
alone would be insufficient for 29. The positions outside this rule can
still have much shorter solutions. A rank-nine entrance plus a 20-turn
finish, for example, would work.

### Can a flexible route handle these starts?

We filtered 1,048,576 legal draws with seed 3102 for ties at ranks
seven, eight and nine. The [probe](probe31.rs) follows the actual edge
lift on every decreasing word on both sides, independently of the family
bit file. It retained starts for which every such destination is long.
We tried a flexible **29-turn** search on their union with up to 256
endpoints per side and entrance length.

| Ranks | Tied draws | Both long only | Solved in at most 29 | Used a longer entrance |
|---|---:|---:|---:|---:|
| 7, 7 | 3,805 | 1,026 | 1,026 | 0 |
| 8, 8 | 177,875 | 35,734 | 35,734 | 83 |
| 9, 9 | 278,969 | 2,794 | 2,794 | 33 |

The search found all **39,554** solutions. It switched sides for 1,890.
These are observations about the chosen search order. The trials do not
prove that either decision was necessary or that the unsampled positions
are covered. See the [filter runs](results/repair/pairs.log), [29-turn
run](results/repair/all29.log), [solutions · local file](../docs/research/local-data.tsv#L3678)
and [native verification](results/repair/all29.native). To repeat the
selection after building the solver, run from `data/upper`.

```sh
a=../../upper/target/release/anchors
for b in 29 30 31; do
    "$a" --probe31 trace16/words.bin 1048576 3102 "$b" 11 256 long-pairs >"pair$b.tsv"
done
cat pair29.tsv pair30.tsv pair31.tsv | cut -f1 >pair-all.txt
"$a" --probe31 trace16/words.bin --all-file pair-all.txt 29 11 256 flex >all29.tsv
python3 -B ../../upper/check_probe31.py all29.tsv --input pair-all.txt --bound 29
```

## Reproduction

From the repository root, check the saved detour partition and all final
physical words, regenerate the Lean tail in memory and compare it to the
committed file. The mass checker verifies the arithmetic and consistency
of the saved summaries. It does not rerun the searches.

```sh
python3 -B upper/check_repair.py
python3 -B upper/check_probe31.py upper/results/repair/all29.tsv.gz --bound 29 --count 39554
python3 -B upper/terminal_mass.py
python3 -B upper/rare_neighborhood.py
(cd lean && lake build Fto Fto.TerminalLoad Fto.RepairTail)
```

The rest requires the large local tables. See the [reproduction guide](REPRODUCE.md)
for the rank file, rank-ten histogram, orbit tables and
[ORW1 recovery](REPRODUCE.md#complete-and-partial-prefix-recovery).
The [hash list](results/repair/file.sha) pins the particular ORW1 stream,
which can vary when several words solve the same problem. Other required
inputs in `data/upper` are `anchors.bin`, `relative.bin`, `near5.bin`,
`far5.bin`, `orbit-jumps10.bin` and the orbit-9 counts below. Only
rediscovering the reference requires the orbit-10 partial scores. Compile
from the repository root on Linux with OpenMP, CUDA and Rust. Set the
architecture for the device in use. Use fresh output paths.

```sh
set -eu
c++ -O3 -std=c++17 -pthread -march=native upper/terminal_load.cpp -o data/upper/load
data/upper/load data/upper/ranks.bin 10 data/upper/long-only.bin
data/upper/load --rank10 data/upper/histogram.txt
cargo build --release --locked --manifest-path upper/Cargo.toml --bin anchors --bin uniform-mass
cd data/upper
u=../../upper
a="$u/target/release/anchors"
# The optional two-sided count also needs joint.bin.
"$u/target/release/uniform-mass" --family-matrix long-only.bin
db=open-orbit9-repeat-away-counts16-96.bin
w=trace16/words.bin
arch=sm_86
c++ -std=c++17 -march=native -O3 -fopenmp "$u/repair_front.cpp" -o front
c++ -std=c++17 -march=native -O3 "$u/repair_bridge.cpp" -o bridge
c++ -std=c++17 -march=native -O3 "$u/finish_profile.cpp" -o profile
nvcc -arch="$arch" -std=c++17 -O3 -DORBIT_LEN=10 "$u/repair.cu" -o repair
nvcc -arch="$arch" -std=c++17 -O3 "$u/score21.cu" -o score21
nvcc -arch="$arch" -std=c++17 -O3 -Xcompiler=-fopenmp "$u/short_pass.cu" -o short-pass

./score21 relative.bin anchors.bin "$db" "$w" score21.bin
./profile relative.bin "$w" "$db" score21.bin
OMP_NUM_THREADS=10 ./short-pass "$w" "$db"
FTO_CHECK_ZERO=1 OMP_NUM_THREADS=10 ./front "$w" "$db" 22 1 0 369600 ring1.brf
FTO_REPAIR_ORDERED=paths.bin ./repair "$w" ring1.brf 0 8 ring1.8.brf 0
RAYON_NUM_THREADS=12 "$a" --repair-replay "$w" ring1.brf ring1.8.brf paths.bin --ordered
bash "$u/repair_tail.sh" ./repair "$w" ring1.8.brf trace
./bridge "$w" --find trace/c12.brf open-orbit10-repeat-away-counts16-96.bin.partial >anchor.txt
"$a" --repair-replay "$w" ring1.8.brf trace/c12.brf trace/all.txt anchor.txt >complete.tsv
python3 -B "$u/repair_verify.py" complete.tsv | cmp - ../../lean/Fto/RepairTail.lean
```

The two largest temporary files are about 951 MB each. The final Rust
command also works with just the pinned ORW1 stream and the four small
files `ring1.8.brf`, `c12.brf`, `all.txt` and `anchor.txt` in
[results/repair](results/repair). To check the shape frequencies, build
[audit_lift.rs](audit_lift.rs) as described in that file, then run
`./audit-lift --shape-counts` from `data/upper`. For the stress tests pass
the desired budget, shape and key interval to `front`, use `score21.bin`
at 21, then run `repair` through depth five or seven with an audit count
of four. Surviving entries only indicate a missing witness in this test.
