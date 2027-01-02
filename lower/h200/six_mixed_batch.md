# Mixed-center batching benchmark

From the repository root, on ARM64 with Python 3 and a C++17 compiler, run
`python3 -B lower/h200/six_mixed_batch.py --depth 7 --buckets 128`.
The worker runs on one thread. No paid service is used.

The first test plants one edge bucket from an archived 16-turn word for
6287 into a 12-target group. Both sides use five retained steps and three
streamed steps. All three methods recovered the new spelling
`327d85a2037378a0` and agreed on the complete route. The Python driver
checks the center lift and joined state before undoing the rotation and
target symmetry. It then calls `order_six.audit` on the original queue,
which checks both native and physical models.

The second test selects the highest mean queue rank among groups with
18 open targets. Queue order follows an edge and center walk score.
The rank is a prioritization heuristic. At the time of this run, the
345 eligible groups were headed by 10610–10615, 10658–10663 and
11344–11349 as a single batch. Each side uses seven retained steps and
three streamed steps. Three different center bodies share one edge
permutation and differ by powers of a common palette permutation of order
three. Within each body six targets differ only at the corners.

| Mode | Method | Left insert attempts | Right probes | First run (s) | Reverse run (s) |
|---|---|---:|---:|---:|---:|
| 0 | Separate table and right stream per body | 24,191,820 | 74,515,338 | 1.084 | 0.783 |
| 1 | One table with three body tags | 24,191,820 | 24,838,446 | 0.647 | 0.585 |
| 2 | One table with canonical palette images | 8,063,940 | 24,838,446 | 0.342 | 0.353 |

Timings include table initialization, construction, center transforms,
filters, exact lookups, corner tests and native hit recovery. They exclude
the common queue, graph, shell and scheduler preparation and Python replay.
Each method found two exact center matches, neither with matching corners.
This positive-only benchmark cannot exclude solutions. No depth-23 timing
or success-rate claim follows from the smaller shell.

For a generator β, the key of a center word x is the least of x, βx and
β²x. Store the minimizing exponent in bits 62–63 of the left row. When
center keys coincide, subtract the right exponent from the left modulo
three. This selects the body for exact corner checks. The group must be
formed in the final coordinate system after applying the transporter.
All incoming left paths use the actual center-site permutation of a
retained representative. A colored state alone cannot reconstruct that
permutation. Every shell representative here was checked against explicit
site replay.

## Frozen 11+12 sample

Run `python3 -B lower/h200/six_mixed_witnesses.py` to check the recorded
midpoints without building any graph, replaying the sampler or reading
the live completion list. It uses the fixed order-six catalogue. For
ledger inclusion, `six_mixed_witnesses.samples(q)` audits just the five
positive rows. The control is stored separately and never added.

The native sample can be reproduced with
`python3 -B lower/h200/six_mixed_batch.py --sample23 --batch-id 10610 --buckets 128`.
An explicit batch ID selects all 18 rows, independent of subsequent
completions. The larger sample streams three and four steps respectively
from the same shell of 19,851,275 rows. The asymmetric control uses 8+9
turns with one edge hint. The 11+12 sample uses no edge hint and caps
left tables at 4,194,304 insert attempts. It skips nontrivial stabilizers
at the meeting edges. None of these runs supports a negative conclusion.

The frozen run used 1,388,118,016 peak worker bytes and 18.29 seconds
inside the native executable including setup. It tried 260,872,693 builds
and 756,326,306 probes. Of 17,830 exact center matches, 12 matched corners
and the first path for each of five distinct cases was saved.

Each line of `results/six-mixed/10610/matches` holds the case ID,
left and right lengths, ordinary midpoint action index, and two unsigned
path tokens. Each token is the initial frame index followed by one
hexadecimal digit per turn in execution order, printed as a decimal
integer. The replay checks all 60 midpoint sites and reverses the frame
changes before native and physical sticker verification.

## Ordering turns inside each extension

Add `--prune` to the 11+12 command above. The [repeat run](results/six-mixed/10610/pruned.log)
removed internally reducible and out-of-order extensions. We apply the
same filter when recovering a left path. The 8+9 control remains
unfiltered. It deliberately uses a longer word than its known solution.

| Same 128 buckets | Build attempts | Right probes | Comparison time | Whole worker |
|---|---:|---:|---:|---:|
| Original | 260,872,693 | 756,326,306 | 10.02 s | 18.29 s |
| Pruned | 136,401,818 | 358,658,833 | 6.26 s | 14.21 s |

The two trials returned the same five verified target words. These are
individual timings on one CPU thread, excluding compilation, Python setup
and final independent replay. The decrease in work is reproducible on this
batch. The pruning proof concerns shortest paths under transport
hypotheses. It need not retain every nonoptimal witness on other batches.
