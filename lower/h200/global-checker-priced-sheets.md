# Priced two-core sheets and mixed-seam unions

## Predicate and accounting

Fix a visible prefix (x) with a replayable word of length (p), an
orientation of the checkerboard groups (H_A,H_B), and a paid seam (u).
Write each checkerboard action as a core and a trit action. The core group
has 11,520 elements, fixes edges, and acts faithfully on corners. The trit
group fixes corners. Write the route as (x,C_A(c)T_A(i),u,C_B(d))
for the zero right trit pilot. All factors use their shortest labelled
checkerboard words, and the seam is charged literally.

Call the two center palettes R and L, with A cores acting on R and B cores
on L. After applying (T_A(i)u) to L, require both its B-core orbit
and the initial R palette's A-core orbit to be free. Each output palette
then determines a unique core on its respective side, given the sheet.
The output edges are fixed. For canonical orbit representatives, let
(a_0,b_0) be the initial transporters, and (A=a_0 C_A(c)),
(B=b_0 C_B(d)) their normalized corner actions. All corner actions
are identified through the same faithful 11,520-element group. The output
corner action has the form (P A Q B), where
(P=Xa_0^{-1}), (Q=u_{m corner}b_0^{-1}), and (X) is the prefix
corner action.

For a fixed seam and right trit, bucket sheets by output edge and the
two palette orbit IDs. Different buckets are disjoint. For a fixed
normalized A, group sheets by (P A Q). A bit of B in the union for an
offset represents one distinct full state, since both palettes and the
corner action are then fixed. A sheet contributes precisely those bits
with (p+|u|+d_A(c,i)+d_B(d,0)\le D). Bitwise OR counts the union once,
including cases where different sheets have different prices. Any set bit
has a sheet and a replayable word as a witness. The formula also applies
across seams if one buckets by physical output R palette, output edge,
and L orbit; the seam-specific inverse on R determines the core. The
physical palette method avoids assuming that two seam images of a core
orbit coincide. Nonfree cases are excluded by this pilot.

## Results

- The fixed-trit packing retained 913 disjoint sheets, certifying
  120,774,099,584 states at 21 and 121,164,595,200 at 23. The variable-trit
  packing retained those plus 348 sheets, for 166,956,998,834 and
  167,347,814,400 respectively. These are distinct **within the chosen
  fixed-frame ledger**. The two implementations of the cross-trit test
  produced the same ledger hash. The independent finite audit checks the
  orbit and price counts. The native computation excludes nonfree palettes.
- The separate symmetry bound sums the 576 images with multiplicity.
  For the variable-trit packed ledger at 21, the largest bound on any
  named slice is 3,414,726,100, and slices 4 and 5 have zero. One named
  slice contains 1,019,744,590,233,600,000 states under the native product
  census. The upper bound is not an observed distinct count.
- The exact-union pilot uses all 4,335 free sheets from visible prefixes
  through three, three left trits and right trit zero. In one selected
  16-sheet bucket, the 21-turn union is 132,710,400 versus 132,213,663
  from the previous packing in that bucket. At 23 the union is already
  132,710,400. Summing the 16 sheets would overcount by 1,985,468,660
  at 21. Other buckets were not exhaustively counted.
- The mixed-seam pilot uses the empty seam and the charged noncommuting
  two-turn seam `30` in native move notation. There are 182 mixed
  edge/L-orbit buckets in the preflight. The selected bucket has 15 empty
  and 5 paid-seam sheets. At 21 the exact union is 259,701,933 states,
  with 377,515 shared across the seams. At 23 it is 265,004,043, with
  414,720 shared. The selected named-slice intersections 12 and 19 each
  contain 11,520 states from this bucket. These slices may overlap.
  Sixteen dual-model replays and a literal subrectangle comparison pass.
  Setup was about 3.7 s and the full pilot about 6.1 s on this machine.

## Limits

The union calculations are exact for their stated buckets under the native
factorization and group-action premises. They do not establish Lean
soundness, historical novelty, completeness of the selected slice, or a
23-turn diameter. The packed results and mixed-bucket results cannot be
added without a cross-ledger intersection. The 24 named slices can overlap.
The native group and legal-product census remain computational premises.

The coarse capacity script counts every same-face-normalized prefix
spelling, both orders and 12 frames, multiplying by the charged suffix
price histogram. It overcounts intersections. For unrestricted trits,
prefix depth at most 8 gives at most 4.59437182% of the fixed-frame
population at 23, and depth 9 gives at most 26.52713656%. Thus depth 9 is
necessary for 10% in this route class, and depth 10 is the first not
vetoed for 50%. At 21 the corresponding depths are 11 and 12. These are
necessary thresholds, not predictions of achievable coverage. Additional
paid seams or runs change the bound.

## Reproduction

From `lower/h200` run the Python files `global_checker_disjoint_sheets.py`,
`global_checker_disjoint_sheets_audit.py`, `global_checker_variable_sheets.py`,
`global_checker_variable_sheets_audit.py`,
`global_checker_variable_symmetry_bound.py`, `global_checker_sheet_capacity.py`,
`global_checker_sheet_union.py`, and `global_checker_mixed_sheet_union.py`.
The fixed-trit ledger must be generated before the variable-trit pilot,
and the latter before its audit and symmetry bound. Results and compressed
sheet ledgers are in `results/global-checker-*-sheets*` and the corresponding
union/capacity JSON files. `global_checker_exact_sheets.py` independently
uses the full corner test for cross-trit collisions; it produced the same
ledger as the conservative pilot on this panel.

## Necessary number of sheets for a named slice

