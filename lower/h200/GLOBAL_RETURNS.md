# Short solutions when the edges and centers are solved

**Every legal corner arrangement with solved edges and centers has a
solution in at most 20 turns.** The intermediate turns may disturb any
pieces. This statement concerns one family of 11,520 positions. It
gives a 23-turn solution whenever the edges and centers can be solved
in three turns, regardless of the resulting corners. A second table
[extends that guarantee to four turns](../../lean/Fto/Lower/GlobalFour.lean).

The [Lean certificate](../../lean/Fto/Lower/GlobalReturns20.lean)
contains the three theorems `anchor`, `radiusThree` and
`variableRadius`. The last one uses the [cost of an individual row](../../lean/Fto/Lower/GlobalReturns.lean)
instead of charging every row 20 turns. The ledger gives upper bounds.
There is no claim here that any of these solutions is shortest.

## Finding the paths

Think of two positions X and Y that agree on every edge and center.
Let A solve X, and let B solve Y. Apply A to Y. The edges and centers
are now solved in the same frame as X would have reached. To solve
what remains, undo A and apply B. Renaming the turns under a rotation
gives a solution in the standard frame. Each pair of paths of length
at most ten therefore supplies a solution of length at most twenty.
The common meeting arrangement can have scrambled centers.

[The search](global_returns.cpp) reuses the quotient layers in
`twist_packed.cpp`. It generates the final layer one edge bucket at a
time. The key change is matching equal edges and centers while letting
the corners differ. This handles every corner difference in one run.
When the edge has a nontrivial stabilizer, the join tries every allowed
alignment of the second endpoint. The group acts regularly on corner
rows, so the difference can be indexed using the inverse site
permutation of the first corner row. The code checks this permutation
for consistency on all 16 outgoing turns of every row.

Only the same and adjacent search depths are paired. The search keeps
one successful pair per nonidentity orbit and reconstructs paths
through the earlier layers. These choices are for finding witnesses.
No exclusion relies on the search being complete.

The [Bespin log](results/global-return-search.txt) records 239 seconds
on one CPU thread for the search including its table setup, excluding
input generation, recovery in Python and proof checking. At depth nine
we could already solve 11,290 rows within 18 moves. The final pass
supplied 166 more in 19 and 64 in 20. All 285 nonidentity representatives
plus the solved state expand under 48 symmetries to exactly 11,520
different corner rows.

## Saving the fourth turn

Suppose a position needs four setup turns to solve its edges and
centers. Stop after three. The remaining edge and center pattern is
one turn from a solved frame. All 16 choices in all 12 frames belong
to one family under the puzzle symmetries. The Lean proof checks all
192 changes of frame. It suffices to give a 20-turn solution for every
corner row in that one family.

For 11,456 rows, undo the setup turn and use a solution of length at
most 19. For the other 64, combine matching faces at the join and
also try reversing paths. That left 45 rows. The older solved-body
ledger brought it down to 27, which fall into nine orbits under the
three symmetries preserving this neighbor. Replacing prefixes of
archived solutions found [six 19-turn solutions and three 20-turn
solutions](results/global-return-nine.tsv). The [second certificate](../../lean/Fto/Lower/GlobalNeighbor20.lean)
checks the assembled solutions for all 11,520 rows from scratch.

This covers 790 family types with 433,900,800 positions modulo rotations.
The solved family was already complete, so 789 are new. Of these, 63
are within three turns and 726 are in the fourth layer.

## Checking the result

Run `bash lower/h200/verify_global_returns.sh` from the repository root.
It reconstructs the ledger from [285 solutions](results/global-return-seeds.tsv),
checks each row on both the native model and the 72 physical stickers,
and feeds the packed data to the Lean kernel. It compares the generated
source with the committed file and checks the [proof digests](results/global-return-proof.json).
It repeats the check for the one-turn neighbor and verifies the four-turn
theorem. Alternatively, from `lean/` run
`lake build Fto.Lower.GlobalReturns20 Fto.Lower.GlobalFour` to check
the formal results directly. Neither requires the search.

Adding `--search` regenerates the witnesses with a C++17 compiler.
Adding `--control` compares the compressed count with full masks
through five turns on a small synthetic union.
Use `--union DIRECTORY` with the directory from the full
[earlier census](GLOBAL_GAPS.md) to reproduce the counts below.

