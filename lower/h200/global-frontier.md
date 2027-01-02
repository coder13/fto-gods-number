# A guaranteed set of 23-turn solutions in each short projection

This is a partial coverage result for the face-turning octahedron. It
does not raise the lower bound or decide the diameter.

The [adaptive construction](global-frontier-adaptive.md) combines this
projection with centre routes to improve the guaranteed count below.
The [intermediate pattern test](global-frontier-gates.md) measures the
limitations of covering all positions by an 11+12 split.

**Theorem.** Retain the twelve edge labels and the partition of the
twenty-four centre sites into groups of equal colour. Forget the names of
the centre colours and all the corners. If this pattern can be reached
from a solved frame in at most eleven turns, at least 5,045 different
positions with that pattern have solutions of at most 23 turns.

The count is per oriented pattern. A pattern has 24² choices of colour
names and 11,520 corner rows, giving 6,635,520 completions. A named family
fixes both colour assignments. Knowing 5,045 solutions across several
assignments leaves open whether any particular named family is complete.

## Proof

First take the pattern one specific turn from solved. Choose move 0 in
the native model. For this pattern, the [packed certificate](../../lean/Fto/Lower/GlobalFrontier5045.lean)
supplies 5,045 rows solvable in at most 13 turns. The Lean kernel
checks the solutions, strict ordering of the rows, agreement on the
edges and, after turn 8 undoes move 0, the exact centre partition.
There are 78 different assignments of names among these rows in the
native replay.

For an arbitrary nonempty setup from a solved frame, choose the
symmetry that places the frame and first turn in this form. Apply
the remaining at most ten turns to each of those 5,045 rows. Moves
are permutations of sites, so the rows stay distinct and their
partitions continue to agree. Undo the ten turns and use the
13-turn solution. For the empty setup apply move 8 directly to the
5,045 rows and allow one extra turn to return.

[GlobalFrontierAll.lean](../../lean/Fto/Lower/GlobalFrontierAll.lean)
proves three versions. `every_projection` starts from any of twelve
frames, `reached` handles a legal input that passes the forward distance
test, and `disjoint` gives an injection for any collection of distinct
oriented patterns. These theorems use no computed shell sizes. The
auxiliary [comparison proof](../../lean/Fto/Lower/GlobalFrontierLift.lean)
checks strict order by comparing all adjacent pairs in parallel, one
bit of a chosen site at a time. Equality of states would imply equality
of the selected bits, so it suffices to check this smaller key.

## Finding the rows

Two short scrambles can meet at the same edges and centre triples
while differing on which colours occupy the triples. Take a solution
of the first meeting state and apply it to the second. The result
regroups the centres with the edges solved in a common frame. Undo
that solution and solve the second state. Frame changes preserve cost.

