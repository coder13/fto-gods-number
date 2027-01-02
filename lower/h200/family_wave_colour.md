# Checking 576 centre colourings in one FTO search

The [previous search](family_wave_many.md) shared paths from solved
across families. This search also shares paths from the target. It
replaces 576 scans with one by delaying the choice of centre colours.
On the same first 576 families the search fell from 8.26 seconds to
1.39 seconds. Both returned exactly the same 26,707 solutions.

On 560 templates this method found 28,586,589 distinct starting positions
with solutions of at most 23 turns. **No family was completed.** A miss
leaves the position open. Only two of 416,888 meeting groups were tried,
and the method only needs one solution per recorded position.

## Why one scan works

Fix the edges and the division of each set of 12 centres into four
triples. Each of the two sets admits 24 assignments of colours to
triples. Each assignment pair specifies a family of 11,520 possible
corner rows. A single template thus represents up to 6,635,520 starts.

Choose a path from each end of the
[10+13 join](family_wave_many.md#reverse-lookup-by-edge-image). Assume
the edges already agree. For each palette, label the triples in order
of first appearance at the meeting point. The two lists of triple
indices must match. If they do, their four colours in order of first
appearance give bijections L and R from the four indices to actual
colours. The only possible relabelling at the meeting point is

    Q = R ∘ L⁻¹.

It is sufficient because each centre with index i then has colour R(i).
It is necessary because all four indices occur. The meeting frame g
acts on colours by c_g. Accordingly the original target needs
c_g⁻¹ Q c_g, including when the frame interchanges the two palettes.
The corner calculation is independent of this relabelling. Pulling the
solved-side corner row back along the target path gives one starting
corner index. The pair (original colour assignment, starting corner
index) identifies a hit. These indices are shared across meeting groups.

The [C++ search](family_wave_colour.cpp) enumerates the 369,600 possible
rows of one palette and verifies the encoding has 15,400 distinct
partitions. Ten colours and the order of the last two suffice since
each colour occurs three times. A bitmap and cumulative bit counts index
the 15,400² partition pairs. Every solved-side path in a matching slot
is considered. Workers share that read-only table. Each uses an 810 KiB
bitmap to retain the first solution per start in its current template.
Output is in template order regardless of thread scheduling. Alternative
solutions to the same start can have different reverse endpoints, so
this is unsuitable for counting all reverse endpoints.

## Like-for-like control

For meeting group 248,862 the old code already shared its solved-side
index across all 576 names of the first template. Both methods used
one join worker and the same 15,433,778 solved-side arrivals.

| Quantity | Fixed names | Shared scan |
|---|---:|---:|
| Target arrivals inspected | 357,564,672 | 620,772 |
| Matching path pairs | 43,720 | 43,720 |
| Distinct starts | 26,707 | 26,707 |
| Initial tables (s) | 10.10 | 9.76 |
| Search including meeting index and output (s) | 8.26 | 1.39 |
| Combined (s) | 18.36 | 11.15 |

The 576-fold reduction in target arrivals gives 5.95× search speed and
1.65× with startup. The new index costs more to build and the older
search writes text while the new one writes binary. The comparison
includes those differences. Sorting receipts by their complete text
after decoding the binary records gave exact agreement.

## Two meeting groups on the wider panel

We used the [same 560 canonical inputs](family_wave_many.md) from
160-turn random scrambles, each with all 576 colourings. This is a
reproducible sample, with no assumption of uniformity. Since edges
come first in canonical order, only actions fixing the canonical
edges can equate two variants. The driver checks all such actions.
559 templates had trivial edge stabilizer and one had order two.
All 322,560 resulting families are distinct under the 576 actions and
each has trivial stabilizer. This checks overlap within the experiment.
It does not establish novelty against every previous solution bank.

| Meeting group | Starts | Fewest missing in a family | Median missing | Most missing |
|---|---:|---:|---:|---:|
| 248,862 | 12,256,662 | 11,203 | 11,484 | 11,515 |
| 99,549 | 16,388,364 | 10,510 | 11,472 | 11,512 |
| Union | 28,586,589 | 10,446 | 11,435 | 11,499 |

The groups overlap on 58,437 starts. The second adds 16,329,927 after
mapping both results to the same original corner indices. All families
have hits in both groups. Of 3,715,891,200 possible starts, 3,687,304,611
remain unresolved by these two searches. Even the best family has only
1,074 hits. The [global census](global-template.md) has over 56
quadrillion named families. An approach visiting each individually
would need to finish roughly 21.9 billion per second over 30 days.
Measuring partial solutions on a Mac cannot establish an A40 time
for complete families.

| Apple Silicon CPU time (s) | 248,862 | 99,549 |
|---|---:|---:|
| Single worker search | 43.08 | 40.08 |
| Four workers search | 10.85 | 9.71 |
| Four-worker run initial tables | 9.53 | 10.04 |
| Independent replay, one turn at a time | 29.64 | 39.90 |
| Independent replay, triples | 15.40 | 20.48 |

Four-worker output was byte-identical to single-worker output.
For scale, the previous single-worker searches of these groups on
just the original 560 names took 26.17 seconds. Here one worker took
83.15 seconds for 576 times as many families. That works out to about
181 times as many partial family scans per second. This comparison
amortizes the index over a larger panel. Only the first-template
control above times both methods on identical inputs.

Preparations use two threads in either mode. The four-worker searches,
two separate startups and one combined replay with triples total
76.13 seconds, including a 0.13 second shared replay overhead. The
second pass cost about 40.23 seconds including its own startup and
replay. These are sums of stage timers. They exclude compilation,
model generation, Python analysis and Lean. The
[measurements](results/family-wave/colour/bench.json) retain additional
trials including one in which two searches ran concurrently
and the second group took 22.74 seconds. Timings fluctuate with other work.

## What is verified

The [independent checker](family_wave_colour_audit.cpp) reads both
path tokens, reconstructs the face turns, checks the frame, generates
the claimed input by direct permutations of the colour labels and
replays each receipt both ways on 60 sites and 72 stickers. It checks
for duplicate starts per group. It does not use the search's corner
or colour ranking tables. The one-turn and three-turn implementations
gave identical output across 28,645,026 receipts. A one-bit change to
a claimed starting index was rejected. The original colour assignment
reproduced both previously saved 560-family receipt files exactly.

The Lean kernel checks the [first template control · local file](../../docs/research/local-data.tsv#L59)
and the reverse positions of those selected solutions in two batches
using `Fto.Sliced`. These are positive upper bounds for explicit positions.
The [manifest](results/family-wave/colour/control.json) records the
generated sources' digests. The wide search and its counts are native
checks. There is no Lean proof of global coverage or shortest distance.

## Reproduce

Use the pinned Lean toolchain and Python 3.10+ with project dependencies.
The default invocation rechecks the saved control in Lean and computes
the summary from [one line per family · local file](../../docs/research/local-data.tsv#L60).
The three columns give counts for the two groups and their union,
in panel order then lexicographic permutation order for each palette.

```sh
cd lean
lake build Fto.Sliced
lake env python3 -B ../lower/h200/family_wave_colour.py
```

To regenerate and replay all receipts, use a fresh path, a little-endian
C++17 host, several GB of memory and at least 2 GB of working disk space.

```sh
lake env python3 -B ../lower/h200/family_wave_colour.py --run ../data/colour-rebuild
```

The [driver](family_wave_colour.py) compares the new full receipt digests,
control solutions and per-family counts to the saved results. As in the
original join, meeting groups with at least 2²⁶ solved-side arrivals
are outside this implementation's memory limit.