## Counting the surrounding positions

For each canonical body in a breadth-first traversal, retain a single
route from the root. At distance d use every row of the root with an
explicit solution of length at most 23 − d. A turn followed by a change
of frame permutes the corner rows bijectively. A route therefore carries
exactly as many distinct rows as its starting set.

For an untouched body with trivial stabilizer, the number alone suffices.
Each transported row gives one orbit and 48 positions modulo rotations.
The counter materializes the actual rows if the body overlaps any previous
forward or inverse result, has a nontrivial stabilizer, or comes within
128 rows of completion. It merges the images under the destination
stabilizer before counting. The first root takes priority if both roots
reach the same body. This avoids double counting and can leave usable
solutions uncredited.

The [combined ledger](results/global-return-report.json) credits the
one-turn neighbor through radius three, the solved body through seven,
and the earlier 21-turn anchor through six. This increases coverage
from 43,194,092,804 to 563,245,048,424 positions modulo rotations.
It leaves 56,800,010,473,821,315 family types incomplete, including
4,181,049 with partial coverage.

The [union program](global_return_union.cpp) and [reconciliation](global_return_count.py)
are native computations. Lean proves the solution rules and the
corner-only certificate. It does not certify this global census.

## Where the saving stops

There are six symmetry classes of two-turn edge and center patterns.
Giving each of them a complete 20-turn ledger would extend the same
argument to a fifth layer. Their three-turn neighborhoods include
9,971 outstanding family occurrences. Removing 633 repeats gives
9,338 distinct families. None is counted as newly complete.

The [first transfer](results/global-return-next.tsv) from the one-turn
ledger leaves 815 checks. The [prefix search](global_splice.cpp) using
four replacement turns and cuts through seven turns found solutions
of length at most 20 for 602 of them in 2.20 seconds on a single Bespin
CPU thread. Increasing the replacement length to five and adding the
earlier branch and supplemental ledgers took 31.86 seconds with the same
[per-family counts](results/global-return-pilot-summary.tsv). The
[replayed solutions](results/global-return-pilot.tsv) include longer
answers, which do not discharge a 20-turn obligation. The six remaining
counts at that checkpoint were 5, 7, 49, 50, 51 and 51. Even a perfect search of these targets
would improve local upper bounds only.

Reusing the pilot solutions, nine earlier answers and 285 return seeds
at depth four supplied [one more](results/global-return-extra.tsv),
leaving 212. All 212 already have 21-turn solutions. They cannot raise
the lower bound. [Grouping the remaining checks](global_return_shared.py)
shows that they map back to [19 one-turn parents or seven two-turn
parents](results/global-return-shared.json). A 19-turn solution of each
of the former or an 18-turn solution of each of the latter would suffice.
The shorter budgets may be impossible. The direct 20-turn checks remain
available even if both grouping strategies fail.

The [transfer comparison](results/global-return-transfer.tsv) tests
other roots as well. For each available stabilizer order below 48, it
selects the first archived parent with the most solutions of length at
most 19, skipping orders with no such solutions. Each row in the table
below is a separate experiment. The checks are the missing orbits
after transferring and simplifying the first turn but **before** the
more expensive prefix search. Counts of potential new families exclude
the 2,541 complete families and [deduplicate overlaps](results/global-return-transfer-summary.txt)
within a row. Do not sum the rows.

| Parent | Checks at 20 turns | Potential new families | Checks per family |
| --- | ---: | ---: | ---: |
| One turn from solved | 815 | 9,338 | 0.087 |
| Earlier 21-turn anchor | 10,336 | 3,123 | 3.31 |
| Selected order 1 | 129,641 | 32,700 | 3.96 |
| Selected order 4 | 44,280 | 9,408 | 4.71 |
| Selected order 8 | 9,913 | 4,707 | 2.11 |
| Selected order 12 | 10,016 | 3,144 | 3.19 |
| Selected order 16 | 3,796 | 2,353 | 1.61 |
| Selected order 24 | 3,497 | 1,564 | 2.24 |

The favorable behavior near solved depends on the abundance of short
solutions. High symmetry alone did not reproduce it. The comparison
took about seven CPU seconds to enumerate potential gains and closed
zero additional families. The fifth-layer pilots also closed zero.
The four-turn result is a useful local reduction, with no defensible
extrapolation to an exhaustive A40 runtime.
