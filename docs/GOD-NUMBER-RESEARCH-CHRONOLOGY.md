# Regular FTO research chronology

This is a record of the progression toward a 23-turn proof and the evidence behind the runtime estimates. The [timing reconstruction](road-to-23/evidence.md) separates the cost of one search per body from the estimate after symmetry reduction. The later measurements change both the workload and the hardware.

## 1. Establish the puzzle and the bounds

Regular FTO uses interchangeable centers of the same color, free whole-puzzle rotations, and one move for either direction of an outer-face turn. A 23-turn position was verified by independent native and geometric models, with a computer-assisted exclusion through 22. The project also has a conditional, computer-assisted global upper bound of 32. The working interval remains **23–32**.

The [23-turn exclusion writeup](research-evidence/fto-23-exclusion.md) records the checked positions. The repository contains the [32-turn proof scope](../upper/STATUS.md), [Lean statement](../lean/Fto/Run32.lean), and [body census](../lower/h200/BODY_CENSUS.md). A 23-turn solution for a particular position establishes an upper bound for that position. A search timeout establishes no lower bound.

## 2. Replace the naive state walk with projections and symmetry

A fixed frame has 239,500,800 even edge permutations, 369,600 assignments on each center side, and 11,520 legal corner arrangements per body. The [census](../lower/h200/BODY_CENSUS.md) checks the product and the symmetry counts. Identifying free rotations leaves 31,408,133,379,194,880,000,000 positions. The project's 576 actions give 654,336,112,126,691,174,304 position classes. Stabilizers vary, so dividing every set by 576 is unsafe.

A body fixes edges and both center sides. A slice fixes one center side. The research split a body into corner rows and a slice into edge and opposite-center assignments. This exposed opportunities for shared work. It did not itself produce a complete partition with priced solutions.

## 3. Explore constructive routes and checkerboard runs

The two alternating face sets each generate structured subgroups. A run is a consecutive sequence on one side. The team used priced subgroup paths, symmetry, aligned entrances, and corner-action tables to turn one checked route into many witnesses. The [research map](research-evidence/research-map-2027-01-01.csv) records ideas, tests, and outcomes, including failed routes.

The [review](review/REVIEW.md) reports a six-run construction on 552,960 frozen starts. It reached 455,252 within 23 turns. Four selected bodies became complete after extra openings and direct repair. These are local successes. The six-run-only counting obstruction in the review shows that a fixed run pattern cannot cover every position. Extra turns and repair must be charged inside the same 23-turn budget.

## 4. Credit distinct families and test the GPU pipeline

The A40 pipeline generated and verified selected lists. A warm panel took 21.677 seconds. Early volume estimates credited only selected families, and repeated edge classes made it unsafe to multiply that yield indefinitely. The initial one-owner accounting allowed at most one source per free edge class.

The [sustained A40 report](research-evidence/a40-sustained-report.md) records 18 completed rounds, 2,589.72 measured round-seconds and 2,877.13 seconds of recorded wall time. Its scoped, deduplicated symbolic bound was 66,475,951,202,836,673 classes. The 16-round inventory audit found 414,834 free edge classes, all reserved or credited. A straight line at the observed rate suggested 9.83–10.93 months, but the inventory was exhausted. Those figures do not predict completion.

## 5. Reserve two turns and revisit the same edges

The [two-turn analysis](research-evidence/two-turn-volume-report.md) took the same twelve selected lists and added alternate endings. After excluding previously reserved free edge orbits, its conditional symbolic volume rose to 23,161,064,668,763,750 distinct full classes within its comparison. This was about 17.99 times the earlier panel credit. The analysis needed 28,252 equivalent panels at that yield.

At 31.86 illustrative seconds per panel, the 720-hour budget would require over 34.73% of the panel volume to be genuinely new, including checks and final gaps. That time added separately measured GPU and CPU stages. No combined production pipeline or sufficient supply of distinct panels was demonstrated. The 4–5 month idea was a throughput hypothesis, not a verified schedule.

## 6. Measure overlap and the cost of the last gaps

The [CPU family benchmark](research-evidence/cpu-family-report.md) tested repeated-edge folds with exact accounting and sample replay. Its selected folds credited 15.25–20.94 trillion classes in 53–73 seconds each. The folds were deliberately eligible, and overlap between all folds and the historical inventory was not reconciled. CPU rates cannot substitute for A40 rates.

