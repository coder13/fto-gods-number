# Counting starts covered by a partial uniform run

[uniform_mass.rs](uniform_mass.rs) takes one decimal depth-ten slot ID per
line, with no duplicates. Its results count fixed-corner starts whose two
AE distances are both at least ten. The list must contain only slots for
which every edge lift, opposite colouring and spatial corner has been
covered. The program checks membership in mask0.bin and counts coverage
conditional on the listed successes. It does not verify solver witnesses.

## Why partial lists need special care

A slot represents one centre-class representative and one edge coset.
Its weight is the number of raw centre colourings mapped to that
representative by AeSym. For each such colouring, the chosen mapping
permutes the edge cosets bijectively. All preimages of this slot have
edges in the same orbit. Thus the original list has a well-defined
one-side count even if its coverage differs between edges in that orbit.

For an edge orbit i, let T(i) count the opposite centre choices of
depth ten on each edge, with E(i) counting those of depth eleven.
Let j(i,l) describe the opposite edge orbit on lift l. The one-side
depth-(10,10) contribution of a listed slot of weight w is

    960 w Σ_l T(j(i,l)).

The analogous formula with E gives (10,11). The 81-term sums are
independent of which edge in orbit i is used. Matched symmetries
permute the lifts and conjugation by the checkerboard exchange
preserves the matched symmetry group, as in [joint.rs](joint.rs).

Simply averaging a partial list over each edge orbit could give a wrong
two-side intersection. The program first adds every image of each
listed edge under the stabilizer of its centre representative. Each
added slot inherits coverage because the matched colour and position
symmetry acts bijectively on legal completions, preserves lengths and
takes a solved frame to a solved frame. Two maps of the same raw centre
to its representative differ by an element of this stabilizer. The
expanded predicate therefore depends only on the full matched
symmetry orbit, regardless of AeSym's tie-breaking rule. In particular,
for any two edges in the same orbit, a group element mapping one edge
to the other bijects their allowed centres.

The program verifies centre weights times stabilizer orders equal 288,
checks that each added slot is at depth ten, and repeats the stabilizer
test on the expanded set to check closure. The reports distinguish
the original one-side count from the two-sided result after expansion.
For example the singleton slot 31 represents 12 projections and has
23 further images at the representative. Counting all 24 gives 288
projections before joining the opposite side.

## Removing earlier coverage

Use cost zero for the three depth-eleven slots. For depth-ten slots use
the endpoint count in thin48.txt and a sentinel 49 for unlisted entries.
As in [routes.rs](routes.rs), entries above 32 need only be present when
a partner could bring their sum to at most 48. The sentinel is sufficient
for both the minimum-15 and sum-48 predicates. The code compares all
entries through cost 32 to thin32.txt and checks closure of the stored
costs under each representative's stabilizer.

For each edge orbit, split the weighted centre counts by cost and
uniform status, then divide each bucket by orbit size, checking exact
divisibility. Write H(i,a) for these per-edge counts. The matrix of
ordered checkerboard buckets is

    M(a,b) = 960 Σ_i size(i) H(i,a) Σ_l H(j(i,l),b).

The code checks every transposed pair and the total of
1,155,720,372,584,474,880 difficult starts. It accounts for the
(11,11) controls, both mixed orders, minimum cost through 15 and fold48
by the single predicate min(a.cost,b.cost) ≤ 15 or a.cost+b.cost ≤ 48.
The result of 3,611,721,346,560 agrees with
[the spatial census](results/spatial15.log). Only the complementary
matrix entries can add new uniform coverage. This calculation assumes
the earlier transfers, the depth and endpoint tables and the native
symmetry correspondence.

## Reproduction

From data/upper, with the existing joint.bin, mask0.bin, thin32.txt
and thin48.txt files and a completed three-column fast output, run

```sh
awk 'NF == 3 && $3 == 0 {print $1}' uniform-runs/r0.fast > passed.txt
RAYON_NUM_THREADS=1 cargo run --locked --release --manifest-path ../../upper/Cargo.toml --bin uniform-mass -- passed.txt
```

