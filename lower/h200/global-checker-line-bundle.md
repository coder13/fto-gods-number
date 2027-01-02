# Pricing twelve related keys together

This strengthens the eight-turn budget calculation for the free AB
alignment census, using global-checker-line-trim.md for its moment cap.
Run global_checker_line_bundle.py and regenerate PaletteBundle.lean with
global_checker_line_bundle_lean.py. The pricing and controls took 1.93
seconds on the local CPU, excluding the earlier native census.

## Why the prices are linked

Keep one actual middle per normalized template. Its keys for corner c are

    (u T(c)⁻¹, S V(c) v).

Exactly twelve corner elements g satisfy S V(g) = ρ S for a permutation
ρ of the four colours. The native test checks closure and distinctness.
Replacing c by g c changes the key by a common map independent of the
middle, the alignment and the core c. On the first coordinate it acts
on sites by T(g)⁻¹. On the second it recolours by ρ. Each second row
contains all four colours, so no two of these images agree. This applies
also when a first row has nontrivial stabilizer.

Every key first appearing at depth d therefore brings eleven other keys
at exactly d. If one appeared earlier the inverse map would take the
original key back to that earlier level. Select any single occurrence
of one key per orbit, and use that same middle with the twelve left
translates of c for the entire orbit. This cannot choose an occurrence
twice across distinct key orbits. Reindexing the original core by right
multiplication commutes with the left translates.

For each original middle, partition its 11,520 cores into 960 left
orbits, then sum the charged weights over each orbit. If the level has
n middles and k new keys, use the cheapest k/12 orbit sums in the list
of n copies of these 960 sums. Grouping constrains which prices can be
simultaneously low. At depth eight there are just 43 distinct orbit
prices for the selective objective. This rule concerns witness selection.
It does not assume that the twelve paths have equal cost.

The same trit deletion bound holds for this choice since it already
allowed every occurrence from each middle above the retention threshold.
The native checks include 1,536 explicit transport comparisons and
11,520 tests with a deliberately duplicated key set. Lean verifies the
abstract key map and free recolouring implication as well as the two
conditional pricing calculations. The numerical census, group linkage
and spectral hypotheses remain separate.

| Scope | Conditional lower bound modulo rotations |
|---|---:|
| One direction | 73,541,407,898,602,447,685 |
| Two directions with overlap allowance | 115,614,572,462,525,685,976 |
| Including the disjoint nonfree slices | 115,614,573,160,237,048,576 |

The last row replaces the earlier combined bound and covers at least
0.36810% of the product census. It does not include the full AA bank.
The price argument makes no assumption about independence of templates.

## Independent price audit

Run `python3 -B global_checker_bundle_audit.py` from lower/h200.
It reconstructs the twelve-element subgroup and its 960 disjoint
corner orbits directly from the site actions. It independently builds
a frequency table of orbit prices for each depth and objective and
checks both the threshold and the sum of the cheapest required
assignments. All 18 distributions and the combined arithmetic agreed.
This checks pricing against the physical subgroup. It does not
establish the native distinct-key census or the spectral bound.

## Kernel-checked price certificates

The 18 orbit-price distributions are frozen in
`results/global-checker-bundle-prices.json`. Run
`python3 -B global_checker_bundle_certificate.py` from `lower/h200` to
reconstruct them from the native action. The corresponding Lean source
`lean/Fto/Lower/BundlePrices.lean` can be regenerated with
`python3 -B global_checker_bundle_certificate_lean.py` from the same
folder. Each certificate checks the number of orbit slots, the sum of
shortfalls below the threshold, the availability of the required slots,
and the exact threshold-price identity. The generic `threshold` theorem
applies the pricing inequality to any list of prices.

All 18 certificates passed Lean kernel checking. Their numerical claims
are conditional on the native action and census linkage. The independent
physical reconstruction in `global_checker_bundle_audit.py` also passed.
This adds auditable arithmetic evidence to the existing bound and does
not establish a new global coverage figure.
