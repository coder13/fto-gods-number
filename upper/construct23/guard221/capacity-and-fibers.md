# Physical capacity and slice-fiber reductions

`TraceCapacity.lean` links the trace-normal move rule to the actual
physical model. Every solution of length d gives an outward normal word
of length ≤ d from one of the 12 physical goal frames. Thus a list of
distinct legal states in a slice has length at most the number of
filtered outward words, counting collisions with multiplicity.
`traceWords_iff` specifies exactly the accepted words, and
`not_uniform` turns a strict cardinality shortfall into a failure of
uniform coverage. `no_twenty` specializes this to the reported 224
maximum and required inventory.

The 224 computation reports a maximum ≤20 word count of
758,663,001,030,963,674 against 1,019,744,590,233,600,000 legal states
per selected slice. The resulting minimum shortfall is
261,081,589,202,636,326. The arithmetic is kernel-checked. The native
DP's agreement with the physical filtered-word count and the legal
inventory cardinality remain external premises of this specialization.
The test gives no 21-turn solutions or global 23-turn bound.

`GuardSliceFiber.lean` gives an exact constructive obligation for a
realizable named slice p. Given a legal representative t matching p,
`one_side_iff` says that all legal states in p have solutions ≤ n
exactly when all physical edge/corner indices in each of 369,600
opposite-palette fibers have solutions ≤ n. The representative choice
does not supply paths. The proof uses the physical bijection from
`CenterFiberGeneral` and the equality of side palette ranks. The
guard side Boolean is the negation of the palette codec Boolean; the
proof checks the actual site lists.

For the 223 plan, a sufficient concrete certificate consists of the
24 named slices, their legal representatives, and a replayable
≤21-turn solution for each indexed state in every compatible fiber.
The `upper_of_fibers` theorem combines the physical fiber obligation
with the separate radius-two access theorem. A shared parametric
solver can discharge many entries if its full-state replay and cost
are proved. The 24 slices have 8,870,400 named pairs before overlap
accounting. These reductions alone do not produce the required paths.

Both files were checked serially with Lean 4.37.1. Their printed axioms
are limited to the standard classical axioms. No GPU or paid work was
used.

## All named slices

`AllSlicesCapacity.lean` constructs, for any realizable named side slice,
a distinct legal inventory of exactly 1,019,744,590,233,600,000 physical
states. The construction uses the existing center-fiber bijection and
does not evaluate the enormous list. `canonical_iff` identifies any
realizable slice with one of the 369,600 palette ranks on its side.

`all_named_obstruction` proves that no realizable named slice is
uniformly solvable within 20 if the filtered physical trace count is at
most 799,523,861,760,354,969 for every canonical palette on both sides.
The native 224 all-depth runs report that maximum for each side,
covering 369,600 assignments per side (30,800 uncolored partitions
times 24 color assignments). The implied shortfall per slice is at
least 220,220,728,473,245,031. The native DP bound is still an explicit
hypothesis of the Lean theorem. The DP implementation, input mapping,
and its numeric output have not been proved equivalent to the Lean
filtered-word count. The finite cardinality and transport arguments
are kernel-checked.

The stronger `named_missed` theorem gives a distinct physical inventory
with at least 220,220,728,473,245,031 entries outside radius 20 whenever
the reported per-slice count bound holds. This is a lower bound on
uncovered states, not an explicit list of hard scrambles or a proof that
any of them has distance 21.
