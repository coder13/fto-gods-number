# A shared search for 11,520 regular FTO positions

See [the time-limited symmetric attempt](ATTEMPT.md) for the prepared depth-23 job. New jobs use schema 3. Keep old job sources for earlier receipts.

For one scramble, hold **all edges and both colour-centre orbits** fixed.
Search the projected position once. Every word reaching one of the twelve
solved frames on those sites determines exactly one initial corner row by
inverting the word on that frame. Record that row. An absent row after a
complete through-23 search is a candidate for a distance of at least 24.
The program constructs a legal scramble for it. A shallow test, a partial
shard set or a complete set of hits for all rows establishes no such bound.

This is experimental search software. The [Lean reduction](../../lean/Fto/Lower.lean)
states the mathematical obligations. The native engine and its receipts
have no automatic Lean verification. No through-23 exclusion is asserted.

## Quick checks

Run from the repository root on a little-endian machine with Python 3.10+
and C++17. The CUDA build defaults to `sm_90`. Select a different target with
`GPU_ARCH` if needed. The build writes under `data/lower-gpu`.

```sh
bash lower/h200/build.sh cpu
python3 -B lower/h200/test.py data/lower-gpu/engine-cpu
bash lower/h200/build.sh gpu
python3 -B lower/h200/test.py data/lower-gpu/engine-gpu
```

The small suite compares the covered corner set with unrestricted
16-way sticker traversal through depths 0–4, including a nonidentity
frame, two symmetry reductions, a negative example and a zero-radius run.
It also exercises restart, replay, witness reconstruction and rejection of
missing, truncated, swapped and incorrectly counted receipts. A separate
test builds the production edge lookup (~1 GB host plus device), compares
10,000 keys to direct enumeration of all 576 transformations on the CPU,
then runs the first small case with this index.

```sh
python3 -B lower/h200/test.py data/lower-gpu/engine-gpu --fast
```

To exercise the command line without the large index, try this small job.

```sh
tool=lower/h200/run.py
engine=data/lower-gpu/engine-cpu
job=data/lower-gpu/tiny
python3 -B "$tool" init "$job" --engine "$engine" --base 021 \
    --depth 4 --radius 2 --split 1 --shards 3 --batch 32
python3 -B "$tool" work "$job" --engine "$engine" --stop 1
python3 -B "$tool" work "$job" --engine "$engine"
python3 -B "$tool" collect "$job"
```

The example should cover one row and leave 11,519 missing. The generated
scramble demonstrates reachability. Its length is not a distance estimate.

## Queue a future H200 job

Use a new directory for each plan. Input is a string of native lowercase
hex digits, one per move. Digits 0–7 mean `R L U D F B BR BL` in repository
order, 8–f their inverses, and `-` denotes the empty scramble. Physical
Omelettehedron notation is different. To use the legacy ladder's scramble
as an example body, first make the plan below. This reads a position only,
without assuming any earlier exclusion, solve depth or likelihood of success.
A more promising base may come from a separate hard-position screen.

```sh
tool=lower/h200/run.py
engine=data/lower-gpu/engine-gpu
job=data/lower-gpu/ladder-r11
base=0d9403ac028c0d3528be8b4fa86d02f1487d9a6dc7456f2894e379bfbfe061a3d8abf87a7030b61a4a4bc3e415ad1a921a1ad05858d058
python3 -B "$tool" init "$job" --engine "$engine" --base "$base" \
    --depth 23 --radius 11 --split 5 --shards 4096 --batch 131072 --fast
```

`init` prints sizes without launching the binary. The following commands
actually schedule work. A worker builds the filters once and processes
its assigned shards in one process. For a pilot, add `--stop 1` to
`work`. This still incurs the entire reverse build. For a cheaper preliminary
benchmark create a separate depth-17/radius-8 plan. The full run is large.

```sh
CUDA_VISIBLE_DEVICES=0 python3 -B "$tool" work "$job" --engine "$engine"
python3 -B "$tool" collect "$job"
```

On N GPUs sharing the same filesystem, run one process per GPU with
`--start i --stride N` for distinct zero-based i. Use the same binary on all
workers and pin each to a single GPU. `--stop` is exclusive. An interrupted
worker can resume using its original arguments. Verified shards are skipped.
Only the unfinished shard is lost, and the in-memory reverse filters are rebuilt.
The filesystem must support atomic hard links. A racing writer cannot replace
an existing result. Keep logs and the final report outside the job directory.

For a symmetric body add `--orbit` at initialization with `--split` at least
2. Inspect `first` and `unfiltered_leaves` in the plan output before paying
for a run. An empty scramble tests every corner-only position and needs
one first move. With all 16 first moves present, omit this option because
its unrestricted second turn adds work.

### Scale

