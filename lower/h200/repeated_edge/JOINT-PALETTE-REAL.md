# Joint corner and palette gate on archived prefixes

This CPU experiment compares the existing 16-symmetry projection gates with
the additional joint corner/palette distance table. It uses 12,535 archived
solved states from 663 bodies and three depth-15 prefixes per state. One is
the recorded solution prefix, and the other two replace its last one or three
moves with deterministic legal turns. Search is bounded to depths 15–18.
Both sides use identical starts and DFS order. Three runs per configuration
alternate in a fixed order. Python checks 128 native gate outputs and checks
the known suffix bound on sampled exact prefixes.

The median was 2.559 s for the baseline and 1.808 s with the joint gate
(1.42×). The depth-17 node count fell from 4,094,604 to 1,838,204.
These are warm CPU search timings on a biased set of known solutions and
perturbations. They do not measure GPU throughput, complete-family closure,
new globally covered positions, or a full-search speedup. Setup includes
building the baseline tables and compiling the benchmark, and excludes
generation of the prebuilt joint bundle. See the JSON for individual runs,
hashes, setup and total times.

From the repository root, generate a fresh bundle and run

```sh
python3 -B lower/h200/global_checker_corner_palette.py --bundle /private/tmp/fto-joint-palette-bundle-new --output /private/tmp/fto-joint-bundle-new.json
python3 -B lower/h200/repeated_edge/joint_palette_real_bench.py /private/tmp/fto-joint-palette-bundle-new lower/h200/repeated_edge/indexed-trace-bank.tsv.gz /private/tmp/fto-joint-real-new.json
```

The bundle must match the manifest hash recorded in the report to reproduce
the exact experiment. Outputs must be fresh paths.

## Gate order and frozen target bodies

The optional `--order-test` measures baseline, baseline-first joint, and
joint-first baseline in interleaved order. On the same 37,605 starts the median
times were 2.398 s, 1.658 s and 0.988 s respectively. Both gated orders
visited identical nodes. This 2.43× ratio applies only to this bounded,
warm CPU DFS. Results are in `joint-palette-order.json`.

A separate test scans every corner of every 64th body in the frozen
independent region, covering 128 bodies and 1,474,560 positions across 32
edge representatives. At remaining budget 8, the baseline passes 1,474,516
positions, the joint test passes 440,012, and their intersection is 440,003.
The joint test therefore rejects 1,034,513 baseline survivors. Nine pass
only the joint test, so both tests remain useful. At budgets 9 and 10 the
joint test rejects 56,040 and 1 baseline survivors respectively. The joint
projection diameter is 11.

The budget-8 joint mask was compared bit for bit against Global Search's
independently generated full-region mask. Three interleaved trials of each
gate order and all counts are in `joint-palette-target.json`. The target
scan measures necessary conditions only. It proves no new position solved
and is not evidence of a GPU or global runtime improvement.

To reproduce the order and target tests, first generate the bundle as above,
then run

```sh
python3 -B lower/h200/repeated_edge/joint_palette_real_bench.py /private/tmp/fto-joint-palette-bundle-new lower/h200/repeated_edge/indexed-trace-bank.tsv.gz /private/tmp/fto-joint-order-new.json --order-test
python3 -B lower/h200/global_checker_palette_masks.py /private/tmp/fto-joint-palette-bundle-new --budget 8 --masks /private/tmp/fto-joint-mask-new.bin > /private/tmp/fto-joint-mask-report-new.json
python3 -B lower/h200/repeated_edge/joint_palette_target_masks.py /private/tmp/fto-joint-palette-bundle-new /private/tmp/fto-joint-target-new.json --reference /private/tmp/fto-joint-mask-new.bin
```

For the target test, the reference is optional. The report records its hash
when supplied. Both gates use necessary lower bounds from projections.
Full-state alignment, actual witness verification and global coverage
accounting remain separate obligations.

## One common move

