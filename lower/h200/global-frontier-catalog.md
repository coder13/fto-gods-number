# Counting shared continuations in an 11+12 search

Can a short list of intermediate centre patterns cover FTO within 23 turns?
Take at most 11 turns from solved to a position on the list, followed by
at most 12 more to the target. A list entry includes the entire spatial
orbit of its centre pattern. Each pattern forgets the colour names and
retains the two partitions into triples.

There are **4,946,728** possible entries. Any such list covering the
whole puzzle needs **at least 970**. In the particular order tested
below, even the first **1,646** entries leave a provable shortfall.
These are necessary conditions on a search strategy. A target missed
by that strategy could still have a solution within 23 turns.

## Why duplicate paths matter

There are 237,160,000 centre patterns before spatial symmetry reduction.
Each has 132,434,362,368,000 positions after identifying the twelve pure
frame relabellings. Call this number N. Counting paths arriving at each
pattern gives an upper limit on how many positions the strategy could
reach there. We can reject a strategy as soon as any limit is below N.

The [first test](global-frontier-gates.md) counted distinct prefix states
for 256 selected entries. Those entries could cover at most 21.44% of
the puzzle. Three improvements make that test more useful.

1. Reuse a single catalogue to measure more possible entries and rerank
   them by their distinct prefix states.
2. Several prefix states can share a continuation. Charge the rest of
   that search once when the first block of opposite-face turns ends at
   the same full position.
3. Merge one-turn arrivals from different opposite-face pairs.

No test gives credit for a solution from a path count.

## Reconstructing full prefix states

Let B(d) contain positions reachable from any solved frame in at most d
moves, and S(d) be the layer first reached at d. A shortest scramble of
length at least eight passes through S(8) after eight turns. Otherwise
we could shorten that scramble. We may normalize the remaining turns
by merging same-face turns and sorting opposite faces within a block.

For any chosen pattern, B(11) is the union of B(7) there and all
arrivals from S(8) with at most three normal turns. The same statement
holds with B(8), S(9) and at most two turns. The
[Lean proof](../../lean/Fto/Lower/GlobalFrontierCatalog.lean) checks both
decompositions on the full state model.

The [catalogue builder](global_frontier_catalog.cpp) stores complete
60-site states at each representative pattern, choosing the unique
pure relabelling that fixes the first edge label. It transfers states
from neighbouring representatives, restores their orientation, and
removes equal rows. The eighth ball fits in 21,567,756 stored rows.
The ninth ball is streamed one pattern at a time. An independent
[edge-first search](global_frontier_catalog_audit.cpp) matched the two
counts at **every** representative. It restores a full-state orbit of
stabilizer order h in a pattern orbit of size m with weight 48/(mh)
per pattern.

| Radius | Positions up to pure frame relabelling | New full-state orbits |
|---:|---:|---:|
| 7 | 80,458,647 | 1,545,862 |
| 8 | 1,033,314,037 | 19,851,275 |
| 9 | 13,270,539,797 | 254,942,326 |

For each candidate take the smallest of three ceilings on its B(11)
count. Count normal scrambles directly, or count the products in each
of the two decompositions before removing duplicate arrivals. The
[ranking code](global_frontier_rank.cpp) takes the top 4,096 ceilings
by the score below and keeps all previous controls, for 4,097 entries
in total. The old 6+5 and new 8+3 reconstructions agreed on every one
of the 256 controls.

## A restriction on every selection

For one pattern orbit write m for its size, n for the distinct B(11)
states at one representative, and f for the number of normal suffixes
of length at most 12 from that representative to any of the four
patterns at centre distance ten. There are W = 29,393,241,312,033
possible normal suffixes through length 12, counting the empty one.
Use the score

    s = mnW + 59,290,000 mnf.

The first term counts paths to all targets. The second counts paths to
the four distant patterns scaled by 237,160,000/4. To cover everything
each term summed over the list must reach the puzzle size, giving a
combined requirement of 62,816,266,758,389,760,000,000.

Every unexamined entry has score at most U = 64,551,929,885,019,302,112.
Only 35 measured entries exceeded U. The sum of their excesses is
229,116,821,749,983,124,560. Even granting U to every other entry, a
list of k entries can supply at most

    k × U + 229,116,821,749,983,124,560.

At k = 969 this falls short. Lean checks the charging inequality and
the resulting minimum of 970 given the numerical premises. The native
enumeration supplies those premises. This argument applies to any
selection within the model, including choices outside the tested list.