For the second column below, concatenate the passing rows of r0.fast,
r1.fast and r2.fast before counting. No later refinement successes are
included. Each block has 32,768 input rows.

| Measure | First block | First three blocks |
| --- | ---: | ---: |
| Passing slots | 30,229 | 93,409 |
| Extra slots by symmetry | 44 | 1,081 |
| Original one-side (10,10) | 159,534,060,606,720 | 1,958,934,357,953,280 |
| Original one-side (10,11) | 2,073,600 | 38,845,440 |
| Closed intersection of both sides | 21,589,205,760 | 3,399,855,264,000 |
| Closed union of both sides | 319,232,533,190,400 | 3,966,142,618,287,360 |
| Overlap with earlier coverage | 534,712,320 | 6,293,376,000 |
| New starts | 319,231,998,478,080 | 3,966,136,324,911,360 |
| Including earlier coverage | 322,843,719,824,640 | 3,969,748,046,257,920 |

An empty input recovers just the earlier coverage. The blocks are
ordered by slot enumeration and cannot be extrapolated as a random sample.

## Including refined passes

After running the block and refinement drivers, audit both stages and
count the union of their passes. The upper endpoint is exclusive.

```sh
python3 -B ../../upper/uniform_blocks.py --until 7 --audit
python3 -B ../../upper/refine_blocks.py --until 7 --audit
cat uniform-runs/r{0..6}.passed >pass06.txt
../../upper/target/release/uniform-mass pass06.txt
```

The [first two blocks](results/mass01.log) gain 8,722 slots by stabilizer
closure. The [first seven](results/mass06.log) contain all their own
stabilizer images. These counts use [the first stage](results/blocks06.log)
and [refinement](results/refine06.log) only. A subsequent test of the open
slots must replace these input lists before a new union is counted.

## Can the two sides save whole slots?

Run `uniform-mass checkpoint416.passed --partners` in data/upper.
[The diagnostic](results/partner416.log) reconstructed 856,008 directed
lifts. After the first 417 blocks every remaining slot can still pair
with an unresolved partner. Adding prior coverage eliminates just 35.
A greedy selection could defer 1,097,091 more slots if every needed
neighbour passes. This requires checking the transfer and all partner
obligations. None of these hypothetical savings enters the census.

## How much does choosing the better face class save?

Run `uniform-mass --matrix` with ranks.bin and joint.bin in data/upper.
[The full table](results/matrix.log) counts starts by both ranks.
Rows and columns use ranks 0 to 11. The calculation checks 1,265,510,400
centre stabilizer actions against the rank table, then checks that
each rank count is divisible by the size of its edge orbit. It independently
rebuilds the 856,008 directed edge lifts, verifies symmetry of the resulting
matrix and checks the total against the full puzzle size.

For orbit i, write A(i,r) for the number of centre choices of rank r
on one edge. On a particular exact edge lift l the other centre colouring
is independent, so the contribution at rank pair (r,s) is

    960 size(i) A(i,r) A(j(i,l),s).

Sum over i and all 81 lifts, with repetitions. Stabilizer invariance is
what allows the use of the per-edge average A in this product.

| Rank threshold | Fixed side at least this high | Both sides at least this high |
| ---: | ---: | ---: |
| 9 | 16,382,363,146,553,327,616,000 | 8,546,949,121,628,460,337,920 |
| 10 | 190,188,926,062,958,592,000 | 1,155,720,372,584,474,880 |
| 11 | 2,759,049,216,000 | 138,240 |

For 32, either entrance of length at most 9 allows a 23-turn finish.
This cuts the hard set by a factor of 164.56 compared with fixing the
face class. For 31, the analogous entrance limit is 8, leaving 27.21%
of starts outside the shortcut. That is 7,395 times the hard set at 32.
These are counts of positions, not expected ratios of runtime. The
computation uses the assigned ranks and makes no claim of optimality.
