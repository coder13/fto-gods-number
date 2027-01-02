# How much can a short first phase remove?

This research checkpoint compares strategies for finding 23-turn
solutions. No search here has run to depth 23 over the whole puzzle.
All positive examples below reuse known positions. The [global state
count](results/global-workload.json) is unchanged.

## One turn, then 22

Pick some edge arrangements and search them to depth 22. Every result
covers itself and at most 16 neighbours in 23 moves. Since we also keep
the inverse of each matching scramble, we can select edge classes in
inverse pairs and search just one side. As before, preserving every
path matters when different paths produce different inverse endpoints.

The [selection program](global_dominating.cpp) uses the 416,888 edge
classes under the 576 symmetries. A route is either staying at the
current edge or making one of the 16 turns. Routes can end in the
same class. A greedy multicover chooses inverse pairs and removes
redundant new additions while preserving the previous level. Every
edge class is then checked against all 17 possible routes.

The [projection program](global_projection.py) picks the cheaper
orientation and face class for each pair. Each job pins the edge and
one partition of 12 centres into four unnamed triples. The other
class has 15,400 raw partitions. For the pinned side we count orbits
under the subgroup fixing the edge and preserving the side. Symmetries
exchanging sides do not qualify for this last step. Both Burnside
counting and direct partition enumeration give the same totals.
The tie rule selects side 0 for all of these jobs.

| Minimum routes | Inverse pairs | Jobs | ms per job in 720 h | Sample orbits lacking evidence |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 25,485 | 392,136,836 | 6.610 | 180,436 |
| 2 | 41,164 | 633,472,258 | 4.092 | 179,202 |
| 3 | 55,519 | 854,386,910 | 3.034 | 176,573 |
| 4 | 69,163 | 1,064,402,708 | 2.435 | 158,341 |

The time allowance assumes no setup, verification or exceptions.
[Counts and fanout](results/global-projection.json) include the number
of selected edge classes whose stabilizer exchanges the two sides.
The output of `--jobs 3` is an edge, a pinned side and a job count.
Add `--expand EDGE` to get rows for that edge. The trailing twelve
digits in each key are a legal placeholder for the unpinned side.
A production implementation must transform both ends of inverse hits
and expand the symmetry images with the correct side.

### Correlated misses

The [replay](global_route_probe.cpp) recomputes the flags through 22
turns from the same inputs as [the earlier audit](GLOBAL_GAPS.md).
It counts a route only when there is a positive certificate of at
most 22 turns at the destination, including for the identity route.
A 23-turn solution by itself does not qualify. The sample is the
original 1,448 families, heavily selected for symmetry. Missing evidence
in this replay is never an exhaustive negative result.

For the three-route plan, 1,275,417 of 16,680,960 sample rows lacked
a recorded solution on *all* eligible routes. Replacing those joint
counts with independent draws at the observed hit rate, stratified by
the number of routes and availability of the identity, would predict
about 502,733 misses. The [raw histogram](results/global-projection-evidence.tsv)
records level, identity availability, number of routes, number of hits
and row count on lines beginning with `rows`.

After taking symmetry orbits, 2,011,643 of 2,188,216 sample orbits
have positive evidence. Across all archived sources, this restricted
replay covers 265,822,139 orbits and 890 complete families. The counts
overlap the earlier audit. The three-route plan cannot be priced by
multiplying the number of jobs by the shallow benchmark alone.

[Lean](../../lean/Fto/Lower/GlobalRoute.lean) proves how to cascade the
positive answers and how to exclude selected first turns only after
an exhaustive depth-22 pass. A positive-only replay cannot do that.
An explicit certificate stream which credits at most two endpoints
per hit and one move around each can cover at most 34 state orbits per
hit, since symmetry conjugates the move set. This would require at
least 19,245,179,768,408,546,315 such hits for all the currently
unknown orbits, even with zero overlap. That restriction does not apply
to a proof covering sets symbolically or to a longer expansion radius.

## Nine turns, then 14

For a set P of edge classes, ask whether a position can reach P in
at most nine turns and finish within fourteen. The following sufficient
condition avoids expanding the nine-turn balls.

Take any existing solution and stop after j turns. Suppose d turns
suffice to reach P from that intermediate edge. Move there, undo those
d turns, then follow the remaining solution. This meets the budgets
whenever j + d ≤ 9 and length − j + d ≤ 14. All other pieces are restored
by the return path, regardless of their arrangement. A commuting pair
at the cut can be swapped. With a spare move, replace a single turn by
two inverse turns on its face and use the intermediate edge as a cut.

