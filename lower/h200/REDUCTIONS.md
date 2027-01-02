# Reduction experiments and scope

All searches here are offline. No pod is required. A positive word proves
an upper bound on one state's distance. An exhausted time limit proves
nothing about its minimum distance.

## Reusing neighbours

Let (s m) denote the state after a turn (m). If (s) has a solution
(w) of length at most 22, then (m^{-1}w) solves (s m) in at most
23 turns. For a 23-turn solution, a first turn on the same face combines
with (m^{-1}), using the order-three law. If the first turn commutes
with (m), the same combination can be made with the second turn when
it is on the same face. Each replacement preserves the full site action.
The rules are checked in `neighbor_seeds_test.py` and the basic identities
in `Fto.Lower.Neighbor`.

`neighbor_seeds.py` transports the resulting words under the 576 native
symmetries and closes under each destination body's stabilizer. The
destination closure matters because different transporters can produce
different corner rows. A length-23 word must never acquire the flag for a
word of length at most 22. A previous experimental count violated this
condition and was discarded.

The corrected scan of 1,341 source ledgers produced 26,821,664 seeded
rows out of 31,357,440 across 2,722 new canonical bodies. Seven bodies
had every row seeded. A local CPU search supplied the single missing
row of an eighth body. The actual ledgers in
`results/neighbors-20261231/` were reconstructed, checked in both models,
and compiled into eight Lean fixed-body theorems. The other rows remain
planning data. Reproduce with

```sh
python3 -B lower/h200/neighbor_seeds.py --limit 1341 --close-symmetry --commuting-prefix
bash lower/h200/verify_census.sh
```

The source ledgers are the frozen 1,341 target ledgers. Seven certificates
are reproducible using `neighbor_certificate.py SOURCE MOVE OUTPUT`.
The eighth uses `neighbor_finish.py` with a local CPU helper. All eight
can be exported with `emit_neighbor_lean.py`. A generated ledger is accepted only
after the independent replay succeeds.

## Count and coverage

`body_census.py` checks the reachability argument and Burnside counts
described in `BODY_CENSUS.md`. `coverage_account.py` counts the disjoint
union of the selected, neighbour and solved bodies. Its complement consists of
positions with unknown distance. It is not a count of positions requiring
24 or more turns. The saved count is in
`results/coverage-account-20261231.json`.

## Opening order

`pair_walk_order.py` computes exact marginal walk counts for each pair of
an edge label and a centre label. It ranks openings using the sum of
those marginals. The score is a scheduling heuristic. Every opening must
still be processed before an exclusion can be certified.

In archived depth-22 runs, the weighted work to reach 99% of the supplied
corner orbits was 65.5% of the mean of 32 shuffled orders. To reach all
supplied orbits it was 97.4%. The depth-23 archive comparison reached
70.3% of shuffled work for the supplied union. Those unions were sometimes
incomplete. These figures measure a proxy for work and do not establish
wall-clock savings. Run `python3 -B lower/h200/pair_walk_order_test.py`
to repeat the comparison and `pair_walk_six.py` to reproduce the
2,114-body order-six survey.

## Pattern and word experiments

The two-edge/centre pattern table has 48,787,200 entries. An ordinary
distance table has diameter 9. `class_cost_pattern.py` partitions move
cost between the two alternating face classes and adds the two exact
projected distances. The sum is admissible because each turn is charged
once. On the 128 random walks per depth tested, this additive bound
pruned no samples at depth 16, while the ordinary pattern pruned 59.
At depth 20 both pruned all samples. These are sampled pruning counts,
with 16 symmetry transforms, and do not measure production runtime.

`corner_edge_pattern.py` couples three named edges with the full corner
row. Its 15,206,400-entry table has diameter 8. At depth 16 it pruned
none of 128 sampled walks against a 23-turn budget. The edge/centre
table pruned 58 on the same walks. This projection also stays offline.

`short_relations_driver.py` independently checks short permutation
rewrites. A word containing a reducible substring can be replaced by
a shorter or lexicographically earlier word with identical action on
every state. Therefore a shortlex-minimal solution survives. The
depth-six rules reduce the theoretical depth-12 word count by about
2.9%. Their runtime overhead has not been measured. Neither experimental
table is used to certify exclusions.

## Complete symmetry accounting

