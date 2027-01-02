# Two hexagons and larger checkerboard subgroups on regular FTO

**Drop the uniform 9 + 14 route.** The [follow-up test](PRUNING.md)
found no extra pruning from two hexagons after both strict four-hexagon
checks. Even the two checkerboard turn counts always admit a balanced
12-turn path on each pair separately.
Two seven-turn constructions give proper intermediate subgroups. A
projection derived from the second is 800 times smaller than the full
one-side centre and edge projection. Its exact maximum entrance distance
is 10. Solving every possible finish in that projection would require at
least 17 turns. An adaptive solver can try several entrances.

None of these tests excludes a 23-turn solution for an individual
position. The negative results apply only to the specified constructions.
The worst-case bounds for the puzzle are unchanged.

## Results at a glance

Distances and volumes below use regular colours, free rotations and single
outer face turns in either direction. A **body** specifies the edges and
both sets of centre colours. A **labelled action** tracks centre sites
individually even when their colours agree.

| Object | Labelled actions | Fixed-frame body orbits |
|---|---:|---:|
| H, four alternate faces | 933,120 | 72,126,996,480,000 |
| K, H with independent corners | 10,749,542,400 | 72,126,996,480,000 |
| L, add mixing on a pair of centre triples | 3,869,835,264,000 | 679,117,824,000 |
| Q, mix both edges and centres on one pair | 154,793,410,560,000 | 16,977,945,600 |

The fixed split below starts at solved, spends at most nine turns reaching
a position in the indicated block and spends the remaining allowance
anywhere. Reversing the entire path gives the solving convention. The
entries are **upper limits on coverage**, rounded upward, for one face
class. A solver may select any of the six pairs independently for each
position in the two rows marked “all pairs”.

| Block | Through 9, at most | 20 total | 21 total | 22 total | 23 total |
|---|---:|---:|---:|---:|---:|
| K | 1,018,207 | 0.008% | 0.096% | 1.232% | 15.927% |
| L, all pairs | 1,038,055 | 0.008% | 0.098% | 1.256% | 16.237% |
| Q, one pair | 1,189,539 | 0.009% | 0.112% | 1.440% | 18.607% |
| Q, all pairs | 2,046,199 | 0.015% | 0.192% | 2.476% | 32.006% |

Even with **both** checkerboards and all pairs, the Q scheme at 9 + 14
covers at most **64.012%**. The calculation allows every physical path
to the block, including paths that leave it and come back. It counts
4,912,740,463,086,369 possible normal suffix words through 14 and uses
31,408,133,379,194,880,000,000 as the denominator.

For a **variable split** the number of unrestricted turns is only a
ceiling. Among other possibilities, a 14-turn ceiling permits 9 + 14,
10 + 13 and 11 + 12.

| Allowed block, one fixed checkerboard | At most 14 unrestricted, 23 total | At most 15 unrestricted, 23 total |
|---|---:|---:|
| K | 12.018% | 78.927% |
| L, any pair | 16.349% | 83.408% |
| Two disjoint centre pairs, any pairing | 20.170% | 88.359% |
| Both centre projections proper, edges in the trits up to rotation | 37.491% | Inconclusive |
| Q, one fixed pair | 92.597% | Inconclusive |
| Q, any pair | Inconclusive | Inconclusive |

In particular all the proper-centre groups in that fourth row together,
on **either** checkerboard, reach at most **74.981%** with 14 unrestricted
turns. Q relaxes the edge condition and falls outside this row. The
64.012% fixed-split result does not extend to adaptive Q with all pairs.

## How the two groups arise

Use the native A faces 0, 1, 2, 5 (F, BR, U, BL in physical notation).
Let T be the 81 independent rotations of their four edge triples, coupled
to the same rotations of the corresponding A-centre triples. Let C be
the 11,520 corner permutations, including orientation. On B centres the
A generators preserve six pairs, one pair per vertex. Their action V is
the even permutations of six pairs with an even number of flips. It too
has order 11,520. In H each B permutation determines its corner action.
K allows C to vary independently. All group computations use pullbacks
on the right, with identical centres merged only at the colouring stage.

* **L** uses `D R D' BL' D R' D'` (native `34b53cb`). It is a conjugate
  of one A turn. Cancel its edge and B actions using H. The residue acts
  on the corners and on six A sites in triples 1 and 3. Commuting it with
  the zero-trit corner/B graph isolates pure corner permutations. Their
  conjugates generate C. After removing the corners, conjugation by the
  two trits gives all 360 even permutations of the six A sites.
  Thus H and this single word already contain K. The new factor has
  trivial intersection with K since the edge trits determine the old
  A action. There is such a word for every pair.
* **Q** uses `D F' U' BR' U F D'` (native `3021a8b`). On B and corners
  it stays in the old graph. On triples 0 and 1 its joint edge/centre
  action and the two diagonal trits generate exactly 360² possibilities.
  The old trits accounted for 9 of these, so the factor is 14,400.
  H and this word alone have order 13,436,928,000 and still couple B to
  corners. Starting at K gives Q. Using the L word for the same pair in
  addition to the Q word also gives Q from H.
