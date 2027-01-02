# Center-only short actions

This experiment fixes all 24 corner and 12 edge sites pointwise and examines
the induced labelled permutations on the two 12-site center palettes. Move
indices are the native 0–f indices in `model.py`. The center site order is
`AS, BS` in `family_wave_mixed_incidence_verify.py`.

## Results and scope

A 6+6 meet-in-the-middle enumeration found 104,956 nonidentity actions of
minimum length at most 12. The length-10, 11, 12 counts are 5,136, 6,736,
93,084. They produce 96,037 distinct solved-color images including identity.
The trace-normal and broader same-face-only enumerations agree on these
counts. Every exported action in the trace run was independently replayed in
the Python site model. The half-search matches corner and edge projections;
the center permutation is retained for each matching pair. The normal
grammar commutes opposite faces into a fixed order. The broader run checks
the result without that ordering.

For the restricted scheme that concatenates at most two such loops, each of
length at most 12 and total length at most 23, the number of possible actions
is at most 2,351,235,837, including identity. This counts products with
multiplicity. Relative to 136,604,160,000 balanced center-color pairs, the
upper bound is about 1.7212%. It does not bound unrestricted 23-turn solutions,
which can leave the corner/edge stabilizer between visits, or schemes using
arbitrary prefixes. Sample counts in the JSON are diagnostics only.

Nine concrete 10-turn loops generate the full labelled A12 × A12 center
kernel according to the separate native Schreier certificate. This is an
unbounded-length group-generation result. All 880 oriented pure 3-cycles on
either palette have scrambles of length at most 12 fixing every other site.
`CenterThree.lean` checks all 880 explicit witnesses and proves enumeration
coverage; `CenterThreeCorrection.lean` proves that a prefix of length at most
11 to a listed pure cycle can be completed within 23. The prefix may use any
moves. The 21 geometric orbits in `three-orbits.json` provide a smaller native
replay description. These are useful conditional certificates and do not
establish that all states admit such a prefix.

## Reproduction

From the repository root, use fresh output paths.

```sh
python3 -B lower/h200/global_checker_center_kernel.py --audit-actions --output /tmp/center-trace.json
python3 -B lower/h200/global_checker_center_kernel.py --face-only --output /tmp/center-face.json
python3 -B lower/h200/global_checker_center_generators.py --output /tmp/center-generators.json
python3 -B lower/h200/global_checker_center_three.py /tmp/center-trace.json --output /tmp/center-orbits.json
python3 -B lower/h200/global_checker_center_three_lean.py --output /tmp/CenterThree.lean
cmp /tmp/CenterThree.lean lean/Fto/Lower/CenterThree.lean
cd lean
lake build Fto.Lower.CenterThree
lake env lean Fto/Lower/CenterThreeCorrection.lean
lake env lean Fto/Lower/CenterKernelCapacity.lean
lake env lean Fto/Lower/CenterKernelGenerators.lean
```

The kernel census and subgroup order are computational checks. The Lean
capacity theorem assumes the native inventory cardinalities. The concrete
three-cycle witness and correction theorems are kernel-checked. No global
coverage or 24-turn lower bound follows.
