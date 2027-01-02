# Can two hexagons prune a 23-turn FTO search?

**Retire this filter for the current search.** Checking all twelve pairs
removed zero of the 224,629 scored branches that survived both strict
four-hexagon checks. The smaller table also cannot reject a branch with
at least 12 moves left by partitioning costs between the two face classes.
This result changes neither bound on God's number.

## What can be ruled out

A hexagon here consists of a named centre triple and its three edges in
cyclic order. A pair picks two of the four hexagons on one checkerboard.
There are six choices per side. Solved goals allow the twelve rotations.
The existing medium-tier **AE** distance uses all four on one side, with
edge chirality. Every path to that goal also reaches each corresponding
pair goal. Thus both AE checks together dominate all twelve scalar
distances, for every input. This applies to the strict chiral table.
The relaxed trapezoid goal used for the upper bound is different.

Could incompatible move counts prove more? For each of the
**1,366,041,600** projected inputs, we counted feasible starting axes for
paths of a specified length and split between checkerboards. Consecutive
turns had to use different axes. This suffices for native normal order.
A is the marked side, B its complement.

| A turns | B turns | No starting axis | One | Two | Three | All four |
|---:|---:|---:|---:|---:|---:|---:|
| 5 | 5 | 36,792,996 | 54,520,968 | 103,992,168 | 206,108,496 | 964,626,972 |
| 5 | 6 | 0 | 0 | 12 | 1,800 | 1,366,039,788 |
| 6 | 5 | 4,481,804 | 2,487,288 | 7,372,248 | 25,947,712 | 1,325,752,548 |
| **6** | **6** | **0** | **0** | **0** | **0** | **1,366,041,600** |

The last row is unchanged if the checkerboards swap. Every pair admits
the same counts and any first axis, including a choice avoiding the
preceding axis. Each pair can use a **different word**. Intersecting
these counts and possible first axes cannot reject anything at a budget
of at least 12. For nonnegative prices aᵢ and bᵢ per A and B turn, each
pair's minimum price is at most 6aᵢ + 6bᵢ. When the prices across pairs
sum to at most one per class, the combined bound is at most 12. This
leaves open constraints on particular turns, shared words, frames,
other projections or assigned names and corners.

`balance.cpp` starts at the projected solved frames. At depth d it
stores one four-bit mask of first axes for each A count through seven.
A turn contributes its axis if the successor has a compatible route at
depth d−1. The lookup transports the forbidden axis along with the edge
representative. Equal-edge centre rows are retained, with the edge orbit
size as weight. All 61 histograms matched under 48 symmetries and under
12 rotations alone. Direct enumeration on the original site numbers
matched through four turns. The two full counts took 7.42 and 27.41
seconds respectively on one local CPU thread.

## Same branches, same budgets

Each entry after the branch count is the number passing the indicated
test. The first seven rows use all sixteen children of each distinct
parent body at that distance from the end of 4,283 verified solution
words. The budgets are suffix lengths. The actual distances can be
smaller. The last row uses eight seeded normal ten-turn prefixes for
each of the same 375 starting bodies and every allowed eleventh move.

| Turns left | Branches | All pairs | AE on A | AE on A plus B pairs | Both AE |
|---:|---:|---:|---:|---:|---:|
| 7 | 40,752 | 12,232 | 23,412 | 11,976 | 11,733 |
| 8 | 40,672 | 20,504 | 24,266 | 16,261 | 13,143 |
| 9 | 40,672 | 40,338 | 26,407 | 26,292 | 16,862 |
| 10 | 40,640 | 40,640 | 31,309 | 31,309 | 24,576 |
| 11 | 40,752 | 40,752 | 39,355 | 39,355 | 38,281 |
| 12 | 40,592 | 40,592 | 40,592 | 40,592 | 40,592 |
| 13 | 40,576 | 40,576 | 40,576 | 40,576 | 40,576 |
| 12, normal prefixes | 38,834 | 38,834 | 38,834 | 38,834 | 38,834 |

The second comparison uses all 155 saved hits of the exact unnamed
template test. These inputs retain all edges and both centre partitions.
For each hit we restored the original colour names and replayed every
edge-compatible normal word through the indicated budget, 3,503,900
routes in total. The triple test requires each named triple separately
to be achievable with the full edge row. Different triples can use
different words.

