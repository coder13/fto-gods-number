# A complete index for symmetric FTO positions

We can now enumerate **every regular FTO position with at least four
symmetries**, once up to symmetry, using 24 products of two lists.
This gives a reproducible queue for the lower-bound search. An entry
in the queue says which state to try. Only a verified solution or an
exhaustive exclusion can settle that state's distance question.

| Full stabilizer order | Classes | With a solution through 23 in these inputs | Outside these inputs |
|---|---:|---:|---:|
| 4 | 3,159,188 | 21,551 | 3,137,637 |
| 6 | 12,004 | 1,120 | 10,884 |
| 8 or more | 15,196 | 15,196 | 0 |
| **Total** | **3,186,388** | **37,867** | **3,148,521** |

A class of order h represents 48/h regular positions modulo the
12 free frames. These classes account for **38,096,352** positions,
of which the listed evidence covers **357,636**. There is no proof
that the hardest position has four or more symmetries. The lower
bound remains 23.

## What this buys for the whole search

The same partition of **all** FTO positions has 31 products. Every
row in a product shares the same list of possible columns. We have
a formula for their sizes and can enumerate the high-symmetry part
without going through the ordinary families.

There is a sharp limitation. In the largest product every one of
4,789,926,624 edge and corner representatives must be paired with
every one of 136,604,160,000 centre patterns. Its
654,323,902,933,155,840,000 classes alone make up 99.99813% of
the total. Grouping into lists reduces the cost of describing the
search. A solver still needs a way to certify many entries together.

For a 30-day A40 budget, the largest product would allow about
0.541 milliseconds per row, including all 136.6 billion columns.
Checking entries individually would take about 252 trillion checks
per second. These are required rates, with no hardware speed
assumption. We have no measured way to meet them.

The [ordinary family count](results/global-frontier-snapshot.json)
stays at 11,884 complete out of 56,800,010,473,823,856. Each ordinary
family fixes edges and centres and varies the corners. The new
partition crosses those family boundaries.

## Separating the two lists

Write a position as a corner action y, an even edge permutation e
and two balanced rows of centre colours X and Y. Each colour occurs
three times. The [two checkerboard groups](global-checker-cells.md)
supply permutations T(y) on the first row and V(y) on the second.
Write D(y) for their simultaneous action and set

    base = (e, y)
    pattern = (X, Y) D(y)⁻¹.

This change of coordinates is reversible. For fixed y each centre
row still has 369,600 choices. We recover the colours by applying
D(y) to the pattern.

A frame rotation r acts on the centre sites by D(r). Since
D(y r) = D(y) D(r), the pattern stays fixed under frame rotations.
For any symmetry fixing solved, the site permutation p conjugates
the two actions along with the corners, exchanging the two rows
when it exchanges the face classes. In particular

    D(p⁻¹ y p) = p⁻¹ D(y) p

on the centre sites. Thus the action on the pattern is independent of
the base. [The program](global_checker_panels.py) checks the product
law on every corner action and four generators, checks all frames,
and checks conjugation by each of the 48 solved-preserving symmetries
on those generators. The 576 combined actions factor uniquely into
a solved-preserving action and a pure frame. The frame subgroup is
normal and acts freely on the edges.

Choose the least edge representative in an orbit, then the least
corner row under its remaining symmetry group. Let J be the group
still fixing the pair, projected to the 48 solved-preserving actions.
The projection is injective on this stabilizer because a pure frame
fixing the edge permutation is the identity. Two patterns over that
base give equivalent positions exactly when they are in the same
J-orbit. Conjugate stabilizers use the same pattern list after a
change of coordinates.

This yields the [31 products](results/global-checker-panels.json).
For a pattern with stabilizer L among the 48 symmetries, the full
position has stabilizer J ∩ L. The size of the intersection matters.
Two subgroups of the same order can give different column counts.

For each subgroup L we count the patterns fixed by it. Every orbit
of centre sites has one initial colour choice. Propagate that colour
around the orbit and discard inconsistent assignments. A small
dynamic program enforces three occurrences of every colour. Subtract
the counts for strict supergroups, largest first, to obtain the
number N(L) with exact stabilizer L. There are 98 subgroups to
consider. In a product with stabilizer J, the number of columns
of full order h is

    h / |J| × sum of N(L) over all L with |J ∩ L| = h.

Summing over the bases reproduces the
[earlier census](results/symmetry-census.json) separately at every
order and all 31,408,133,379,194,880,000 positions modulo frames.

## Constructing the part of order four and above

If the full order is at least four, both the base and pattern have
at least that much symmetry. This leaves 125 of 416,888 edge
classes, 1,690 edge and corner bases, and 3,208 pattern classes.
There are 37,040 patterns before identifying their 48-way symmetry
images. We need multiple orientations of some patterns because
the chosen base can have a smaller symmetry group.

