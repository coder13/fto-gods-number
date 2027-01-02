# How many turns must come from each face class?

Research note, 31 December 2026

Give turns on four alternating faces a cost of one and make the other
four faces free. How many paid turns are necessary? We can now answer
this question for **every regular FTO position** with a table of
128,990,400 bytes, plus an edge index. Repeating the query with the
classes exchanged gives two lower bounds that we can add.

The largest sum is **14**. Only 96 of the 17,293,455,360 positions that
require seven turns on each side can actually be solved in 14. All
the others require at least 15 according to the native exhaustive check.
The gap is real because the two minima may require different solutions.

This gives a way to test collections of positions together. It also
shows why a search based only on the two minima cannot reach our
23-turn goal economically. **The lower bound on God's number stays
at 23.** No additional family has been certified complete through 23.

## Counting all positions

Write A for native faces 0, 1, 2, 5 and B for 3, 4, 6, 7. Either
direction of a paid face costs one turn. The following counts use the
12 free goal frames. Exchanging A and B leaves the distribution unchanged.

| Minimum A turns with B free | Positions |
|---:|---:|
| 0 | 933,120 |
| 1 | 38,899,906,560 |
| 2 | 362,833,741,612,800 |
| 3 | 695,516,743,883,013,120 |
| 4 | 260,802,063,736,251,091,200 |
| 5 | 16,546,571,469,755,129,998,080 |
| 6 | 14,600,050,554,003,853,317,120 |
| 7 | 13,411,048,476,672,000 |
| 8 | 1,034,643,456,000 |
| **Total** | **31,408,133,379,194,880,000,000** |

The count at zero recovers the order of the B checkerboard group.
The [census](results/global-checker-demand.json) also records the
intermediate counts, the joint edge calculation and the input hashes.

## Why two small searches suffice

Use right actions. The B checkerboard group has two independent
factors. Its 81 settings of four triple rotations act on the edges
and B centres. Its 11,520 corner actions y carry a permutation T(y)
of the A centres. We can choose both factors at will between consecutive
paid turns. See the [factorization](global-checker-cells.md) and the
[corner normalization](global-checker-panels.md).

The first search keeps the edges e and the B centre colours Y. Call its
distance r. It identifies states related by free B rotations. It also
allows all goal frames. The second search keeps the A colours X in
coordinates relative to the corners, P = X T(y)⁻¹. Call its distance p.
A free B sequence leaves P unchanged.

For a paid turn m whose corner action is c and whose A site permutation
is a, the new normalized row is

    P T(y) a T(c)⁻¹ T(y)⁻¹.

The [action check](global_checker_demand.py) enumerates y and finds
**the same 320 three-cycles for every choice of m**. Thus any desired
step on P is available for any step chosen in the first search. The
corner orientation that selects this cycle is independent of the free
edge rotations. A final free sequence sets the required corners and
edge rotations. This proves that the two component paths can be run
together whenever their lengths agree.

The second search has a loop at its solved row, so any length at least
p works. A positive length in the first search can be extended by one
by replacing a turn with its inverse twice. At distance zero we can
return in two turns and hence in any larger length. A one-turn return
would put a paid turn in the group of 972 free edge actions, which the
program excludes. Consequently

    minimum A turns = 2          if r = 0 and p = 1
                      max(r,p)  otherwise.

There are 369,600 normalized rows. Their counts from zero through six
are 1, 192, 10,206, 114,261, 200,555, 43,188 and 1,197. For any fixed e
and Y, each such row is possible with every corner orientation. Multiply
the joint counts by 11,520 and divide by 12 for the goal frames.

### Reducing the first search

Start from 239,500,800 even edge permutations. On the right, allow
the 81 free edge rotations and 12 frames. On the left, an initial free
rotation at solved changes edge labels while fixing the solved B colours.
A frame on the left permutes the B colour names as well. Both operations
preserve the paid distance. For a left frame this follows by relabelling
solved to a goal frame, leaving the turn sequence unchanged.

