# Mixed-center 11 + 12 sampler

Run commands from `lower/h200`. The fast evidence check requires Python only.

```sh
python3 -B six_multi_witnesses.py
python3 -B six_multi.py results/six-multi/01 --verify
```

To regenerate a frozen run with a C++17 compiler on ARM64, substitute a fresh output directory.

```sh
python3 -B six_multi.py six_multi_replayed --reproduce results/six-multi/01
```

The frozen manifest supplies the selected catalogue indices, opening count, offset and optional filter changes. Reproduction compares the raw meetings, controls and emitted words byte for byte. Elapsed times and peak memory vary. For fresh positive searches, `--width 4 --batches 2 --take 128` uses the highest aggregate queue ranks among fully open compatible groups. The ranking is heuristic.

## Sharing

Each partition consists of three center colorings with six corner variants per coloring. The three colorings lie on one cycle of a label permutation of order three. Across partitions, the edge permutation and this label permutation agree after normalizing the choice of generator. The worker builds one shell and graph, then shares each pruned path and right-hand center key among up to eight partitions. Every candidate partition must be present in all filter masks for that key. This is a necessary condition only. Each exact comparison retains the center key, its cycle exponent and the corner coordinate. A hit prompts a second traversal to recover the physical lift and compare the actual intermediate states before emitting paths.

The default filter uses two byte masks at independent addresses. `--blocked` places four masks in the same aligned 128-byte block, using nibbles for up to four partitions. `--defer` stores the left keys sequentially and builds exact hash tables only after collecting right candidates. A further 524,288-bit filter marks all candidate center hashes. Removing a left key whose bit is absent cannot remove a matching pair.

Before processing fresh jobs, each worker compares a 32-opening control slice against separate pruned passes of the original single-partition kernel. It checks path counts, exact center matches, full matches and recovered paths, including all five known cases from partition 10610. Filter admissions must also agree for the default masks. The blocked masks have different false positives.

## Evidence and scope

In each numbered folder, `matches` and `controls` contain the case, split lengths, action index, left path and right path in decimal. The top digit of a path token is its frame index. Each subsequent hexadecimal digit denotes one turn. The replay checks the 60-site meeting, converts the paths back to the input frame and requires `order_six.audit` to validate both the exact native state and the physical sticker model. The derived rows must match `words.tsv` exactly. Controls are excluded from the additions.

One lift per solved-colored shell representative, ordinary edges only, path pruning and a capped selection of openings make this a positive-only sampler. A missing word supplies no lower bound.

## Control measurements

All timings below are native single-worker wall seconds for the same 32 openings within a row, excluding graph and shell construction. Each row compares joint versus separate passes on exactly its own four partitions. The first two trials used the same four groups. Trial 03 retained the known group and used three different neighbors. Contention varied between trials. These ratios do not establish an eight-way speedup.

| Trial | Filter and table | Joint | Separate | Speedup |
|---|---|---:|---:|---:|
| 01 | Two byte masks, eager | 10.94 | 12.98 | 1.19× |
| 02 | Blocked masks, eager | 9.11 | 11.84 | 1.30× |
| 03 | Blocked masks, deferred | 7.74 | 17.58 | 2.27× |

The initial queue contained 548 solved cases. For each subsequent selection, whole partitions attempted earlier were excluded, even if the earlier pass found no word. Every evidence set is frozen independently of the current queue.

| Trial | Partitions per batch | Batches | Openings per batch | Targets | New verified words | Worker seconds | Peak GB |
|---|---:|---:|---:|---:|---:|---:|---:|
| 01 | 4 | 2 | 128 | 144 | 27 | 95.86 | 1.38 |
| 02 | 4 | 4 | 128 | 288 | 50 | 283.39 | 1.46 |
| 03 | 8 | 6 | 64 | 864 | 91 | 276.38 | 1.35 |

Worker seconds include setup and the control comparison. All 168 additions are distinct 23-turn upper bounds over 1,296 previously open targets. The sample does not establish shortest lengths.
