# Short edge corrections and conjugation

The experiment fixes the solved corner and center **colors**, and measures
which even permutations of the twelve distinct edge sites have short
corrections. It concerns a restricted slice of the puzzle, with all nonedge
colors solved. It does not establish the distance of an arbitrary position.

A 6+6 join finds 1,624 nonidentity edge actions with witnesses of at most
12 turns, with length histogram 8:40, 9:72, 10:36, 11:12, 12:1,464.
The trace-normal and same-face-only searches agree on actions and minimum
lengths. Each exported witness was replayed in the Python site model.
`EdgeKernelShort.lean` checks all 1,624 visible witnesses. Of the selected
12-turn witnesses, 1,416 also fix all nonedge **sites** pointwise;
`EdgePointwiseSeeds.lean` checks those concrete scrambles.

A pointwise edge-only action can be conjugated by any scramble. For other
seeds, conjugation by g is valid at solved colors when the seed preserves
the nonedge colors of the state after g. The generic results
`EdgeConjugation.conjugate_only`, `visible_conjugate`, and `visible_pair`
are kernel-checked. Each conjugation costs the seed length plus twice the
length of g. The code uses the edge permutation and center-color state of
g as its search coordinates. It retains all selected seed permutations,
including their labelled center actions, when testing compatibility.

The native census reports the following numbers of distinct even edge
permutations reachable within 23 turns with nonedge colors restored.

| Construction | Distinct edge permutations |
| --- | ---: |
| Up to two original short loops | 449,423 |
| One short loop conjugated by up to seven turns | 13,057,545 |
| Previous union plus a shared conjugator for two short loops | 14,788,567 |
| Previous union plus two independently conjugated loops | 16,276,029 |

The ambient alternating group on 12 edges has 239,500,800 elements.
The last count is about 6.80% of that group. Costs in the reports are
minimum costs **within the listed constructions**, not full-puzzle
distances. The selected bank contains one witness per edge action; other
witnesses with different center permutations might yield additional
conjugates. The native union is not a Lean enumeration of all 16 million
actions. It gives constructive coverage for this restricted slice only.
No 24-turn counterexample follows from the remaining actions.

## Reproduce

From the repository root, using fresh output paths:

```sh
python3 -B lower/h200/global_checker_edge_kernel.py --output /tmp/edge-trace.json --bank-output /tmp/edge-bank.json
python3 -B lower/h200/global_checker_edge_kernel.py --face-only --output /tmp/edge-face.json
cmp /tmp/edge-bank.json lower/h200/edge_kernel_short.json
python3 -B lower/h200/global_checker_edge_kernel_products.py --output /tmp/edge-products.json
python3 -B lower/h200/global_checker_independent_loops.py --output /tmp/edge-loops.json
python3 -B lower/h200/global_checker_visible_pair_audit.py --output /tmp/edge-audit.json
python3 -B lower/h200/global_checker_edge_kernel_lean.py --output /tmp/EdgeKernelShort.lean
python3 -B lower/h200/global_checker_edge_pointwise_lean.py --output /tmp/EdgePointwiseSeeds.lean
cmp /tmp/EdgeKernelShort.lean lean/Fto/Lower/EdgeKernelShort.lean
cmp /tmp/EdgePointwiseSeeds.lean lean/Fto/Lower/EdgePointwiseSeeds.lean
cd lean
lake build Fto.Lower.EdgeConjugation
lake env lean Fto/Lower/EdgeKernelShort.lean
lake env lean Fto/Lower/EdgePointwiseSeeds.lean
```

The Python physical audit checks the un-conjugated pair count independently
and tests compatible and incompatible conjugations. The larger union counts
are computational results from the native scanner. The Lean theorems
certify the concrete seed words and the generic transport rules. They do
not prove the global union count or the full 23-turn diameter.