The [local costed experiments](../lower/h200/overnight-guided-two-run/README.md) then tested one fixed edge and named palette with all opposite palettes and corners. Depth seven reached 457,164,953 of 4,257,792,000 states within 23. Depth eight reached 1,445,520,834. The all-move transport and repeated kernel tests report exact scoped increments and costs. None completes a named slice. A projected edge-and-one-palette calculation reached all but 221 edge permutations in one case while ignoring corners and opposite centers.

The frozen edge kernel generates the entire fixed bucket when cost is ignored. Its costed ball is much smaller. For the tested edge and named palette, direct arrival costs at least 11 moves by the depth-ten projection census. At most 712,217 positional actions fit in the remaining 12 moves. This restricted prefix-then-kernel route needs at least 5,979 distinct seeds even with no overlap. The [capacity calculation](../lower/h200/overnight-guided-two-run/return-transports/kernel-ball-bound.json) does not rule out other routes.

## 7. What the runtime estimate still needs

A defensible full-proof forecast needs a constructive coverage rule for every symmetry class, including nonfree cases, an exact ownership rule across all families, a costed way to close every remaining gap, and a held-out end-to-end measurement including generation, verification, storage and merge. The historical panel arithmetic alone supplies none of these guarantees. No finite completion time is established by the current pipeline.

The archived [evidence manifest](research-evidence/manifest.json) records hashes of the report snapshots and the source workspace names. Links inside those snapshots refer to their original workspaces and may require the original artifacts. The [review](review/REVIEW.md) gives a broader account of the worker approaches and their limitations.

## 8. Chalkboard trial

The local Chalkboard run on team `fto` used Ada and Bo in run
`3aad25a90bd7`. Ada proposed a constructive test and Bo challenged its scope.
The discussion identified the need for a common goal frame when intersecting
projected word sets. It also suggested an exact quotient-distance test as a
possible obstruction. A quotient distance above the budget can exclude a full
state, while a smaller value cannot certify it.

The trial produced no full-state certificate or new global bound. Its recorded
usage was 15,047 tokens. Chalkboard preserves named Pi sessions, tool receipts
and a shared discussion, which is useful for handoff. The trial gives no
evidence that it improves mathematical discovery over the existing direct Pi
workflow. Use it selectively for a named discussion and keep direct research
and independent checks as the default. The local registry contains the
discussion and evidence under the run ID above.

## 9. Price corrections after transport

For one frozen source edge, a costed ball of edge-identity loops gives at most
712,217–721,665 positional actions per arrival across the 24 named palettes
with twelve moves left. At least 5,900–5,979 arrivals per bucket are needed
even before overlap. This excludes only the restricted arrival-then-loop rule.

