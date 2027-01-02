# Joint coverage by weighted entries

A 13-turn entry can reach every A-only continuation in 23 turns if each
of its 32 possible ten-turn tails can be reached from some aligned
14-turn entry in nine turns. The second entry may differ by tail.
`GlobalCheckerWeighted.weightedMany` proves the transfer, and
`weightedList` provides a finite-list interface. The kernel checks
the 60-site alignment and the nine-turn bitset witness for each
generated representative.

The three-suffix join found 306 alignments across 229 root groups.
201 groups passed the joint test. After excluding single-entry successes
and symmetry duplicates, 21 classes remained relative to the earlier
inventory. Two also occur in the four-suffix single-entry inventory,
leaving 19 additional classes.

The four-suffix join found 1,485 alignments across 926 root groups.
After excluding single-entry successes, 171 groups passed the joint test.
93 additional classes remained after whole-block symmetry comparisons
against the earlier inventories, including the 21 three-suffix classes.
The generated proofs check two to five entries per representative.

The 190 additional single-entry prefix4 classes are also kernel checked
in `WeightedExtendedConcrete`. The native increment and symmetry
accounting are separate from the Lean proofs. Position-level intersections
with the full historical inventory have not been counted. No global
23-turn bound follows from these results.

## Reproduce

Extract `inputs/receipts.tsv` from
`data/global-checker-packed-20261231.tar.gz` into a fresh directory.
From the repository root, with `R` set to that file:

```sh
D=lower/h200/results
python3 -B lower/h200/global_checker_weighted_list_lean.py \
  "$R" "$D/global-checker-weighted-multi4/audit.json" \
  /tmp/WeightedListConcrete.lean /tmp/WeightedListClosure.lean
python3 -B lower/h200/global_checker_weighted_extended_lean.py \
  "$R" "$D/family-wave/weighted-prefix4-v1/weighted-prefix4-increment.json" \
  /tmp/WeightedExtendedConcrete.lean /tmp/WeightedExtendedClosure.lean
cmp lean/Fto/Lower/WeightedListConcrete.lean /tmp/WeightedListConcrete.lean
cmp lean/Fto/Lower/WeightedListClosure.lean /tmp/WeightedListClosure.lean
cmp lean/Fto/Lower/WeightedExtendedConcrete.lean /tmp/WeightedExtendedConcrete.lean
cmp lean/Fto/Lower/WeightedExtendedClosure.lean /tmp/WeightedExtendedClosure.lean
cd lean
lake build Fto.Lower.WeightedListClosure Fto.Lower.WeightedExtendedClosure
```

The saved joins and token lists allow independent regeneration of the
native multi-entry audit. Supply the original weighted and paired
audits plus the extra inventories to
`global_checker_weighted_multi.py`. The audit replays full physical
alignments and checks the joint miss masks. The native four-suffix
search source is `family_wave_weighted_prefix4.cpp`; to retain
individually unsafe alignments, remove only its
`if(bad[81*h+t])continue;` filter.
