# A symmetry test using both centre rows

Can we use the [rare centre rows](global-checker-same.md) to select
hard positions? We fixed both rows relative to the corners and varied
every edge and corner arrangement. This gives a sample in which one
can count the successes of a restricted search exactly. We found
**1,387 candidates** with at least four symmetries outside the three
checks below. Of those, 82 have six symmetries. A different search
could solve any of these in 23 turns or fewer.

Each position is counted modulo the twelve solved frames. A symmetry
class groups these positions further under the puzzle symmetries. A
named family fixes the edges and centre colours and varies the corners.
Our choice takes at most one position per oriented family. This is why
even a billion successes here do not close a billion families.

## The three checks

| Source | Additional symmetry classes | Additional positions |
|---|---:|---:|
| All four orders with up to eight middle turns | 21,186,033 | 1,016,909,241 |
| [11,884 complete families](results/global-frontier-snapshot.json), after overlap | 221 | 1,667 |
| [Independent solutions](results/global-checker-double-solutions.tsv) outside both | 75 | 824 |
| **Union** | **21,186,329** | **1,016,911,732** |
| Outside this union | 4,768,920,919 | 228,903,856,268 |
| Entire sample | 4,790,107,248 | 229,920,768,000 |

The first two sources share 11 classes, or 109 positions. The last
source consists of verified answers returned by a separate search on
the shortlist. Other partial archives may contain additional answers.
The union covers about 0.4423% of the sample. It overlaps earlier
global coverage estimates and earns no new complete-family credit.

| Stabilizer order | Sample classes | Full families | Four orders | Shared | Separate answers | Outside all three |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 4,789,926,624 | 8 | 21,185,236 | 0 | 0 | 4,768,741,380 |
| 2 | 176,078 | 2 | 666 | 0 | 0 | 175,410 |
| 3 | 2,856 | 14 | 105 | 5 | 0 | 2,742 |
| 4 | 1,376 | 0 | 15 | 0 | 56 | 1,305 |
| 6 | 106 | 0 | 5 | 0 | 19 | 82 |
| 8 or more | 208 | 208 | 6 | 6 | 0 | 0 |

The [101 scrambles](results/global-checker-double6-handoff.tsv)
were prepared before the separate answers arrived. The 6 in the file
name is the stabilizer order. The scrambles are long constructions
from solved. The independent answers have lengths 21 (9), 22 (19) and
23 (47). These are lengths of solutions found, with no optimality claim.

## Defining the sample

Use face classes A = {0, 1, 2, 5} and B = {3, 4, 6, 7}. Write G for
the 11,520 corner actions. The [checkerboard factorization](global-checker-cells.md)
gives actions V of G on B centres and T of G on A centres. A turn
on A moves the corners and the B centres together. Its other factor
rotates a triple of edges and the corresponding A centres. There are
81 choices for these four ternary rotations. B has the reverse roles.

G has a unique nonidentity central element z. It is an involution.
Using right actions and solved colours S, prescribe both rows at
visible corner action y by

    X(y) = S_A T(z y)        Y(y) = S_B V(z y).

Undoing V(y) gives the rare B row 321230103012 in our site order.
Each row on its own distinguishes all 11,520 choices of y. There
are 239,500,800 even edge permutations, so the sample has
239,500,800 × 11,520 / 12 positions. This is one part in
136,604,160,000 of regular FTO.

The program checks invariance for each corner row under all 576
combined site and colour actions. For each action, multiply the
number of fixed corner rows by the number of fixed even edge
permutations. The average is 4,790,107,248 classes. An independent
calculation starts from edge stabilizers and uses subgroup inversion
on the corners. It gives the same population by stabilizer order.
Each class of order h represents 48/h positions.

## Searching all four orders together

A scramble starts in class A, has a middle m of d turns, and finishes
in class R, either A or B. Reversing and inverting it gives a solution.
The symmetry that swaps A and B supplies the other two orders.
We absorb matching turns into the ends, including the commuting turn
of a double opposite-face block. A nonempty middle starts with a
single B turn and ends with a single turn outside R. The empty middle
is also included.

