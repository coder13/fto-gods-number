# How far the saved FTO solutions take us

The [global result](STATUS.md) remains **32 face turns**. The stored
depth-16 words give solutions to many more positions when the available
budget is cut. Even a very small nonzero upper estimate on the number
left over leaves the diameter question open.

| Budget | Previous minimum within | New minimum within | New maximum outside |
|---:|---:|---:|---:|
| 29 | 88.60748496% | 88.68819373% | 3,552,827,199,860,267,792,671 |
| 30 | 97.94220704% | 98.51315923% | 466,988,929,916,200,152,625 |
| 31 | 99.93580523% | 99.98239699% | 5,528,774,685,363,589,024 |

These are conditional counting bounds. All percentages are rounded
down. The [earlier estimates](REPAIR.md#separating-short-and-long-destinations)
used a single checkerboard. The new [29 and 30](results/repair/short-limits.log)
and [31](results/repair/corner-mass.log) calculations use the joint
distribution of both checkerboards. The respective upper counts shrink
by 0.71%, 27.75% and 72.58%. None of these percentages measures the
fraction of proof work completed.

The [follow-up census](LABEL_EIGHT.md) extends the shape 1 shortcut
to a full projection label, then uses per-label costs and all available
normalizations. The tables below retain the earlier values for comparison.

## When spending an extra move helps

The cases that need nine moves to reach any target and more than nine
to reach a short target contribute 55.69% of the new ceiling at 31.
Can the extra move pay for itself? We tested the two choices on the
**same 27,734 starts** from the [seeded trial](SHORT_ENTRANCES.md#matched-trial-on-minimum-s--10-and-both-r--9).
Both face classes need at least nine moves to reach any target and
exactly ten to reach the short family. For each choice we tried the
first available entrance per face class. Each finish could use any
applicable normalization and the saved depth-16 words.

| Budget | Missed by nine to any target | Missed by ten to a short target | Missed by both | Solved by either |
|---:|---:|---:|---:|---:|
| 29 | 5,808 | 11,006 | 2,379 | 25,355 |
| 30 | 945 | 2,265 | 74 | 27,660 |
| 31 | 396 | 24 | 0 | 27,734 |

The first column of misses includes 308 starts where neither face
class has a nine-turn entrance. The [paired results](results/repair/matched.log)
show why taking a union helps. Trying additional ten-turn short
entrances already solved this entire sample at 29 in the earlier trial.
The sample alone cannot tell us whether two choices ever fail at 31.

We tested that question on a separate [catalogue](SHORT_ENTRANCES.md#where-the-sample-missed-the-difficulty)
of 651,488 representatives with at most one ten-turn short entrance per
side. The short-only search missed 11,785 at 31. Trying the first
ordinary nine-turn entrance per side solved 8,979 of those. Trying up
to 256 per side solved 9,000. An uncapped search at nine on the remaining
**2,785** found no more solutions. Of these, 2,660 had no nine-turn
entrance, 124 had one eligible side and one had both sides eligible.

Allowing **all target families at ten** solved every one of these 2,785
even at 29. The search tried 15,688 endpoints including nine-turn
retries and possible repeats. The [solutions](results/repair/matched29.tsv.gz)
passed geometric and native replay. [Lean](../lean/Fto/Matched.lean)
proves the 29-turn statement for the listed starts and their symmetry
images. The earlier catalogue already covers them using a search
through eleven turns. The gain here is a shorter entrance limit on
this set. The classifications and miss counts rely on the search code.

The open problem is to certify whole families of starts, including
their possible corners, without testing each physical position.
An H200 budget would need timings to identify all remaining families,
resolve them and verify coverage. The 32-turn run omits these new costs.
There is no five-hour estimate for an exhaustive 29-turn run yet.

## What is checked

The puzzle has 31,408,133,379,194,880,000,000 positions with a reference
corner fixed. Fixing just the edges and all the centres gives a **base**.
There are 11,520 corner arrangements at a spatial base before the choice
of reference frame. We count in all twelve frames and divide by twelve
when reporting position counts.

* [One complete base](../lean/Fto/Peak.lean) has a Lean proof in 22 moves,
  including every legal corner completion and symmetry image. The proof
  also gives 29 for any position whose base can reach that orbit in
  seven moves. This result is independent of the search tables.
* The estimates below are conditional on external censuses and their
  correspondence to the physical puzzle. [Lean](../lean/Fto/CornerTail.lean)
  checks the counting argument and the numerical implications. The
  [Python checks](corner_tail.py) reconcile the logs. Neither one
  re-executes the GPU searches.

## What happens when we shorten the finish

Take one normalization per short-family entry and the same 160,324,319
reference words across the whole database. These counts have a common
denominator of 74,494,328,832,000 weighted terminal entries.

| Finish | Misses | Miss rate | Most misses at one base | Guaranteed corners out of 11,520 |
|---:|---:|---:|---:|---:|
| [19](results/repair/nineteen.log) | 47,098,517,044,824 | 63.22% | 8,314 | 3,206 |
| [20](results/repair/twenty.log) | 21,561,002,746,952 | 28.94% | 4,460 | 7,060 |
| [21](results/repair/short-centres.log) | 2,660,541,035,864 | 3.57% | 909 | 10,611 |

If either side has a ten-turn short entrance, the word for that base
works regardless of the corners. As the corners vary, the entrance
permutes the possible arrangements. If both sides need eleven turns,
the existing exceptional catalogue gives 29 for all of them. Hence,
subject to those checks, **every** base has at least 3,206 corner
arrangements solvable in 29, 7,060 in 30 and 10,611 in 31. The
[Lean injection proof](../lean/Fto/BaseLimit.lean) covers any list of
distinct legal exceptions. A position with a particular corner
arrangement still needs a solution.

The [dense GPU search](centre_twenty.cu) computes the missed lifts as
an 81-bit set, changes the centre frame, then transposes 32 × 32 bit
blocks to count each lift separately. This avoids one atomic addition
per miss. Both runs independently matched the earlier 21-turn totals
on all 4,065,600 short keys. Each also checked 704 complete physical
bases against direct CPU lookups. The [21-turn histogram](centre_tail.cu)
checked 352 full bases. The preliminary [sample](results/repair/centre-probe.log)
plays no part in the inequalities.

For 22 turns, the [third detour pass](results/repair/third.log) tested
all available normalizations and the bounded detour set through length
three. Its counts at depths zero through two agree with the previous
run for each shape. There were 151,474 CPU comparisons. At depth three
the weighted count fell to 10,186,965,968. Subtracting the independently
solved shape 1 leaves **10,138,955,464** weighted misses, with at most
36 at any physical base. Before applying the shape weights this is
513,306,853 missing entries on ten shapes. The physical replays of
every repair are available only for the separately tested cases.

## How one base was selected

We counted missed finishes at each base for the 15 long solver shapes,
using one normalization and 22 turns. The largest count was 503.
Recomputing all 29,937,600 bases of shape 21 on the CPU reproduced
the entire [GPU histogram](results/repair/long-centres.log).
The [maximum](results/repair/peak-cpu.log) occurred once in this shape,
at pattern 37113, edge offset 22 and physical opposite-centre code
6417588. A large miss count is a property of the search table.
The optimal distance of the base is unknown.

Trying the other normalizations reduced 503 misses to 460. The short
detours through eight moves left two. A nine-move search with a longer
excursion found one solution and a twelve-move search found the other.
These detours are part of the 22 moves. The lengths before padding were

| Moves | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Words | 5 | 40 | 182 | 459 | 1,032 | 2,108 | 3,306 | 4,388 |

[Rust](results/repair/peak-replay.log) checked the complete partition and
replayed the words on 72 stickers. [Python](results/repair/peak-native.log)
checked both the geometric and native encodings, the common 36 sites and
the entire 24-site corner orbit. The [Lean kernel](results/repair/peak-lean.log)
checked a packed tile of moves on the native puzzle. It uses the
[closure theorem](../lean/Fto/CornerTable.lean) to cover all legal corner
choices. The claim about which base attained the maximum is external.
The estimates below conservatively keep all 503 misses.

## Choosing the face class and the edge labelling

Let r be the minimum distance to any trapezoid target on one checkerboard
and s the distance to the [short family](SHORT_ENTRANCES.md). A projection
forgets the corners, the opposite centres and the choice of a cyclic
offset for each of four triples of edges. There are 81 choices of these
offsets, called lifts.

[Shape 1](REPAIR.md#a-complete-22-turn-finish-test-on-shape-1) has a
complete 22-turn finish test. Each of the 2,592 short target projections
has three of its 81 lifts in shape 1. A single shortest path transports
three good lifts back to the start. Taking the union over every shortest
path gives the following result for r = s.

| r | Shortest paths cover this many distinct lifts | Range per projection | One-side positions | Bound |
|---:|---:|---:|---:|---:|
| 7 | 99,603,086,064 | 3–46 | 35,340,768,584,884,224,000 | 29 |
| 8 | 945,403,887,780 | 3–59 | 335,444,425,846,548,480,000 | 30 |
| 9 | 4,479,524,127,900 | 3–69 | 1,589,406,832,964,966,400,000 | 31 |

At rank nine this covers 10.90% of the 41,081,950,515,708 eligible lifts.
Even the best individual projection misses twelve lifts with this strategy.
The three lifts at a seed form a line varying one of four ternary digits.
Moves and changes of frame permute the digits, change signs and add
constants. The [enumerator](shape_lifts.cpp) only needs the 108 possible
lines. [Lean](../lean/Fto/LiftEntry.lean) proves the recurrence for
simultaneously decreasing r and s. The [action audit](results/repair/liftjoin-audit.log)
checks 1,809,216 labelled moves, 2,412,288 line preimages, 117,934,080
ordered triples and normalization of the 288 frames by checkerboard exchange.

To count positions covered by **either** side, group the 239,500,800
full edge permutations into 833,040 orbits. Conditional on the exact
edges, the two centre assignments can be chosen independently. The
[joint count](results/repair/liftjoin.log) gives
3,097,953,410,942,452,619,520 positions with a rank-nine entrance to
shape 1 on at least one side. Restricting to positions with both ranks
at least nine leaves 1,573,321,555,478,491,257,600 of
8,546,949,121,628,460,337,920 covered this way, or **18.41%**.
Merging the lifted rows reproduces the [independent Rust matrix](results/repair/priority.log).
The multiplication of centre counts does not apply to corner failures.

## Counting the possible exceptions

Each key of the saved word table uses a centre colouring relative to
the corner arrangement. Counting corners at a physical base requires
undoing this change of frame. We checked [all 11,520 maps](results/repair/check-centres.log)
independently. Each histogram for a solver shape contains 81 × 369,600
physical bases. The short projection labels are 1–10 and 19. Their solver
shapes have different indices, 1–8, 10, 11 and 19. Their weights sum to
216. The other 15 nonzero shapes have weight 243.

For one distance class let p count the projected starts and q count the
projected targets. For every subset U of destination labels the number
of projections with all available labels in U must be at most
p × weight(U) / q. We use the [earlier subset census](REPAIR.md#separating-short-and-long-destinations).
At ranks nine and ten its long allocation is exactly the number forced
to the long family. For the short case apply the inequality to U together
with all long labels, then subtract the forced long starts. For the
long-only case take U entirely in the long family.

For each start and reachable label, fix a common entrance word independent
of the corners and untracked sites. This maps distinct bases to distinct
bases, and distinct corner states at a base to distinct corner states at
the destination. If a start is still too far, its image also misses the
remaining budget. Restricting the starts by the opposite side can only
remove bases. For an integer threshold t, charge up to t misses per base
directly and apply the subset inequality to the excess. If H(t) sums
max(0, missed corners − t) over weighted destination bases, the charge for
a population of N positions is bounded above by

    N × t / 11,520 + (p / q) × H(t).

The [formal argument](../lean/Fto/CornerTail.lean) uses arbitrary
permutations, restrictions and coordinatewise decreases of the terminal
counts. It includes the factor 3,456 from the 288 projection symmetries
and twelve frames. We minimize over every integer t from 0 to 11,520
and round down only after summing the rational bounds.

For 31, either rank at most eight suffices by the earlier 23-turn finish.
Remove the rank-nine shape 1 entrances on both sides. Use the following
classes on the remaining positions.

| Class | Distances | Entrance + finish | p | q |
|---|---|---:|---:|---:|
| 1 | r = s = 9 | 9 + 22 | 507,184,574,268 | 2,592 |
| 2 | r = 9, s > 9 | 9 + 22 | 56,215,569,576 | 2,916 |
| 3 | r = s = 10 | 10 + 21 | 6,617,541,720 | 2,592 |
| 4 | r ≥ 10, s = 11 | Deferred | 4,932 | |

We test all six orders of classes 1–3. The earlier class of the two
sides gets the charge. On each row we bound the diagonal plus later
classes, then the strict upper row for the reverse direction. This
counts ties once. The 28,800,000 class 4 pairs are in the earlier
[29-turn catalogue](SHORT_ENTRANCES.md#direct-check-of-both-s--11).
The [31-turn implication](../lean/Fto/Clipped31.lean) takes the six
population, transport and histogram constraints as hypotheses. The best
order was 1, 2, 3. Omitting the shape 1 entrance filter but keeping
the same terminal counts would give 5,704,503,327,179,050,589 instead.

For 30, charge rank eight on either side using the earlier split and the
updated short 22-turn counts. Charge the rank-nine short entrances with
21 available. Of the rest, 104,574,512,581,548,629,760 positions have a
ten-turn short entrance and 46,920,960 belong to the 29-turn catalogue.
For 29, keep the earlier one-sided charges through rank nine. When that
side needs ten or eleven, take the better short entrance instead.
Use the opposite rank-nine bucket where r = s = 9 and uniform corner
limits elsewhere. The [numerical implications](../lean/Fto/ShortLimits.lean)
include separate estimates on just the pairs of ranks at least nine.
In that population the minimum fractions covered are 67.92566780%
for 29 moves and 95.04109822% for 30 moves.

## Reproduction

From the repository root, the following check needs the committed data
only. It regenerates the proof sources for comparison and builds the Lean
modules. Run with Python assertions enabled.

```sh
bash upper/corner_check.sh
```

The [clean run](results/repair/corner-check.log) used Lean 4.37.1.
It rebuilt both numerical modules, the physical tile and the 2,785
fallback solutions byte for byte. The [paired check](matched_routes.py)
reads one byte per sampled start in the order of the original trial.
Bits 0–1, 2–3 and 4–5 flag misses for nine and ten turns at total
budgets 29, 30 and 31, respectively. Reproducing the misses requires
the search inputs.
The upper counts also use the 23-turn finish and terminal distance data
from the [earlier 33-turn calculation](https://gist.github.com/ArhanChaudhary/726b0670d9fcb5a1eafb2578d8dd42b0)
as described in [the earlier derivation](REPAIR.md#a-conditional-bound-on-the-number-of-hard-positions).

To repeat the censuses use the [repair inputs](REPAIR.md#reproduction)
and [short distances](SHORT_ENTRANCES.md#reproduction), including
`score21.bin`, `joint.bin` and `short.bin`. Build the Rust tools
`anchors`, `uniform-mass` and the standalone `audit-lift` as described in
[audit_lift.rs](audit_lift.rs). Use fresh filenames for binary outputs.
The [input hashes](results/repair/corner-inputs.sha) identify the tables
used here. Substitute the right CUDA architecture for the machine.

To reproduce just the paired trial after the short-distance workflow,
run `bash ../../upper/matched_routes.sh matched` in `data/upper` with
a fresh output directory name. It uses `ten29.tsv`, `sole31.log`,
`ranks.bin`, `short.bin`, the regular solver data and `trace16/words.bin`.
The [script](matched_routes.sh) repeats the searches, checks each
positive witness, reconciles the ordered starts against each miss list
and compares the new Lean module to the stored one.

```sh
set -eu
u=data/upper
c++ -std=c++17 -O3 -march=native -pthread upper/shape_lifts.cpp -o "$u/lifts"
(
  cd "$u"
  bin=../../upper/target/release
  "$bin/anchors" --centre-map centres.bin
  ./audit-lift --check-centres centres.bin >check-centres.log
  ./audit-lift --shape-one shape-one.bin >shape-export.log
  "$bin/uniform-mass" --short-matrix short.bin >priority.log
)
"$u/lifts" "$u/shape-one.bin" --audit >"$u/liftjoin-audit.log"
"$u/lifts" "$u/shape-one.bin" "$u/ranks.bin" "$u/short.bin" 7 >"$u/lifts.log"
"$u/lifts" "$u/shape-one.bin" "$u/ranks.bin" "$u/short.bin" 7 --join >"$u/liftjoin.log"
cd data/upper
u=../../upper
w=trace16/words.bin
db=open-orbit9-repeat-away-counts16-96.bin
for name in centre_tail centre_twenty short_pass; do
  nvcc -std=c++17 -O3 -arch=sm_86 -Xcompiler=-fopenmp "$u/$name.cu" -o "$name"
done
nvcc -std=c++17 -O3 -arch=sm_86 -Xcompiler=-fopenmp -DFINISH_BUDGET=19 "$u/centre_twenty.cu" -o nineteen
./centre_tail "$w" "$db" centres.bin 22 >long-centres.log
./centre_tail "$w" score21.bin centres.bin 21 >short-centres.log
./centre_twenty "$w" score21.bin centres.bin >twenty.log
./nineteen "$w" score21.bin centres.bin >nineteen.log
OMP_NUM_THREADS=10 ./short_pass "$w" "$db" 8 centres.bin >third.log
```

Give the two Python scripts the resulting log directory as a positional
argument, including the earlier logs `terminal.log`, `r10.log`, `short.log`
and `score21.log`. The optional `--partial` mode of `corner_tail.py` is
only a diagnostic during a run. It cannot emit a Lean module.

The selected base can also be rediscovered. Continue in `data/upper` with
the `repair` binary compiled with `-DORBIT_LEN=10` and the `anchors` binary
from the repair workflow. The input directory needs `orbit-jumps10.bin`.

```sh
c++ -O3 -march=native -std=c++17 -fopenmp "$u/centre_peak.cpp" -o peak
./peak "$w" "$db" centres.bin 21 22 peak.brf >peak-cpu.log
frontier=peak.brf
try_peak() {
  stage=$1
  lo=$2
  hi=$3
  audit=$4
  shift 4
  FTO_REPAIR_TRACE="peak$stage.trace" ./repair "$w" "$frontier" "$lo" "$hi" \
    "peak$stage.brf" "$audit" "$@" >"peak$stage.log"
  frontier="peak$stage.brf"
}
try_peak A 0 8 128
try_peak B 6 9 0 --long
try_peak C 9 10 0 --long
try_peak D 9 10 0
try_peak E 11 11 0 --long
try_peak F 11 11 0
try_peak G 12 12 0 --long
cat peak[A-G].trace >peak-all.trace
"$u/target/release/anchors" --repair-replay "$w" peak.brf peakG.brf peak-all.trace \
  >peak.tsv 2>peak-replay.log
gzip -cn peak.tsv >peak.tsv.gz
python3 -B "$u/peak_verify.py" --check-logs peak.tsv.gz >Peak.lean
```
