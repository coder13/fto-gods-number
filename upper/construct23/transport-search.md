# Finite transporter search

`TransportSearch.lean` supplies the algebraic contract for the residual
join in `global_checker_repeat_many.cpp`. `centralizer_list_iff` says that
if the stored centralizer is complete and `d * h = h * r`, then the list
`zs.map (h * ·)` contains exactly the elements `g` with `d * g = g * r`.
`candidates_iff` gives the corresponding specification using a full list
and a filter. `forced_partner` verifies the alternate one-list search
formula, including the order of the inverse on the right.

The physical implementation uses a common class representative to construct
`h`. `ConjugateCollision.common_representative` proves that step for maps.
The group laws, native multiplication order, complete centralizer list,
and the transporter's physical alignment remain obligations of the concrete
instance. The algebra alone does not verify the C++ table or the census.

Run `lake env lean -j1 ../upper/construct23/TransportSearch.lean` from
`lean/` with the project toolchain.