Under the free active-palette condition, fix a prefix, seam, order, goal
frame and both trits. A named R palette fixes at most one active A core.
There are at most 11,520 choices of the other core. Thus one such sheet
covers at most 11,520 states in a named slice, before charging prices.
Allowing all 81² trit pairs in a prefix/seam/order/frame unit gives at
most 75,582,720 states. The slice has 1,019,744,590,233,600,000 states
under the native product census. Even with no overlap, at least
1,349,176,889 such units are required for 10%, and 13,491,768,889 for
the whole slice. These are lower bounds on unit counts, not proofs that
the units exist or are disjoint.

The price-sensitive script `global_checker_sheet_slice_capacity.py`
uses the minimum A price for each trit and the exact B-core price
histogram, then sums all normalized prefix spellings, both orders and
12 goal frames. With the empty seam only, prefix depth 6 is insufficient
for 10% of a named slice at 21 or 23, and depth 7 is the first not
vetoed. With all 64 charged B–A seams also allowed, depth 5 is
insufficient for 10% at 21 or 23; depth 6 is already inconclusive even
for full coverage. This is a deliberately optimistic tuple bound.
Nonfree active palettes and other route grammars are outside this
specific bound. See the JSON for exact integers and thresholds.

## Variable right trit on the frozen mixed bucket

The mixed-bucket union can allow a right trit (j) by applying the
corresponding permutation to the output R palette and edge and pricing
(d_B(d,j)). The right trit fixes L and corners, so the B-bitset
coordinate still works. On the same frozen edge/L-orbit bucket,
`global_checker_trit_extension.py` adds trit 1 to trit 0. It finds 22
free sheets, 20 with trit 0 and two with trit 1.

At 21 the union contains 522,914,999 distinct states, an increment of
263,213,066 over trit 0. The two trit families overlap in 1,657,314
states. At 23 the union contains 528,765,963, an increment of
263,761,920, with 1,658,880 shared. The named-slice intersections 12
and 19 remain 11,520 each. A 60-state literal comparison and 16 dual
replays pass. Setup took about 4.2 s, total about 8.2 s. The new trit's
gain is confined to the reported bucket, and historical overlap remains
unknown. Reproduce with `python3 global_checker_trit_extension.py`.

## Transfer through full B cosets

A stronger compression groups arrivals by their complete right (H_B)
orbit. For each head (z), normalize its corner row using the unique
B-core action, then minimize over the 81 B-trits. This gives a canonical
representative (r=z h_z). The full B action is free on visible legal
states: its core is faithful on corners, and its trits are faithful on
distinct edge labels. Thus the 933,120 targets in this orbit are exactly
(r g), and the arrival (z) reaches them at charged cost
(p_z+d_B(h_z g)). For several arrivals take the minimum, retaining
the minimizing source. Distinct representatives give disjoint orbits.
This is an exact union for the enumerated arrivals and B continuations.

The frozen pilot in `global_checker_coset_transfer.py` uses named
palette 12, prefixes through three, three A-trits and two seams.
It admits heads that can reach that palette using B-trit 0 or 1, then
allows all priced B continuations. There are 2,547 distinct heads in
2,546 B cosets. Only one coset has two heads, each of length 7, and
the second adds zero states at 21 or 23. Each coset intersects the named
palette in 11,520 states. Exact covered counts are 29,030,455 at 21 and
29,329,144 at 23. The respective complements in the named slice are
1,019,744,590,204,569,545 and 1,019,744,590,204,270,856.
A state of restricted cost 24 is exported as a replayable control.
It is not a distance-24 claim for unrestricted moves.

The run checks 17 dual-model witnesses plus the over-budget control.
Setup and total were approximately 3.5 s and 4.7 s in the recorded
run. This is native computation. Other arrival families and goal frames
are not included, and historical overlap is unresolved. The example
outside the selected multihead coset is itself solved in 16 turns, so
a single coset cannot certify the named slice. Reproduce with
`python3 global_checker_coset_transfer.py`.

## Target-first obstruction with all trits and frames

The target `restricted_over_budget_example` from the coset pilot
lies in named slice 12. For each prefix (x), seam (u), and goal
frame, index the products (T_A(i)_E u_E T_B(j)_E) by their edge
permutation. An edge hit fixes (i,j) candidates. Undo the seam and
right trit on the target R palette. The A-core transporters from the
prefix R palette to that preimage are exactly
(a_0^{-1}operatorname{Stab}(R_0)a_1). For each such core, the target
corner row determines the unique B core. Check all 60 sites and charge
the two exact subgroup prices, prefix and seam. This also handles
nonfree R palettes by enumerating the stabilizer.

The fixed-frame coset test in `global_checker_target_coset.py` found
399 edge-compatible trit pairs and one full arrival over all prefixes
through three, both fixed seams and all trits. Its B continuation leaves
8,500 of the 11,520 named-slice states in that coset uncovered at 21,
and 97 at 23. The target itself costs 24 in this restricted grammar.
The two planted controls recover nonzero trits, including the paid seam.

`global_checker_target_frames.py` repeats the exact target decision
for all 12 goal frames and both orders, with an empty seam or the
corresponding fixed opposite-side two-turn seam. Only frame 0, order
A-first has a match, of cost 24. A transported B-first planted control
also passes. Thus the named slice cannot be fully certified by this
specific route language. This supplies no lower bound on unrestricted
distance, and does not exclude longer prefixes, other seams or more runs.
The native exhaustive search and subgroup prices are computational
premises. The 24-turn witness and positive controls are dual-replayed.
