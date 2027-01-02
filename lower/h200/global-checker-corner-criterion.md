# A Lean criterion for two aligned checkerboard entries

The existing [shell theorem](../../lean/Fto/HA.lean) gives a ten-turn
representative for any checkerboard scramble whose corner permutation is
neither identity nor the six-flip. Its representative agrees on the full
site action, including edges and centres.

The two exceptional corner permutations form a group of order two.
Suppose an entry s and an entry reached from s by a B-face scramble d
both have verified solutions of length at most 13. For a target reached
from s by a B-face scramble w, either w has a nonexceptional corner
action, or the route from the second entry, inverse(d) followed by w,
has one. If both had exceptional actions, their composition with the
inverse of the second would make d exceptional as well. Thus when d is
nonexceptional, the target has a solution in at most 13+10 turns.

[GlobalCheckerCornerCriterion](../../lean/Fto/Lower/GlobalCheckerCornerCriterion.lean)
proves the algebra and the two-entry result for the A class.
[GlobalCheckerBBridge](../../lean/Fto/Lower/GlobalCheckerBBridge.lean)
checks the full 60-site conjugation to the B class, proves the B result,
and provides `coverAligned` for entry scrambles from any two solved
frames. It also provides `adjacent` for entries separated by one B turn.
The input alignment and entry lengths are explicit hypotheses.

## Matched sample

The [independent corner audit](global_checker_corner_audit.py) replayed
the B-only alignment routes and their conjugated A-corner actions for
all 29,988 mixed additions in the source-aligned sample. All had a
nonexceptional corner action. There were 23 distinct corner actions.
Of the alignment routes, 29,972 had length one and 16 had length two
through nine. The [report](results/global-checker-corner-audit.json)
records the input digests and multiplicities.

Reproduce from `lower/h200` with

```sh
python3 -B global_checker_corner_audit.py \
  results/family-wave/mixed-aligned/receipts.tsv \
  results/family-wave/mixed-aligned/receipts.tsv.paths \
  --check results/global-checker-corner-audit.json
```

The original [mixed audit](family_wave_mixed_audit.cpp) independently
replays the entry scrambles and their alignment in both physical models.
The corner audit checks the route and its projection for each row.
The Lean adapter can use those scrambles and routes directly once their
concrete equality and nonexceptional conditions are supplied as Lean
proofs. Per-row linkage to the native receipts and the global partition
remain open. The 29,078 retained after the expanded matched-overlap test
are relative to that subset only. No global coverage is credited here.

The corner criterion is conservative for two entries. It avoids the
full 10/10 forbidden-product table when the corner action of d is already
nonexceptional. Some exceptional-corner offsets are also safe, as shown
by the separate [mixed-offset calculation](global-checker-mixed-offsets.md).
