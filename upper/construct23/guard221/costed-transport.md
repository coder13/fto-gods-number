# Costed physical fit

`GuardCostedTransport.lean` checks the physical linkage used by the
selected-slice certificates. A target fits an entrance u and a tail v when
its 36 non-corner sites equal the entrance and its 24 corner sites equal
the entrance read through v. The tail must fix each labelled non-corner
site. These tests allow repeated center colors.

`fits_eq` proves equality with the full replay. `solve_fits` reverses
that replay at cost |u|+|v|. `multi_slice_fit` instantiates the test for
the existing 26-entrance, 161-tail bank. `slice_of_fits` supplies the
whole-slice implication when the fit supply is established.
`upper_of_fits` additionally charges at most two access moves and
reflects the solution through the physical paired symmetry.

The global premise still requires a fit of cost at most 21 after access
for **every** legal target. For a useful finite certificate, restrict
entrances and tails to explicit shared libraries and verify the fit
supply, including the complement. The current bank certifies only the
states counted in multi-slice-count.json. No universal supply or new
distinct global coverage follows from this theorem. The Lean checker
establishes physical soundness, while native counting and overlap with
other inventories remain separate.
