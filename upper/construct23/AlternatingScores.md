# Alternating priced checkerboard anchors

`AlternatingScores` constructs a physical A-short / B-one / A-full
route. The first A word is the explicit edge-trit word, the B turn is
charged, and the final A action has its certified eleven-turn bound.
Eight conserved A triple sums distinguish 158 selected anchors.
`image_injective` proves 147,432,960 distinct fixed-frame states.
`image_priced` charges the actual head length. Of the anchors, 94
have head length at most three, giving 87,713,280 states within 14;
the entire family is within 15.
`image_key_cost` additionally accepts an individual `shortKey` witness
and charges its actual bound plus the selected head length. It replaces
the eleven-turn final word on the same complete physical state.

`disjoint_prior` proves separation from the 105-anchor A-full family
in `VariableCheckerScores8`. Their union has 245,410,560 states within
15. No separation from other research families or full-slice supply is
claimed. The selected score is an invariant of A moves, not of arbitrary
physical moves.

`AlternatingKernel` links arbitrary fixed head generators to physical A keys.
`whole_slice_priced` permits a different key price per corner.
`whole_slice_mixed` permits distinct heads, keys, exits and paired frames
per corner, charging all lengths and requiring physical base alignment and
distinct final corners. Its supply premise remains open.
`head_supply_lower_bound` proves that the common-head/common-trit version
requires at least 1,092,833,280,000 heads for any whole named slice in a
fixed frame. The 158-head example cannot meet that premise. This bound
does not apply to the per-corner mixed version.

With the project dependencies in `LEAN_PATH`, compile
`AlternatingScoreData` and `AlternatingKernel` then `AlternatingScores`
serially with `lean -j1`.
Regenerate the data using `python3 upper/construct23/generate_alternating_scores.py --lean /path/to/lean`.
The generator selects the cheapest head for each new score among all
81 trit words and eight B turns. Lean independently verifies the
physical separation and cost, so the selection heuristic is not trusted.
