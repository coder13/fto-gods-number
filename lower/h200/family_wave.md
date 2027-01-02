# Searching many FTO families together

[Short solutions shared across families](family_wave_reach.md) cover
20 additional complete bodies in Lean. The same experiment checks
symbolic exception lists against a full scan of 1,824 more families.
[Internal replacements](family_wave_rewrite.md) then resolve 5,128 of
the remaining assignments on this particular route plan.
[Sharing missing cases](family_wave_shared.md) tests automatic grouping
on held-out families and compares direct and shared searches.
[Alternative first turns](family_wave_seams.md) close two 20-turn
anchors and add 672 bodies to the 2,541-family snapshot.
[Checkerboard blocks](family_wave_ball.md) test hundreds of thousands of
bodies at once by starting with the most restrictive corner assignments.
[Shared block indexing](family_wave_atlas.md) extends the test to all
1,448 source ledgers and lets the two face classes cooperate per corner.
[Named recovery](family_wave_names.md) uses one shared table to recover
all successful colour and corner assignments for a given prefix through
nine remaining turns. It retains inverse results before deduplication.
[Shared centre patterns](family_wave_product.md) test four necessary
corner assignments across all edge permutations. Combining six routes
recovered ten two-corner matches missed by checking routes separately.
[Batched suffix search](family_wave_batch.md) checks up to 11,520 corner
assignments together and completes five further families in Lean.
[Shared meetings](family_wave_many.md) reuse the solved side across
560 different families and compare 10+13 and 11+12 on the same targets.
[Shared colour assignments](family_wave_colour.md) check 576 names
per template and measure partial coverage across 322,560 families.
[Leaving a palette free](family_wave_free.md) shares a 10+13 search
across 8,870,400 families and extracts one Lean-checked example for
each of 15,400 partitions of that palette.
[Corner probes](family_wave_gate.md) test whether a proposed set of
routes can finish whole families. Five checks exposed missing coverage
in all 1,135,411,200 families in the wider experiment.
[Fixed-edge finishes](family_wave_slice.md) share the exact missing
checkerboard actions between entries, with 321,305 complete blocks
across two tests. The blocks cut across the usual family boundaries.
[Two-turn continuations](family_wave_fan.md) share replay across 16
extensions and count coverage in partial blocks. A separate edge
census bounds what complete blocks alone could achieve.
[Conditional shortcuts](family_wave_dual.md) and the other face class
repair 13,602,985 gaps and complete another 192 fixed-edge slices.
The 291 colour-dependent rules are checked in Lean.
[All 81 edge settings](family_wave_offsets.md) give 8,052 conditional
rules. Counting across all centre colours shows which pairs of entries
can ever finish a block with these rules. The same two input lists
yield 272 additional complete blocks over the B-only baseline.
[Eight continuations in one replay](family_wave_fold.md) took 13.01 s
versus 116.29 s for separate passes. Shorter entries with a shifted B
finish added 12,352 blocks beyond the simpler join reductions.