The optional lookahead requires a single move whose successor passes both
palette-side gates at budget k−1. At k≥2 this is necessary for a solution
within k, including a state already at a goal. The check allows all 16 moves
and therefore also admits moves a particular DFS history might forbid.

On the same panel, at budget 8 the existing baseline and joint gates admitted
440,003 positions. Requiring a common next move reduced this to 174,059.
At budget 9 the corresponding counts were 1,418,520 and 1,318,716.
At budget 7 they were 8,864 and 1,726. The native implementation passed
192 planted legal-path controls. The budget-8 joint mask still matched
the independent reference bit for bit.

This costs additional successor checks. It is a pruning experiment, with
no measured full-search speedup or newly solved positions. The saved report
is `joint-palette-lookahead.json`. Add `--lookahead` to the target-test
command to reproduce it.

## Shared successor computation

The fast lookahead caches the 288 palette images for each body and move.
The two-move pilot additionally caches distances for all two-move
continuations, then indexes them by the transported corner. On eight bodies
(92,160 positions), the baseline and joint gate followed by one common move
passed 12,642 positions at budget 8. Two common moves passed 2,790.
At budget 9 the counts were 84,596 and 57,605. The two-move test used
192 planted legal-path controls and 8,192 direct full-state controls.
The crosscheck also compares the one-move counts with the separate fast
implementation. These are necessary conditions only. The two-move test
allows all move pairs, including ones forbidden by a search history.

## Full-state fixed-prefix search

A separate CPU test searched complete eight-turn continuations from fixed
15-turn prefixes of 32 held-out actual targets, with two random prefixes
per target. It also used 31 guided prefixes from independently supplied
solutions, 62 perturbed guided prefixes, and 16 planted two-turn controls.
Both gate orders agreed on all outcomes. All 31 guided cases and all
16 controls were solved, as were two perturbed cases. The 64 random
prefixes produced no solutions. No case reached the 200,000-node cap.
Found solutions were replayed in both models. The guided cases are already
known solutions and add no unique global coverage.

The median search time was 9.88 ms baseline and 3.99 ms joint-first.
Setup took 9.81 s excluding creation of the joint bundle. These tiny,
fixed-prefix searches cannot price full target discovery or global coverage.
The raw runs, including tails and status, are in
`joint-palette-target-search.json`.

Reproduce the bounded tests from the repository root

```sh
python3 -B lower/h200/repeated_edge/joint_palette_target_masks.py /private/tmp/fto-joint-palette-bundle-new /private/tmp/fto-joint-crosscheck-new.json --stride 1024 --fast-lookahead --two-lookahead
python3 -B lower/h200/repeated_edge/joint_palette_target_search.py /private/tmp/fto-joint-palette-bundle-new lower/h200/repeated_edge/indexed-trace-bank.tsv.gz /private/tmp/fto-joint-target-search-new.json --guided upper/construct23/residual23/independent/scrambles.tsv
```

## Factored shared-prefix gate

`joint_palette_batch_gate.py` compares full-state gate evaluation with
factoring each prefix into a corner permutation and a body transformation.
For each transformed body, the cached method computes both palettes' symmetry
images once and reuses them across all 11,520 corners. Prefix corner
transitions are shared across bodies.

The default panel uses 32 frozen bodies and 16 deterministic 14- or 15-turn
prefixes, giving 5,898,240 position-prefix tests per run. Six alternating runs
matched every mask bit. The median scan times were 0.7785 s full-state and
0.1344 s cached, a 5.79× gate-scan ratio. There were 128 independent Python
transport controls. Setup was 0.95 s excluding joint bundle generation.

This is an exact necessary-gate scan, with no new solved positions. Prefixes
are random, and the comparison excludes actual solution search and GPU work.
The report retains prefix moves and body indices.

```sh
python3 -B lower/h200/repeated_edge/joint_palette_batch_gate.py /private/tmp/fto-joint-palette-bundle-new /private/tmp/fto-joint-batch-new.json
```

