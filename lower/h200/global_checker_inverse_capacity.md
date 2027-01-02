# Limits of state-level inversion

The [counting program](global_checker_inverse_capacity.py) bounds the fraction
of fixed-frame legal coloured positions whose possible inverses all belong to
one paired-symmetry orbit. It uses the product census of even edges, 11,520
corner actions and two independent balanced centre palettes. The full legal
product and physical group order are computationally checked by the existing
Schreier-chain programs, including `global_checker_face_transversal.py`.
This is a native counting result conditional on that census, with small
exhaustive controls. It has no complete Lean formalization.

For one palette, let M be the 4 by 4 matrix of counts of original colour i
at current colour j. Each row and column sums to 3. The number of ways to
colour the inverse positions is 6^4 divided by the product of the factorials
of the entries. If every cell is at most one, exactly half the assignments
have even parity. Otherwise swapping two labels inside a repeated cell
changes lift parity without changing either colouring, so every assignment
has an even lift. The program enumerates these matrices, weighting each by
the number of actual input colourings. The two palettes are independent.
It also compares the formula with the existing concrete inverse checker.

For a fixed inverse corner and edge projection, at most 48 paired actions can
fix the edges. The 576 actions have 48 distinct edge-site permutations, with
12 distinct edge-colour maps for each. Thus more than 48 distinct inverse
colourings cannot all be symmetry-equivalent. Exactly 576 of 136,604,160,000
centre pairs have a single inverse colouring. Only 311,616 pairs have at most
48 possibilities.

For a tighter bound let H be the stabilizer size of a corner+edge projection.
The sum of H-1 over all 2,759,049,216,000 projections is 52,558,848. The
corner fixed counts are enumerated and the even-edge fixed counts use cycle
types and the parity of a conjugating bijection. The latter formula is checked
against all four-site permutations. Thus E[H-1] = 1901/99792000.
If k inverse colourings all lie in one orbit then H >= k. By independence of
the centre assignments and the projection, the fraction in question is at
most P(k=1) + sum over 1<k<=48 of P(k) E[H-1]/(k-1).
This is 96151129/22790127360000000, about 0.000000421898% of the
fixed-frame domain. The bound is not an exact count of symmetry-equivalent
inverses. It does not prohibit reversing a particular supplied solving
scramble and replaying the result.

Reproduce with `python3 -B lower/h200/global_checker_inverse_capacity.py`.
