# Regular FTO can be solved in at most 32 face turns

This is a computer-assisted result for interchangeable centres of each
colour and free rotations. Each outer face turn costs one move in either
direction. No claim of optimality for 32 follows.

The argument uses the 23-turn finish from [Arhan Chaudhary’s 33-turn
proof](https://gist.github.com/ArhanChaudhary/726b0670d9fcb5a1eafb2578d8dd42b0).
The [rank-ten census](results/run32/summary.txt) is complete. Lean checks
the case split, the exceptional join and every individual solution in
the final catalogue. [Run32.upper32](../lean/Fto/Run32.lean) exposes
the four inputs still supplied outside the kernel. The [29-turn
catalogue proof and phase comparisons](STRETCH29.md) extend the earlier
[31-turn tests](THIRTY_ONE.md) on selected families. A global bound below
32 remains open in this project. The [latest 29–31 investigation](REPAIR.md)
includes the two-sided exceptional case, a census of possible destinations
and a complete 22-turn finish test on one of the 27 solver shapes.
The [two-sided corner counts](CORNER_TAIL.md) refine the estimates for
29–31 and include a kernel proof for every completion of a selected base.
The [label 8 search](LABEL_EIGHT.md) now covers all 81 edge variants
of one projected target family in 22 moves. Its companion counts use
both face classes and choose between available finishes.
The [mixed 31-turn search and H200 plan](MIXED31.md) tests all 960
corners on each of 27,734 selected bases. A separate search across all
eleven label 7 shapes raises the conditional minimum share within 31
to 99.98521787%. The [long finish counts and H200 tests](LONG31.md)
raise this conditional share to **99.98631433%**. The first full
long cell checked 143,890,103 rows. In that cell, two extra moves
give the same contribution to the current count as seven.
The worst-case claim remains 32.

## Proof by cases

Choose either of the two alternating classes of faces. Track its centre
colours and the edges modulo the four cyclic relabellings. The other centre
colours, corner state and 81 edge lifts still have to be accounted for.
A slot is a representative in this projection. A key indexes a family of
finishes after a route to a trapezoid. The two counts measure different
parts of the proof.

1. **Some side has rank at most nine.** A decreasing move on every
   nonterminal slot reaches a target in at most nine turns. A 23-turn
   solution from every needed target then suffices. The reported 33 proof
   supplies that second statement externally. The
   [domain inclusion proof](../lean/Fto/Trapezoid.lean) checks that the
   actual target representatives meet its entrance condition. The large
   radius-one BFS and
   final exceptional solutions have not been reproduced here. The
   [nonzero-ring reduction](../lean/Fto/SkipZero.lean) and
   [finish theorem](../lean/Fto/ExtendedFinish.lean) give a route to
   replacing that input with kernel-checked certificates.
2. **Both sides are deep and at least one has an ordinary rank-ten slot.**
   For that slot, find ten-turn routes to targets. Each starting position
   needs just one route with a 22-turn finish. Different starts may use
   different routes. [Uniform coverage](UNIFORM.md) first looks for
   possible failures on all routes at once. [Refinement](UNIFORM_REFINE.md)
   restores exact orientations and edge lifts, then tests residual positions
   individually. A slot that fails this sufficient test is unresolved.
   The opposite side or an independent solution can still cover it.
3. **Both sides belong to the deferred list.** The
   [finite join](../lean/Fto/JoinProofRare.lean) handles pairs from three
   rank-eleven and fifteen rank-ten representatives. Membership on just
   one side never permits omitting the other side's test.

## Final accounting

Each row counts disjoint rank-ten slots. A slot includes every completion of
its tracked centres and edges. The first pass uses a restricted family of
terminal shapes, and the second admits every shape.

| How the slot was discharged | Slots |
| --- | ---: |
| Restricted family, empty intersection | 24,592,273 |
| Restricted family, exact lift checks | 474,984 |
| All shapes, empty intersection | 13,958 |
| All shapes, exact lift checks | 3,851 |
| Remaining lifts solved individually | 85 |
| Deferred to the two-sided join | 15 |
| **Total** | **25,085,166** |

[The reconciliation](results/run32/reconcile-final.log) ties each group
to the raw file digests. All 112,691 residual occurrences are represented
by 110,361 distinct physical starts. The [Lean pages](../lean/Fto/CensusPages)
and [independent replay](reconcile32.py) check the words and solved frames.
[All 1,396 rows](results/run32/deep765.log) match with precisely 15 deferred
slots and no other omission. The [overlap calculation](results/run32/checkpoint765.log)
leaves zero of 1,155,720,372,584,474,880 starts with both ranks at least ten.

## What still depends on external evidence

| Hypothesis of Run32.upper32 | Evidence |
| --- | --- |
| Downhill | [CUDA table](results/run32/descent.log), [native scan](results/run32/native.log), [action comparison](results/run32/actions.log) |
| PhaseTwo | Chaudhary’s radius-one search and exceptional words. Lean [checks domain inclusion](../lean/Fto/Trapezoid.lean) |
| CompleteKeys | [Depth-16 anchor replay and 22-turn coverage](results/run32/orbit.run) |
| Partition | [Entrance words](results/run32/route-replay.log), [lift checks](results/run32/lift.log), [group rechecks](results/run32/checkpoint765.recheck), [row audit](results/run32/deep765.log) and the link from the native coordinates to the formal model |

The [finite join](../lean/Fto/JoinProofRare.lean) covers the 15 listed
slots together with the three rank-eleven slots when both sides land on
this list. [The kernel audit](results/run32/finallean.run) checks a theorem
with the above hypotheses. It does not execute the large searches.

The external computation fixes the nine-turn return database at prefix
depth sixteen for the rank-ten batches. Changing it changes the failure
sets and requires new plans. A separate deeper search measures a possible
improvement. Its retained-witness audit checks the partial entries and
carries forward complete entries from the original computation.

Counts of difficult starts use [two-sided overlap accounting](UNIFORM_MASS.md).
They include previous direct work. The denominator is the set with both
sides at rank ten or higher. A percentage of this set gives neither a
probability of success nor a fraction of the Lean proof completed.

See [reproduction instructions](REPRODUCE.md) and the
[literature review](LITERATURE.md).
