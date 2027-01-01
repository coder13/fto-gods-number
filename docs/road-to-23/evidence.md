# Evidence and replay guide

[Return to the research history](README.md)

From a checkout of this repository, use Python 3.10 or newer. No GPU, package installation or Lean build is needed for these two checks.

```sh
python3 -B docs/road-to-23/block.py
python3 -B docs/road-to-23/check.py
```

| Question | What you can reproduce here | What still relies on the research runs |
|---|---|---|
| Do the two short scrambles suffice? | Rebuild the checkerboard action and both distance tables for all 933,120 members. | How the workers found the pair. |
| Which corners escaped the search through 22? | Enumerate legal corners, replay the CPU hits, expand by symmetry and check all four 23-turn solutions. | Exhaustiveness of the native searches and correctness of their pruning rules. |
| How big is the search? | Count openings, check that the orbit histograms restore the legal-state totals and repeat the workload arithmetic. | Derivation of the histograms, including exceptional stabilizers. |
| How long did the A40 run take? | Sum the per-list costs. Reconstruct all 9,072 edge assignments, then recompute both estimates using the recorded block counts. | Original clocks, input selection, block counts, gap counts and certificate production. |
| Does revisiting an edge recover more solutions? | Reconstruct the 47,185,920 targets, replay 10,261 words, and check the bitmap hash in both orders. | Generation of the starting lists and which words the restricted solver found. |
| Were the two sides disjoint? | Replay both solutions for every reported collision, check the stabilizers and recompute the subtotal. | Whether the full join found every collision in the source inventories. |

The small tables here are extracts. [Source hashes](observations.json) identify versions of the larger research artifacts. Names under `source_sha256` are archive identifiers. Some archives are outside this checkout. A digest identifies a file for comparison and gives no guarantee that the computation was complete.

## Distance 23

These are the two scrambles from Bespin's 31 December 2026 UTC verification, in [physical notation](../../upper/convert.py). Start solved, read left to right and count BR and BL as one turn each.

```text
A  BL' B U R U BL BR L BL L B R' U B D BL L U' F D' L BL U
B  BR' BL B L D' L' BL BR' D B L U B' L BL' D' B' BL' BR U BL U BL
```

Inverting a scramble supplies a 23-turn solution immediately. Establishing that no shorter solution exists was the expensive part.

* The RTX 3050 rerun matched 1,536 earlier partitions. Search time was 52 min 28 s excluding the interruption between runs.
* A second implementation on a Ryzen 7 3700X changed the move order, prefix selection and lookup table. In 1 h 40 min 59 s it processed 121,320 branches. The original comparison found **all 11,636 normalized paths** required by the GPU records among the **12,514 CPU paths**. The two raw lists need not be identical.
* [paths22.tsv](paths22.tsv) contains the solved-frame index and move sequence from every `hit` line of `FTO-23/cpu.log`. Each hexadecimal digit is a native move ID from [Data.lean](../../lean/Fto/Data.lean). To recover a starting position, play the inverse word from that solved frame. Every start has the same edges and centres.
* There are 7,204 distinct starting corner rows in these CPU records. Apply just the symmetries that preserve the common body. The result contains 11,516 of the 11,520 legal rows. The remaining rows are the one image of A and three images of B in that body. [check.py](check.py) checks both displayed scrambles after orientation and a separate solution for each missing row.

The external release's Lean argument checks the witnesses and exclusion from the recorded hits. Its lower-bound conclusion assumes completeness of the filters and workers. The archive sources are `FTO-23/RESULT.md`, `argument.md`, `cpu-replay.log`, `playable.tsv` and `four.tsv`. For the independent upper-bound argument, see the [32-turn report](../../upper/FTO-32.md) and [its replay instructions](../../upper/REPRODUCE.md).

## The centre experiments

The original A40 arithmetic uses the interval between progress records 24 and 96 from `depth23b.log` in `runpod-a40/depth23.tar.gz`. Records 48 and 72 are included for inspection. The model prices every generic opening equally. It omits setup and independent verification. The separate positive-search sample stopped early and had a median of 81 openings tested out of 4,347 available. Many of its chosen bodies had extra symmetry.

