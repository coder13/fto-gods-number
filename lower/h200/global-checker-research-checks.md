# Local checks on mixed entries and candidate exclusion

These experiments do not establish a global 23-turn bound or a 24-turn
counterexample. No GPU or rented machine was used.

## Distinct entries

For the B-face subgroup, the native full-site BFS has 933,120 elements,
and exactly 32 lie outside radius 10. For a target with coordinate x,
each aligned entry d tests the coordinate d*x. Right multiplication by x
is injective. Consequently at most 32 distinct entries can all miss this
particular target. Any 33 distinct aligned entries with ten turns left
therefore cover the whole block. The [Lean theorem](../../lean/Fto/Lower/GlobalCheckerManyEntries.lean)
proves the general finite-list statement and its transfer to solutions.
It assumes a complete miss list and valid transfers for the entries.
It does not establish that any block has 33 entries.

The [two-entry test](global-checker-mixed-offsets.md) is much more useful
when entries are scarce. There are 145 unsafe relative actions for two
radius-10 entries, including only the identity among zero-edge actions.
The [packed certificate](../../lean/Fto/Lower/GlobalCheckerMixedProducts.lean)
checks the 1,024 miss-product identities. Its association with the native
enumeration is checked by the generator, and completeness of the miss
list remains a separate obligation. The expanded matched sample retained
29,078 mixed blocks after subtracting 910 overlaps from 29,988 additions.
These are relative to the tested subset. Historical global overlap remains
unknown.

## Local move pruning

The [rewrite proof](../../lean/Fto/Lower/GlobalCheckerMoveRewrite.lean)
checks that native scrambles 0189018 and 10981 have the same site map.
The [benchmark](global_checker_move_pruning.py) checks all conjugates and
inverses in the 576-action symmetry group and counts the resulting
normal scrambles by a finite automaton. There are 96 distinct length-seven
patterns. At depth 23, eliminating them removes 0.00202482% of normal
scrambles. A fixed-first-turn depth-seven test counted 5,452,726 distinct
labelled site permutations before the rewrite and 5,452,720 after it.
The measured times ranged from 3.01 to 3.24 s before and 2.74 to 3.19 s after. A single timing pair does
not establish a speed gain. The fixed-prefix result concerns this subtree
and is not a global count of distinct states. A removed scramble has a
shorter unrestricted representative, so the rule is safe for unrestricted
distance search. The conjugate identities are checked in the native model.

Reproduce with `python3 -B global_checker_move_pruning.py --bench`.
The [recorded output](results/global-checker-move-pruning.json) includes
the exact depth counts.

The Pi shortlex rules were also tested against the existing grammar.
The [selected rules](results/global-checker-shortlex-rules.json) retain
656 identities whose left sides are normal and whose replacements decrease
the project's face-first shortlex order. The other proposed rules were
excluded because they are non-normal or do not decrease that order.
The [checker](global_checker_shortlex.py) verifies every retained
full-site identity and counts accepted scrambles with an automaton.
The reduction is 2.04% at depth 18 and 2.76% at depth 23.
In the fixed-first-turn depth-seven test, distinct labelled permutations
fell from 5,452,726 to 5,420,242. Timings were 2.59 s and 2.62 s.
This sample establishes no runtime benefit. Equal-length replacements
are safe for unrestricted shortest search because each decreases the
well-founded face-first shortlex order. Ordered commutations also
decrease that order.

Reproduce with `python3 -B global_checker_shortlex.py --bench`.
[Recorded results](results/global-checker-shortlex-bench.json) include
the full depth counts. These are counts of scrambles, and the benchmark
counts distinct permutations only within the selected subtree.

## Candidate-specific SAT

The [CNF encoder](global_checker_candidate_sat.py) uses the 60-site
regular colouring, all 12 solved frames, and an identity padding move.
A single variable selects each turn. Guarded bit equalities implement
its site permutation. Same-coloured centres share a value. The encoding
therefore represents solutions of length at most the requested depth.
It has no heuristic pruning or symmetry restriction.

For the 24-turn construction 57a4ad96d67ca73d628b6da0, the depth-23
instance has 5,011 variables and 155,880 clauses. Its construction was
replayed in both physical models. The encoder passed 192 one-turn/frame
controls, a known 23-turn assignment, a small SAT solution replay and
a depth-zero UNSAT control. Z3 timed out after eight seconds on the
candidate. This gives no distance exclusion or independently checked
UNSAT proof. A future UNSAT result would need a checked proof trace and
a verified encoding linkage before it could certify a lower bound.

Reproduce the bounded test with
`python3 -B global_checker_candidate_sat.py --solve-seconds 8`.

## Exact join pilot

The [pilot](global_checker_screen_pilot.py) runs the existing complete
11+12 join on a deterministic subset of 72 of 416,888 edge groups.
The candidate has 16 normalized orientations. Two runs visited
160,319,978 left arrivals and 130,717,196 right arrivals. The joins took
44.39 s and 31.11 s on two CPU threads. The second candidate run took 53.35 s
including setup, followed by the verified 23-turn positive control, with about
1.25 GB native RSS for the candidate. The verified receipt has status
partial. The sample found no solution. Extrapolating by group count gives
about 50 to 71 hours on this machine and configuration, with substantial
uncertainty from unequal bucket work, load and early positive exits. The sample covers about
0.0173% of the edge groups. It cannot exclude any full-target solution.

Reproduce with `python3 -B global_checker_screen_pilot.py --control`.
The optional control replays a known 23-turn solution from the selected
group. The pilot has a five-minute limit including setup. It saves no
large temporary files. A complete negative run and independent proof
verification would still be needed for a distance-24 claim.