**If every edge is within two turns of P, every position solvable in
19 moves or fewer admits this split.** Stop after seven moves, or at
the end of a shorter solution. The two visits along the detour use at
most four extra moves. [Lean](../../lean/Fto/Lower/GlobalPivot.lean)
proves the general rule, its converse for a certified absence of such
a split, and the exact 9+14 requirement for a distance-23 start.
A miss on a particular supplied solution does not exclude other solutions.

### Selecting the edges

The [baseline](results/global-pivot-baseline.txt) takes 8,192 distinct
inverse pairs with trivial edge stabilizer from a deterministic ordering.
It leaves 520 edge classes farther than two turns from the selection.
The [construction](global_pivot.cpp) keeps the first 7,168 pairs, then
greedily covers the holes with additional free pairs. This reaches 7,453
pairs and two remaining classes with no such pair within two moves.
Adding those self-inverse classes produces the [7,455 representatives](results/global-pivot-pairs.txt).
The two exceptions have large stabilizers and their scan cost may differ.

An [independent check](global_pivot_verify.cpp) expands both directions
and all paths of at most two moves, canonicalizes directly without
a rank table and sums the exact orbit sizes. The counts at distances
0, 1 and 2 are 14,908, 178,247 and 223,733 respectively, accounting for
all 239,500,800 even edge permutations. Inversion pairs seed classes,
not the balls around those classes. Each ball is expanded separately.

### Results and limitation

The [revised replay](results/global-pivot-counts.txt) checks all
16,680,960 original solutions on 60 sites and closes under each body's
stabilizer. It recovers 438,866 sample orbits using the listed cuts,
versus 449,085 on the larger baseline. The stronger worst-case edge
guarantee did not improve the aggregate replay rate on this sample.
All supplied solutions of length at most 19 pass. Only 99,326 of
2,614,816 length-23 rows pass before symmetry closure. Those lengths
refer to supplied solutions, without a claim of optimality.

Of the length-23 solutions, 2,432,686 have a noncommuting pair at the
only possible cut. Those fixed cuts occupy 156,402 inverse edge pairs.
Even choosing the most frequent 7,455 pairs can capture only 411,771
of those particular cuts. A different solution to the same start may
pass a different cut. This is a diagnostic for the archived solutions,
not a lower bound on necessary pairs for the entire puzzle.

The edge census and trial programs are native checks. The Lean results
are conditional on their stated cover or completeness hypotheses.
The radius-two guarantee alone gives no counts for the true distance
layers and does not raise the lower bound.

## A movable checkpoint with a guaranteed join

Take any face and turn it zero, one or two times. The three resulting
states form a triangle. Select a set P of edge classes meeting every
such triangle. The [Lean proof](../../lean/Fto/Lower/GlobalTriangle.lean)
gives an exact test for the existence of a solution in at most 23 turns.
This is a reduction of the search problem. Whether every start passes
the test remains open.

For a 23-turn solution write the path as 11 turns, a turn m, and 11
more turns. Let x and y be the states just before and after m.

* If x belongs to P, split after 11 turns.
* If y belongs to P, split after 12 turns.
* Otherwise the triangle forces the third vertex into P. Replace m
  by two copies of its inverse and split between them. Both halves
  now have length 12. The last turn of the first half and first turn
  of the second half must be identical, including direction. Compress
  them into their single inverse to recover 23 turns.

For 22 turns use the same argument with a 10-turn prefix and 11-turn
suffix. Even the third vertex fits the ordinary 11+12 budget. At most
21 turns leaves room to reach P in one turn and undo it.
The theorem `twentyTwo` thus needs just the first split. The theorem
`safeSearch` allows any predicate, keeping a vertex if its exclusion
would leave a triangle empty. For this particular selection the separate
native check found zero such repairs across the even edge permutations.

### Which tails need to be kept?

Lean's `filtered` theorem only needs tails up to 11 plus length-12
tails whose first turn leaves P. Indeed, if the turn goes to another
selected vertex, move it into the prefix. The special join only needs
a face for which both other vertices are outside P. An implementation
must retain the matching first-turn labels, including the alternative
order of a commuting pair when changing orientation. Keeping the first
solution per endpoint can lose a join. Flipping the direction of a turn
preserves normality at its boundary because the face stays the same.

