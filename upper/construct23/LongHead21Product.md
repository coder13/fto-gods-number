# Charged long-head product

LongHead21Product.lean defines an independent physical product of
a zero-trit A shell of radius 11, arbitrary edge signatures with a
word of length at most 6, and a zero-trit B shell of radius 4.
The head costs at most 17 and the whole route at most 21.
Each shell hit includes a priced word witness. The emitted state is
the actual solved-frame replay, in A, middle, B order.

The kernel proves injectivity of the full parameter product, using
edges to recover the middle, the true centre side to recover the A
signature, and labelled physical corner tips to recover the B action.
The recognition theorem checks edges, centres and all B tips.
The priced bound uses the lengths of the chosen words. The fixed
21 bound is their worst-case sum.

The concrete_product theorem certifies 12 × 17 = 204 distinct
physical states as a small explicit control inside this generator.
The full product is parametrically certified but its cardinality
and intersection with named slices are not enumerated here. No
whole-slice or global bound follows from this theorem. The tail
bank is restricted to zero-trit B words.

Build serially with the repository's Lean 4.37.1 toolchain, after
building the imported modules. Set LEAN_PATH to the directory
containing their .olean files and lean/.lake/build/lib/lean, then run
lean -j1 -o /tmp/LongHead21Product.olean upper/construct23/LongHead21Product.lean