The RTX 3050 tests changed both hardware and unit of work. The counts of locally normalized words begin 1, 16, 208. From length three on, the count is twelve times the sum of the preceding two. Group consecutive turns around the same pair of opposite faces. Each group has one or two turns after simplification. Once its predecessor is chosen, there are three possible new axes with four one-turn or four two-turn choices each. This gives **4,532,738,665,807,872** words at depth 14. Different words can reach the same position.

| Archived report | Unit priced per prefix | Measured input to the estimate |
|---|---|---|
| `row.md` | A row of second palettes at fixed edges and first grouping | 0.662896 ms per 100,000 row queries |
| `all-edges.md` | One grouping pair, ideal 48-fold symmetry | 35.627 ms per 32,768 queries |
| `ending-cache.md` | One of the 4,946,728 actual representative pairs | Mean of four prefix and reconstruction timings per 32,768 queries |

The reconstructed models in [check.py](check.py) keep the historical conventions of 365 days per A40-year and 365.25 per RTX 3050 kernel-year. The counts in `centre-coverage.md`, `colour-routes.md`, `edge-colour.md` and `global-checker-arrivals.md` instead measure constructive coverage. They price no complete GPU run.

## Checkerboard example and audit files

[block.py](block.py) uses the two words from entry 3243, counting from zero, in `mixed-aligned/receipts.tsv`. It aligns them with an explicit nine-turn bridge. The [converter](../../upper/convert.py) handles differences between the physical face labels and the engine's internal order and turn directions.

The program splits every move into two commuting permutations on disjoint site sets, retaining the accompanying centre changes. It enumerates the two factors, then visits the product using only **simultaneous** steps of the two parts of a real face turn. Reaching every product coordinate establishes that the factors really can vary independently. The edge and corner checks distinguish those positions even after free rotations. The maximum distance of 11 is for this restricted move graph.

For the larger archived panel, the workers reported a packed Lean check of the B-side transfers for 29,988 entries across 111 modules in 84.1 s on CPU. That result concerns the supplied entries. It does not establish that those entries cover every target on FTO.

[collisions.tsv](collisions.tsv) has four tab-separated fields with no header. They are the 60-byte position as hexadecimal, the stabilizer order under 576 actions, and two solution words in native hexadecimal move IDs. The [model](../../lower/h200/model.py) loads the [symmetry generators](../../lean/Fto/Generators.lean). Dividing the number of distinct images by 12 converts each contribution to rotation classes.

The literal-colour filter rejected 126 of 128 known A hits and 125 of 128 B hits. Full normalization passed 3,072 rotated positive tests and distinguished 256 altered states. The corrected packed recount uses ten representatives with 48 images modulo rotations and two with 24. Keep all arithmetic in that unit until the union is complete.

## How to read the A40 tables

* [timing.csv](timing.csv) contains one row per list in visit order. The two controls consume first occurrences and are excluded from held-out times and counts. The other rows are four lists in each size tier. `edge` stores the twelve edge labels in site order, one hexadecimal digit per site. `stabilizer` counts paired symmetries fixing that arrangement. `tokens` counts starting scrambles. `input_sha256` identifies the original input stream.
* [lanes.csv](lanes.csv) contains eight rows per list. A lane in this file is one continuation, in native move order 0, 1, 2, 5, 8, 9, 10, 13. `blocks` is the number touched. `old` counts completions after simplifying the join, `new` counts additional completions from replacements, `gaps` counts individual holes before replacements and `repaired` counts the holes they filled. `fresh` counts retained edge settings out of 81. The benchmark's baseline and pipeline both apply the replacements.
* For each lane, apply its turn to the list's edge permutation. Write the integers 0 to 80 in base three. The digits, least significant first, give the powers of native moves 3, 4, 6 and 7. Reduce each resulting edge under the 576 paired actions and mark it seen. The first-use check is scoped to these files. The stronger repeated-edge test compares whole positions.
* Baseline warm seconds equal generation, CPU packing, baseline device, verification and hashing. Pipeline warm seconds equal generation, pipeline device, verification and hashing. Fields ending in `_s` are seconds. `pipeline_replay_s` and `pipeline_scan_ms` are **inside** device time. The latter is in milliseconds. The two archived median scan times used in the earlier 115.47-day comparison are a separate experiment.
* Generation was measured once and charged to both warm totals. Shared setup included the input-hash pass. The cold estimates add shared costs once per method across both controls and all twelve held-out lists. They exclude the time to rent and boot a machine. Neither calculation assumes a speedup from overlapping stages.

