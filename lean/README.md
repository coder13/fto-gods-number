# Machine-checked part of the FTO search

Use the version in [lean-toolchain](lean-toolchain). From this directory run
`LEAN_NUM_THREADS=2 lake build`. No mathlib or external table files are
needed to check the committed proofs. A first build checks 24 batches of
explicit solutions. Use `lake build Fto.Reduction Fto.Counting` for just the
short reduction and counting arguments.

## What the kernel checks

- [Model](Fto/Model.lean) uses 24 corner stickers, 12 distinct edge pieces
  and 24 centres in two colour orbits. A state is a function from the 60
  sites to labels. Legal states are those reached from solved by a word of
  16 possible moves. A goal can have any of 12 spatial frames. Inverses and
  third powers of the generated move permutations are checked on every site.
- [Orbit](Fto/Orbit.lean) proves that each of six transformations sends
  every move to one move and sends every goal to a goal. Two generate the
  12 rotations of positions alone. Four more change positions and colours
  together, including reflections. The preservation result needs no
  assumption about how many positions the transformations cover.
- [Replay](Fto/Replay.lean) checks actual words. [Exceptions](Fto/Exceptions.lean)
  combines the [2,928 representatives](Fto/Proofs) into a theorem for
  their entire closure under the six transformations. Each has a solution
  of length at most 26. The external enumeration that identifies this closure
  with the simultaneous depth-11 cases is separate.
- [Optimal](Fto/Optimal.lean) checks the minimum number of selected labels
  and their minimum total weight for a 55-row subset of the joint constraints.
  These rows are necessary if the computed masks are correct. Feasibility
  on every row of the full search also needs the external computation.
- [Counting](Fto/Counting.lean) proves the counting inequality used for the
  residual estimate, including the arithmetic for the specific inputs.
- [Reduction](Fto/Reduction.lean) proves that the decreasing-depth bit rule
  and a lifting property yield actual words. It combines short reductions,
  selected 10-move reductions and direct solutions.

## What remains

The [root theorem](Fto.lean) is **conditional**. Inspect the arguments
of `Fto.conditional32`. A concrete atlas, its lift, descent, coverage and
exception correspondence, and the two finish guarantees are required.
The 23-move premise is supported by a published computational result.
The selected 22-move premise is open. No declaration of a proof of
`Fto.upper 32` without hypotheses is included.

The model itself uses native tables as definitions. The geometric interpretation
of those bytes is an external check. The generated tables can be compared
against a fresh build using [the reproduction instructions](../upper/README.md).
The kernel checks the proof terms, with no `sorry`, `native_decide` or custom
axioms. `#print axioms` in the root module reports standard Lean dependencies.