The [builder](global_checker_demand.cpp) obtains 348 edge representatives.
If h pairs of left and right actions preserve the edge, it represents
972²/h edge permutations. The search retains all 369,600 B rows at
each representative, including stabilizer ties. Its 648 transitions
per representative choose one of 81 free rotations and one of eight
paid turns. Frame changes can be moved through a turn by conjugation.
For sparse layers the search expands forward and fills the entire
stabilizer orbit. For dense layers it looks for a predecessor in the
previous layer, which already contains all its stabilizer images.

The [distance checker](global_checker_demand_verify.cpp) shares the
edge representatives and row numbering. It uses a different permutation
implementation and checks the zero set, equality under stabilizers,
a descent from every positive label, and a change of at most one on
every edge. It suffices to inspect arcs from outside levels 5 and 6
for the last test. Any larger jump must have such an endpoint, and
moves are reversible. It checked all 128,620,800 entries and the separate
369,600-entry table. Additional tests cover 67,060 physical transitions
and 1,892 distinct archived positions with replayed solutions.

## Can both demands be high at the same time?

Fix e. The two ring distances rA(e,Y) and rB(e,X) now use independent
rows. The [join](global_checker_demand_join.cpp) multiplies the two
histograms at each of 416,888 edge representatives, weights by orbit
size and averages both face orders. This last step accounts for
symmetries that exchange A and B.

A ring distance of eight never coincides with seven or eight on the
other side. The normalized distance is at most six. Thus the only ways
to reach a sum of 14 are 7+7, 8+6 and 6+8.

| Contributions to the maximum | Positions |
|---|---:|
| Both ring distances seven | 17,293,455,360 |
| Ring distances eight and six, both orders | 975,914,334,720 |
| An eight and a six forced only by the normalized row, both orders | 6,548,846,166 |
| **Total** | **999,756,636,246** |

For the last row, an eight forces a monochromatic pattern with two
pairs of colours exchanged in the chosen edge frame. For each of the
three possible exchanges, 69 of 11,520 corner actions give normalized
distance six on the opposite side. This condition depends on the
forced pattern and the corners alone. It adds 546,686,288,640 ×
69 / 11,520 positions in each direction.

The 7+7 set contains 32,111 ordinary families up to symmetry, including
15 in the [existing snapshot](results/global-frontier-snapshot.json).
Every corner arrangement in these families has the same two minima.
The remaining 32,096 families are a selection for research. They do
not exhaust the 56,800,010,473,811,972 families outside that snapshot.

## Testing whole products of centre rows

For any fixed edge and fixed prefix, the two resulting ring costs
still depend on separate rows. If the remaining budget is b, keep a
pair whenever its costs add to at most b. This set is a union of
rectangles, one for each split k and b−k.

At 7+7 and a budget of exactly 14, every turn has to reduce its own
ring cost by one. The other cost is unchanged. At each prefix we
therefore filter just one list, carrying the other list intact.
An empty list rejects the entire product. At a solved edge and centre
arrangement the edge fixes the final frame. Undoing the path from
that frame gives the only compatible starting corner arrangement.

The [complete scan](global_checker_demand_grid.cpp) covers 1,276
edge representatives and 293,598 pairs before reducing by the edge
stabilizers. The first two rows below use the same branches. The last
two also keep only the lexicographically first prefixes under the
edge stabilizer and order adjacent commuting turns. A least sequence
in the combined orbit satisfies both restrictions.

| Work at depth 14 | Row tests |
|---|---:|
| Evaluate each pair separately on the same branches, calculated | 7,211,009,664 |
| Filter one list at a time, measured count | 555,289,264 |
| Evaluate each pair separately on the reduced branches, calculated | 678,653,739 |
| Filter one list at a time on the reduced branches, measured count | 149,733,151 |

These are operation counts. They include duplicate pairs before
symmetry reduction. In a local single-thread run, carrying the current
edge frame through the recursion took about 19 seconds versus 78 seconds
for direct physical edge updates, including table loading. Their
outputs matched byte for byte. A separate reduced run took about
13 seconds. Timings vary with other work on the machine.

Eight paths survived in the unreduced scan. They give eight distinct
starts, two symmetry classes, two ordinary families and **96 positions**
modulo frames. The [report](results/global-checker-demand-grid.json)
records both scans. The two-model replay and the Lean batch verify
the solutions. The native exclusion gives at least 15 turns for
17,293,455,264 positions, including all corners in 32,109 families.