[The index builder](global_checker_panel_index.py) explicitly fills
the fixed patterns, then tests the actual intersection and keeps
one representative per J-orbit. The 24 nonempty products use
51,589 column records and 1,690 base records. Their expansion is
3,186,388 distinct classes. The files including one evidence byte per
entry occupy 6,131,330 bytes before compression.

The [physical check](global_checker_panel_verify.cpp) works on the
reconstructed 60-site positions. It compares the edge and corner
representatives under all 576 actions. It checks every resulting
centre row under the remaining stabilizer, rejecting repeated
orbits and incorrect orders. It also recomputes the completed-family
flag. The [separate reader](global_checker_panel_replay.py) verifies
SHA-256 digests of all expanded states and evidence bytes. The
[archived totals](results/global-checker-panel-index.json) include
the exact union, overlap masks and the family snapshot digest.

## Where the solutions came from

A nonzero evidence byte records all matching sources. The last
column credits each class to the first matching source in this table.

| Bit value | Input | Matching classes | Additional classes |
|---:|---|---:|---:|
| 1 | [Complete named families](results/global-frontier-snapshot.json) | 36,654 | 36,654 |
| 2 | [Earlier order-six replays](../../lean/Fto/Examples/OrderSix.lean) | 728 | 713 |
| 4 | [Opposite centre rows](results/global-checker-route1.tsv) | 20 | 16 |
| 8 | [Aligned centre rows](results/global-checker-route0.tsv) | 66 | 58 |
| 16 | [Further answers to the opposite-row shortlist](results/global-checker-double-solutions.tsv) | 75 | 68 |
| 32 | [Separate search using the products](results/global-checker-panel-solutions.tsv) | 1,134 | 358 |

The five solution files contain 2,023 records. We check all of them
on both puzzle models, match every symmetry image and credit 1,213
classes outside the complete families. Across **all orders**, these
explicit sources cover 121,238,557 classes or 5,815,168,468 positions.
Other experiments provide [larger coverage guarantees](global-checker-arrivals.md)
without identifying each individual position. Their overlap with this
index is unknown.

### Two patterns that preserve every symmetry

There are exactly two patterns fixed by all 48 actions. They are
the solved colours and the [opposite colours](global-checker-double.md)
obtained from the central corner involution. Over either pattern,
the stabilizer of the full state is exactly the base stabilizer.

We tested all four checkerboard orders with at most eight middle
turns and at most 23 turns overall. To restrict this test to order
four and above, we expand the 125 eligible edge classes to 15,264
oriented edges. If q is the edge row before applying the first
triple rotations a, a hit requires q = a⁻¹ e for an eligible e.
These choices occupy just 948,672 of 239,500,800 even edge slots.
For each slot we record the admissible first rotations and replay
a concrete solution for every retained class outside the ledger.

On the opposite pattern this filter reproduced all 20 answers of
the unrestricted search byte for byte. The aligned pattern supplied
66. The first standalone filtered runs took about 12 and 42 seconds
on one Mac CPU thread. The two filters discard different numbers of
intermediate routes. The `mass` lines in these filtered reports count
constructions after the preliminary tests, before the final stabilizer
check. Only the verified solutions enter the evidence bytes.

## Reproduction

From `lower/h200`, use a new output directory for the export.

```sh
python3 -B global_checker_panels.py
python3 -B global_checker_double_test.py --full
python3 -B global_checker_panel_positive.py
python3 -B global_checker_panel_index.py --export data/panel-check
python3 -B global_checker_panel_replay.py data/panel-check
```

In an export, file N.bases contains the native corner and edge prefix,
the centre permutation and the symmetry index for restoring the original
coordinates. N.rows contains the full stabilizer order, pattern order
and normalized colours. N.evidence has one byte per pair, with the
base as the outer loop. The reader's `stream` yields product, base
index, column index, order, byte and state. A zero byte means that
these inputs provide no answer. Audit the export before using it.

From `lean` run

```sh
lake build Fto.Lower.GlobalCheckerPanels Fto.Lower.GlobalCheckerPanelPositive
lake build Fto.Lower.GlobalCheckerDouble Fto.Lower.GlobalCheckerDoubleExamples
```

[Lean checks](../../lean/Fto/Lower/GlobalCheckerPanels.lean) the
abstract product construction given equivariance and representative
hypotheses, the table arithmetic, and the
[packed solution batches](../../lean/Fto/Lower/GlobalCheckerPanelPositive.lean).
The FTO-specific normalization, subgroup enumeration, Python bindings
and native index remain external to Lean. This is a research result.
It does not establish a higher lower bound or the exact diameter.
