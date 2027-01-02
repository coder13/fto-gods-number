# Parameterized transfer and sparse translated balls

## Transfer

`EquivariantTransfer.transfer` proves a costed transfer of a head/tail
route through any map commuting with the allowed tail moves. It requires
a new goal frame, an actual new head reaching the mapped old head, and
the length of the new head plus the unchanged tail to fit the budget.
It does not assume the map preserves every legal state.

`compatible_iff` gives an exact test for a site-keyed label map at a
pair of anchors. For sites in the same key, equal old labels must have
equal new labels. The site key must also be invariant under each
allowed move. This permits symbolic proofs for a parameter family when
the compatibility and head-alignment conditions can be proved uniformly.
The price and target inclusion must still be checked.

`no_checkerboard_relabel` is a concrete obstruction to a blanket
site-keyed relabeling claim. Even solved and its legal one-turn neighbor
cannot be related this way for an H-invariant site key. Sites 36 and 37
start with the same colour and diverge. This does not rule out richer
commuting maps or separate head certificates.

## Sparse translated balls

`TranslatedBalls.Action.sparse` captures the Wave184 pattern. Its
abstract action supplies composition, inverse cancellation, and actual
word realizations. The base head plus radius must fit 23. A finite hole
list may overapproximate the complement, provided every other element
has a word within the base radius. Each hole needs an alternative head
and a relative word from its offset, priced with that head.

The theorem requires upper certificates for the selected words. It
does not require shortest-path lower bounds. To claim the exact
physical block, separately prove that the desired states lie in the
action image. For distinct block totals, use the separate disjointness
argument. Wave184's native full-site normalization and its residual
membership tests remain native evidence until linked to these premises.

Both files passed local Lean kernel checks with standard axioms.
