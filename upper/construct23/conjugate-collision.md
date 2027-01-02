# Corner collision exclusion

`ConjugateCollision.lean` proves the relative-action implication used by
Global’s repeated-edge comparison. In function composition order, equality
`X (g (p x)) = Y (g (q x))` for every site implies
`Yi (X x) = g (q (pi (gi x)))`, given the stated inverse laws. Thus the
relative corner action and relative tail action are conjugate.

`fixed_count_perm` proves equality of the number of fixed sites of every
power when the transporter permutes the supplied site list. `exclude_count`
rules out the collision when one power has differing fixed-site counts.
The enumeration must be preserved by the transporter. `corner_closed`
and `corner_inverse` check the physical single-turn restriction, and
`physical_control` rejects a conjugacy between the identity and a real
turn’s corner action. The theorem does not establish the native program’s
cycle-signature encoding or its complete transporter enumeration. Those
remain separate obligations for the multiway census.

For the residual join, `common_representative` constructs a reference
intertwiner from two transports of the same representative.
`centralizer_factor` proves that every matching intertwiner has a unique
factorization through that reference and a map commuting with the relative
tail action. `centralizer_construct` proves the converse. The inverse laws
in `centralizer_factor_perm` ensure the factor remains a permutation when
the original maps are permutations. These results justify the search
parameterization once the native representative transports and complete
centralizer list have been checked. They do not certify that list themselves.

Run `lake env lean -j1 ../upper/construct23/ConjugateCollision.lean` from
`lean/` with the project toolchain.