A [destination-local correction test](../lower/h200/overnight-guided-two-run/README.md#destination-local-corrections-after-one-move)
added 9,048,085 distinct fixed-frame states within 23 across 24 routed targets,
including 1,148,900 within 22. It charged the source, transport and correction
moves. The native pass took 12.52 seconds, with source generation and rebuilding
separately costing about 1,323 and 66 seconds. Independent dual replay checked
64 paths and a physical inverse-route audit recovered all 56 positive controls.
The result covers a small subset of those targets and supplies no global
novelty or completion estimate.

The [edge-map audit](../lower/h200/overnight-guided-two-run/README.md#random-source-edge-reach)
also prices random source selection in an optimistic edge-only model.
The 4,608 maps have 864/77 colliding pairs per uniform even input on average.
At the cardinality minimum of 51,975 independent random source edges, expected
edge reach is only 63.06%–63.21%. The model ignores center compatibility,
move costs and full-state coverage, so this supplies no completion forecast.

## 10. Test the center compatibility of transported families

Edge-only covering can look much stronger than full-body covering. A
[two-pin symbolic test](../lower/h200/overnight-guided-two-run/README.md#center-projections-of-the-transport)
found 2,592 source cosets whose 4,608 images cover the edge projection.
Each has 1,814,400 source edges. It ignores opposite centers and corners.

With one move and the frozen destination corrections of costs 0, 4 and 5,
a single named source palette reaches only 183,900 of 369,600 opposite
palettes. Even using all 24 named source palettes, 18 targets retain the
same 48 missing opposite palettes in the current coordinates. Six targets
have a same-side route. The [independent physical audit](../lower/h200/overnight-guided-two-run/return-transports/center-source-audit.json)
checks all 864 missing target/palette pairs and a complete forward union for
one target. Source cost, edges and corners were unrestricted in this
projection. The obstruction is specific to these routes and selected sources.

Two additional source palettes suffice to repair the missing center projections
under the same route. The [center-only repair](../lower/h200/overnight-guided-two-run/return-transports/center-repair-audit.json)
replays all 864 pairs. It requires source solutions of at most 22, 18 or 17
moves, depending on the final segment. The exhaustive candidate scan shows
one added palette can cover at most 480 of the 864 pairs. This is a
projection result. No edge or corner coverage, or source-slice solution, follows.

The [canonical-word count](../lower/h200/overnight-guided-two-run/return-transports/center-word-bound.json)
also bounds full-state coverage. At depth 20 the maximum across all 369,600
balanced side palettes is 78.41% of the population of a complete side slice.
At depth 21 this counting test no longer rules any slice out. The
[cheaper center repair](../lower/h200/overnight-guided-two-run/return-transports/center-repair-no-kernel-audit.json)
uses ranks 2646 and 3258 and one move per missing pair, leaving 22 moves for
the source. Both are unproved full-state obligations. The earlier repair
using ranks 2303 and 29 cannot supply all its assigned rank-29 fibers at 17
moves by the word-count bound, so the cheaper route is the relevant one.

The [control-distance check](../lower/h200/overnight-guided-two-run/return-transports/control-palette-distance.json)
places the two cheaper source palettes five and six moves from the nearest
symmetry image of the 23-turn control in the center projection. It replays
full states in those slices with conditional lower bounds of 18 and 17 moves.
This supplies no matching upper bound.

## 11. Price the missing center fibers

The 864 missing target center pairs can be routed through two larger
whole-side source palettes. The [two-move census](../lower/h200/overnight-guided-two-run/return-transports/center-two-move-cover.json)
enumerates all 225 distinct center actions of length at most two, using both
side orientations and all 576 symmetries. No single source covers more than
504 holes. Ranks 2303 and 29 cover all 864, conditional on proving both
full source slices within 21 moves. Independent physical center replay checks
all routes, with 96 one-move and 768 two-move tails. Export, native census and
replay took approximately 6.7, 2.1 and 6.6 seconds on the Mac.

A mixed option uses rank 2303 within 21 and rank 3258 within 22.
The [mixed replay](../lower/h200/overnight-guided-two-run/return-transports/center-mixed-move-audit.json)
assigns 432 targets to each source, with 480 one-move and 384 two-move
tails. The [control-distance audit](../lower/h200/overnight-guided-two-run/return-transports/control-source-slice-distance.json)
finds that ranks 2303, 29 and 3258 are five center moves from a symmetry
image of the 23-turn control, and rank 2646 is six. Conditional on the
control's depth-22 exclusion, the former slices contain states requiring
at least 18 moves and the latter one at least 17. These are lower bounds
on the worst state in each slice, with no matching upper proof.

A smaller unit fixes both center palettes and leaves edges and corners free.
The [one-move audit](../lower/h200/overnight-guided-two-run/return-transports/fiber-neighbor-audit.json)
found 13,824 distinct source orbits for 864 targets. With two moves the
[direct-digit audit](../lower/h200/overnight-guided-two-run/return-transports/fiber-two-move-direct-audit.json)
checked all 194,400 routes against all 576 symmetries. Of 193,686 source
orbits, 192,980 reach one target and 706 reach two. The 586 distinct
two-target edges form 449 components, including 320 isolated targets.
A matching of 248 edges attains the sum of the component-wise floor-halves,
so the minimum source-fiber count for this restricted rule is 616.
The [physical replay](../lower/h200/overnight-guided-two-run/return-transports/fiber-two-move-replay.json)
checks all 864 transports and inverses. The chosen cover can be read as
248 source fibers requiring a 21-move proof for 496 targets, plus 368 targets
requiring a direct 23-move proof. A fixed center-pair fiber contains
2,759,049,216,000 edge/corner states under the project model. None of these
source proofs is supplied by this census. The two whole-side slices are
a different, stronger kind of obligation. No global runtime follows.

Reproduce from `lower/h200/overnight-guided-two-run` with the generated
center inputs from the preceding sections.

```sh
python3 -B return-transports/fiber_neighbors_export.py
return-transports/fiber_neighbors return-transports/center-codes.bin return-transports/fiber-actions.bin return-transports/fiber-moves.bin return-transports/fiber-targets.bin return-transports/fiber-neighbors.bin
python3 -B return-transports/audit_fiber_neighbors.py
python3 -B return-transports/fiber_neighbors_export.py --two
return-transports/fiber_neighbors return-transports/center-codes.bin return-transports/fiber-actions.bin return-transports/fiber-moves-two.bin return-transports/fiber-targets.bin return-transports/fiber-neighbors-two.bin
return-transports/audit_fiber_neighbors_two return-transports/center-codes.bin return-transports/fiber-actions.bin return-transports/fiber-moves-two.bin return-transports/fiber-targets.bin return-transports/fiber-neighbors-two.bin
python3 -B return-transports/fiber_neighbor_cover.py
python3 -B return-transports/audit_fiber_two_cover.py
python3 -B return-transports/center_two_move_export.py
return-transports/center_two_move_cover return-transports/center-codes.bin return-transports/center-two-move-actions.bin return-transports/center-two-move-same.bin return-transports/center-repair-holes.bin > return-transports/center-two-move-cover.json
python3 -B return-transports/audit_center_two_move.py
python3 -B return-transports/audit_center_two_move.py --mixed
python3 -B return-transports/control_source_slice_distance.py
```

## 12. Extend the center-fiber routes to three moves

The [three-move census](../lower/h200/overnight-guided-two-run/return-transports/fiber-three-move-cover.json)
uses 2,913 distinct center actions through length three. It examines
2,516,832 routes for the 864 missing center pairs. The routes lead to
2,456,342 canonical source fibers. A source reaches at most four targets.
The greedy selection uses 343 source fibers, of which 342 require a
20-move full-state proof and one requires a 21-move proof. The
[physical replay](../lower/h200/overnight-guided-two-run/return-transports/fiber-three-move-replay.json)
checks every assigned route and inverse. The
[direct-digit audit](../lower/h200/overnight-guided-two-run/return-transports/fiber-three-move-direct-audit.json)
checks all routes against the 576 symmetries.

The [independent dual audit](../lower/h200/overnight-guided-two-run/return-transports/fiber-three-dual-audit.json)
checks 2,513,934 distinct source-target incidences. Its nonnegative target
weights sum to 292 times the scale and no source has weight above the scale.
Thus any cover by this restricted set of source fibers needs at least 292.
The gap between 292 and 343 remains open. These are center transports with
edges and corners unrestricted. They supply no full-state source proofs.

## 13. Reconcile the full depth-seven transfer

The [all-target union](../lower/h200/overnight-guided-two-run/transfer-depth7-audit/union-all-audited.json)
uses all 16 moves and all 24 named targets. It contains 39,148,053 distinct
states within 23 moves, including 9,430,206 within 22. None overlaps the
source bucket. The output key includes target, edge, opposite palette and
corner. The route census has no source-body returns and each target palette
has a trivial stabilizer. The [held-out replay](../lower/h200/overnight-guided-two-run/transfer-depth7-audit/heldout.json)
checks all 56 available transported samples with both replay models.
The native union took 11.58 seconds and a separate run peaked at
424,804,352 bytes of memory. Route export took 4.01 seconds, the depth-seven
source generation 134.31 seconds, and its verification 22.65 seconds.
The fixed source bucket has 457,164,953 states within 23 out of
4,257,792,000. The 24 destination buckets each gain between 1,536,836 and
1,772,996 states within 23. These counts are scoped to this source and
these destinations. They do not establish global novelty or a completion time.

## 14. Bound uniform source-fiber solutions

A fixed pair of center palettes leaves 239,500,800 legal edge permutations
and 11,520 corner configurations in this model. Its full fiber therefore
contains 2,759,049,216,000 states. A fixed tail transports the whole fiber
bijectively. A uniform source proof within the remaining budget must cover
every one of those states.

For a necessary bound, reduce any move word using order three on each face
and commutation of opposite faces. This gives a normal form in the free
product of four copies of C3 × C3, with single turns costing one and
opposite-face double turns costing two. Each such word from any of the
12 solved frames gives at most one full state. Additional puzzle relations
can only reduce the number of distinct states.

Let E_n count these normal forms at each center-pair endpoint. Let A sum
the 16 single-turn actions and B sum the 16 opposite-face double actions.
The generating function obeys

\[
\big[(1+2t+13t^2+12t^3-12t^4)I-(t+t^2)A+t^2B\big]E(t)
=(1+t-2t^2)^2 E_0.
\]

The [short-word audit](../lower/h200/overnight-guided-two-run/return-transports/audit_center_word_recurrence.py)
checks the recurrence by explicit enumeration through depth four.
The native calculation uses all 237,227,020 center-pair symmetry classes.
Its [75-minute run](../lower/h200/overnight-guided-two-run/return-transports/center-word-fiber-fast-run.log)
matches an independent weighted total of spherical normal-form words.

The [candidate audit](../lower/h200/overnight-guided-two-run/return-transports/center-word-all-sources-verified.json)
finds at most 2,183,849,343,536 words through depth 20 for any of the
2,456,342 candidate source fibers in the three-turn route census.
Every candidate falls below the full-fiber population. All 2,322,432
three-turn routes are therefore excluded as uniform 20-turn source
proofs. The [global barrier audit](../lower/h200/overnight-guided-two-run/return-transports/uniform-fiber-barrier.json)
also sums the maximum count at each depth through 19. The resulting
374,906,636,186 is below the population of any full center-pair fiber.
This excludes every fixed tail of four or more turns at total budget 23.

Consequently only tails of at most two turns remain in this uniform
whole-fiber routing scheme for the 864 targets. The matching from section
11 certifies a minimum of 616 routing obligations. It does not prove
those obligations solvable. The [stabilizer audit](../lower/h200/overnight-guided-two-run/return-transports/uniform-fiber-cover-price.json)
finds all 616 selected source fibers have trivial stabilizer. They contain
1,699,574,317,056,000 distinct full-state project orbits, with 248 fibers
requiring a 21-turn proof and 368 requiring a 23-turn proof. This is an
obligation count, not a measured runtime. State-dependent tails and finer
partitions remain outside the barrier.

Reproduce the counter from the generated center inputs in the preceding
sections. The supervised run has a 05:45 local deadline and a memory guard.
For a later reproduction, review and adjust that deadline before running.

```sh
python3 -B return-transports/fiber_neighbors_export.py --three
return-transports/fiber_neighbors return-transports/center-codes.bin return-transports/fiber-actions.bin return-transports/fiber-moves-three.bin return-transports/fiber-targets.bin return-transports/fiber-neighbors-three.bin
python3 -B return-transports/fiber_three_move_cover.py
python3 -B return-transports/audit_fiber_three_dual.py
python3 -B return-transports/center_word_fiber_export.py
python3 -B return-transports/center_word_all_sources.py
python3 -B return-transports/run_center_word_fiber_bound.py
python3 -B return-transports/analyze_center_word_all_sources.py
python3 -B return-transports/audit_uniform_fiber_barrier.py
python3 -B return-transports/price_uniform_fiber_cover.py
```

## 15. Price the routing with nontrivial stabilizers

The previous selected cover uses only trivial center stabilizers. The
[complete stabilizer census](../lower/h200/overnight-guided-two-run/return-transports/fiber-two-stabilizers.json)
checks all 193,686 two-turn candidate source keys. Of these, 60 have
stabilizer two and each reaches one target. They reach 52 targets in total.
The remaining keys have trivial stabilizer.

For a stabilizer of order two, Burnside gives the number of full-state
project orbits as half the sum of the fiber population and the number
of fixed states. The edge fixed count is the number of even conjugators
between the site and color permutations on 12 edges. The corner fixed
count is checked over all 11,520 legal corner configurations. Their
product gives the fixed full-state count under the model.

The [weighted routing](../lower/h200/overnight-guided-two-run/return-transports/uniform-fiber-weighted-price.json)
minimizes the number of full-state project orbits among uniform routes
with tails of at most two moves. It uses exact matching recursion on the
586 possible target pairs and the cheapest singleton for each target.
The minimum is 1,655,429,543,165,952 orbits. The
[route replay](../lower/h200/overnight-guided-two-run/return-transports/uniform-fiber-weighted-replay.json)
checks all 864 transports. The selected 616 source fibers include 280
that require solutions within 21 moves and 336 within 23. This objective
counts obligations. It does not establish that any of the source fibers
have those solutions or price a way to prove them.

The earlier 1,699,574,317,056,000 figure describes a different feasible
cover. The weighted route reduces the orbit count by using some
order-two stabilizers, at the cost of more stringent source budgets.

Reproduce after generating the two-turn inputs and building the native
programs.

```sh
return-transports/fiber_stabilizers return-transports/center-codes.bin return-transports/fiber-actions.bin return-transports/fiber-neighbors-two.bin > return-transports/fiber-two-stabilizers.json
python3 -B return-transports/price_fiber_routes_weighted.py
python3 -B return-transports/audit_fiber_two_cover.py --weighted
```

## 16. Reconcile the weighted obligations and test recursive transfer

The [inventory intersection](../lower/h200/overnight-guided-two-run/return-transports/uniform-source-inventory.json)
credits 187,971 distinct project orbits from the existing packed fixed-edge
ledger within the selected source budgets. The explicit panel contributes
none. The [independent inverse audit](../lower/h200/overnight-guided-two-run/return-transports/uniform-source-packed-audit.json)
links all 187,971 raw credits to the direct depth-eight ledger or a
costed transport from the separately audited cheap ledger. It finds
176,929 direct and 11,042 transported credits, with none unresolved.
The native audit took about 5.2 seconds after input generation. The
ledger construction and model remain premises. The remaining
1,655,429,542,977,981 orbit obligations are not a runtime prediction.

The [recursive barrier](../lower/h200/overnight-guided-two-run/return-transports/recursive-uniform-barrier.json)
checks all 4,480 one-move routes from the 280 selected sources that need
a 21-turn proof. They lead to 4,219 distinct neighboring fibers. Every
neighbor has fewer than 2,759,049,216,000 normal-form words through
depth 20, with a maximum of 2,045,667,967,590. A longer fixed tail would
require a uniform proof within 19, excluded by section 14. These 280
sources cannot be reduced further by a positive-length fixed-tail
whole-center-pair transfer. State-dependent tails and finer partitions
are still possible.

The inventory script requires the review panel and the generated packed
ledgers. Set `FTO_REVIEW` and `FTO_PROJECT` when they are outside the
default locations. Large generated ledgers are not included in this
source directory. The native audit takes the model, actions, fixed body,
depth-eight ledger, cheap ledger and generated query file in that order.

The expanded inventory also checks six explicit archives containing 45,181
rows and finds no additional matches. All 187,971 packed credits lie in
the 23-budget fibers. None of the 280 21-budget fibers has a credit in
these inventories. The [budgeted price](../lower/h200/overnight-guided-two-run/return-transports/uniform-fiber-weighted-price.json)
splits the obligations into 728,389,006,589,952 orbits at 21 moves and
927,040,536,576,000 at 23 moves.

The [throughput threshold](../lower/h200/overnight-guided-two-run/return-transports/uniform-proof-time-threshold.json)
asks what an individual-state solver would have to sustain for this
restricted route alone. At 120 days it would need about 159.7 million
new verified orbits per second. At 150 days it would need about 127.7
million per second. No measured full-proof rate supports either number.
A symbolic proof could cover many states per operation, so these
thresholds do not bound all proof methods. They do not estimate the
completion time of the full puzzle.

## 17. Test sensitivity to the cost of shorter proofs

The [budget sensitivity](../lower/h200/overnight-guided-two-run/return-transports/uniform-fiber-budget-sensitivity.json)
solves the weighted routing problem under hypothetical per-orbit costs for
21-, 22- and 23-turn proofs. When 21-turn proof effort is 1.25 to 1.75
times 23-turn effort and 22-turn effort equals 23-turn effort, the
616-source route remains optimal in the tested cases. At twice the
23-turn effort, the 864 direct source fibers are preferred.

This comparison assumes a constant cost per individually proved orbit
within each budget. Those costs have not been measured. It demonstrates
why minimizing the number of source fibers or even the number of
full-state orbits alone does not determine the fastest proof.

## 18. Check the entire candidate inventory

The [candidate-wide archive audit](../lower/h200/overnight-guided-two-run/return-transports/uniform-all-candidate-inventory.json)
checks all 193,686 possible two-turn source fibers. It finds 188,001
distinct credited project orbits. Of these, 30 are explicit guard-slice
words replayed in both models and 187,971 come from the previously audited
packed ledger. The fixed-edge ledger contributes to 48 center fibers.
The additional 30 words lie outside the earlier selected cover.

The [remaining-cost optimization](../lower/h200/overnight-guided-two-run/return-transports/uniform-fiber-remaining-optimum.json)
subtracts eligible credits before matching. The minimum remaining count is
1,655,429,542,977,951 orbits. Its [replayed route](../lower/h200/overnight-guided-two-run/return-transports/uniform-fiber-remaining-replay.json)
uses 292 source fibers at 21 moves and 324 at 23 moves. Compared with the
earlier selected route, the optimization saves only 30 orbits while requiring
12 more stringent source proofs. The count objective therefore gives little
reason to prefer it when the proof costs are unknown.

Reproduce with the generated ledgers and review panel available.

```sh
python3 -B return-transports/audit_all_candidate_inventory.py
python3 -B return-transports/price_fiber_budget_sensitivity.py --remaining
python3 -B return-transports/audit_fiber_two_cover.py --remaining
```

## 19. Count every possible 20-move whole-center source

The [global capacity count](../lower/h200/overnight-guided-two-run/return-transports/center-word-cumulative-verified.json)
enumerates all 237,227,020 center-pair orbits under the 576 goal symmetries.
For each pair it counts graph-product normal forms through 20 moves ending
at one of the 12 goal center pairs. These counts upper-bound the number of
distinct full states solvable from that pair, since different words can
represent the same full state. A full center-pair fiber contains
2,759,049,216,000 states. Only 10 center-pair orbits, comprising 3,024 raw
pairs, reach that word-count threshold. Their maximum count is
3,417,397,324,081. The native run took 2,640 seconds and its weighted total
matched the independent free-product series. All 2,456,342 prior candidate
query counts matched byte for byte. Explicit short-word enumeration also
checked the cumulative recurrence through depth four.

A fixed three-move transfer into a uniformly 20-move-solvable full fiber
can therefore reach at most 3,024 × 2,913 = 8,808,912 raw center pairs,
or 0.00645% of the 136,604,160,000 possible pairs. This is an upper bound
that ignores collisions between neighborhoods. It does not prove any of
the ten source fibers solvable, and does not exclude shorter transfers,
state-dependent transfers, or finer partitions. It strengthens the
whole-fiber restriction in section 14 without giving a full-proof time.

The count uses the existing center codes, symmetries, moves and goal
exports. With those generated inputs available, run

```sh
c++ -O3 -std=c++17 return-transports/center_word_fiber_cumulative.cpp -o return-transports/center_word_fiber_cumulative
python3 -B return-transports/audit_center_word_cumulative.py
python3 -B return-transports/run_center_word_fiber_cumulative.py
python3 -B return-transports/verify_center_word_cumulative.py
```

The supervisor has a local wall-clock deadline and a memory-pressure stop.

## 20. Measure the exact neighborhood of the ten eligible sources

The [second pass](../lower/h200/overnight-guided-two-run/return-transports/center-word-capacity-routes-verified.json)
identified the ten source representatives. It took 2,609 native seconds
and reproduced the cumulative query output byte for byte. The union of
their at-most-three-move neighborhoods contains 10,476 center-pair orbits,
or 6,016,896 raw center pairs. This is 0.004405% of the 136,604,160,000 raw
pairs. The calculation enumerates all 2,913 projected move actions through
three turns, canonicalizes under all 576 symmetries, and uses stabilizers
to count raw pairs. The union removes overlap between source neighborhoods.

The [sticker-model audit](../lower/h200/overnight-guided-two-run/return-transports/center-word-routes-physical-audit.json)
checks the ten source orbit sizes and 80 deterministic routes against the
independent sticker representation. No full-state source is proved solved
by this test. Even if every eligible source were uniformly solvable within
20 moves, a fixed tail of at most three moves into one of those sources
could cover only the reported center pairs. Other budgets, state-dependent
tails and finer partitions remain open. This does not estimate the time
for a complete God’s-number proof.

After building the native programs with the parent `build.sh`, and with the
generated center inputs available, reproduce the second pass and audits.

```sh
python3 -B return-transports/run_center_word_capacity_routes.py
python3 -B return-transports/analyze_center_capacity_routes.py
FTO_PROJECT=/path/to/lower/h200 python3 -B return-transports/audit_center_capacity_routes.py
```

The supervisors default to the original overnight stop times. For a later
reproduction, set `FTO_STOP_AT` to a future local ISO timestamp before
running either supervisor. The memory-pressure stop remains active.

A subsequent [full sticker-model audit](../lower/h200/overnight-guided-two-run/return-transports/center-word-routes-full-physical-audit.json)
checked all 29,130 representative routes, rather than only the 80-route
sample. Every canonical projection and all ten source orbit sizes matched.
Run the same audit with `--all` for the full check.