Write c, t and r for the three corner actions, k = c t and y = k r.
The first four ternary rotations only affect the edges here because
they act on the solved A colours. Call the final rotations b.

* **AB.** Undo T(r) on the A row. This leaves X(k) = S_A m_A, which
  determines k or rules out the middle. For each b look up
  S_B V(c) m_B b in the Y table to determine y.
* **AA.** Put p = V(t)⁻¹ m_B. Cancelling V(r) requires
  S_B V(k) p = Y(k). The [sparse probe](global_checker_same_probes.cpp)
  rules out most middles before we try the 11,520 values of k.
  At depth eight only 25,752 of 209,101,824 pass this first test.
  For each b the A row now forces X(y) = S_A m_A b.

We recover c = k t⁻¹ and r = k⁻¹ y. We charge the true checkerboard
distances for both ends using breadth-first tables of 933,120 entries
each and keep totals through 23. For every successful combination we
replay the 48 nonedge sites and test all 81 first rotations on edges.
We also expand complete 60-site products for controls at each depth.

There are 226,631,865 AA and 226,631,857 AB normal middles through
eight turns. The program takes one of twelve rotated copies where
possible. Across all four orders there are 1,231,852,482 successful
constructions counting multiplicities. A sorted index retains the
canonical corner and edge pair plus two bits for the end types.

| End types actually found | Classes | Positions |
|---|---:|---:|
| AA or BB only | 203,287 | 9,756,840 |
| AB or BA only | 20,979,913 | 1,007,017,297 |
| Both types | 2,833 | 135,104 |

The [shortlist builder](global_checker_double_targets.cpp) enumerates
edge cycles satisfying e(p(i)) = c⁻¹(e(i)) for nonidentity symmetries
fixing the chosen corner row. Here p and c denote site and colour
permutations. This produces every class with nontrivial stabilizer.
We check all their counts against subgroup inversion. The
[1,462 exported rows](results/global-checker-double-candidates.tsv)
have order at least four and occur in neither of the first two sources.

## Verification and reproduction

From `lower/h200` run

```sh
python3 -B global_checker_double_test.py --reports-only
python3 -B global_checker_double_test.py --full --direct
python3 -B global_checker_double_lean.py --remaining remaining.tsv
```

The second command builds both native programs and regenerates all
reports and index digests. It also repeats each search without the
twelve-way rotation reduction. Both variants share the projection
and key logic. They returned identical reports, including the sorted
key checksum. The depth-eight native runs took 19.29 and 204.11 seconds
respectively on one low-priority Bespin CPU thread, excluding compilation,
model preparation and the separate target audit. The 169,488,264-byte
index is regenerated on demand. SHA-256 is
`da8d85bef6710a0f27dfff61902d1eb60e18599175dc4ddfec8b17ef3f280d25`.

Candidate IDs are `double` followed by the zero-based candidate row.
The scramble and answer files each contain ID, 60-byte state in hex,
and native moves 0 through f separated from the state by a tab.
Scrambles run from solved to the state. Answers run from the state
to a solved frame. The remaining file lists ID, order and state.

From `lean` run

```sh
lake build Fto.Lower.GlobalCheckerDouble Fto.Lower.GlobalCheckerDoubleExamples
```

[Lean](../../lean/Fto/Lower/GlobalCheckerDouble.lean) checks the
cancellation identities and arithmetic given the census. The
[packed proof](../../lean/Fto/Lower/GlobalCheckerDoubleExamples.lean)
checks reachability and distinctness of the 101 supplied states and
the length bounds for the 75 supplied answers. It uses checkpoints
every 64 turns. The Python test regenerates the proof source exactly
and replays the paths in both the native and 72-sticker models.
The symmetry reduction, indexing, coverage enumeration and binding
between lists remain external to Lean. No lower bound follows from
a miss in this experiment.