The [meeting search](global_frontier_returns.cpp) uses halves of length
at most six and seven. It retains successful paths only. After combining
these [witnesses · local file](../../docs/research/local-data.tsv#L444) with the
[corner-only solutions](results/global-return-seeds.tsv), apply each
of the 48 symmetries fixing solved. For the one-turn pattern, undo the
turn before the supplied solution. Merge repeated faces, commuting an
opposite turn first when useful. Choose the shortest supplied result
per distinct 60-site state. Every retained solution is replayed in both
the 60-site and 72-sticker models.

For example, the older corner table offers 461 rows at cost at most
twelve. Allowing centre colours to change raises this to 1,699.
Stopping the setup one turn earlier and spending thirteen on the
one-turn pattern gives the 5,045 used in the theorem. These lengths
are upper bounds for individual rows.

## Counting without duplicate credit

Use just one route per pattern. Orient the edge row to its lexicographic
minimum over the twelve rotations, choose the first descending turn by
native move number at every step, and choose the lexicographically first
symmetry taking the terminal frame to solved and the last turn to move 8.
For a setup of length d > 0 spend d−1 moves before looking up the one-turn
pattern. For d = 0 use the regrouped table directly. This rule depends
only on the pattern, so it never chooses different routes for different
colour assignments or corners in the same pattern.

If a canonical pattern has stabilizer order h, its orbit contributes
48/h patterns modulo rotations. Count all oriented states first and divide
by twelve. Distinct edge labels make the rotation action free. For each
distance d, divide the difference of consecutive projected position
volumes by 6,635,520 to obtain the number of patterns. Multiply by the
number of distinct completions in the selected table within the budget.
The construction counts all those starts exactly once. No sum with
earlier solution ledgers is made, as those can intersect this set.

| Distance | Patterns modulo rotations | Completions per pattern | Positions covered |
|---:|---:|---:|---:|
| 0 | 1 | 37,494 | 37,494 |
| 1 | 16 | 37,494 | 599,904 |
| 2 | 208 | 37,494 | 7,798,752 |
| 3 | 2,688 | 37,494 | 100,783,872 |
| 4 | 34,752 | 37,446 | 1,301,323,392 |
| 5 | 446,432 | 37,325 | 16,663,074,400 |
| 6 | 5,698,120 | 35,964 | 204,927,187,680 |
| 7 | 72,580,984 | 32,830 | 2,382,833,704,720 |
| 8 | 924,810,046 | 30,089 | 27,826,609,474,094 |
| 9 | 11,736,567,812 | 28,268 | 331,769,298,909,616 |
| 10 | 147,926,905,496 | 10,838 | 1,603,231,801,765,648 |
| 11 | 1,850,086,357,580 | 5,045 | 9,333,685,673,991,100 |
| **Total** | **2,010,753,404,135** | | **11,299,119,218,650,672** |

The [coverage calculation](results/global-frontier-lift.json) also
prices the same bank for longer supplied setups. Only distances up
to eleven enter the census. For a more distant pattern, every route
must pay at least its projected distance, leaving fewer completions
in this particular bank. Even with no overlap, covering all 6,635,520
completions this way would require at least the following numbers of
routes.

| Minimum setup length | Completions per route at most | Minimum routes |
|---:|---:|---:|
| 11 | 5,045 | 1,316 |
| 12 | 1,074 | 6,179 |
| 13 | 286 | 23,202 |
| 14 | 81 | 81,920 |
| 15 | 18 | 368,640 |
| 16 | 14 | 473,966 |
| 23 | 1 | 6,635,520 |

These are lower bounds on work for this particular construction.
They do not constrain other endgames or the optimal solution length.
No new complete family is claimed relative to the 3,213 in the
[previous snapshot](global-products.md).

The numerical weights and the larger variable-budget counts use native
code. The Lean theorem supplies a uniform floor of 5,045 times the
number of patterns, conditional on that input count. The [membership
test](global_frontier_member.py) recovers an actual solution on the selected
route or prints `?` for an input outside this construction. It does not
test all possible routes. Its [independent controls](results/global-frontier-member.json)
include one full set of 5,045 completions from the last shell, other
depths, and twelve rotations on each of 144 test positions.

## Combining two counts without assuming independence

The [overlap calculation](results/global-frontier-overlap.json) gives
**at least 80,212,732,721,177,521 positions modulo rotations solvable
within 23 turns**. That is about 0.0002554% of the puzzle. This is a
lower bound on the size of a set of short solutions. It gives no new
lower bound on the diameter.

The first set A is the 11,299,119,218,650,672 positions constructed
above. The second set B uses one fixed setup per centre partition pair.
Here the edges can vary. The [independent centre calculation](results/global-frontier-centres.tsv)
has 224,546,249 pairs within eight moves of regrouping, 12,613,747 at
nine and four at ten. Undo the selected setup on all the home-centre
returns of length at most 15, 14 and 13 respectively. The corresponding
return counts, in units of twelve oriented states, are 315,178,191,
29,443,181 and 3,037,977. Together they give 71,143,469,403,816,674.
The proof below applies to this fixed setup. Choosing separately by
name or edge can change the overlap.

Work on oriented states until the end. For a set S and one exact edge
and unnamed-centre pattern t, let S(t,a) count its corner rows with
colour assignment a. Define H(S,j,k) to be the number of patterns
with at least j assignments that each contain at least k corner rows.

* One assignment of height h contributes once to each level k = 1,…,h.
* At each level, a pattern with b such assignments contributes once to
  each rank j = 1,…,b. Thus summing H over both indices counts S exactly.
* Every pattern counted in H(A ∩ B,j,k) contributes to both H(A,j,k)
  and H(B,j,k). Bound each term by the smaller of the two counts.

This [Lean inequality](../../lean/Fto/Lower/GlobalFrontierOverlap.lean)
needs no assumption about which assignments or corners coincide.
Different patterns can use completely different orderings of names.
Sorting the counts at each pattern makes the counts at rank j
available directly. A fixed setup acts by permutations on the edges,
centre sites and corners, so these sorted counts transport unchanged.

For B the native checker replayed all 6,566,532 stored representatives,
verified their canonical order and grouped them first by edge and then
by centre assignment. If the stabilizers of the edge, named body and
full state have orders e, b and h, each full orbit contributes b/h
corners per named body. Each body orbit supplies e/b assignments per
fixed edge image. Sort all those heights and weight the resulting
profile by 48/e. This divides oriented counts by twelve. The same
scaling is used throughout the sum of minima. A uses all rotations
of its selected positions. B can be counted oriented with the one
chosen setup for each partition pair. Dividing the oriented union by
twelve is safe even if the two selections use different conventions
for choosing representatives.

| Quantity in units of twelve oriented states | Count |
|---|---:|
| Cap using only the number of corners per named body | 3,400,475,200,260,587 |
| Cap after also grouping assignments by pattern | 2,229,855,901,289,825 |
| Gain over the B guarantee | 9,069,263,317,360,847 |
| Lower bound on the union | **80,212,732,721,177,521** |

The input witnesses and computed histograms remain native evidence.
The exact intersection is unknown. Do not add the result to the old
ledger or to another construction without accounting for overlap.

## Testing whole branches earlier

For the [exact projected index](global-template.md), a miss rejects
every possible centre assignment and corner row for the tested prefix.
Two earlier tests let us skip whole branches at the cost of false positives.
In each canonical edge bucket map the paired partition rank v to
⌊v/64⌋. Each code admits at most 64 exact ranks. Write the code as a
quotient and an R-bit remainder. For each group of 64 quotients store
one run of ones per quotient followed by a zero delimiter, then the low
bits in quotient order. Use R = 5 at eleven and R = 9 at ten.
The exact radius-nine lookup resolves aliases before reporting any hit.

[GlobalFrontier.lean](../../lean/Fto/Lower/GlobalFrontier.lean) proves
the alias bound, rejection of whole subtrees conditional on a complete
index, and a visit bound without assuming independent tests. It also
proves that only fourteen directions at a newly reached point can lead
to the next layer. The native enumeration, bit offsets and lookup code
are not kernel-verified.

| Radius | Exact templates | Distinct compressed codes | Exact pass rate | Compressed pass rate ceiling | Bytes |
|---:|---:|---:|---:|---:|---:|
| 10 | 3,347,233,315 | 2,854,217,433 | 0.00339% | 0.18525% | 4,148,028,992 |
| 11 | 41,890,710,051 | 33,789,529,356 | 0.04248% | 2.19299% | 34,406,906,656 |

The exact radius-nine file and both compressed tests total
39,631,624,900 bytes. Checking the two sides separately against
the same edge row would admit at least 45.31% at radius eleven,
since the two witnesses might follow incompatible routes.

The [census and benchmark data](results/global-frontier.json) give
payload sizes for all edge buckets, with directory entries, padding
and guard space. The comparison with 48 GB leaves out graph storage,
runtime allocations, model data and search buffers. Only sampled
buckets were packed into queryable filters. There was no A40 run.

### CPU controls

For each root compare all 225 normal extensions of length 0, 1 or 2
against radius nine. There is no preceding turn constraint in this
experiment. All three methods retained identical lists of extension
indices, including multiple routes to one endpoint. An independent
site replay checked every hit, all archive roots and a systematic
sample of negative roots.

| Starts | Direct | Test at 10 | Test at 11 and 10 | Exact hits |
|---|---:|---:|---:|---:|
| 65,536 sampled | 2.387 s | 0.242 s | 0.0195 s | 70 |
| 4,283 known positives | 0.148 s | 0.0698 s | 0.0704 s | 69,628 |

Times are means of two opposite-order traversals on one low-priority
Bespin CPU thread. The sample draws 512 edge rows with orbit weights
and 128 uniform rank pairs per row, then shuffles the queries. The
controls come from independently checked solutions cut eleven moves
from the end. The trial built only the necessary packed buckets and
checked all 270,298,915 stored codes in those buckets. Setup and
validation before the timed searches took 28.1 seconds. The benchmark
excludes full index construction, named solution recovery and any GPU
measurement. A gain on sampled roots is not an end-to-end speedup.

### Cost of repeating this for every template

Let W(k) count normal prefixes of length k and A(d) bound the fraction
of oriented positions admitted by the compressed test at d. A fixed
prefix permutes the oriented states. Across a uniform full-puzzle
input, the mean number of filter probes for the length-14 frontier
is therefore bounded above by

    W(12) + W(13) A(11) + W(14) A(10).

The estimate charges a potential child whenever its last required
test passed, even if a previous test would have suppressed it.
Charge each code at most 64 × 48 × 576 × 11,520 positions modulo
rotations. This even allows a full orbit for every rank alias at ties.
The formula prices the specified frontier only. It does not include
building prefixes, processing early solutions or enumerating suffixes.
The bound is 43,205,036,063,162 probes on average, compared with
4,532,738,665,807,872 unrestricted normal prefixes of length fourteen.
This is a ratio of counts, not elapsed times.

Even a perfect free rejection after 12 turns would require over
10²¹ first tests per second to run that schedule separately for all
98,611,144,325,792 templates in 720 hours. The filters are useful for
a smaller set of searches. A full proof needs shared work across
different templates or a different argument.

## Reproduction

Use a little-endian host and the working directory made by
[global_template.py](global-template.md). All large generated tables
stay outside version control. From `lower/h200` run

```sh
d=../../data/global/templates
python3 -B global_frontier.py "$d" > "$d/frontier.json"
c++ -std=c++17 -O3 -pthread -march=native global_frontier_returns.cpp -o "$d/frontier_returns"
(cd "$d" && ./frontier_returns 6 > returns6.tsv && ./frontier_returns 7 > returns7.tsv)
python3 -B global_frontier_lift.py --build "$d" --frontier "$d/frontier.json" > "$d/lift.json"
python3 -B global_frontier_lean.py "$d/GlobalFrontier5045.lean"
cmp "$d/GlobalFrontier5045.lean" ../../lean/Fto/Lower/GlobalFrontier5045.lean
c++ -std=c++17 -O3 -pthread -march=native global_frontier_route.cpp -o "$d/frontier_route"
python3 -B global_frontier_member.py "$d" --audit
python3 -B global_frontier_overlap.py
(cd ../../lean && lake build Fto.Lower.GlobalFrontierAll Fto.Lower.GlobalFrontierOverlap)
```

The compressed return bank in the repository is sufficient to regenerate
the Lean proof without building the large tables. The membership tool
uses the exact through-nine file and the uncompressed tenth shell.
Pass legal 60-byte states as one hex string per line on standard input.
It returns native solution moves, `-` for the empty solution, or `?`.

To repeat the overlap arithmetic, the repository includes the
[sorted profiles](results/global-frontier-profile.tsv) and centre
shell counts. To regenerate those two inputs independently, use
`words` and `names` from the fixed-setup `centre-coverage.zip` in
the templates directory. The SHA-256 of `words` is
`88b922118a54363d8ee44fd4d796b8c71a63cccfe7264ddad7292ff54b24d1b3`.
The large witness archive is separate from this commit.

```sh
c++ -std=c++17 -O3 -pthread -march=native global_frontier_overlap.cpp -o "$d/frontier_overlap"
(cd "$d" && ./frontier_overlap --shells > shells.tsv && ./frontier_overlap > profile.tsv)
diff -w results/global-frontier-centres.tsv "$d/shells.tsv"
cmp results/global-frontier-profile.tsv "$d/profile.tsv"
```
