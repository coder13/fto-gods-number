# Three-run membership and short-anchor capacity

The route is a physical anchor x, followed by H_A H_B H_A or H_B H_A H_B. Each H is a labelled checkerboard action with its shortest native word. The anchor is reached from one of the 12 goal frames. Costs include the anchor and every run. No free middle turns are assumed.

## Capacity test

For the forward order, on the named S0 palette the first and last A cores act, the B trit acts, and A trits and B cores fix S0. Fix the first A action and the B action. The number of final A cores taking the resulting palette to the target is either zero or the stabilizer size of the target in the projected A-core group. For each price d the number of final A trits on any core is at most the maximum of that price count over all A cores. Convolving this coefficientwise maximum with the full A and B price histograms, then multiplying by the stabilizer, bounds the forward tuples.

For the reverse order, fix the two B trits and the A trit. Undo the last B trit on the target. The possible A cores mapping the starting palette to that preimage number at most its stabilizer in the A-core group. Each costs at least the minimum A price for the fixed A trit. The two B-core price histograms can then be convolved. Use the largest preimage stabilizer over the 81 final B trits. Both calculations ignore edge, corner and S1 constraints. They count tuples, so collisions only make the bound looser.

The script enumerates 2,700 distinct visible anchors across all frames and words of length at most two, keeping the least cost of each. The cost counts are 12, 192 and 2,496. It sums the priced bounds over anchors and both orders. This is an upper bound on the union, with no assumption of disjointness.

For slices 6 and 7 the smallest upper at budget 23 is 825,367,554,800,864,988 out of 1,019,744,590,233,600,000 states, or 80.9386549%. At least 194,377,035,432,735,012 states in either named slice are outside this restricted language. At budget 21 the upper is 61.6757798%. These figures use the native legal-product census and labelled action prices. Other anchors, other orders and longer interleavings remain possible. The bound gives no distance-24 counterexample.

## Constructed fibers

The unseamed fiber fixes two A cores and all three trits, then varies the B core. The S1 action of the B core is free on the intermediate palette in each selected case. Thus the 11,520 affordable cores give distinct full states. The S0 target, native full-state replay and total word length are checked for every record.

At slice 6 the anchor is frame 1 with an empty word, A cores are 694 and 4, and trits are 43, 4 and 4. The 11,520 states have actual charged lengths 6 through 15. Of these, 36 intersect the retained forward depth-5 two-run catalogue at the same anchor and none intersect the retained reverse catalogue or frozen bank. The marginal count is 11,484 in this scope.

At slice 20 the anchor is frame 1 with word 5f, A cores are 5065 and 0, and trits are 5, 14 and 0. The 11,520 states cost 9 through 18. All 11,520 overlap the retained forward catalogue, leaving zero marginal states. The two fibers are disjoint because their literal S0 palettes differ. Other anchors and historical partial inventories remain unreconciled. Neither fiber closes its slice.

All 23,040 exported words were replayed in the native model. The audit also replayed 65 per fiber in the independent sticker model. The compressed files contain the full state and its solving word. There is no Lean theorem for these fibers yet.

## Correction to 2538375b

The initial capacity and fiber selection scripts omitted the price-11 bin in
some histograms. The checkerboard diameter is 11. Corrected results above
include that bin. The slice-6 certificate and its 11,484 marginal states are
unchanged. The corrected slice-20 choice has zero marginal states. The earlier
reported slice-20 marginal of 11,412 was a valid separate selection, but is
superseded by the corrected deterministic selection. Its old artifact can be
reproduced from commit 2538375b with the old selection code. The earlier
80.9334% upper was invalid and is superseded by 80.9386549%.

## Independent depth-two control

The frozen Pi record is in `results/global-checker-unseamed-pi-source.json`, copied from the coordination workspace's `audit-reverse-anchor/depth2-witness.json`. Its SHA256 is recorded in the control result. The frame-11 anchor a6, B word, two middle turns and A word replay to the exact named slice-1 state in nine charged turns. Exact membership in forward H_A H_B H_A and in the tested fixed-seam forward route at that anchor both fail at budget 21. This is a route distinction for one state.

## Reproduction and stop condition

Run from `lower/h200` with Python 3.

- `python3 global_checker_all_short_anchors_bound.py`
- `python3 global_checker_unseamed_capacity.py`
- `python3 global_checker_unseamed_three_run.py`
- `python3 global_checker_unseamed_fiber.py --slice 6 --emit results/global-checker-unseamed-slice6.tsv.gz`
- `python3 global_checker_unseamed_fiber.py --slice 20 --emit results/global-checker-unseamed-slice20.tsv.gz`
- `python3 global_checker_unseamed_pi_control.py`
- `python3 global_checker_unseamed_audit.py`

The fiber builds took about 3 seconds each. The full runs including catalogue construction and overlap took about 16 seconds each. These are local single-run timings. The all-short-anchor bound rules out a whole-slice proof using only this language for slices 6 and 7. Further enumeration of these fibers cannot remove that obstruction. A useful next test must allow a costed anchor beyond two turns or a richer interleaving, and must price the new union against the existing certificates.
