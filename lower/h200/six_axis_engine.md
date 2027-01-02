# Checking a pair or two pairs through 23 by opposite-axis joins

This is an ARM64 C++ prototype. Its default is a small stratified sample.
The ranked and stratified runs saved here are **positive-only**. They
do not establish the absence of a word at any unexamined length or
task. A complete run would require every task at both bridge lengths
and independent validation.

## Why one join suffices

The per-target graph and distance proof are in six_half.md. The
initial moves may use the whole K0 quotient, including both opening
classes. Each full target has a turn-commuting translation t with
t² in H. The second target substitutes D t, where D flips every
corner and commutes with all the actions used here. A shared graph
must pass the lift, edge and active-action checks in six_half.py
and six_axis_targets.py.

At any shortest path, split off eight turns from either end. Their
endpoints have exact distance eight to their respective origins.
For lengths 20 to 23, take two or three further turns from either end
before joining in the middle. A single opposite axis A generates a
3×3 grid. Two grid positions differ by zero, one or two turns according
to the Hamming distance of their two phase coordinates. For 23 take
the maximal run on the axis of turn 12. It is either a singleton or
a commuting double. For 20, 21 and 22 use a zero-turn join and choose
one of the axes not used by either exposed turn. Thus both extensions
from the middle to the two shells can start off A. The analogous
check with zero or one further turn covers lengths 16 to 19. With
one or two further turns the same argument uses turn 11 in a word
of length 21 and zero-turn joins for lengths 18 to 20. Equal
and one-turn translated intersections of exact shells zero to seven
cover all shorter lengths. The worker checks these on each invocation
and aborts for investigation on any such intersection.

## Enumeration and exact comparisons

1. At every canonical edge retain all four axes. Form components
   under the edge stabilizers, the four nonidentity single-face turns
   of the chosen axis and the target translation. Compare component
   counts before and after translation to independent Burnside sums.
   Check that the selected roots, 18 grid cells and their ties cover
   every canonical edge-axis pair. This includes self-paired tasks.
2. Walk from each root out through both sides of its nine-cell grid.
   Side one applies the translation on its first arc. Conjugate the
   second face and the blocked axis through each change of frame.
   From that cell stream every normal extension of the required
   lengths beginning off the blocked axis. Use all edge-stabilizer
   lifts at the final shell bucket. Intermediate ties permute the
   available moves, so they need not be applied separately.
3. The internal ordering proof is in six_half_prune.md. An independent
   count recurrence decomposes normal extensions into axis blocks of
   length one or two. It counts both nonempty plans and actual visits
   weighted by shell populations and terminal stabilizers. Each
   processed task checks its enumeration against these figures.
   With `--inward`, six_axis_inward.hpp also checks the final streamed
   run against faces leading back to shell seven. If a singleton
   could commute with an inward turn, the low-first rule uses the
   frame before the streamed turn. Swapping these two replaces only
   the endpoint at depth eight and retains a legal shortest path.
   Over a union of payloads only common inward faces are used.
4. Invert the entire path map on each shell row to bring its centers
   into the common root frame. Verify each plan on the first row
   against successive forward actions. Hash the exact 48-bit center
   value and route index. The bit filters only reject impossible
   matches. On a center collision enforce the length and phase
   constraint, then recompute all source corner choices and compare
   both orientations. Large build sides split into chunks with an
   entire opposite scan for each chunk. No tied edge is omitted.
5. For each saved candidate reconstruct both paths to their ordinary
   frame representatives. The root row x is recorded before either
   phase shift. One route begins at x shifted to phase P, the other
   at t(x) shifted to phase Q. Trace these to h S and k S using the
   stored canonical rows. The inverse first route, reduced phase
   difference P⁻¹ Q and second route take t h S to k S. Apply k⁻¹
   and transport back to the requested target. Audit the resulting
   word in both the native and independent 72-sticker models.

## Sharing without assuming the same corner action