* Both seven-turn costs are genuine for mixed returns to these labelled
  groups outside H. The return check through six finds none after stripping
  pure A ends, even allowing a final rotation. At seven it finds 96
  normal words with both ends B for the union of L and 48 for the selected
  Q, counting words rather than distinct actions. Membership of either
  particular example is checked in the unrotated frame.
* A shorter extension helps explain an existing method. The five-turn
  `3028b` has the same edge and A actions as one A turn, but breaks
  the B pairing. With K it unlocks all even B permutations. Its solved
  orbit is the strict four-hexagon target before Chen's relaxation.

The small closures and pure-corner extraction are in `structure.py`.
For an L orbit, the selected six A colours have 20 to 180 arrangements,
since a repeated colour lets any odd action be corrected. On B, remember
the multiset of six unordered colour pairs. Pair-order parity matters
when all pairs differ. Flip parity matters when no pair has two equal
colours. A flood fill checks these invariants on all 369,600 colourings
and finds 66 orbits of sizes 640 through 11,520. The edge trits contribute
81, so L moves between 1,036,800 and 167,961,600 different bodies.
Q increases those sizes by 40. These are fixed-frame numbers.

## Which coordinates can be reused?

Grouping a position s with sH or sQ is useful for storing bodies, but the
next unrestricted turn need not preserve the group. For example solved
and `F'` share a Q body orbit for pair 0,1. Appending `D` separates them.
The test checks this example. A move table instead needs an equivalence
preserved by every right multiplication.

For a fixed pair 0,1, the coarsening forced by identifying the **solved
Q block** has a simple description. In the labelled action group a
right-move invariant equivalence identifying solved with all of Q must
identify it with the group generated by Q and the stabilizer of the
solved colouring. This follows by appending arbitrary words to either
side of an equivalence and using inverses. The solved stabilizer contains
the individual centre trits. They uncouple the A trits from the edges.
On B they also break the six-pair structure and force full freedom.

Keep the positions of the two other edge triples, each up to cyclic
order, and the positions of the corresponding two A colours. Forget B
and corners. On the remaining six edge sites the parity is already
fixed by those two marked triples. On A, the stabilizer of identical
colours supplies the parity corrections. Thus these marks suffice and
(73,920 × 18,480 = 1,366,041,600) coordinates remain. Equivalently,
choose two ordered disjoint sets of three out of twelve in 18,480 ways,
then keep two orientation bits for edges. This is a projection of the
whole puzzle. It accepts a larger target than the original Q orbit.
Forcing a single transition table to identify **all** Q pairs with
solved would lose all the remaining information, since the overlapping
six-site groups generate the alternating groups on both coordinates.
Use separate relabellings of the same table.

### Exact distances to the two marked hexagons

| Distance | Projected states |
|---:|---:|
| 0 | 12 |
| 1 | 96 |
| 2 | 1,056 |
| 3 | 11,520 |
| 4 | 123,864 |
| 5 | 1,316,052 |
| 6 | 13,456,116 |
| 7 | 121,184,084 |
| 8 | 646,692,668 |
| 9 | 578,205,816 |
| 10 | 5,050,316 |
| **Total** | **1,366,041,600** |

Two full breadth-first searches used 48 actions and the 12 rotations
alone. They visited 28,464,896 and 113,837,184 representatives. All
weighted layers agreed. Each edge representative retains its residual
centre stabilizer. A separate Python search with no symmetry reduction
checked depths 0–4. The lookup returns a shortest entrance by descending
in the caller's frame. Two symmetry modes returned identical replayed
paths on 260 tests.

The target has 3,240 edge settings × 20 A colourings × 11,520 corners
× 369,600 B colourings = **275,904,921,600,000** positions, after
accounting for rotations. There are just **216,753,912,153,993**
normal words through 16 returning even the required edges, summed over
all lengths and frames. That alone rules out a uniform 16-turn finish.
It does not impose a 27-turn lower bound on any puzzle.

## Why the capacity bounds apply

A shortest word can combine consecutive turns of the same face and order
commuting opposite pairs A first. If a normal prefix ends with an A run,
its length b is minimal within H. After a B turn, the first of those A
turns has at most six choices since its commuting opposite would sort
before B. The later turns also have six. A final A run therefore gives
at most min(H[b], 6^b) possibilities per preceding word, where H[b] is
the exact four-face layer size. A pure A word uses the ordinary H count.

`edge.cpp` counts normal paths by last face on 246,400 edge classes
modulo T and rotations, or on 73,920 classes for Q with twelve possible
goal frames. `ends.cpp` counts all normal words ending in B through
length 11, joining their two halves on a complete edge key. It checks
the A and B colours from the solved frame. Its edge counts must agree
with the separate recurrence. For longer prefixes we also strip an
initial A run and use the edge recurrence for long middle words. For
short middles we retain only safe A tests after stripping the initial
run. B colours can change under this operation, so those tests are
dropped. The smaller of the applicable upper bounds is used for each
length. The six Q choices share at least the K words, counted just once.