* Ordinary normal words of length 12 number 27,119,666,184,192. At depth 23
  with radius 11 the first filter probes occur at length 12. The empty
  body's first-move reduction brings this to 2,097,713,479,680. Both counts
  exclude shorter prefixes, reverse construction and all positive probes'
  descendants. These counts are independent of the 11,520 corner choices.
* The reverse construction inserts 47,610,310,392 words up to radius 11,
  counting the empty word once. There is no guarantee of a particular false
  positive rate. Inspect the observed per-depth `expanded` counts and elapsed
  seconds across several shards before estimating runtime.
* Radius 11 reserves 136,810 MiB of filters on the H200 profile or 126,570 MiB with gpu-small. Radius 10 reserves 13,930 MiB.
  Add roughly 1 GiB for the edge map, driver overhead and
  `(max(depth,radius)+2) × 16 × batch × 48` bytes of frontier/hit buffers.
  At depth 23 and batch 131072 these buffers consume 2,400 MiB. Budget
  at least 138 GiB of free device memory for the H200 profile for the example and several GiB
  of host memory. Allocation failures stop the worker. Decreasing batch
  size reduces buffer memory. Decreasing radius increases forward work.
* The CPU executable shares the enumeration algorithm and is intended
  for small checks. Without `--fast` every fingerprint scans 576 images.
  `--fast` is mandatory for radius above six. The depth limit is 24 and
  the largest split is six. Radius zero disables reverse filtering.

## What must hold for an exclusion

1. **Legal candidate.** The model reads [Data.lean](../../lean/Fto/Data.lean).
   Sites 0–23 are corner colours, 24–35 individual edges and 36–59 regular
   centre colours. The turn word `[0,1,2,12]` repeated nine times fixes
   every noncorner site. That seed and its 16 single-turn conjugates reach
   11,520 distinct rows by BFS. To request a corner row, pull it back
   through the base word, reconstruct a seed path, append the base and
   replay all 60 stickers. See [Witness.lean](../../lean/Fto/Lower/Witness.lean).
2. **Complete language.** Same-face adjacent turns shorten. Opposite faces
   commute and are ordered by increasing face number. Applying those
   rewrites preserves the endpoint and never lengthens the word. A goal is
   checked at each visited depth, including zero and the depth cutoff.
   The first edge identifies a candidate frame, then all remaining sites
   must match. Reaching a goal does not end expansion because a longer
   hit may cover a different corner. Compare [Batch.lean](../../lean/Fto/Lower/Batch.lean).
3. **One-sided suffix filter.** For every radius r up to the requested
   limit, insert fingerprints of the solved body, the one-turn word
   0, and all words starting with 0 followed by one of 1,3,7,9,11,15
   and a fresh normal suffix. The third move is unrestricted. The
   symmetry group maps every frame/first-turn pair to (0,0). After
   normalization, a symmetry fixing this pair can move the second turn
   to the list. Normalize the suffix again after that symmetry. The Lean
   theorem [seeded_of_pairs](../../lean/Fto/Lower/Reverse.lean) recovers
   the original filter premise for any stable test. This reduction
   works independently of the starting body's symmetries.
4. **Invariant key.** Among the 576 images choose the smallest edge rank.
   Ties minimize a 64-bit hash of the entire transformed centre row.
   Every transformed position has the same set of images. The fast
   index enumerates the even edge permutations in lexicographic order,
   grouping them by orbit. It stores one map to the representative and
   uses *all* stabilizers of that representative to cover ties. For an
   even permutation the first ten symbols determine the last two.
   The model checks parity preservation. Each insertion uses atomic OR
   on a 256-bit Bloom block's component words. All writes finish before
   any query kernel. Hash coincidences may add work, never remove a hit.
5. **Optional starting symmetry.** The subgroup preserving the initial
   36-site body acts on first moves. Search one representative per orbit,
   leaving the next move unrestricted and normalizing the remaining tail
   starting with that next move. The collector closes every reported
   corner under the same subgroup, including depth-zero hits. See
   [Stabilizer.lean](../../lean/Fto/Lower/Stabilizer.lean).
6. **Coverage and trust.** Prefixes are in native numeric order. Shard i
   receives the half-open interval between floor(iP/N) and floor((i+1)P/N)
   of the P prefixes. Shorter hits belong to shard zero. Receipts bind
   source/model hashes, binary digest, parameters, range, expansion counts
   and one solution per locally covered corner. The collector checks
   checksums, exact shard set, counts before filtering, and replays saved
   hits. Filtered level counts and absence of omitted hits still rely on
   the worker. Checksums detect accidental corruption, not forged results
   or incorrect CUDA execution. To recompute and compare receipts run
   `work --replay` with an independently built binary and the same sources.
   A publication-quality exclusion still needs an independent audit of
   negative results or a checked certificate discharging the Lean premises.
