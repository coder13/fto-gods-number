# Costed mixed bodies and corner corrections

`PhysicalTipPairs` proves that the two stickers at each tip identify a
physical tip on every legal state. `InterleavedProduct.base_separate`
recovers the middle from edges and the left action from a stable centre
side. The hypotheses are about the actual entrance and words. They
remain obligations for each proposed family.

`MixedCornerWordsVerified` checks 1,326 actual words of length ≤15,
each fixing every labelled noncorner site, with distinct solved-corner
signatures. The six `MixedCornerChecks*` files were checked serially
with Lean 4.37.1 and kernel reduction. `PricedMixedCorners.family`
combines the bank with the physical body separation proof and the
explicit sum of prefix, middle and correction costs. It does not assert
that the hypotheses hold for every state or that a slice is complete.

## Concrete weakest-slice control

The minimum-count row of the frozen single-anchor survey is slice 1.
Its example has a 9-turn route to frame 4. Appending the inverse of a
labelled-body-fixed word of length at most 14 gives 894 distinct physical
states within 23. `WeakestMixedCorner.family` checks this family in Lean,
and `base_observed` links the base to the exported 60-site state.
The native and independent geometric models replayed every exported
solution. Costs are 9: 1, 21: 202, 22: 192, 23: 499.

The frozen 24,463-state witness bank contains none of these 894 raw
states. One belongs to the frozen three-anchor A-middle-B union at
budget 21, leaving 893 outside that union and the frozen bank. The
comparison uses the 49 selected middle representatives and the
same three anchors as `global_checker_anchor_union_all.py`.
This is one endpoint's extension, with unequal budgets explicitly
charged. It does not establish novelty against other inventories,
symmetry classes or whole-slice coverage.

## Separate small anchor pilot

`near_body_mixed_pilot.py` samples priced A-middle-B routes from the
first cost-8 and cost-9 entries in the frozen near-body certificate.
It retains all compatible left palette actions in membership tests.
The fixed-seed pilot obtained 146 distinct raw states, all within 21,
with costs 18: 51, 19: 45, 20: 15, 21: 35. All were dual-replayed and
outside the frozen three-anchor family for their selected slice.
These sample states are also outside the frozen witness bank and
disjoint from the 894 above. This pilot is native evidence, without a
separate Lean proof for each sampled endpoint. It gives no estimate
of the entire anchor families.

## Reproduction

Run from the repository root:

```sh
python3 upper/construct23/weakest_mixed_corner.py
python3 upper/construct23/near_body_mixed_pilot.py --weakest
python3 upper/construct23/near_body_mixed_pilot.py
```

`weakest_mixed_corner.json` records source hashes and a digest of the
decompressed receipt TSV. `weakest_mixed_corner_overlap.json` records
three-anchor membership masks. `near_body_mixed_pilot.json` records
the sampled full states and solutions. The bank generator pins its
source hash in `generate_mixed_corner_bank.py`.

For Lean, make the existing `upper/construct23` imports available on
`LEAN_PATH` along with `lean/.lake/build/lib/lean`. Compile
`PhysicalTipPairs`, `InterleavedProduct`, `MixedCornerBank`,
`MixedCornerWordsCore`, `MixedCornerWordsData`,
`MixedCornerChecks0` through `MixedCornerChecks5`,
`MixedCornerWordsVerified`, `PricedMixedCorners`, and
`WeakestMixedCorner` in that dependency order with `lean -j1 -o`
to a temporary directory on `LEAN_PATH`. The kernel-checked family
still requires a supply theorem for global coverage.

## Short interleaved access veto

The nonidentity checked corner bank starts at length 12. Thus a
literal concatenation to a 23-turn certificate needs an interleaved
prefix of cost at most 11. `mixed_corner_access.py` enumerates the six
cost-8/9 near-body anchors, all 64 B-then-A middle words and up to one
move on either end, charging the full word. Among 3,456 prefixes of
cost at most 11, none lands on any of the 24 named side-0 slices.
Body-fixed corner loops cannot change the slice. This veto applies
only to these anchors and charged words, without seam reduction.