Run `bash lower/h200/verify_census.sh` from the repository root after
the separate frozen audit in `verify_lower.sh`. Commands below use
`lower/h200` as their working directory. The numerical census is a
computational result. The enumerators are outside the Lean kernel.

* `symmetry_census.py` enumerates edge orbits, inverts fixed counts on
  the subgroup lattice of each edge stabilizer and checks the population
  and Burnside totals. `symmetry_crosscheck.py` and its small-subgroup
  module reproduce the distribution by directly constructing high-order
  bodies and counting incidences. The low-order residual uses the
  previously checked population and Burnside totals.
* `coverage_account.py` counts complete body orbits. `direct_account.py`
  adds partial orbits. Never add the two reported totals. For stabilizer
  order k, one full-state class contributes 48/k positions modulo the
  twelve free rotations. See `results/direct-account.json`.
* `order_six.py` builds the 11,876 full-state classes of order six
  over bodies of order six. The 512-case pilot scored bodies using
  edge–centre marginals at depth 23, breaking ties by body and corner
  bytes. The raw file stores the 80 successful words. Run
  `python3 -B order_six.py` to reproduce all 84, including the four
  independent inverse transfers. Results are keyed by the full start
  and the zero-based queue index. This is the starting point for the additional screens below.
* `inverse_six_test.py` identifies 56 disjoint inverse pairs and 190
  self-pairs where centre colours make the inverse well defined.
  The other 11,574 representatives have multiple inverse colourings.
  A direct replay is required for each destination. All 56 pair maps
  were tested with long words in all twelve frames. Four pairs yielded
  new short words in the pilot. Do not infer short solutions for the
  other 52 from the pilot alone.
* `order_six_lean.py` generates `Fto.Examples.OrderSix`. To repeat
  the timed screen independently, use `python3 -B order_six.py --helper
  ../../upper/target/release/target-cpu --file ../../data/lower/new.tsv`
  with a fresh path. The solver has a time limit, so the set of returned
  words can differ. The frozen words are sufficient for verification.

### Beyond the pilot

The [inversion search](six_pair_search.md) starts with opposite-face
pairs and inserts short blocks. The [threefold search](six_alternate.md)
joins words commuting with a selected rotation. Both search restricted
word sets. A miss gives no lower bound. `order_six_followup.py` schedules
one member per remaining invertible pair and each unsolved self-inverse
row. The longer screen includes three mixed-centre controls. Its
`--tables` argument accepts existing solver tables to avoid rebuilding.
The time limits are for discovery only.

`combined(q)` replays every archive, keeps one shortest supplied word
per case and tries every valid remaining inverse transfer. Replay is
mandatory even after transfer. To export the disjoint residual queue
without modifying the verified data, from the repository root run

```sh
python3 -B lower/h200/order_six_followup.py --remaining data/lower/next-six.tsv
```

Use a fresh output path. Each line contains the original zero-based
index and the exact 60-byte start in hexadecimal. `order_six_lean.py`
builds the final batch from the same audited union. The verifier checks
that it reproduces the checked-in Lean file byte for byte.

### Which remaining rows can share a solved-state search?

There are 302 targets with a unique inverse colouring. Of these, 231
lack a short word in the merged set. Each can translate solved corner
pieces and poses, edge labels and centre colours to the target. A
translated copy of a solved-ball representative depends on the choice
of representative. The script `six_lifts.py` checks the eight required
images and compares sample orbits with all 576 transformations.

For index 1136, `six_ball.py --radius 9 --threads 4 --even-next` uses
eight colour permutations after the six-corner flip. At each depth d,
one side uses the exact shell d and the other its union with all one-step
successors. A first solution of length 2d or 2d+1 must cross these sets.
The extra even check uses the successors on both sides. Every strictly
descending crossing has a reverse with the opposite bucket order, possibly
using a different lift. We check all 8 × 576 reversal cases and keep ties.
`OrderSixBall.lean` proves the split, eight-image reduction, reversal
and legality. These are conditional reductions. The C++ graph and its
exhaustive comparisons have not been certified by Lean.
The [run](results/six-ball-1136.log) found no word through 20, then
the solver using a 90-second cap found [a 23-turn word](results/1136.tsv).
Lean checks the positive result in OrderSixBall.solved23. This row
is included once in the merged table.

