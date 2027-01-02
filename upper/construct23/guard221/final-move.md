# A final move after the shared tail

The order u, v, m can preserve the selected side even if v alone does
not. `GuardSliceWords.certificate_final` checks the composed side
permutation with 12 color comparisons and charges |u|+|v|+1. It does
not assume intermediate slice membership. The full replay determines
edges, centers and corners. Two concrete controls passed the kernel.

The bounded native pilot uses the same 26 entrances and the existing
corner correction bank. It tries all 16 final moves within 21 total
turns, retaining only full replays matching the entrance's selected
side. It compares literal full states against the local previous
banks and the frozen coordinator guard-join231 states5.bin. The pilot
found 12,619 distinct states and 12,529 outside that literal union,
across 981 body values absent from the union. These counts are
native and do not include symmetry deduplication or other inventories.
The eight sampled words passed native and geometric inverse replay.
The coordinator's broader prefix search may overlap this construction.

Reproduce with

    python3 upper/construct23/guard221/after_tail_pilot.py MODEL_JSON upper/construct23/GuardMultiSliceCorners.lean lower/h200/center-fibers-audit/corner-complete.json.gz STATES5_BIN

Input hashes and the exact cost histogram are recorded in
after-tail-count.json. The Lean theorem checks the rule and controls,
not the full native census. No complete slice or global bound follows.
