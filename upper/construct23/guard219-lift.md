# Two-turn guard lift

`Guard219Lift.upper_of_guard` proves the costed implication in the actual
physical move model. Every legal state must either reach the guard in
at most two moves, or be a symmetry image of a legal state in one of
the listed named-center fibers. Every guarded state must be solvable
within 21, and every state in each representative fiber within 23.
The symmetry preserves the physical goal and charges no extra moves.
The exceptional branch receives no additional two-turn allowance.

`fiber_from_catalogue` connects a representative's full-fiber bound
to the physical catalogue from `CenterFiberGeneral.exact_fiber`.
The catalogue is noncomputable. A native certificate needs a checked
codec/coverage bridge to establish its premise.

The external guard219 census identifies 576 named pairs in eight
paired-symmetry orbits of sizes 12, 12, 36, 36, 96, 96, 144, 144.
Its Burnside count of 2,759,052,234,144 full-state orbits is native
accounting under the stated legal-product model. Neither the native
access census nor all eight representative fiber bounds nor the
universal guarded 21-turn bound is proved by this implication.
No global 23-turn bound is claimed.

Center equality is preserved under every move, as proved by
`centers_run`. Thus any center-invariant guard's witnessed ≤2 entry
transfers unchanged to every legal state in the same named fiber.
`access_from_representatives` reduces accessibility to a covering
list of legal center representatives, with an explicit classification
and checked entries or exceptional membership. This avoids checking
the same entry separately for each edge/corner state. The native
eight-orbit classification still requires its physical symmetry
linkage to instantiate `upper_of_guard`.
