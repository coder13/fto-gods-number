# Complementary appended regions

These are fixed-frame constructive counts relative to the frozen A + all selected B
+ 225 corner-loop product. They have no global symmetry novelty credit.

inner.json appends the fixed four-turn edge fixer 0189 before the canonical
outer edge scramble u. For each selected source centre and corner action,
compare the transformed target with the full old bank, at each budget.
Aggregate by the exact outer edge distance histogram.

outer.json instead appends 0189 after u. For each of 64 selected distance-three
edges, conjugate the appended action by u to move it into the inner coordinate.
The outer edge is unchanged, so different selected edges give disjoint regions.
All inner source centres are selected by mix(key) mod 65536 = 0.
The 15,774 additional fixed-frame states and 116 improved costs refer only to
this finite slice and this baseline. Both pilots independently replay 64 examples
in the native and 72-sticker models. Timings exclude prior bank generation.

Reproduction requires the frozen A/B banks, corner codec, 64 B shards and
(for outer.json) edge distance table used by the nested-factor experiments.
Run global_checker_append_region.py or global_checker_outer_extension.py with
--help for required paths. Inputs are documented in results/nested-factors-v1.