## Shared-root search adapter

The isolated `joint_palette_shared_search` adapter uses the cached gate at
the root and the existing joint-first full-state search for continuations.
Ten body-prefix jobs cover 115,200 target-prefix searches. Direct and cached
runs agreed on every status and returned tail, with 1,002,674 nodes per run.
No searches hit the cap. Both hits were guided controls, and both were
replayed in the native and physical models. Median times were 0.2850 s
direct and 0.2760 s cached, a 1.03× ratio. Setup was 9.62 s excluding bundle
generation. This does not justify a production change by itself.

The additional gate-union report counts distinct target positions across
prefixes. All 368,640 positions passed at least one 14-turn prefix gate.
The 349,331 passing at least one 15-turn prefix gate were already in that
union. A passing gate is a necessary condition only.

```sh
python3 -B lower/h200/repeated_edge/joint_palette_shared_search.py /private/tmp/fto-joint-palette-bundle-new upper/construct23/residual23/independent/scrambles.tsv /private/tmp/fto-joint-shared-new.json
```

## Common-move masks

For each canonical joint projected state, the mask builder records the
16 moves that decrease distance and the 16 moves that do not increase it.
The table uses four bytes per slot. The builder checked 236,613,376 arcs
and all canonical nonzero distances had a descent. The projected symmetry
action transports both masks back to the original move frame. The query
checked 16,384 transported physical arcs independently.

For remaining budget k≥2, a side at distance k allows only descending moves.
A side at k−1 allows nonascending moves. A side at distance at most k−2
allows all moves by the distance inequality. Intersecting the allowed masks
therefore tests whether a common next move can satisfy both projected
bounds. An empty intersection excludes a solution within k, assuming the
projected bounds and move transport are correct. The generic Lean statements
are in `lean/Fto/Lower/JointDescent.lean`. The concrete generated table and
its connection to the physical model are checked computationally here and
are not yet a kernel-checked Lean certificate.

On 1,474,560 frozen target positions, the mask query agreed with the
independent direct one-move lookahead counts. At budget 8 it passed 174,062
positions versus 440,012 for the separate joint bounds. At budget 9 it
passed 1,318,716 versus 1,418,520. These are necessary conditions, not solves.

An isolated full-state search comparison used 48 fixed-prefix subproblems,
including random, guided, perturbed and planted controls. At a one-million
node cap all three modes finished all 48 with identical results, 24 found
and 24 exhausted. The median of two alternating runs was 2.934 s for
joint-first, 1.838 s for full masks and 1.856 s for masks at budgets 8–9.
Node counts were 6,813,290, 3,493,146 and 4,643,942. Found paths were
replayed in both models. The mask build took about 10 s and adds about 75 MB.
These are CPU subproblem timings, with prebuilt tables. They do not measure
global coverage or GPU throughput. No new global target credit is claimed.

Reproduce with fresh paths after generating the joint bundle

```sh
python3 -B lower/h200/repeated_edge/joint_palette_descent.py /private/tmp/fto-joint-palette-bundle-new /private/tmp/fto-descents-new.bin /private/tmp/fto-descents-new.json
python3 -B lower/h200/repeated_edge/joint_palette_descent_query.py /private/tmp/fto-joint-palette-bundle-new /private/tmp/fto-descents-new.bin /private/tmp/fto-descents-new.json /private/tmp/fto-descent-query-new.json --reference lower/h200/repeated_edge/joint-palette-lookahead.json
python3 -B lower/h200/repeated_edge/joint_palette_mask_search.py /private/tmp/fto-joint-palette-bundle-new /private/tmp/fto-descents-new.bin /private/tmp/fto-descents-new.json upper/construct23/residual23/independent/scrambles.tsv /private/tmp/fto-mask-search-new.json --cap 1000000
```

### Static ratio plus common-move masks

