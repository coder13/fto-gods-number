# Physical center-fixed fiber

`CenterFixedFiber.exact_fiber` constructs a bijection between
`Fin 239500800 × Fin 11520` and legal physical states whose 24 center
stickers equal the solved state in the fixed native frame. The count is
2,759,049,216,000. No rotation quotient is taken. The edge coordinate
uses the existing edge ladder; the corner coordinate is the physical
corner rank. The proof changes the two palettes while retaining corners
and edges, then uses the corner ladder while retaining the base. These
are reachability constructions with no short-length claim.

`coverage_iff n` reduces the fixed-center n-turn obligation to every
entry of a noncomputably chosen bijective catalogue. `routed` permits an
a-turn prefix and b-turn finish with a+b as the budget. For 23 turns one
must still supply the universal costed route on that catalogue. The
prefix may change the centers and the finish may use any legal moves and
any of the twelve goal frames. The theorem gives no new distance bound
by itself. It does not cover states with centers in a different frame
unless a separately justified symmetry transports them.

`GatewayInventory` constructs a logical duplicate-free inventory with
membership exactly `legal` and closure under every word, using
`LegalCoordinates.representative_coordinates`. It instantiates the
physical gateway inequality on that inventory. This is a noncomputable
proof device, not an instruction to enumerate the inventory. The full
native route table codec, endpoint and row/column checks remain separate
obligations.

Both files were kernel checked serially with standard axioms only.