## Where the ranked plan fails

Sort the measured candidates by decreasing actual score, breaking ties
by increasing representative ID. The [path test](global_frontier_ranktest.cpp)
propagates all selected prefix counts to all centre patterns using the
[normal-path recurrence](global-frontier-gates.md#count-paths-in-both-directions).
It also runs backwards from orbit 221079353, which contains six patterns
at distance nine. This yields the first cut at which the least supplied
pattern has enough paths. At 1,457 entries it has 132,383,613,903,112.
At 1,458 all patterns have enough paths, with a minimum of
132,465,603,798,792. The margin is only 0.024%.

| Entries | Distinct prefix states including spatial images | Patterns short before sharing |
|---:|---:|---:|
| 256 | 278,176,224 | 237,157,793 |
| 1,458 | 1,240,690,944 | 0 |
| 1,536 | 1,297,437,264 | 0 |
| 4,096 | 2,951,751,188 | 0 |

The revised 256-entry plan has a coverage ceiling of 26.03% before
sharing. The next test reduces even this ceiling.

## Share the first block

Call each distinct position reached by a selected prefix a seed. The
two turns on an opposite pair of faces commute. From a seed they
generate a three-by-three grid. The row and column record how many
times each face has turned, modulo three. Distance using only these
faces is the number of coordinates that differ. The edge labels
distinguish the nine tiles even after pure relabelling.

Take a shortest continuation from **any** seed to a fixed target and
put it in normal form. If its first block ends at a tile that another
seed in the grid reaches more cheaply, that other seed gives a shorter
continuation, a contradiction. If several seeds reach the tile equally
cheaply, one suffices. They all leave the same position, budget and
restriction on the next block. A tile that is itself a seed needs no
incoming block. Each seed already gets one empty continuation, and a
nonempty continuation from it is counted at its own first block.

The [incremental pass](global_frontier_axis.cpp) evaluates all first
2,048 cuts of the same ranking. For each tile and positive cost c,
start charging at the first rank with a seed at distance c. Stop at
the first rank with a closer seed. Divide simultaneous ties evenly.
There are at most four ties at a fixed positive distance, so the code
keeps integer units of 1/12. Full-state equality decides membership.

For a tile q, let F(d,q) count all normal paths through d to the
chosen target set. Let H(d,q) count those that do not start on the
current axis. Partition by the first block on that axis to obtain

    H(d,q) = F(d,q) − Σ H(d − distance(q,r),r)

over the eight other tiles r, treating negative budgets as zero. A
tile reached with cost c contributes H(12−c,q). Before merging any
tiles, summing all these first blocks and the empty path must recover
the original F(12,q) at every seed. The program checks this for both
the whole puzzle and orbit 221079353.

| Entries | Paths removed globally | Paths remaining per pattern in orbit 221079353 |
|---:|---:|---:|
| 256 | 13.87% | 24,435,996,489,584 |
| 1,458 | 10.36% | 119,513,904,293,368 |
| 1,536 | 10.29% | 125,290,838,866,456 |
| 1,632 | 10.19% | 132,366,902,243,928 |
| 1,633 | 10.18% | 132,440,090,669,472 |
| 2,048 | 9.88% | 162,526,447,728,408 |

The six centre patterns in that orbit each lack at least
67,460,124,072 positions at rank 1,632. This rejects every subset
of those entries. The 1,633rd entry brings the ceiling just above N.

### Independent all-pattern calculation

The [static pass](global_frontier_axis_all.cpp) ignores entry order
and counts a grid with r occupied tiles once by weighting each
observation by 1/r. It uses integer units of 1/2520. At rank 1,633
the 1,367,378,256 seeds meet 4,832,911,848 grids across the four axes.
Of their tiles, 19,756,717,560 have minimum cost one and 18,269,976,048
have minimum cost two. The remaining tiles count every seed four times.

To propagate the result to every destination, let Eᵢ be the column
of tile counts for axis i, multiplied by t or t² according to cost.
In the notation of the previous recurrence, the column of nonempty
paths is the sum of F Mᵢ⁻¹ Eᵢ. Here F is the formal series of normal
paths by exact length. Its coefficients are symmetric on individual
patterns because paths have inverses in normal form. Group by orbits
only after summing over the axes and accounting for orbit sizes. Write
Aᵢ for the four single turns on that axis and Cᵢ for the four products
of two turns on opposite faces. The identity

    D² Mᵢ⁻¹ = (1+t)² I − t(1+t) Aᵢ + t² Cᵢ

gives a degree-four right-hand side after multiplication by Eᵢ. The
same previous-layer recurrence now computes all destinations. Add
the empty path once per seed.

The static and incremental methods agree on 36,098,527,313,904,976,178,424
paths overall and 132,440,090,669,472 at the weakest pattern. Every
pattern passes this particular test at rank 1,633. More collisions can
still appear later in a path.

## Sharing between axes

Suppose two seeds reach the same non-seed position q in one turn on
different axes. The first-block calculation allows all normal tails of
length at most eleven starting off the incoming axis. Every normal tail
qualifies for at least one arrival, since it can start on at most one
axis. The union costs one unrestricted tail set at q. This also works
for three or four axes. Lean checks that we can always choose a legal
incoming turn and reach the same full state.

The [cross-axis pass](global_frontier_cross.cpp) groups incoming turns
by their destination pattern, then by equality of all 60 sites in a
common frame. When q first becomes a seed, the grid test already
removes all of its one-turn arrivals. The cross-axis correction ends
at that rank. It makes no correction for shared two-turn arrivals.

At rank 1,633 there are 150,129,132 distinct shared one-turn destinations
and 175,755,684 redundant incoming axes. Orbit 221079353 loses another
726,523,248,528 paths per pattern.

| Entries | Remaining paths per pattern in orbit 221079353 | Shortfall per pattern |
|---:|---:|---:|
| 1,633 | 131,713,567,420,944 | 720,794,947,056 |
| 1,642 | 132,371,233,172,736 | 63,129,195,264 |
| 1,643 | 132,445,869,876,832 | 0 |

Only the chosen orbit has been tested after this last correction. The
1,643-entry plan could still fail elsewhere or through deeper overlap.
The universal restriction remains 970. The stronger exclusion concerns
subsets of the first 1,642 entries in this ranking.

## What the existing ledgers can cover

A named family fixes the edges and both classes of named centres,
leaving all 11,520 legal corner assignments free. For the
[family census](results/global-frontier-snapshot.json), the 2,541
earlier keys and 672 additional keys are disjoint. The radius-five
body search contains 10,128 keys and overlaps those lists in 1,462.
This reconstructs 11,879 keys. The [five new ledgers](family_wave_batch.md)
bring that to **11,884 of 56,800,010,473,823,856**.

The independent snapshot check replayed 69,120 anchor rows and ten
gap solutions at length at most 20 in both the 60-site and 72-sticker
models. The radius-three union of those six anchors equalled the
radius-five body search. The 11,879-key list matched the supplied
one byte for byte. The five additional ledgers passed both models on
all 57,600 rows. Stabilizer weights give 5,815,157,760 positions in
the merged complete families. They may overlap other partial coverage,
so this number is kept separate.

Exactly 32 completed families belong to the six weak patterns. Each
has stabilizer order eight and contributes 6 × 11,520 positions. Even
giving the rank-1,642 plan full credit for all of those positions
leaves at least

    6 × 63,129,195,264 − 32 × 6 × 11,520 = 378,772,959,744

positions outside both sets. A family contributes at most 48 × 11,520.
At least **684,992 families** must therefore have a gap in this plan
even with the complete-family supplement. This does not identify any
particular scramble or exclude a shorter solution by another route.

## The last six turns

There is a further deduction independent of the first-block calculation.
Of the 5,808,384 normal six-turn endings, only 5,778,072 distinct
permutations of all 60 sites occur. Equal permutations have identical
effects on every state, including those with repeated centre colours.

To avoid subtracting the same paths twice, use only twelve-turn
continuations with a single turn in the first block. Reject a branch
if its first destination or any of the fifteen one-turn neighbours
other than the original position projects to any of the first 1,660
entries. No first-block or cross-axis correction can have merged this
branch at the cuts tested. Require an axis change between turns six
and seven. Within each group of equal endings, count only those allowed
by that change and deduct all but one of the allowed copies.

The [independent checker](global_frontier_ending.cpp) sorts opposite
turns in descending order and joins after turn five. It recovers the
same counts as the companion calculation with ascending order and a
join after turn four at all 29 cuts from 1,632 through 1,660. Sorting
within a block preserves its action and axis. Both the boundary after
the first turn and the boundary before the ending are between blocks.
This also lets us use one representative times the orbit size for the
sum over the six spatial images of the target.

| Entries | Additional repeated paths in six images | Minimum position gap before ledger credit | Minimum families still affected after credit |
|---:|---:|---:|---:|
| 1,643 | 1,471,145,596,512 | 1,402,100,543,520 | 2,535,624 |
| 1,644 | 1,472,471,852,352 | 947,963,084,688 | 1,714,339 |
| 1,645 | 1,473,346,624,512 | 521,026,605,216 | 942,247 |
| 1,646 | 1,474,328,151,552 | 86,960,848,320 | 157,261 |

At rank 1,646, after subtracting 2,211,840 positions of prior credit,
the gap is at least **86,958,636,480** positions. Rank 1,647 is
inconclusive. The two tables concern different selections. Their
shortfalls must never be added.

## Cost and verification limits

One low-priority CPU thread on Bespin built the catalogue and ceiling
records in 98.6 s. The independent depth-nine check took 63.7 s.
Reranking took 31.0 s including setup. With the catalogue in memory,
reconstructing the 256 old controls took 5.1 s. These are separate
measurements. The first-block pass for 2,048 cuts took 67.2 s, the
static all-target check at rank 1,633 took 60.8 s, and the cross-axis
pass took 63.1 s. The ending check took 19.9 s. None of these timings
measures a full solution join.

At rank 1,643 after the first-block and cross-axis corrections there
are about 3.61 × 10²² candidate
paths. A design streaming one bit per path, with a full factor of 48
from spatial symmetry, would require about 36 TB/s sustained over 720
hours. This cost applies only to that representation. Further work
should test whether we can certify sets of continuations without
materializing the paths.

The shell identity, cheapest-prefix rule, shared suffix, choice of axis,
equal ending actions and numerical implications passed Lean. The enumeration, orbit
tables, transfer of counts, and completeness of the data supplied to
those implications are native checks. This research establishes no
new bound on the puzzle diameter.

## Reproduction

From `lower/h200` the following commands use the saved evidence. The
snapshot command reconstructs the key list from the earlier lists and
body search, and verifies the five new ledgers. To repeat the extra
anchor replay, supply `--archive DIR` with the independently supplied
`five-turn.zip`, `ten-answers.tsv`, `completed-3234.txt` and
`completed-11879.txt`. Those external inputs are optional for the
key reconstruction and are outside this commit.

```sh
set -e
d=../../data/global/templates
mkdir -p "$d"
python3 -B global_frontier_snapshot.py --batch results/family-wave/batch \
    --emit "$d/completed.txt" > "$d/snapshot.json"
cmp "$d/snapshot.json" results/global-frontier-snapshot.json
python3 -B global_frontier_catalog.py > "$d/catalog.json"
cmp "$d/catalog.json" results/global-frontier-catalog.json
(cd ../../lean && lake build Fto.Lower.GlobalFrontierCatalog)
```

For a full native rebuild, first create the little-endian `model` as
in [the template search](global-template.md). The earlier
[6+5 baseline](global-frontier-gates.md#reproduction) supplies the
control file. Rebuild the machine-format scratch files `catalog8`
and `catalog-rank` together.

```sh
set -e
d=../../data/global/templates
cp results/global-frontier-distinct.tsv "$d/distinct.tsv"
for i in catalog catalog_audit rank ranktest axis axis_all cross ending; do
    c++ -O3 -march=native -std=c++17 -pthread "global_frontier_${i}.cpp" -o "$d/frontier_$i"
done
(
    cd "$d"
    ./frontier_catalog --rank
    ./frontier_catalog_audit > radius-audit.tsv
    ./frontier_rank 4096 > rank.tsv
    ./frontier_ranktest < rank.tsv > plans.tsv
    ./frontier_ranktest 221079353 < rank.tsv > threshold.tsv
    ./frontier_axis 2048 221079353 < rank.tsv > axis.tsv
    ./frontier_axis_all 1633 221079353 < rank.tsv > axis-all.tsv
    ./frontier_cross 2048 221079353 < rank.tsv > cross.tsv
    ./frontier_ending < axis.tsv > ending.tsv
)
for i in radius-audit rank plans threshold axis axis-all cross ending; do
    cmp "$d/$i.tsv" "results/global-frontier-$i.tsv"
done
python3 -B global_frontier_catalog.py --native "$d/catalog-rank" > "$d/check.json"
cmp "$d/check.json" results/global-frontier-catalog.json
```

The optional native check re-reads all 4,946,728 records in Python,
checks their total mass and prefix and suffix counts, and independently
recovers the largest omitted ceiling. The [summary](results/global-frontier-catalog.json)
includes the input digests.