The [factorized search](#factorized-search) below can leave **both**
centre classes free. It preserves the forward and inverse results of
each compatible pair. The earlier one-class test measures the savings
against separate scans.

The old [palette search](GLOBAL_PALETTE.md) fixes the edges and both
partitions of centre sites into triples. The new CPU search fixes the
edges and just **one** partition. A matching solution and its ending frame
tell us exactly which starting position to credit.

A face class has 12 sites. There are 12! / ((3!)⁴ 4!) = 15,400 partitions
into four unnamed triples. Each pair of partitions allows 24² colour
assignments. One query therefore ranges over 8,870,400 labelled bodies
before symmetry reduction. A hit solves one start. It leaves every other
corner assignment in that body unclassified unless there is separate
evidence for it.

## Direct comparison

On the Mac, one CPU thread, fixed scramble `010ad96d`, first face class,
suffix radius six. The reference reused one indexed suffix table across
all 15,400 separate template scans. Both implementations wrote all paths.
The reference checks frame and solution multisets including repeats, and
checks that each reference hit belongs to its declared template.

| Depth | Reference search | New search | Speedup including setup | Matching paths | Distinct starts |
|---:|---:|---:|---:|---:|---:|
| [9](results/family-wave/reference.json) | 3.357 s | 0.00616 s | 39× | 12,204 | 9,455 |
| [10](results/family-wave/reference10.json) | 50.227 s | 0.0449 s | 152× | 83,416 | 51,379 |

These are single trials at each depth. The search columns exclude setup,
compilation and replay. Setup took 12.02 s versus 0.365 s at depth 10.
The reference writes a progress record per template. The comparison
measures this particular implementation and position. A separate
[replay with paired output](results/family-wave/pairs.json) took 1.15 s
to check and export the depth-10 paths. Retaining only the first solution
for each start would lose 827 of 51,600 distinct inverse endpoints.

## Why the join works

1. Split a normal solution after D − R turns. Handle shorter solutions
   directly. Enumerate all normal suffixes of lengths zero through R,
   building backwards from frame zero. Include all prefixes of length
   D − R. Check the normal move rule at the join as well.
2. Normalize the 12 edges by the unique frame relabelling sending the
   first edge to zero. The program checks that the frames act regularly
   and are closed under composition. An even permutation with its first
   entry fixed is determined by the next nine entries, since parity fixes
   the last two. Rank these entries in the remaining 11! / 2 possibilities.
3. Replace colours in the selected class by their order of first
   appearance. Pack the twelve two-bit labels alongside the edge rank.
   Both parts of the key are exact. Hash collisions only lengthen a chain.
   All suffixes on a chain keep their full keys and paths.
4. Equal keys give the same edges up to a unique frame and the same
   selected triples up to a change of names. The slot that supplies the
   first edge on the suffix side determines which frame sends that edge
   to the prefix's first edge. Undo the combined path from that frame.
   This reconstructs the other centre partition, the names in both
   classes, and all corners. Conversely, every qualifying solution
   necessarily meets these two tests at its split.
5. An independent checker replays the recovered start and the inverse
   endpoint on both native sites and 72 geometric stickers. It verifies
   the chosen edges and partition. The saved raw stream preserves every
   solution, even when several solve the same start. The optional paired
   TSV has forward state, solution, inverse state and inverse solution.
   The forward-only export keeps one solution per state and loses information
   needed for inverse coverage.

The enumeration argument and software checks are research evidence.
Lean checks the algebra below. The native enumeration is still outside Lean. Replaying
positive results cannot certify that a missing position requires more moves.

## Depth 11 and scale

The same 16 edge orbits were searched with [class 0](results/family-wave/both0.json)
and [class 1](results/family-wave/both1.json) fixed. The two searches found
1,183,139 and 828,130 distinct starts. Their intersection fixes both
partitions and equals the 418 distinct starts from the reference. Their
union contains 2,010,851 starts before symmetry reduction. Both controls
reproduced the complete 4,190-path reference multiset. For these runs
the matching paths were generated once and checked separately. Inverse
counts in the reports are per group and may overlap between groups.

The current implementation supports suffixes through six and prefixes
through eight. At depth 23 the exact mean number of matches over all
one-class queries would be about 1.61 × 10¹⁴. Each normal solution
determines one edge row modulo the twelve frame relabellings and one
selected partition. Divide the total number of normal paths by
(12! / 2 / 12) × 15,400. The resulting [mean](results/family-wave/scale.json)
does not assume uniformity. Actual groups vary greatly. Enumerating all
matches this way is impractical at depth 23.

## Factorized search

An edge row leaves 15,400² pairs of centre partitions, or 136,604,160,000
labelled bodies. A body fixes the edges and centres and leaves 11,520
corners. Searching across this range does **not** give a solution for
each member.

The [builder](family_wave_blocks.cpp) stores lists of compatible prefixes
and suffixes instead of writing a line for every path. For an edge-only
query use side 2. Sides 0 and 1 also constrain the named partition.
The key normalizes the midpoint edges under the 12 frame relabellings.
In the default format the first actual edge also fixes which frame to
use for every suffix in the block. Count the valid products by multiplying
counts of last and first turns, excluding disallowed seams. An empty half
uses a separate boundary value. Short paths before the cut go straight
to the output. A fixed opening consumes part of the 23-turn budget.

For a solution consisting of prefix P then suffix Q ending at frame F,
the start is F Q⁻¹ P⁻¹. The inverse result starts at solved P Q and
has solution Q⁻¹ P⁻¹. Multiple solutions of one start can generate
different inverse positions. The [reader](family_wave_cover.cpp)
therefore forms both unions separately, before discarding duplicates.
In each direction it groups identical colour rows. It can also merge
permutations with the same action on all these rows, keeping the union
of their boundary masks. Full expansion replays each half on 60 native
sites and 72 physical stickers.

For a particular forward body B, look up B P against F Q⁻¹ at the
noncorner sites. For an inverse body C, look up C Q⁻¹ against solved P.
In palette mode, replace centre colours by first-appearance indices for
each lookup. The two sets of four colours occupy disjoint classes, so
this tests all 24² assignments together. Every reported start retains
its actual colours. This positive-only mode checks complete solutions
in both models and the Python runner checks the selected bodies and
replays each answer again.

[Lean](../../lean/Fto/Lower/FamilyWave.lean) proves the two grouping
identities, the body tests, transport of allowed colour relabellings,
reuse of the prefix edge action and the conditional frame identity.
It does not verify the enumeration, data structures or saved computation.

### Measurements

On one Mac CPU thread, for [16 depth-11 edge rows](results/family-wave/blocks.json),
the raw join emitted 18,085,745 matches in 8.23 s (323 MB). Factorization
wrote 136,025 blocks and short paths in 1.14 s (33 MB). Index setup
took about 0.25 s separately. The full endpoint sets and total path
counts matched a replay of the raw stream for each row.

| Reader query per edge and direction | Forward positions | Inverse positions | Seconds |
|---|---:|---:|---:|
| All positions | 11,865,118 | 11,856,638 | 18.93 |
| One labelled body | 138 | 121 | 4.62 |
| One pair of partitions, 576 bodies | 418 | 401 | 5.01 |

Counts sum distinct positions per query. Directions and queries may
overlap. Times exclude the raw reference comparison and Python audit.
The focused rows answer smaller questions than the first row. The
418 starts agree with the earlier independent two-partition control.
The [optional shared frames](results/family-wave/frames.json) saved just
1,658 of 2,936,651 suffix entries. Keep separate frames by default.

For a second test, take 32 distinct 12-turn openings from verified
23-turn solutions in family 1179 and search up to 11 further moves.
The raw join produced 17,447 paths before rejecting 350 illegal seams.
All 17,097 retained paths were accounted for. Each planted start and
inverse was recovered. These selected openings do not exhaust depth 23.

### Batch catalogue

The [catalogue](family_wave_catalog.cpp) groups prefixes by their exact
permutation of the twelve edge sites, independently of the input.
It applies each action to a batch of edge rows and links it to the
appropriate cached suffix list. Two 32-bit indices describe a product.
The lists preserve the original moves, including paths with identical
edge actions and different centre or corner actions. Shorter prefixes
are indexed by the normalized inverse edge permutation. The count
mode discards each batch after counting. Expand mode writes the default
factor format for the reader. Both halves currently support up to six
turns in the catalogue. The standalone builder supports eight plus six.

The [batch test](results/family-wave/catalog.json) processed 7,455
selected edge rows in 59 batches of up to 128. The 449,280 five-turn
prefixes used 102,049 different edge actions. With a radius-six suffix
index, counting 892,645,359 matching paths took 34.40 s plus 0.24 s
setup. Two runs produced the same per-row digest. The largest batch
used 4,307,208 bytes of pair indices, excluding both catalogues and
vector capacity. Every 59th row gave 127 checks. Exporting those full
blocks took 2.13 s versus 3.72 s for the standalone builder, including
setup. Every half, frame and product count agreed after sorting blocks.

These timings measure the front of the search. The dense reader still
formed over 17.2 million combinations in each direction for 18.1 million
paths. Counting path pairs cannot establish coverage of a family. A
depth-23 search still needs a way to prove that whole sets of positions
are covered without expanding the products. These tests give no A40 ETA.

### Reproduce the factor tests

From `lower/h200`, run the following. Omitting `--all` runs only the small
split, corruption and opening tests. Counts and endpoint digests should
agree. Output sizes can vary with timing strings.

```sh
python3 -B family_wave_blocks.py --all
python3 -B family_wave_blocks.py --all --share
python3 -B family_wave_catalog.py --pivots
(cd ../../lean && lake env lean Fto/Lower/FamilyWave.lean)
```

## Independent batching control

A separate tagged worker processes up to 16 different templates with one
suffix table. The unused top four bits of a 23-turn path carry the lane.
Every lane receives the same ordinal interval in its own tree. A partial
frontier drains at group boundaries. Receipt replay checks the lane,
shard, frame, prefix, move order, both directions and path multiplicities.

On [Bespin's RTX 3050](results/family-wave/gpu.json), depth 11, 17 shards
and 8,192 nodes per batch, two trials per width averaged 62.6, 41.3 and
30.0 ms for widths 1, 4 and 16, respectively. The number of forward kernel
launches fell from 1,528 to 208. Setup cost 21.04 s once. These short GPU
timings refer to the initial tagged worker before CPU threading was added.
The [Mac](results/family-wave/mac.json) reproduced its path digest.
The [four-thread CPU test](results/family-wave/team.json) used a batch of
1,024. CPU workers share read-only tables and use private scratch buffers.
They run separate groups in parallel. Width 16 gives one group and one
active CPU worker. No depth-23 or A40 speedup is established.

## Reproduce

Run in `lower/h200`. Use a fresh directory. The regression suite deliberately
feeds truncated receipts to the checker, so six rejected inputs are expected.

```sh
set -eu
w=$(mktemp -d)
c++ -std=c++17 -O3 family_wave_join.cpp -o "$w/join"
c++ -std=c++17 -O3 family_wave_check.cpp -o "$w/checker"
python3 -B family_wave_build.py > "$w/wave.cpp"
c++ -std=c++17 -O3 -pthread -I. "$w/wave.cpp" -o "$w/wave"
python3 -B family_wave_test.py "$w"
python3 -B family_wave_scale.py > "$w/scale.json"
cmp "$w/scale.json" results/family-wave/scale.json
gzip -dc results/family-wave/3050.log.gz > "$w/gpu.log"
python3 -B family_wave.py "$w/gpu.log" --raw > "$w/gpu.json"
cmp "$w/gpu.json" results/family-wave/gpu.json
gzip -dc results/family-wave/example.log.gz > "$w/sample"
python3 -B family_wave_join.py "$w" --depth 10 --side 0 --scrambles 010ad96d \
  --recheck "$w/sample" --pairs --export "$w/pairs.tsv"
python3 -B family_wave_reference.py "$w" --depth 9
python3 -B family_wave_reference.py "$w" --depth 10
for side in 0 1; do
  python3 -B family_wave_join.py "$w" --side "$side" --reference "$w/gpu.json" \
    --save "$w/side-$side.log"
done
FTO_WAVE_THREADS=4 python3 -B family_wave.py "$w/team" --engine "$w/wave" \
  --batch 1024 --widths 1 2 4 8 16 16 8 4 2 1
```

For CUDA use `nvcc -std=c++17 -O3 -arch=sm_86 -I. -x cu "$w/wave.cpp" -o "$w/gpu"`
and run `python3 -B family_wave.py "$w/new" --engine "$w/gpu"`.
The join itself uses the CPU. Raw logs contain timings, so byte digests
identify a particular run. Compare path digests and counts across runs.