For entries 31 and 32 the same group of 96 relabelings allows one
lookup in a larger quotient. The [group calculation](six_supergroup.md)
gives 52,600 edge orbits and tests the actual comparisons through radius
three. Run `six_supergroup.py` to reproduce it. This does not justify
using this larger group for unrelated targets.
The full graph verifier is `six_graph.py`. Reproduce the shared checks
from the repository root with

```sh
python3 -B lower/h200/six_shared.py --radius 9 --threads 4 --even-next
python3 -B lower/h200/six_shared.py --radius 8 --threads 4 --two-next
```

Both check through 20. They test planted intersections and compare every
decoded representative through radius four with an independent Python
expansion. For the extra layers each supplied path must replay on the
original start. An interior hit halts for investigation. Add only
independently audited words to the ledger.

The [first run](results/six-shared-20.log) took 62.4 seconds. Fusing
the final move with the target translation brought that to
[47.4 seconds](results/six-fused-20.log) on the same machine. In the
[two-layer run](results/six-stream-20.log) the executable took 47.7
seconds while retaining 21,527,543 history rows instead of 276,469,868.
Timings exclude compilation and Python. These are single runs sharing
the same graph. Both targets had zero hits in all three runs.

At radius d the ordinary pass covers through 2d+1. One extra layer
covers 2d+2. The union of the first and second successor sets on
both sides covers through 2d+4. Mixed pairs cover 2d+3. Each incoming
arc uses a canonical edge. A non-minimal intermediate corner/centre
row is safe because all 16 moves are tried and each transport permutes
those moves. Canonicalize the full destination row before comparison.

[SharedShell.lean](../../lean/Fto/Lower/SharedShell.lean) proves the
shell recurrence and both exclusion criteria for a symmetric graph
with an adjacency-preserving involution. A projection of real solution
paths suffices. [CosetMeet.lean](../../lean/Fto/Lower/CosetMeet.lean)
gives the general coset reduction. Neither proof instantiates the actual
graph tables or verifies the C++ execution.

The [next search and samples](SIX_SAMPLES.md) supplied two verified
22-turn words for entries 31 and 32 and 18 more 23-turn words.
The [Lean bounds](../../lean/Fto/Lower/SharedCases.lean) cover both paired
starts directly. The [half graph](six_half.md) supplied four more,
and the shared mixed-centre trial supplied five, bringing the total to 548. Later trials
added eight from the smaller graphs, 168 from [multi-body joins](six_multi.md)
and four from [axis joins](six_axis_engine.md), for 728 in total. The [complete case-33 family](six_verify_body.py)
contains six of them. [Direct accounting](direct_account.py) tests that
overlap before adding any partial classes. The [mixed-centre benchmark](six_mixed_batch.md)
compares three ways of sharing work across targets. The
[inversion census](six_inverse_count.md) explains why reversing words
saves considerable work on some individual bodies while having a small
global effect.

## The six-corner twist

A whole position with solved edges and centres has 48 body symmetries.
The 11,520 possible corner rows split into 286 orbits under them.
`solved_body.py` and `corner_returns.py` supply words by local search
and composition. `solved_certificate.py` verifies the frozen words and
regenerates the six `SolvedRows` modules. The 256-lane certificate
chunks overlap only around the excluded row. Their union is checked
to be exactly all indices except 7,664.

* `python3 -B twist_meet.py --six` reconstructs the 24-turn witness
  via a symmetric midpoint. `Fto.Examples.TwistCase.incumbent` checks
  the native word independently. `TwistCase.solved_body_except`
  identifies the one row omitted from the original 11,519-word batch.
  `twist_blocks.py`, the other midpoint variants and the
  [square tests](twist_alt.md) search restricted word forms only.
* `Fto.Lower.Twist.notSeven` in `TwistGate.lean` rejects all words
  through seven with a decision tree. Lean verifies the classification
  on both sides of the split, independently of how the tree was found.
* `TwistCycle.lean` proves safe reversal and gives a counterexample to
  cycling words. `TwistBall.lean` proves the single-ball criterion.
  `TwistKey.lean` justifies the [middle-turn rule](twist_middle.md).
  Use either middle-turn orientation or endpoint-pair ordering. Their
  savings do not multiply.
* `TwistFilter.lean` reduces the full exclusion to verified layer
  coverage and query separation. False positives are recorded using
  exact keys. Interior one-turn queries follow from zero-turn checks
  on the next layer. The reference implementation keeps all such
  queries for its unpruned comparison.