## Combined 24-endpoint certificate

`MultiBaseCorner.family` kernel-checks 7,200 distinct legal physical
states within 23, sharing the previously checked corner bank.
`base_observed` checks all 24 exported 60-site endpoints against
their frame words. Distinct noncorner signatures separate the bases,
and labelled noncorner fixation and distinct corner signatures separate
the extensions. The price is the base word length plus the bank word
length. The proof uses the actual 24 endpoints, so it establishes no
whole-slice coverage.

The independent native/physical audit
`near_body_mixed_pilot.py --all-corners` replays all 7,200 solutions.
Of these, 24 belong to the frozen three-anchor union at budget 21;
7,176 lie outside that union and the frozen 24,463-state witness bank.
This is raw-state accounting for the 49 selected middle representatives,
with the extension budget 23. Other inventories and symmetry overlap
remain unaccounted for. The detailed per-slice masks are in
`multi_base_corner_overlap.json`.

Regenerate `MultiBaseCornerData.lean` with
`python3 upper/construct23/generate_multi_base_corner.py`. Compile it
and `MultiBaseCorner` after the preceding Lean files. Run
`python3 upper/construct23/near_body_mixed_pilot.py --all-corners`
for the overlap audit.

## Longer-middle pilot and extended kernel certificate

The fixed-seed pilot `near_body_mixed_pilot.py --long-middle` sampled
16 normalized middle words at each length 7, 8 and 9. It used the solved
anchor, retaining one cheapest priced join per sampled middle and named
slice. It replayed 991 distinct states within 23, of which 930 were
outside the three frozen short-middle anchor families even at budget 23
and outside the frozen witness bank. This is a sample, not an exhaustive
count of longer-middle coverage.

Five of these states had cost 11. Their bodies are distinct from each
other and the preceding 24 bases. Each accepts the identity and 202
length-12 corner words at total cost ≤23. `ExtendedCorner.family`
kernel-checks the combined 8,215 distinct states, including the earlier
7,200. Its base-observation theorem checks the exported physical
endpoints. It uses the same kernel-checked bank and exact body
separation as the earlier proof.

The 1,015 added states have zero intersection with the three frozen
short-middle families at budget 23 and the frozen witness bank.
Five are already in the native longer-middle pilot, leaving 1,010
outside that pilot as well. The 7,200 earlier states have zero
intersection with the longer-middle pilot. Thus the two inventories
contain 9,201 distinct raw states, of which 8,215 have the combined
kernel certificate. Other inventories and symmetry overlap remain open.

Reproduce with

```sh
python3 upper/construct23/near_body_mixed_pilot.py --long-middle
python3 upper/construct23/near_body_mixed_pilot.py --extended-corners
python3 upper/construct23/near_body_mixed_pilot.py --all-corners --budget23
python3 upper/construct23/generate_extended_corner.py
```

Compile `ExtendedCornerData` and `ExtendedCorner` after the preceding
Lean dependencies. The generator pins the decompressed longer-middle
receipt digest. The overlap audit uses only the 49 selected short-middle
representatives for each of the three frozen anchors.

## Symmetry transport

`SymmetryInverse` checks inverse indices for all 576 paired actions
and proves injectivity on states with bounded labels.
`SymmetricCornerFamily.family` transports the priced family, proving
that the action preserves bodies and cost. Its remaining premise
`bodyFree` requires distinct transformed bodies for all 29 bases and
576 indices. The native audit finds 29 distinct body orbits with trivial
stabilizers, 8,215 full-state classes, and 4,731,840 framed states.
The audit finds five classes in the long-middle pilot and none in the
frozen witness bank. The body separation premise remains to be proved
in Lean. The numerical orbit count is native evidence.

Run `python3 upper/construct23/corner_symmetry_audit.py`. Regenerate
the inverse data with `python3 upper/construct23/generate_symmetry_inverse.py`
and compile `SymmetryInverseData`, `SymmetryInverse`, and
`SymmetricCornerFamily` serially after `ExtendedCorner`.
