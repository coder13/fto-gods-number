# Fixed-trit core fiber test

For one saved positive from each of the five B labels, fix its goal
frame, alternating board order, exact run prices and trit at every run.
Vary only the core action at each run, retaining the exact price.
The 21-turn charge is unchanged.

Each board action factors into a trit on edges and its own centers,
and a core on corners and the opposite centers. With the trits fixed,
the edge result is fixed. The target A-center constraint depends on
the B cores alone, and the target B-center constraint depends on the A
cores alone. Thus one can filter the two core-choice products
independently before joining their corner actions.

If nA and nB core assignments pass their respective center tests, the
number of reachable distinct corners is at most nA*nB. A full-block
certificate needs all 11,520 distinct corners, so a product below
11,520 is a stop gate for this fixed-trit route family. Passing the
gate would still require exact corner deduplication and replay.

| Label | A assignments | B assignments | Center passes A/B | Distinct corners |
| --- | ---: | ---: | ---: | ---: |
| B04 | 48 | 52 | 1 / 1 | 1 |
| B06 | 4 | 144 | 1 / 1 | 1 |
| B09 | 2 | 144 | 1 / 1 | 1 |
| B0a | 4 | 648 | 1 / 1 | 1 |
| B0d | 96 | 48 | 1 / 1 | 1 |

These five fixed frames have five distinct bodies. The 80 source rows
reduce to five paired orbits. No additional corner was reached by
varying the cores in these fixed trit schedules. Other trit schedules,
prices and frames are not excluded. No global novelty or whole-slice
coverage is credited.

Run `python3 -B global_checker_fixed_trit_fiber.py PATH` in
lower/h200 with PATH set to the saved B-selected-positive.tsv. The
script caps the raw action product at 100,000 per case, cross-checks
the separated join against direct full-site enumeration on these five
cases, and dual-replays each distinct hit. Results are in
results/global-checker-fixed-trit-fiber.json. The factorization uses
the native 60-site model and its subgroup BFS prices. The numeric
fiber census is not a Lean proof.