For a fixed split multiply the cumulative prefix capacity by the number
of unrestricted words in the remaining budget. For a variable split,
move leading A turns of the suffix into the block. For suffix lengths
0, 1 and 2 the resulting counts start at 1, 8 and 96. Later counts
satisfy u[j] = 12 (u[j−1] + u[j−2]). Sum u[j] times the prefix capacity
through 23−j over the permitted suffix lengths. The same argument uses
totals 20–22 in `results.json`. Overlaps only make these bounds looser.

The broad proper-centre test uses two elementary facts.

1. Conjugate the A trits by the candidate group's A action. If their
   three-site supports connect all twelve sites, they generate the full
   alternating group. To see this, build the connected component one
   triple at a time. With two old sites, conjugates give the cycles
   needed to add the third. With one old site, conjugating the new
   cycle by an old cycle gives a second triple sharing the two new
   sites. These first generate the alternating group on four sites.
   The disconnected case preserves a partition into unions of the
   original triples. Every element then maps some whole triple to
   another whole triple, or sends a union of two triples to such a union.
2. On B, if an added permutation breaks the pairing, the conjugated V
   contains a double flip with a crossed pair. Choose its other pair
   to avoid the old mate of one crossed endpoint. A double flip in V
   can then intersect that support in just the endpoint. The commutator
   gives a three-cycle meeting two old pairs. Its V conjugates connect
   all pairs, forcing the full alternating group. A proper extension
   must therefore preserve the matching. Allowing odd pair permutations
   as well gives an upper set of 23,040 solved B rows.

## Conditional test at the difficult edge

For native edge row `018945ba2376` the separate pure-checkerboard
calculation supplied a weighted capacity of 1,220,956,409,839,306 per
triple against 1,251,790,848,000,000 required. **The first number is
an external premise.** We did not repeat that search. The weight of a
three-site colour row is one plus its number of equal pairs minus
occurrences of the specified colour. It lies between zero and four.
Use the average of the weights on sites 42–44 and 48–50 for colours
38 and 40 respectively.

`stress.py` allows arbitrary interleavings of the four checkerboard
faces and a fixed list of additional directed words for each side. The
prefix uses their literal costs. The unrestricted suffix has at most
15 turns and the sum is at most 23. There are no edge-compatible suffixes
shorter than nine. Each normalized suffix determines its trits and
frame uniquely because the trits and rotations intersect trivially.

* For the six explicit L moves and their inverses the extra unweighted
  count is at most 5,517,153,897,648. The remaining deficit in weight
  is at least 8,765,822,570,102. Under the supplied premise at least
  **2,191,455,642,526 fixed-edge positions** still escape this route.
* More generally allow up to **15 directed words per side**, each
  costing at least seven and acting on edges only by trits. For a single
  use the effect on trits is a translation. The maximum contribution
  per word is 500,997,953,856 across both sides. Two uses require a
  length-nine suffix and leave no other turns. The total weight remains
  short by at least 774,557,224,934.

These tests count an inverse as another directed word. A larger menu,
free changes to the menu between positions, edge mixing as in Q, or
discounts for cancellations across composite boundaries need different
counts. The same conditional obstruction cannot be asserted for them.

## Prior work and verification

The pinned [phase design](https://github.com/ArhanChaudhary/omelettehedron/blob/199a29026d4630cc1fa867d7e6246ef08ff68825/docs/PHASES.md)
reports checking ordinary move subsets and extensions by words through
three moves. The [Chen solver](https://github.com/ArhanChaudhary/omelettehedron/blob/199a29026d4630cc1fa867d7e6246ef08ff68825/docs/CHEN.md)
targets four hexagons and permits other turns under colour conditions.
The earlier upper search used a relaxed trapezoid target, both face
classes and a 23-turn finish. Its four-face table is in `upper/ha.cpp`.
These results reuse the table's histogram. The new two-hexagon
calculation does not establish a faster solver.

From the repository root or the extracted kit, use Python 3.10+, a
C++17 compiler supporting unsigned 128-bit integers and Lean 4.37.1.

```sh
python3 -B upper/blocks24/check.py
python3 -B upper/blocks24/stress.py
python3 -B upper/blocks24/routes.py 5af927049ad8243c00a6af4251968f0a
(cd lean && lake build Fto.Lower.Normal && lake env lean ../upper/blocks24/BlockCosts.lean)
```

The example returns `04d364fa6b`, a ten-turn entrance in native hex.
The checker verifies exact agreement with the archived counts and the
numerical inputs copied into Lean. The optional `scan.cpp` and `scan.py`
explore short generators. The feasibility test uses the separate path
counts. Lean proves the A-first normal form, six choices after the
boundary, colour transport through arbitrary words, suffix absorption,
a counting lemma and numerical inequalities. The group computations,
physical-to-native identification, BFS and word counts remain external.
No GPU or rental is needed.
