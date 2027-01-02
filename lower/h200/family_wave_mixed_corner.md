# Transported corner criterion

The optional `WAVE_MIXED_CORNER_ONLY=1` mode uses the nonexceptional
corner action test in [GlobalCheckerCornerCriterion](../../lean/Fto/Lower/GlobalCheckerCornerCriterion.lean)
and its [B bridge](../../lean/Fto/Lower/GlobalCheckerBBridge.lean).
The native B action must be read on the transported tips
`p(tipSite r i)`, with p from the B bridge. The [Python check](family_wave_mixed_corner_bridge.py)
checks every recorded B scramble against the full site permutation
and checks all three transported tip copies against the Lean move
convention. Reading the original tips directly is invalid.

The [exhaustive action test](family_wave_mixed_corner_group.cpp)
found 932,958 nonexceptional actions among 933,120. All passed the
old 10/10 offset test. The latter also accepted 17 exceptional
actions. Both fresh depth-aware panels retained identical keys with
the new predicate. The [corner audit](family_wave_mixed_audit_corner.cpp)
replays both entries in both models, checks the exact B action and
aligned endpoints, and checks the transported predicate. The theorem
requires both entries within 13 and supplies the additional 10 turns.
The native receipt-to-Lean linkage is still a separate formal obligation
for each certificate or a checked batch.

[Logs](results/family-wave/mixed-corner) record both panels.