| Turns left | Hits | All pairs | Triples | Triples + pairs | Triples + both AE | One word solves the named body |
|---:|---:|---:|---:|---:|---:|---:|
| 7 | 2 | 0 | 1 | 0 | 0 | 0 |
| 8 | 17 | 3 | 6 | 3 | 2 | 2 |
| 9 | 136 | 133 | 104 | 103 | 30 | 21 |
| **Total** | **155** | **136** | **111** | **106** | **32** | **23** |

The pair check removes five of the 111 named survivors. Both AE checks
remove 79, including those five. The last column leaves corners open.
These are selected, related branches, so these rates describe this
sample only. No statistical confidence interval is needed for the
pointwise dominance or the exhaustive count.

## Cost and memory

Single CPU thread, one warm-up and seven timed passes. Times include
the child move and table lookup from prepared parent coordinates.
Both kernels evaluate all 16 moves, including unused siblings. We checked
dominance on all 335,136 children, scored 323,645 and retained all 17,818
distinct known continuations by parent, budget and move.

| Check | Median ns per child | Range in ns |
|---|---:|---:|
| One pair | 19.0 | 15.8–26.2 |
| Six pairs on one side | 86.4 | 77.0–91.1 |
| All twelve pairs | 154.1 | 148.6–159.8 |
| One AE side | 17.7 | 16.2–18.4 |
| Both AE sides | 29.0 | 28.6–29.8 |

One pair table serves both sides. Distances and transition arrays take
28.34 + 9.59 MiB. The pair probe built its table in 3.28 seconds and
peaked at 64.3 MiB. AE shares one 984.12 MiB distance table across
sides. Loading existing tables took 1.37 seconds and the solver process
peaked at 1,114.3 MiB including supporting tables. The AE kernel uses
the solver's batched prefetch and parent-relative mod-3 decoding. These
are implementation timings. Neither the full search speed nor GPU
throughput was measured. With both AE checks resident, skip the pair
lookup entirely. A memory-constrained solver could use the smaller
table alone through nine remaining turns.

## What Lean checks

`upper/blocks24/PairPruning.lean` proves the recurrence on physical
moves, normality of the witnesses, the conditional cost ceiling for
integer prices with a common scale, and the goal inclusion argument.
The native enumeration, symmetry indexing and benchmark remain external.

A separate theorem, `prefix_template_exact`, needs **no native count**.
For the repository's `GlobalPalette.Shares` relation, a fixed prefix passes
the exact unnamed test if and only if some legal member can complete it
within budget. Reverse the suffix from the corresponding solved frame,
then undo the prefix. This supplies a compatible colouring and corner
row. The frame witnesses concatenate short scrambles and solutions
already recorded in `upper/enrichment24/results/positions.tsv`.
Consequently no sound test can discard another **whole** such group
after an exact hit. Pruning can still help a specified set of names,
corners or allowed continuations. A coarse filter may also have false
positives that an exact test removes.

## Reproduction

From the repository root or the extracted kit, run the count with
Python 3.11+ and a C++17 compiler. The Lean command uses Lean 4.37.1.

```sh
python3 -B upper/blocks24/pruning.py --counts-only
(cd lean && lake build Fto.Lower.GlobalTemplate && lake env lean ../upper/blocks24/PairPruning.lean)
```

The accompanying kit contains the saved scores. Check it without solver
tables using the following commands.

```sh
shasum -a 256 -c SHA256SUMS
python3 -B upper/blocks24/pruning.py --scores-only
```

A full rerun also requires Rust, Cargo and the existing medium
`ae-sym288-chiral.prun` and `cb-sym24.prun` files. The driver reuses
the pinned dependency and lockfile from the enrichment pilot.

```sh
python3 -B upper/blocks24/pruning.py --tables data/upper/local-tables
```

The runner compares the deterministic results and SHA-256 digests in
`upper/blocks24/pruning.json`. Timings may vary. In
`data/blocks24/prune/cases.tsv` each row lists the cohort, remaining
budget, parent body in native hex, scored-move mask and known-move mask.
Each corresponding record in `pair.out` and `ae.out` is 32 bytes, two
one-byte distances A then B for each native move 0 through 15. The pair
values are the maxima over the six pairs per side. In `controls`, one
line per saved template hit records the word count, the eight-bit
named-triple mask and the shortest named body hit, with 99 for none.
