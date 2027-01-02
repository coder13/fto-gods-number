# Counting the second setup on the face-turning octahedron

The current native calculation guarantees at least **100,573,976,724,736,617**
positions solvable in 23 turns or fewer, counting whole-puzzle rotations
once. This is a lower bound on the number of short solutions' distinct
starting positions. The lower bound on the diameter stays at 23.
No additional complete named family is credited.

| Construction | Positions covered, at least |
|---|---:|
| Single setup per centre pattern | 71,143,469,403,816,674 |
| Single setup per pattern and colour class | 88,222,880,976,162,985 |
| Allow two setups at four intermediate patterns and their images | 96,989,959,422,372,865 |
| Combine that result with the short edge and centre projection | 100,573,976,724,736,617 |

The rows compare guarantees. Different choices can keep different
positions, so a difference of totals need not equal a set difference.
The last row accounts for overlap. It supersedes the earlier [fixed
calculation](global-frontier.md#counting-without-duplicate-credit).
The numerical inputs are native evidence. The [Lean file](../../lean/Fto/Lower/GlobalFrontierAdaptive.lean)
proves counting rules and conditional arithmetic.

## What a route transports

Ignore edges and corners. Keep the grouping into four triples on
each of the two centre palettes. There are 15,400² pairs of partitions,
called patterns here. The home pattern groups the triples by face.
For any pattern, 24² assignments of colours to its triples form 48
classes under the twelve pure frame relabellings. They act freely.
A representative assignment permits 239,500,800 edge arrangements
and 11,520 corner rows per edge.

For one such assignment, a fixed sequence of turns permutes edge
arrangements and corner rows. Thus a set of known solutions with the
destination assignment gives exactly as many solvable starts with
the source assignment, with the same histogram of corner counts per
edge. For every input pattern and assignment class we can independently
choose the most productive route. The sets for distinct inputs are
disjoint. All counts below use oriented populations divided by twelve.
For a union of differently oriented constructions the quotient by
twelve is a lower bound, since any physical position has at most twelve
orientations in this model.

## Single setup

The [home replay](global_frontier_overlap.cpp) checks the 6,566,532
representative scrambles from the fixed centre bank. It splits each
named-body orbit by its assignment class. For a body with stabilizer
of order b, let m be the number of its 48 spatial images landing in
a specified class. That class gets m/b distinct edges. This follows
by counting the 576 actions with multiplicity and dividing by twelve
for the free relabellings and by b for repetitions. The code checks
integrality for each body. For every cutoff the [split histograms](results/global-frontier-colours.tsv)
sum to the previously recorded histogram at every corner count.

The 48 classes at cutoffs 13, 14 and 15 give only 24 distinct scores.
Equal scores have identical edge histograms in this bank. The
[CPU calculation](global_frontier_adaptive.cpp) checks the profile
selection by moving through 4,946,728 spatial orbits of patterns.
For each budget the score is the maximum of the previous score, the
previous scores after each legal turn and any available home bank.
Reaching a differently oriented representative also permutes the
class indices. The code stores the eight block labels in order of first
occurrence within each palette and checks that every cached class
permutation is a bijection. The distance from home limits the rows
visited at each step. At budget 23 the [weighted choices](results/global-frontier-adaptive.tsv)
account for all 11,383,680,000 classes and reproduce 88,222,880,976,162,985.

## Multiple setups

At distance three, 168 of the 2,520 patterns have two distinct shortest
actions. They form [four orbits](results/global-frontier-forks.tsv)
of sizes 48, 48, 48 and 24. For each representative, undo each setup
on the entire 15-turn home bank. At each of the 48 target assignments
use the same deterministic function of the final edge and corner
arrangement for both routes. Set one bit among 2²⁷ possible indices.
An occupied bit has a witness, and two different bits require two
different positions. A collision can only lower the count. In particular
this argument requires neither a random hash nor independence.

| Pattern rank | Occupied indices over 48 assignments |
|---:|---:|
| 1,037 | 593,210,796 |
| 1,026 | 593,577,824 |
| 329 | 593,205,532 |
| 753 | 593,733,806 |

The [fast counter](global_frontier_merge.cpp) stores each normalized
home state as an edge permutation and a corner index. A control takes
every 4,096th input scramble, expands it under 48 symmetries and acts
on the 60 sites directly before normalizing the assignment. Each of the
192 sets of occupied bits matched the packed implementation. The four
sample totals were 153,980, 153,983, 153,980 and 153,981.

Offer the [new counts](results/global-frontier-merged.tsv) at budget
18, allowing five more turns. Take the best choice at each step as
before. The [final selection](results/global-frontier-multi.tsv)
takes a merged count for 1,841,799,600 classes. They contribute
24,188,589,457,149,574 positions, with 72,801,369,965,223,291 from the
remaining classes. One low-priority CPU thread on Bespin took about
39 seconds to count the four pairs and 62 seconds to propagate them,
excluding compilation, model generation and the earlier return search.

## Bounding overlap with the edge and centre projection

The independent [short projection](global-frontier.md) supplies
11,299,119,218,650,672 positions. For a threshold k starting at 1,
count the number of named bodies with at least k covered corner rows.
Summing these counts over k recovers the number of positions. For the
intersection take the smaller count at each k. This works even when
the setup depends on the centre colours.

* For a single route the selected histogram gives each threshold
  count directly. [The calculation](results/global-frontier-adaptive.json)
  bounds the intersection by 4,496,642,140,377,080.
* For a merged route, k covered corners on one edge require at least
  ⌈k/2⌉ covered corners from one of the two home assignments. Charge
  both routes using the largest number of edges reaching that threshold
  among the 48 home classes at budget 15. Add these upper bounds to the
  exact threshold counts for the remaining single routes.

The resulting [intersection cap](results/global-frontier-multi.json)
is 7,715,101,916,286,920. At most 31,408,032,805,218,155,263,383
positions lie outside this combined guarantee. This does not say
anything about their optimal distances. Counts from other ledgers
must stay separate until their overlaps are known.

## Reproduction

From `lower/h200` the small checked-in tables suffice to repeat
the arithmetic. The separate [midpoint screen](global-frontier-gates.md)
explains the limits of changing setups.

```sh
python3 -B global_frontier_adaptive.py
python3 -B global_frontier_multi.py
(cd ../../lean && lake build Fto.Lower.GlobalFrontierAdaptive)
```

For full regeneration use the little-endian model, `names` and
`words` described in [the original instructions](global-frontier.md#reproduction).
The input archive is separate. Save all three inputs in the directory
below. The replay expects exactly the bank pinned in the JSON reports.

```sh
set -e
d=../../data/global/templates
for i in overlap adaptive forks merge; do
    c++ -O3 -march=native -pthread -std=c++17 global_frontier_${i}.cpp -o "$d/frontier_$i"
done
(
    cd "$d"
    ./frontier_overlap --colours > colours.tsv
    ./frontier_adaptive < colours.tsv > adaptive.tsv
    ./frontier_forks 3 > forks.tsv
    ./frontier_merge 27 forks.tsv --sample < colours.tsv > sample.tsv
    ./frontier_merge 27 forks.tsv < colours.tsv > merged.tsv
    ./frontier_adaptive merged.tsv < colours.tsv > multi.tsv
)
for i in colours adaptive forks merged multi; do
    cmp "$d/$i.tsv" "results/global-frontier-$i.tsv"
done
```
