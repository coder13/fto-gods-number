# Whole named-slice criterion

`WholeSliceCornerBank.lean` proves `whole_slice` and
`whole_slice_from_arrivals`. These are conditional theorems.

For each canonical palette/edge base, the first needs one legal
anchor with a priced solution, a shared bank of 11,520 words whose
solved-corner projections are distinct, and proof that each word
preserves the anchor's actual base. The second permits a different
legal anchor and word for each corner index. Its endpoints must all
have the requested physical base, have pairwise distinct corner
projections, and satisfy anchor price plus word length ≤ the budget.

`whole_slice_from_paired` also permits a separate paired symmetry at each
arrival. The actual base and corner separation are checked after transport.
Paired transport preserves the bound on legal states, as proved by
`paired_within` using the physical inverse symmetry.

`whole_slice_fixed` reduces repeated base-preservation checks to a single
sitewise-fixed word catalogue. It then needs one priced legal anchor per
canonical base. This stronger premise may be expensive or impossible at
the desired budget and has not been established.

The proof maps these endpoints to the existing 11,520 legal corner
ranks. The separation premise makes this map injective, hence onto.
Matching the base and corner readings gives full physical equality.
The inverse arrival word followed by the anchor solution pays the
stated cost. The canonical cover theorem then handles every legal
state in the named slice, including unrestricted pieces.

`whole_slice_guarded` allows a word to permute equal-colored base sites.
`guard_exact` proves equivalence with actual base preservation, including
the site-range condition. `whole_slice_uniform` checks a sufficient
structural guard once per word for every base of the slice. Its remaining
anchor obligation is one priced solution for corner zero of **every**
canonical palette/edge base. The structural guard is sufficient and need
not capture all base-preserving words.

`shared_bank_minimum` proves that this shared-word interface requires
at least 11,520 catalogue entries. `CornerBankCapacity.lean` also proves
that if every nonempty catalogue word costs at least 12, concatenating
catalogue words with total literal cost ≤23 produces an existing entry
when the empty word is present. This does not rule out cancellations,
inserted moves, different anchors, or multiple route families.

The native literal audit of `UniversalCorners.lean` finds 725 entries,
including the empty word, with minimum nonempty length 16. The source
hash and length histogram are in `UniversalCornerCapacity.json`.
Run `python3 upper/construct23/universal_corner_capacity.py` to reproduce
the audit. The generic obstruction and shared-bank lower bound are
kernel-checked. The audit of the 725 literals is native and is not
imported into the generic capacity theorem. This particular bank alone
cannot supply 11,520 separated corner actions under literal concatenation
cost ≤23.

## Remaining obligations

For an actual ≤23 result, supply these anchors, words, prices, physical
alignment and separation for **every** canonical base of the selected
slice. No such universal supply is established here. The current
translated-family recognizer alone cannot cover that slice, even with
all affordable short accesses (see `MixedAccessCapacity.md`).
The flexible arrival criterion may use other mixed families, provided
their physical alignment and costs are proved. A global result also
needs coverage of all legal states by named slices with charged access
within the overall budget.

## Check

Build `CornerBankCapacity`, `NamedSlicePortfolio`, `PhysicalTipPairs`, `CornerTransport`, and `SymmetryInverse`
and their dependencies first. With those oleans and the project
library on `LEAN_PATH`, run

```sh
lean -j1 -o /tmp/WholeSliceCornerBank.olean upper/construct23/WholeSliceCornerBank.lean
```

The kernel reports only propext, Classical.choice and Quot.sound.
