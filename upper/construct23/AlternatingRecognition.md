# Charged A–B–A recognition

`AlternatingRecognition.route_iff` is an exact equivalence between a
physical A–B–A route of length at most `k` and three independently
priced labelled keys with a full-state join. The starting state must
be legal for the B-key direction. `radiusA_keys` supplies the A side;
the B side uses the existing `radius_keys` theorem. `route_bound`
reverses the charged route into a solution.

`AlternatingWitness.witness` instantiates the recognition on the
158-head alternating family, with the actual head and final key costs.
`full_tail` supplies a 15-turn route for every member of that family.
These are the same 147,432,960 states proved in `AlternatingScores`, so
there is no additional coverage to add. The equivalence does not say
that every legal target admits such a route, or that its route is a
globally shortest solution.

With project dependency oleans on `LEAN_PATH`, compile
`AlternatingRecognition` and `AlternatingWitness` serially using
`lean -j1 -o "$OUT/NAME.olean" upper/construct23/NAME.lean`.
The printed axioms are the standard Lean axioms only.
