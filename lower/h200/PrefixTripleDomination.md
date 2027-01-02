# Lifting priced bridges to entire suffix families

`PrefixTripleDomination.lean` proves that a bridge from a base anchor
to an extra anchor, with no greater combined anchor and bridge cost,
dominates every B-suffix endpoint at every budget. The proof composes
physical words and adds their lengths. It makes no claim about distinct
orbits or native table completeness.

The literal control checks that source 0 followed by [5,5,4,5] equals
source 0 followed by the B word [4] on all 60 sites. The access cost is
common. The general theorem can be instantiated with the 855 bridges
from `results/global-checker-all-prefix-triple-bridges.tsv.gz` once their
full physical equalities and price inequalities are supplied in Lean.
The independent native audit checks all 855, and checks the literal
candidate enumeration. Only the control and generic theorem are
kernel-checked here.

With prerequisite oleans built, run from the repository root

    LEAN=lean
    export LEAN_PATH="/private/tmp/fto-check23:$PWD/lean/.lake/build/lib/lean"
    "$LEAN" -j1 -o /private/tmp/PrefixTripleDomination.olean lower/h200/PrefixTripleDomination.lean

The reported axioms are propext, Classical.choice and Quot.sound.