1081/1085 and 1083/1084 have different corner transports. Their edge
and center lifts agree, as do their active K0 actions. 1075/1076 and
1078/1077 also agree after reordering the eight lifts by body map.
The engine checks this equality byte-for-byte, constructs both exact
balls separately, and unions only the center rows within each edge.
This is a candidate filter. The union does not collapse the original
corner tables. At any center equality it reopens **both** original
source buckets of each pair independently and tests all compatible
corners. It never joins corners from different graphs. For example,
two 39,702,508-row balls for the 1081 batch give 39,750,158 unique
edge-center rows, 0.12% more than a single original ball.

The dense kernel hashes the smaller side. The optional sparse kernel
first marks the smaller side's center signatures in a bit filter,
then hashes just the possible matches from the larger side and probes
with the smaller side again. Only values already tested in the filter
can be omitted from that hash table. A true center equality sets both
required bits during the preview, regardless of collisions. Every
retained exact match goes through the same phase and corner checks.
`--compare` runs both kernels on identical tasks with no early stopping.

## Reproduction

Run from lower/h200 with Python 3, an ARM64 C++17 compiler, and no
provider credentials. Sample ranges index a deterministic ordering for
a fixed base and bridge length. The final two tasks completed by two
workers can differ when stopping early. Targets are listed in tag order.

| Base | Tag 0 | Tag 1 | Tag 2 | Tag 3 | Axis tasks |
|---|---:|---:|---:|---:|---:|
| 1089 | 1089 | 1090 | | | 46,328 |
| 1081 | 1081 | 1085 | 1083 | 1084 | 46,344 |
| 1075 | 1075 | 1076 | 1078 | 1077 | 46,504 |
| 1080 | 1080 | 1082 | | | 46,344 |
| 10490 | 10490 | 10491 | | | 46,504 |

Default sampling uses one random task in each equally populated stratum
by total visits. `--seed 0` takes consecutive tasks in increasing size.
`--ranked` takes a heuristic order prioritizing high estimated match
yield per unit work. `--offset` applies to either deterministic order.
`--wanted` stops at a bit mask of target tags. It defaults to zero,
which disables early stopping. `--output` requires a fresh directory
and preserves all raw matches for independent replay. Known 23-turn
witnesses passed with `--witness` select extra control tasks by their
central edge and axis. The C++ matcher receives only that task hint.
The ordinary ranked runs use no hints.

```sh
# Replay all registered paths and both puzzle models against the queue
python3 -B six_axis_witnesses.py

# Four control targets and sixteen stratified jobs
python3 -B six_axis_engine.py --base 1081 --count 16 --witness results/six-half/1081a/words.tsv results/six-half/1083a/words.tsv

# First targeted runs
python3 -B six_axis_engine.py --base 1075 --count 256 --ranked --inward --wanted 5
python3 -B six_axis_engine.py --base 1080 --count 384 --ranked --inward --wanted 1
python3 -B six_axis_engine.py --base 10490 --count 448 --ranked --inward --sparse --wanted 1
python3 -B six_axis_engine.py --base 1075 --count 768 --offset 256 --ranked --inward --sparse --wanted 4
python3 -B six_axis_engine.py --base 10490 --offset 448 --count 1536 --ranked --inward --sparse --wanted 1
python3 -B six_axis_engine.py --base 1075 --offset 1024 --count 2048 --ranked --inward --sparse --wanted 4
```

For a full check the shorter invocation uses `--low 0` and the longer
one uses `--low 2`. Both must have `--seed 0`, no stopping mask, and
the full task count, or separately accounted intervals of that size.
A crash, omitted interval, hit, failed replay or incomplete task count
cannot establish an exclusion. The C++ prototype is not a formal proof
checker. In particular the sampled timing data cannot certify unvisited
buckets. The tests plant route pairs at three different task sizes,
checking both flips, all grid phases, length acceptance and mismatching
centers. These local synthetic checks complement the end-to-end controls.