## Testing more than the minimum

Among all 3,186,388 classes with at least four symmetries, 5,825 have
sum 14. The [archived evidence](results/global-checker-demand-index.json)
has solutions through 23 for 619 of these classes. The other 5,206
all have stabilizer order four. They span 619 literal bodies at 25
edge arrangements. The equality of the two counts of 619 is incidental.

The [variable-budget scan](global_checker_demand_slack.cpp) takes
the entire product of the selected rows at each edge. It uses the
smallest cost on the opposite row as an optimistic bound. This can
admit extra pairs. Every returned solution is replayed and compared
with the exact requested starts.

| Budget | Row visits | Returned paths | Requested starts solved |
|---:|---:|---:|---:|
| 14 | 49,155,738 | 12 | 0 |
| 15 | 1,547,331,940 | 16 | 0 |

Nine distinct starts appeared through 15. Two of the selected bodies
appeared with different corners. This gives a native exclusion through
15 on the 5,206 starts. Their status through 23 remains open in these
inputs. A known 23-turn control scores 12, so a lower score cannot
justify dropping a candidate.

### Why stop here?

A fixed prefix permutes all oriented positions. For a uniform start,
the fraction passing the ring test after k turns is exactly the mass
in the joint ring histogram at sums at most 23−k. The inequality
is monotone along each path because one turn lowers the sum by at
most one. Every accepted prefix also passes at every earlier step.

| Prefix length | Remaining | Fraction passing the ring test |
|---:|---:|---:|
| 9 | 14 | 100% |
| 11 | 12 | 99.9999602% |
| 12 | 11 | 78.5520% |
| 13 | 10 | 29.7022% |
| 14 | 9 | 1.0131% |
| 15 | 8 | 0.01592% |

Even the stronger sum using the normalized rows admits every prefix
through nine. At eleven, rejection requires a demand of at least
seven on one side. The union bound from the one-class census puts
this fraction below one in a million.

At depth 13, even after combining repetitions and ordering commuting
turns, the ring test admits an average of over 104 trillion prefixes
per uniform start if all paths are examined. The [exact cost calculation](results/global-checker-demand-slack.json)
stores lengths, prefix counts, accepted position counts, and the
quotient and remainder of their product divided by the total number
of positions. This is a cost for this enumeration rule. Sharing
prefixes or stopping after the first solution changes the work.
A useful next experiment would need to connect several starts to a
common verified finish before expanding the first nine turns.

## Verification and reproduction

From `lower/h200` use a fresh work directory. The panel export takes
the form described in the [full index](global-checker-panels.md).

```sh
python3 -B global_checker_demand.py --folder data/demand-test --export data/demand-test/bodies.tsv
python3 -B global_checker_demand_grid.py data/demand-test data/demand-test/bodies.tsv --direct
python3 -B global_checker_panel_index.py --export data/panels-test
python3 -B global_checker_panel_replay.py data/panels-test
python3 -B global_checker_demand_index.py data/demand-test data/panels-test --export data/demand-test/queue.tsv
python3 -B global_checker_demand_slack.py data/demand-test data/demand-test/queue.tsv
```

The body list gives the native body, stabilizer order and prior completion
flag. The queue gives the two sorted demands, stabilizer order and native
60-byte position in hex. Both exports are tab-separated without headers.

From `lean` run

```sh
lake build Fto.Lower.GlobalCheckerDemand Fto.Lower.GlobalCheckerDemandExamples
```

[Lean](../../lean/Fto/Lower/GlobalCheckerDemand.lean) checks the abstract
synchronization, distance criterion, lower-limit descent, rectangle
test, ceiling given the exclusion of the two highest simultaneous
ring costs and the arithmetic on the supplied counts. It also checks
the [eight concrete solutions](../../lean/Fto/Lower/GlobalCheckerDemandExamples.lean).
The puzzle-specific group actions, native table generation, orbit
counts, search completeness and binding of the exported data to the
puzzle model remain outside the kernel. This is a research result.