The stronger comparison uses the independently selected 128 fixed-prefix
holdout cases from the Global Search thread. The native starting states and
previous moves are frozen in `joint-palette-ratio-holdout.hex` (SHA-256
4201c12785a21b3ba8e2e72df52d8a2362ea389994bc57a80f218a5844b31440).
Each has 12 moves remaining. The static ratio uses Pi's target149 weighted
table, with move costs 1+A and 1+B on the two sides. Their sum is at most
three times the length of any common solution. The adapted table builder
checks the weighted Bellman inequality on every reachable projected edge.
The table and mask are computational artifacts, with the existing generic
Lean mask lemma providing the logical criterion. Concrete table linkage
remains a separate obligation.

All 128 subproblems exhausted without a solution or cap. Across two runs
per mode, the median search times were 10.100 s for static ratio, 6.350 s
for ratio then mask, and 6.220 s for mask then ratio. Both mask modes
visited 14,283,212 nodes versus 24,999,422 for static ratio. The ordering
difference is small and should be treated as noisy. Sixteen separate
planted controls solved and replayed in both models in each mode.
These timings exclude the approximately 9.84 s local setup, the joint
bundle build, and the weighted table build. The mask adds approximately
75 MB. This is a CPU fixed-prefix experiment, with zero new global
coverage credited and no measured GPU speedup.

The detailed runs and input hashes are in `joint-palette-ratio-mask.json`.
The weighted builder is adapted from Pi target149 `weighted_ratio.cpp`.
With a freshly generated joint bundle and descent mask, reproduce with

```sh
python3 -B lower/h200/repeated_edge/joint_palette_ratio_build.py /private/tmp/fto-joint-palette-bundle-new /private/tmp/fto-ratio-new.bin
python3 -B lower/h200/repeated_edge/joint_palette_ratio_mask.py /private/tmp/fto-joint-palette-bundle-new /private/tmp/fto-ratio-new.bin /private/tmp/fto-descents-new.bin /private/tmp/fto-descents-new.json /private/tmp/fto-ratio-mask-new.json
```

### Weighted tight-move masks

A further experiment stored the moves with weighted deficit zero or at
most one for each projected vertex. For a move of cost c and weighted
distance d, its deficit is c + d(child) − d. The checked distance
potential makes it nonnegative. The two side costs add to three.
If the sum of the two distances is 3k minus slack, the first move's
two deficits must sum to at most slack. For slack zero or one the
intersected masks test this condition without expanding all children.
The generic statement is `lean/Fto/Lower/JointWeightedDescent.lean`.
It does not establish the concrete table linkage in Lean.

The builder checked all 236,613,376 projected arcs. The search also
checked 4,096 transported physical child distances on the holdout
and 512 on planted controls. On the same 128 subproblems, the extra
mask reduced nodes from 14,283,212 to 12,569,842, with identical
exhaustion and all planted controls replaying. The checked run's
median search times were 11.95 s for the existing ratio and ordinary
mask, 15.33 s for weighted-first and 14.81 s for ordinary-first.
An earlier run was faster with the weighted mask, so timings are
unstable. The extra 75 MB and computation have no demonstrated
end-to-end advantage. Keep the ordinary-mask version as the default
candidate. No global coverage was added.

Reproduce the additional test with

```sh
python3 -B lower/h200/repeated_edge/joint_palette_ratio_descent.py /private/tmp/fto-joint-palette-bundle-new /private/tmp/fto-ratio-new.bin /private/tmp/fto-weighted-mask-new.bin /private/tmp/fto-weighted-mask-new.json
python3 -B lower/h200/repeated_edge/joint_palette_ratio_tight_search.py /private/tmp/fto-joint-palette-bundle-new /private/tmp/fto-ratio-new.bin /private/tmp/fto-descents-new.bin /private/tmp/fto-descents-new.json /private/tmp/fto-weighted-mask-new.bin /private/tmp/fto-weighted-mask-new.json /private/tmp/fto-weighted-test-new.json
```