## Controlled cost comparison

The archived joint-compare run used the following fixed selection.

```sh
python3 -B six_axis_engine.py --base 1081 --count 128 --seed 73 --compare --inward --sparse --witness results/six-half/1081a/words.tsv results/six-half/1083a/words.tsv
```

Both methods ran on the same two-thread worker, sparse first, with
identical boundary filtering. The comparison checked **each task** for
equal counts of center matches, legal phase matches and hits for each
target. It passed. All four extra planted-task routes replayed in both
models. Those four tasks are outside the timings below.

| Counter | Dense | Sparse |
|---|---:|---:|
| Table inputs | 333,347,337 | 8,718,658 |
| Preview rows | 0 | 333,347,337 |
| Exact center matches | 5,415 | 5,415 |
| Legal phase matches | 3,229 | 3,229 |
| Matching full rows | 1 | 1 |
| Seconds for 128 tasks | 12.610 | 6.282 |

Peak worker RSS was 1,414,316,032 bytes. The DP counts exactly
346,666,670,488 row appearances over all 46,344 longer tasks before
boundary skips and repeated chunks. This sample visited 953,515,978
such appearances before skipping 186,001,348. Nominal appearances per
task in the full distribution range from 3,513,720 to 121,009,470.
Linear extrapolation of this stratified sample gives about 38 minutes
for the sparse long-task pass, excluding setup, the short pass,
independent replay and proof generation. This is neither an upper bound
nor a measured full run. Scheduling, machine load, and work in rare
large tasks all affect the projection. The DP counts are exact for the
stored balls independently of this timing estimate.

The evidence folders 1075a, 1080a, 10490a and 1075b predate the
last chunk-sizing optimization, which splits on retained candidate
capacity instead of the number of raw rows. Re-running them can change
the number of opposite-side scans and timings. The archived raw words
are verified from their exact paths, not timing or task counts.

## Recorded positives and complete shorter checks

The eight runs in six_axis_witnesses.py contribute only four IDs to
the combined ledger. Their selected words are 1075 in 22 turns (1075b),
1078 in 23 (1075c), 1080 in 23 (1080a) and 10490 in 23 (10490b).
The earlier 1075a word for 1075 is longer. The other IDs 1076, 1077,
1081, 1082, 1083, 1084, 1085 and 10491 overlap previous results.
The replay routine reconstructs every archived candidate from its
matched paths and checks each against its queue target in both models.

The short checks below are separate from that registry. They use all
46,504 tasks for 1075/1076 and 1078/1077 including all 320 self-paired
tasks. Each run uses the two original radius-eight shells and their
39,744,033-row union of edge-center keys. Neither the inward filter nor
early termination was enabled. The archived short logs omit individual
worker timings. Each mode's timing table was checked for all indices
and distinct task IDs before saving the logs.

```sh
python3 -B six_axis_engine.py --base 1075 --low 0 --seed 0 --count 46504 --compare
python3 -B six_axis_engine.py --base 1075 --low 1 --seed 0 --count 46504
```

The first run (short19) checked through 15 with 30,056,352 directed
checks per group. For lengths 16–19 both kernels visited the same
2,083,835,881 logical rows and agreed on every task. There were 64
exact center matches, 26 legal phase matches and zero full matches.
The dense and sparse kernels took 8.98 and 12.52 seconds respectively.
Sparse filtering adds overhead at these small sizes.

The second run (short21) used 26,908,392,230 visits for lengths 18–21.
At 172.34 seconds for the dense kernel the 12,270 exact center matches
gave 6,768 legal phase matches and seven full matches. These all had
tag 3. The first such match recovered a 21-turn word for 1077 and
passed both models. Multiple matches need not give different words.
The short runs produced no additional IDs. The absence of shorter
matches for the other tags is experimental, without a formal exclusion.
Neither short run enumerates the full 22–23 interval.