The [planner](global_triangle.cpp) merges each edge class with its
inverse for selection, then constructs the constraints from **both**
directions. Greedy selection scores the number of new triangles covered
per normal path through depth 12, then removes redundant selections.
The [independent verifier](global_pivot_verify.cpp) recomputes the
triangles directly under the 48 edge normalizers. It checks the
conjugation of turns and sums orbit sizes to 239,500,800. Of 416,888
edge classes, 214,101 are selected and 202,787 are omitted.

There is a limit to optimizing this selection alone. Fix a single face.
Its action on labelled edges partitions the 239,500,800 arrangements
into 79,833,600 disjoint triples, since a nontrivial three-cycle cannot
fix a permutation of distinct edges. A pair of orbits contains at most
2 × 576 arrangements. Hence **at least 69,300 pairs** are necessary
for any plan meeting every triangle. This argument does not constrain
other search strategies.

| Plan | Inverse pairs | Normal paths through 12 per plan |
| --- | ---: | ---: |
| All pairs | 211,379 | 313,794,790,441 |
| Greedy by triangles | 113,923 | 167,983,848,007 |
| Greedy by triangles per path | 107,849 | 156,508,264,694 |
| Same selection with first-turn filtering | 107,849 | 113,939,414,569 to 153,566,733,000 |

Each entry counts paths at one fixed edge per inverse pair, with any
solved frame. A paired implementation must produce both directions
before discarding duplicate endpoints. The filtered interval assumes
one scan per self-inverse class. On distinct pairs it bounds the union
by the larger directional count and by the smaller of the full count
and the sum. It makes no independence assumption. With both directions
counted separately, 186,210,507,064 of 285,752,141,857 length-12 paths
survive, carrying 194,785,295,059 possible leading labels.

### Checking the counts

Group a normal path into maximal blocks on one axis. Each block uses
one face or both opposite faces in a fixed order. For the two face
operators X and Y, each summing the two turn directions, X² = 2I + X
and similarly for Y. The two operators commute. If T counts all paths
by length and B counts paths avoiding this axis in the first block,
then T = (I + tX)(I + tY)B. Writing D = 1 + t − 2t² gives

    D² B = ((1+t)I − tX)((1+t)I − tY) T.

Summing the four first-block choices gives T = goal + Σ(T − B).
The program solves this recurrence coefficient by coefficient. It
checks the total at every depth against 12 times the normal path count,
checks inversion and reconstructs the depth-12 count by leading block
for each selected edge. A separate enumeration of all 449,280 depth-5
paths from one frame checks retained paths and label multiplicities
per selected edge orbit.

### What the sample shows

The [replay](results/global-triangle.txt) checks all 16,680,960 archived
solutions on 60 sites. With short detours and a possible commuting swap,
ordinary splits recover 2,130,960 of 2,188,216 sample orbits. The matching
join handles the remaining 57,256 with those supplied solutions. The
replay tests the cut identities directly, independently of tail pruning.
It does not enumerate the filtered database or prove these lengths optimal.

At 720 A40-hours the conservative end of the interval needs about
59,247 retained paths per second for table generation alone. A fixed-side
schedule over the selected pairs has 1,658,700,186 jobs, or 1.56 ms
each if there were no other costs. The comparison holds the depth-12
table convention fixed. Storing only depth 11 for **all** pairs takes
24,392,343,071 paths and pushes the work to 12-turn prefixes. A smaller
table therefore does not imply a faster end-to-end search. Neither plan
has a demonstrated way to cover all starts within the time budget.

## Reproduction

Run `bash lower/h200/verify_global_projection.sh DIRECTORY/ring` using
the temporary directory produced by `verify_global_gaps.sh`. The script
prints a fresh work directory D. To emit the level-three schedule, run

```sh
python3 -B lower/h200/global_projection.py --edges D/edges --folder D --jobs 3
```

The same script writes D/priced.txt and checks its digest, projected
job count and triangle coverage. To regenerate just the plans and path
counts inside D without reading any ledgers, run `./triangle edges plan`.
Then run `./pivot_verify priced.txt triangles < map`.

To check the radius-two property alone, from `lower/h200` run

```sh
d=$(mktemp -d)
c++ -O3 -std=c++17 global_pivot_verify.cpp -o "$d/verify"
python3 -B global_projection.py --model > "$d/map"
"$d/verify" results/global-pivot-pairs.txt < "$d/map"
```
