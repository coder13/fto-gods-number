# Variable priced short runs

`VariableShortRuns.lean` extends IndependentPricedRuns with an A
zero-trit core priced at 10, a B word priced at 3, and a B zero-trit
core priced at 10. The two cores vary independently. The middle varies
over distinct visible edge signatures of all B words of length at most
3. Repeated colours are allowed.

The kernel proves `family_injective` on the product of the middle
signature range, the left centre-signature range and the short shell
indices. It proves `family_cost` for every member and `csig_tip`
links the centre signature to the certified shell permutation. The
right core is recovered using paired corner stickers. The two other
parameters are recovered on stable edge and centre projections.

The native audit checks all 11,520 radius-10 zero-trit shell hits,
11,520 distinct centre signatures, and 65 distinct radius-3 middle
edge signatures. These imply 8,626,176,000 framed states under the
native finite signature and shell count checks. These numerical
cardinalities have not been proved in Lean. The kernel's injectivity
and cost statements are unconditional on the indicated types.
No historical novelty, symmetry-orbit multiplier or whole-slice
coverage is claimed. This is a solved-frame product.

Run `PYTHONPATH=upper/construct23 python3 upper/construct23/independent_priced_runs_audit.py`
from the repository root. Compile IndependentPricedRuns and then
VariableShortRuns with the construct23 dependency oleans and
`lean/.lake/build/lib/lean` on LEAN_PATH. The printed axioms are
propext, Classical.choice and Quot.sound.
