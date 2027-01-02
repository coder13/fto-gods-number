# Short loops that preserve a literal side

This tests one possible way to build a selected slice. Begin with anchors
already in the literal fixed-side palette `z`. Append any number of words of
at most `k` turns, each of which restores `z` at its endpoint. Intermediate
states may leave the slice. The test ignores edges, corners and the cost of
finding the anchors. Free symmetry transfers after an anchor are outside this
route class.

Each word permutes the 12 opposite center sites. The generated permutation
group `H(z,k)` partitions the 369,600 balanced opposite colorings into orbits.
One anchor cannot cover more than one orbit. This gives a necessary condition
for full-state coverage, even with unlimited loop budget.

For named slices 0 and 1, `H(z,4)` has order 11,520. Its 66 color orbits have
sizes 640, 1,440, 1,920, 2,880, 5,760 and 11,520, with multiplicities
6, 6, 6, 8, 24 and 16. At total budget 21, each nonidentity opposite-site
action in a four-turn loop costs at least four. Five such loops are the most
that fit even with a free anchor. The five-loop group ball contains 11,519
elements and misses one. In each of the 16 free color orbits, an anchor thus
misses one coloring and a second distinct anchor is necessary. The other 50
orbits need at least one anchor each.

The exact projected minimum with free anchors is 82 per slice 0 and 1. Two
distinct anchors cover each free orbit because their one missing colors differ.
In a nonfree orbit, at least two group elements map an anchor to any given
color, so the single omitted group element cannot block that color.

The fixed-side palette alone requires at least four turns from a goal for
slice 0 and five for slice 1. This leaves room for at most four nontrivial
opposite-site loops at budget 21. The lower bound of 82 still holds. The
program constructs 82 abstract color anchors whose four-loop balls cover
all opposite colorings. These anchors have no verified full-state paths.
The exactness applies to the projection relaxation that charges only the
fixed-side distance to enter an anchor. Edges and corners may require much
more work.

For slices 2 through 23 the four-turn group is `A12`, so its unlimited-cost
opposite-color projection is transitive. A five-turn word `0ca48`, together
with the four-turn loops, generates `A12` for slices 0 and 1 as well. Thus five
is the first allowed loop length that removes this particular transitivity
obstruction. It does not establish a 21-turn full-state route.

The B03 deletion lies only in named slice 12. It removes one full state per
literal palette in that slice, leaving every opposite coloring represented.
For the revised `T \ O` obligation the four-turn grammar therefore needs at
least 186 in-slice anchors across the 24 named representatives at budget 21.
The count is 82 each for slices 0 and 1 and at least one for each other slice.
Actual anchors have a cost and edges and corners must also align, so this is
only a lower bound on full-state anchor supply.

The Cayley layers for `H(z,4)` at slices 0 and 1 are
`1, 48, 1261, 7334, 2819, 56, 1`. The result also records lower bounds when
each anchor has a uniform minimum prefix cost. The four-loop balls omit 57
group elements. The code checks the proposed anchor colors by explicit
application of the 11,463 elements in that ball. The five-turn control uses
only one additional explicit physical word. All conclusions concern this
restricted suffix grammar and the project's legal product census.

## Reproduce

From the repository root run the following with assertions enabled.

```sh
d=lower/h200/center-fibers-audit/side-loop-obstruction
python3 -B "$d/loop_obstruction.py" > /tmp/fto-loop-obstruction.json
cmp "$d/result.json" /tmp/fto-loop-obstruction.json
```

The program checks the center projection against a full 60-site BFS through
four turns. It computes group orders with successive Schreier stabilizers,
checks the small group by explicit closure, and checks the 66-orbit Burnside
count by explicit coloring BFS. The five-turn control is replayed on all
60 sites. The selected palette manifest and its digest are pinned.
