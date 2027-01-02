# Parameterized physical certificates

`ParametricFamily.Certificate α P n` supplies a physical decoder, a move
algorithm on parameters, coverage of every legal state satisfying P, a length
bound and a goal replay. `sound` transfers these checks to `within`.
`routed` charges an explicit prefix and a suffix; the suffix may change
centers. `union` allows overlapping predicates for soundness without assigning
duplicate counting credit.

The concrete `loopCertificate` uses lists of at most two existing corner
loops. Its decoder plays the loops from solved and its plan reverses them.
`family_fixed`, `family_legal`, `family_bound` prove the physical predicate,
legality and 18-turn bound. `single_distinct` proves the 16 one-loop states
are distinct. The 273 possible parameter lists are not claimed distinct.
The algorithm takes loop indices as input. Recovering them from an arbitrary
state is not supplied as an efficient algorithm. No coverage is claimed for
states outside this image, or for rotations of this image.

`CenterFixedFiber.coverage_iff` identifies the full fixed-center obligation
as 239,500,800 × 11,520 physical positions. For a global fixed-center
certificate, every remaining catalogue entry needs a bounded replay or a
proved transfer. The catalogue is noncomputable. In particular, its existence
does not establish a 23-turn solution. The concrete family above covers at
least 16 states of this fiber. Its exact distinct cardinality and overlap with
other certificates are uncounted. Worst uncovered count is at most the fiber
size minus 16 using only this certificate.

`GatewayPacked` checks packed route endpoints against physical equality keys
and proves canonical-label equality equivalent to key equality.
`GatewayPackedControl` checks four real native route records.
`GatewayPackedTable.from_table` reduces the full physical weighted transport
claim to explicit finite-table hypotheses. These include coverage of all legal
keys by codes, canonical labels, every endpoint, both weighted sums, selected
destinations and a solution for each selected legal state. The four controls
do not prove the full table or its uniform sums. Nonfree stabilizers are not
priced as free orbits. The logical legal inventory is duplicate-free.

The control generator is `gateway/pack_controls.py NATIVE_DIRECTORY`; its
input is the route tables and model described in `gateway-transport.md`.
All Lean files here were checked serially with Lean 4.37.1 and report only
standard axioms. No full physical 23-turn bound follows.

## Reuse across bases

`transferPlan w v = back w ++ v` is the explicit algorithm for a
descendant produced by w from a base with solution v. `transfer_replay`
and `transfer_price` prove the complete physical replay and exact unpruned
cost. `descendants` lifts any certified base predicate with cost n through
any words of length at most k, at cost k+n. It does not assume that
different base/word pairs give different states.

`loop_descendants` specializes this to a fixed-center base with an n-turn
solution and up to two of the existing nine-turn corner loops. Every
result is legal, still center-fixed and within 18+n. In particular n≤5
suffices for 23. For one loop n≤14 suffices by the same transfer at cost 9+n.
This is conditional coverage, and no bound on the number of such bases is
asserted. The complement consists of legal states with no demonstrated
representation in the chosen family, including any for which the base
certificate is absent. No global coverage fraction is inferred.

`CenterFamilyBank` connects a costed mask and physical goal replay to the
complete fixed-center catalogue. `merge` selects the first available word,
and `merge_hole` proves the exact complement is the intersection of holes.
`residual_iff` and `close_by_edge` reduce the universal fixed-center
claim to precisely the unmasked indices. These theorems are kernel checked.
They do not supply a native-to-catalogue coordinate map or a populated mask.
In particular the actual number of holes and the worst-edge count remain
unknown for this catalogue until that linkage is provided. The list
`holesAt` is a specification, not an efficient full-fiber computation.
