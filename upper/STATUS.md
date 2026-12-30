# What a proof of 32 still needs

Regular FTO uses interchangeable centres of each colour and free rotations.
A turn of one outer face in either direction costs one move. The public
[hard positions](https://www.speedsolving.com/threads/some-hard-positions-for-face-turning-octahedron-puzzle.95216/)
and [Chaudhary's upper bound](https://gist.github.com/ArhanChaudhary/726b0670d9fcb5a1eafb2578d8dd42b0)
give a reported interval of **23 through 33**. Lengths in a restricted
search cannot by themselves improve the lower bound.

The objective here is to establish 32 as an upper bound. Even a successful
proof would leave the exact diameter open. The latest measurements are at
the [end of the report](README.md) and in the [progress ledger](../spec.md).

The [31-turn results](THIRTY_ONE.md) cover specific families. They do
not lower the global bound. The 32-turn search can use the [fully replayed
depth-16 word catalogue](results/stage16.log) for its deep cases.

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

## Evidence and remaining assumptions

| Part | Evidence | What remains |
| --- | --- | --- |
| Shallow descent | [CUDA descent](results/descent.log), [native CPU descent](results/native-rank.log), [action check](results/check-actions.log), [packed theorem](../lean/Fto/ClippedRanks.lean) | Supply all physical row scans in Lean |
| 23-turn target coverage | Published computation and [partial independent proof](../lean/Fto/MixedVerified.lean) | Close all remaining keys and shifts for an independent proof |
| Ordinary rank ten | [Scatter theorem](../lean/Fto/DeepUniform.lean), [corner audit](results/audit-products.log), checked batches | Finish the census. Formal verification also needs the routes, masks, lookup tables and transfer checks |
| Deferred pairs | [Kernel-checked join](../lean/Fto/Classifier32.lean) | Ensure the actual rank table and census use the same exceptional slots |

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