The twelve lists were selected from 72 ordinary and 30 symmetric candidates, ranked separately by size. Each third supplied three ordinary lists and one with a stabilizer of order two. A list needed at least 72 fresh edge settings on each continuation and no more than 32 million starts. This deliberately selects a favourable workload.

## Repeated-edge replay

[edge24967.tsv](edge24967.tsv) holds the source list, solved frame and native solution word for each hit. The original experiment stored the target position too. The archived frame and inverse word suffice to reconstruct it. The audit chooses the lexicographically first ordinary edge shared by different held-out lists, which the source census numbered 24967.

With seed 20261231, shuffle the two centre palettes independently and keep 4,096 distinct pairs. Sort the resulting bodies and the 11,520 legal corner rows by their byte representations. The bit at index `body × 11,520 + corner` records whether a word was found. A set bit is evidence for the position. An unset bit leaves the question open. Both input orders must match the original SHA-256 in [observations.json](observations.json).

## Which ideas stopped paying off

A failed coverage strategy can still find good individual solutions. These controls explain which claims the experiments ruled out.

| Idea | Result and decision |
|---|---|
| One placement of 24 well-spaced anchors per block | Every action is within seven turns of an anchor. That leaves just 16 for some solves. Counting the supply of short words forces a gap in at least 29.50% of oriented blocks for this placement rule. Other arrangements are open. |
| Keep just one checkerboard for the whole finish | The word-count ceiling is 1.021468% at setup 13 and 13.185820% at 14, rounded up. Even allowing arbitrarily long finishes cannot save these depths. At 15 the upper estimate exceeds 100%, which proves nothing about coverage. |
| Allow a single turn outside that checkerboard | Deduplicate suffixes using the 108-element intersection of the subgroup and its conjugate by the extra turn. At setup through 11 the capacity is at most 97.3928%. At 12 this test is inconclusive. |
| Try a small set of variants | Keeping every variant through 12 and a greedy 32 of 128 at 13 retained 63,307/63,336 and 62,236/62,268 blocks on two CPU panels. Recover the missing blocks or keep them in the gap inventory. |
| Speed up input generation | A composed generator matched 279,477,888 tokens. Two local CPU comparisons measured 8.2–9.7× on generation alone. Even instantaneous generation on the A40 panel would leave 6.9474 s if everything else stayed fixed, above 5.10 s. |
| Use a complete row of a fixed-edge region | The 640 × 640 centre grouping gives 7,372,800 targets per row and a 900 KiB bitmap. Each opposite block contributes 18 possible positions. The 11,520 × 11,520 grouping gives 132,710,400 targets and one per opposite block. Selected rows had only 18 and 11,872 witnessed positions respectively. Both blind rows were empty. The layout makes overlap measurable, while finding entrances remains expensive. |
| Join 11 moves to 12 on body 6576 | Thirteen additions to its own snapshot in 51.85 s led to an estimate of 208 CPU-hours for a full scan on that body. The team stopped the proposed expansion. |
| Transform complete words, Luna round 17 | 7,691,940 probes, 9,624 body matches and zero additions among the 9,255 early gaps. |
| Modify a checkerboard prefix, Luna round 18 | Eleven additions against 2,265 sources, zero on a 256-hole sample. All eleven were already present in the later bank of 8,678. Widening the prefix with up to three moves before and two after found one new solution over 11,359 sources. Allowing four before found two including the first. |
| Change the GPU | On two one-million-token samples, all 78 scans on an RTX PRO 4000 Blackwell, RTX A6000 and RTX 4090 matched the CPU control. The 4090 had the shortest device times. Median subprocess wall times were similar on the 4090 and PRO 4000. No new A40 panel time follows from that comparison. |

The searchable archive names for these follow-ups include `anchor-limit.md`, `global-checker-coset-ceiling.md`, `global-checker-interrupt.md`, `latest-pipeline-forecast.md`, `global_checker_stripe_audit.md`, `constructive-waves.md`, `target-owned-coverage-review.md` and `repeated_edge/GPU-COMPARE.md`. The local overlap and word-edit comparisons are captured in `FTO-research-update.md`. That earlier snapshot still had 74 open corners in body 6576. The later `audit.json` and `final-union.json` supersede that count.
