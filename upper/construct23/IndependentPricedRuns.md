# Independent priced runs

`IndependentPricedRuns.lean` gives a three-segment physical family from
solved frame 0: an A zero-trit core, zero or one B turn, then a B
zero-trit core. Each core uses the existing `wordAt c 0` certificate,
with actual length at most 11. The total is at most 23.

The middle is recovered from the edge colours. The A index is recovered
from the visible B-centre colours after undoing the middle. The B index is
recovered from the paired corner stickers on the legal resulting state.
The argument respects repeated colours. `family_injective` uses the
range of visible signatures as its left parameter. `direct_injective`
uses the original two shell indices, with the explicit additional
hypothesis that `signature` is injective. `direct_cost` proves legality
and the move bound for each indexed member. `signature_tip` links the
physical read to the shell permutation.

The native audit checks all 11,520 visible centre signatures from the
packed shell permutations, and all 9 middle edge signatures, with 32
physical word controls. This gives 1,194,393,600 distinct framed states
conditional on the native signature linkage. The finite signature
injectivity premise has not been discharged in Lean. No multiplication
by symmetry orders, global novelty, or complete named-slice coverage is
claimed. No full-product traversal was run.

Run `PYTHONPATH=upper/construct23 python3 upper/construct23/independent_priced_runs_audit.py`
from the repository root. Compile the Lean file with the existing
construct23 dependency oleans on `LEAN_PATH`, followed by
`lean/.lake/build/lib/lean`. The printed axioms are propext,
Classical.choice and Quot.sound.