* `python3 -B twist_ball_fast.py 7` compares exact C++ and Python
  sets through radius five and tests through radius seven in C++.
  With 1,676,268 stored classes it used 15,128,835 oriented probes
  versus 28,496,556 without orientation. Neither search had a hit.
  The corresponding through-15 result is computational. It has no
  complete Lean certificate. Both implementations also check inserted
  positive examples with every key forced into one filter bit.
* `python3 -B twist_radius_bound.py` counts continuations from the
  exact radius-six ball. Overlapping short rewrites add 33,218
  length-seven relations, independently replayed on the full site
  permutation. This gives at most 46,162,240,879 entries through
  radius eleven. `TwistPrefix.lean` checks that one least word per
  orbit suffices, that its prefixes are least and that smaller
  equivalent substrings are forbidden. The concrete rewrite table
  and the automaton count have not been checked in Lean.

### Completing the solved body

`twist_packed.py --radius 9 --both --even-next` recovers four 20-turn
words after finding zero intersections through 19. It stores 276,469,869
cumulative representatives, then streams 3,274,196,308 new rows one
canonical edge bucket at a time. Predecessors are recovered only on
hits. The two models independently replay each answer.
`--radius 8 --bridge --scalar` uses a different split and scalar centre
transport to check the unordered count. The implementation shares the
edge graph with the first run. See [the primary log](results/twist-packed-20.log)
and [the scalar log](results/twist-bridge-20.log).

`TwistShell.lean` proves the exact-shell reductions, conditional on
shorter exclusions. The full computational exclusion through 19 has
no Lean certificate. `twist_planes.py 4 4` generates a separating decision
tree checked by `TwistPacked10.lean` through 10 moves. The 20-turn word
is checked directly by `TwistCase.twenty`. Combined with the original
batch, `TwistCase.solved_body_23` now covers every legal state over this
body. `twist_complete.py` checks that the archived ledger exactly matches
the original batch plus this word. Run it without `--create` to verify.

The [occupancy test](twist_smaller.md) reduces probes by comparing
the two projected bucket populations before moving centres. The
[projected-key test](twist_project.md) checks all possible hits exactly.
The [general proof](../../lean/Fto/Lower/TwoFronts.lean) allows separate
covers from arbitrary candidates and the solved frames. It requires
complete links and verifiable separation of both covers.

## Search experiments

The following operations remain separate from the pinned worker.

* `pair_minimum.py --depth 22` and `--depth 23` optimize over
  416,888 edge representatives and the two centre assignments.
  The best scores coincide with the known orbit of family 146.
  `conditional_min.py` fixes the whole corner row and optimizes
  the remaining 36 matches over 40 corner orbits. Running it and
  then `conditional_min_ties.py` reproduces the two checked-in JSON
  files of the same names. `conditional_verify.py` independently
  checks the three resulting classes and emits their positive Lean
  examples. Two have known solutions in 1160 and 1243. The third
  adds 24 positions up to free rotations.
* `corner_walk.py` measures the cost of obtaining the final supplied
  corner orbit after randomized archive replays. The combined order
  averaged 81.46% of the shuffled cost across ten depth-22 families
  and 89.22% across three partial depth-23 archives. These ratios are
  conditional on the available witnesses, with incomplete archives.
  They do not measure complete-search runtime.
* `prefix_reduce.py` shares equal four-turn endpoints across bodies.
  Resetting adjacency before the common suffix is required. The
  24-neighbour experiment reduced 741,400 openings to 654,750 and
  saved 10.21% of the estimated unfiltered work. Five order-six examples saved
  only about 0.04%. The `Shared` Lean modules prove transport rules
  and small examples. They do not validate the whole execution.
* `reverse_speed.cpp` is a little-endian ARM64 microbenchmark.
  The [raw log](results/reverse-speed-arm64.log) records build
  commands, matching survivor lists and medians. A tiled NEON pass
  took 48.0 ms versus 279.1 ms scalar for 1,695,592 children using
  real edge indexing and a synthetic 128 MiB filter. This measures
  a single layer on the CPU.

## Remaining work

An increased lower bound requires one legal position and a checked
exclusion of all words through 23, including every solved frame.
Search ordering and positive coverage do not supply that exclusion.
The global population count does not supply distances. A proof of the
exact diameter also requires a matching universal upper bound.
