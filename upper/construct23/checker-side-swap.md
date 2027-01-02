# Transfer checkerboard certificates to the opposite side

`CheckerSideSwap.lean` uses the native involution `Orbit.act 5`.
Its image of the A generators in Algebra order is 3, 4, 7, 6, with
inverses 11, 12, 15, 14. Pi177 uses the order 3, 4, 6, 7, so its
last two trit digits must be exchanged before using Algebra coordinates.

The checked involution and `Orbit.equiv` transfer equality of complete
physical actions on bounded states. `eleven_native` compresses any
B-only word to at most 11 B turns. `priced_for` transfers an exact
radius-d shell hit for a specified word, with d < 12, to a B word of
length at most d. The caller must provide the matching A coordinates
and shell hit. It does not establish the converse of shell membership
or identify Pi177's radius-eight holes.

From `lean/` run
`lake env lean -j1 ../upper/construct23/CheckerSideSwap.lean`.
