# Searching 576 centre assignments together

A face turn permutes sites. If we rename the centre colours before
turning, the same renaming still relates the two rows afterwards.
This lets one traversal search up to 576 families with the same edge row
and the same grouping of centres into triples. Each alternating face
class has four colours, with 4! choices of names per class.

These families can have different distances. We store each solution
against the exact starting position it solves. An unmarked position
remains open.

## How the scan works

1. Fix the edge labels and choose one naming of the eight centre triples.
   The worker searches this template. Its suffix filters replace each
   centre label by its order of first appearance, after symmetry actions.
   The edge part of the filter key stays unchanged. Renaming cannot
   change the order in which new groups appear.
2. At a possible solution, the first edge selects the only possible
   solved orientation. Check all twelve edges and the eight uniform
   centre triples. The template colours need not match the solved frame.
3. Undo the solution from that frame to recover the exact starting
   position, including corners. Verify membership in the batch and
   replay in both the 60-site and 72-sticker models. Only the recovered
   assignment and corner row earn credit.
4. Also play the solution from solved as a scramble. Its inverse solves
   this second position. Retain every hit, including repeated forward
   positions, for the [inverse search](GLOBAL_INVERSE.md).

The generator checks the digest of the original engine before modifying
a copy in memory. The new protocol disables corner-only merging and
the original optional first-turn masks. It keeps the normal move order.
A saved receipt contains the model digest, template, requested shard
range, all frame and solution pairs, and per-shard counts. The verifier
checks shard membership, both replays and the counts. It cannot detect
a worker that silently drops hits and adjusts the counts accordingly.

## Results on Bespin CPU

| Depth | Radius | Shared scan | All 576 separately | Hits | Forward positions | Reverse positions |
|---:|---:|---:|---:|---:|---:|---:|
| [8](results/global-palette8.json) | 5 | 0.0872 s | 7.4973 s | 50 | 10 | 10 |
| [11](results/global-palette11.json) | 6 | 0.0867 s | 28.9127 s | 284 | 35 | 39 |

The comparison covers complete normal search trees for the two selected
templates at the stated depths. It uses one CPU thread per scan and the
first timed pass. Each variant builds its own tables once and reuses them
for every assignment. The table excludes compilation, preparation and
independent replay. At depth 11, table preparation took 12.72 s shared
and 12.79 s separate. The second search pass took 0.0832 s and 28.7967 s.
The depth-8 run used the slower symmetry lookup, so times across depths
are not directly comparable.

The depth-11 edge row has trivial stabilizer, so all 576 assignments
are distinct families. Sixteen assignments had hits. Three starting
positions each produced more than one reverse position. Retaining a
single solution per start would lose at least four reverse positions.
Counts in the table refer to native positions before symmetry reduction.

For each depth, the standalone worker used multiple shards. Its sorted
hits with multiplicities matched the shared and separate single-shard
benchmarks. A separate [unrestricted test](results/global-palette-controls.json)
enumerated every scramble through depths 3, 4 and 5 for three selected
templates. It checked the complete set of matching starts and separately
compared the normal solutions. A depth-8 build also passed address and
undefined-behaviour checks with leak detection disabled. The CUDA version
compiled for SM 86. No GPU execution was tested.

## What Lean checked

[GlobalPalette.lean](../../lean/Fto/Lower/GlobalPalette.lean) checks
the edge and centre tests on all twelve solved frames. Its exact_scan
theorem proves that filtering a shared template and reconstructing the
start preserves solvability within the budget. The exclude_shared
theorem derives a lower bound of 24 **if** a legal start is missing from
a certified depth-23 tree and the filter is safe and invariant under the
allowed renaming. Those hypotheses still need proof for a production
run. Neither theorem certifies the C++ or CUDA implementation.

[The replay](results/global-palette-replay.json) checks 668 lanes in
Lean at the stated depths. These count both directions of every hit,
including repeats. The [audit at the time](results/global-inverse-counts.txt)
merges the results with prior evidence, symmetry copies and the existing
neighbour passes. The union increased by 38,976 positions modulo rotations
and 812 full-state symmetry classes. Complete families stayed at 1,663.
The [subsequent gap search](GLOBAL_GAPS.md) accounts for later additions.

## Scale at depth 23

The inverse schedule has 49,963,930,438,166 template inputs before
crediting existing evidence. Even **if** a shared scan cost the same as
one ordinary scan at the archived A40 rate of 13.15 hours, that would
still take about 6.57 × 10¹⁴ A40-hours. This scenario gives the scale of
the remaining problem. The relaxed filters, number of hits, transfer
volume and replay cost at depth 23 remain unmeasured. A few days of
rented compute cannot be justified by the shallow timings.

## Reproduce

Run these commands from the repository root with Lean, Python and C++17.
The last two commands repeat the timing experiments. The compact
receipts can be checked without running the searches again.

```sh
set -eu
(cd lean && lake build Fto.Lower.GlobalPalette Fto.Sliced)
cd lower/h200
work=$(mktemp -d)
python3 -B global_palette_verify.py > "$work/replay.json"
cmp "$work/replay.json" results/global-palette-replay.json
python3 -B global_palette.py --emit "$work/worker.cpp"
c++ -O2 -std=c++17 "$work/worker.cpp" -o "$work/worker"
python3 -B global_palette_test.py "$work/worker" > "$work/test.json"
cmp "$work/test.json" results/global-palette-controls.json
python3 -B global_palette_search.py "$work/test.receipt" --engine "$work/worker" \
    --scramble 010ad --shards 11 --depth 8 --radius 5
python3 -B global_palette_search.py "$work/test.receipt" --scramble 010ad \
    --shards 11 --depth 8 --radius 5 --export "$work/pairs.tsv"
python3 -B global_palette.py --scramble 010ad --depth 8 --radius 5 --repeat 1
python3 -B global_palette.py --scramble 010ad96d --depth 11 --radius 6 --repeat 2 --fast
```

The exported columns are shard, frame, local slot, forward state,
solution, reverse state and reverse solution. States use native site
order. Moves are hex digits with a dash for the empty sequence.
For a CUDA build, compile the generated file with
`nvcc -std=c++17 -x cu -O3 -arch=sm_86`. For the depth-11 standalone
receipt use 17 shards and the same depth, radius, scramble and fast flag
as in the timing experiment.
