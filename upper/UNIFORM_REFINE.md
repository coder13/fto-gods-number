# Refining the single-side comparison

The [uniform test](UNIFORM.md) discards a starting colour and corner pair
as soon as one route succeeds simultaneously for every normalization of
every short shape. Its survivors can use different routes for different
lifts. The optional [refinement](uniform_refine.rs) checks the actual
normalizations for all surviving lifts. It uses the same complete-key
database and admits all 27 shapes, including the shapes of the longer
family **only when the count at budget 22 is zero**.

## Why all twelve orientations are checked

Take a survivor z = X D₀ c⁻¹ for a fixed corner c. Its colour on route i
before normalization is

    yᵢ = z (c D₀⁻¹ Dᵢ c⁻¹).

For each of the twelve symmetries (Lₖ, k) used to partition inverse corners,
recover the spatial starting pair (Lₖ(X), c⁻¹ k), with the second entry
expressed as an inverse corner. Its colour on route i is

    Lₖ(X) Dᵢ c⁻¹ k = Lₖ(yᵢ k).

The colour permutation Lₖ commutes with all site gathers. The code checks
the rank lookup for this action on all 369,600 colours for every k. The
union is invariant under this operation. Individual pattern failure sets
need no such invariance. **Each of the twelve transformed colours is
tested separately** against the pattern belonging to each lift.

For each ten-turn word in the descent, including repeated D values, the
program relabels the endpoint edges 81 ways and checks equality of the
relative permutations. Relabelling commutes with the word, so bit e
always refers to the same starting lift. For each of the twelve
orientations, initialize 81 live bits. On each word, clear bit e if
any normalizer of its pattern gives a complete key. Stop when all bits
are clear. A surviving bit represents an unresolved colour, spatial
corner and lift. It does not prove that the position requires 33 turns.

Survivors of the initial test use at most 960 bitsets of 369,600 bits.
The first surviving pair per slot is also reconstructed directly from
X = z c D₀⁻¹, substituting its actual colours and spatial inverse corner
into the terminal calculations for all 12 × 81 choices. The program
checks agreement with the final 12 masks. As with the uniform comparison,
the route census and complete keys are external inputs.

## Reproduction

From data/upper, using the same inputs as the [pilot](UNIFORM.md), run

```sh
RAYON_NUM_THREADS=1 cargo run --locked --release --manifest-path ../../upper/Cargo.toml --bin uniform -- --refine 3441771689 2735755139 1026107997 88630
```

With `--refine`, timing goes to standard error and the counts on standard
output are deterministic. `--db FILE` can precede or follow `--refine`
before the slot arguments. A slot without a short route reports
`refine unavailable` because the first comparison has no anchor.

| Slot | Words available | Fixed pairs after first test | Spatial pairs checked | Individual lift tests | Remaining triples |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 3441771689 | 44 | 20,976 | 251,712 | 41,553,884 | 0 |
| 2735755139 | 90 | 1 | 12 | 990 | 0 |
| 1026107997 | 133 | 1 | 12 | 8,147 | 0 |
| 88630 | 470 | 0 | 0 | 0 | 0 |

An individual lift test checks one live bit on one word and can examine
several normalizers. Counts exclude the separate direct cross-check.
On one thread the additional setup took 0.44 seconds, and refinement
of the first three rows took 0.63 seconds, 1.7 milliseconds and
3.2 milliseconds respectively in one run. These times exclude the
initial sieve and entrance descent. These comparisons establish no
coverage of untested slots.

## Passing sparse pairs from the GPU

[Refinement.refined32](../lean/Fto/Refinement.lean) proves the extension
to nonempty sieves. It allows an independent entrance word and a choice
of normalizer for each of the 81 lifts after restoring the orientation.
The database must certify every marked shape at budget 22.

For each positive GPU count up to a chosen limit, rerun the same plan
and emit sorted colour and corner pairs. The number must match the
previous run. [The importer](uniform_pairs.rs) reconstructs the entrance
plan and demands byte equality of every permutation. It checks ordered
distinctness, recovers the ordinary multiset rank and checks membership
in the failure set along every selected route. It then invokes the same
refinement code as the direct Rust run. The GPU count is an external
completeness assumption. The CPU checks membership for each supplied
pair. [The pilot](results/pilot15.capture) matches the direct counts.

With a cutoff of 10,000, [the first two blocks](results/refine01.log)
give 32,425 and 32,725 complete slots respectively. Of the 2,198
retested slots in the first block, two still have misses. Both have
twelve signatures, so their difficult starts are covered separately
by the earlier minimum comparison. The open files retain both rows.
The method intentionally leaves larger lists for other checks.

## Pointwise finishes

For a second pass over the open slots, use all 27 shapes and up to 32
distinct gathers. The union grows from 78,975 to 170,783 balanced colours.
A larger union makes any one test weaker. More distinct routes and the
availability of a first route even for slots without a short shape can
compensate. The budget for every accepted key stays at 22.

[AllShapes.refined32](../lean/Fto/AllShapes.lean) allows a pointwise
transfer for a surviving legal triple. [Captured](../lean/Fto/Captured.lean)
connects both refinements to the transposed rows. If a duplicate-free list
of balanced marked pairs attains an upper bound on the count of marked
pairs, every actual survivor is present. Neither the GPU count nor its
input tables are checked by those theorems.

The Rust refinement reconstructs the starting colours, spatial corners
and lifted edge permutation of every surviving bit. It double-checks the
whole 12 × 81 mask for each affected pair, rotates to the fixed-corner
frame and tests a sticker round trip. [The finisher](uniform_finish.rs)
decodes each start afresh, checks parity, centres, corner fixing and its
projection slot, and searches actual ten-move entrances. It replays the
entrance and tests the specific edge and corner shift in the partial
database. No 23-turn key is accepted. This step uses the computed
database and the external identification of the physical coordinates.
The block audit reconciles every row count and retains skipped slots.

| Mask indices | Short pass including refinement | New all-shape passes without refinement | New passes by refinement | Slots needing individual checks | Individual checks | Open |
|---|---:|---:|---:|---:|---:|---:|
| [0–65,535](results/all01.log) | 65,150 | 225 | 150 | 11 | 16,428 | 0 |
| [65,536–327,679](results/all29.log) | 261,630 | 375 | 128 | 11 | 1,057 | 0 |

See [first pass](results/blocks09.log), [short refinement](results/refine09.log),
[the pointwise counts](results/finish09.log) and
[the two-sided union](results/fullmass09.log). These consecutive inputs
are 327,680 of the 25,085,166 depth-ten slots. Their weights differ and
they were selected by enumeration order.

### Run the checks

From data/upper, rebuild the three release binaries uniform, anchors and
uniform-mass with Cargo.lock. Use [the depth-sixteen files](results/orbit9-16.sha256)
and compile uniform_gpu.cu as full32 with the same flags as sieve. Both
drivers also accept `--remote host:/absolute/directory` for GPU work.
The first driver expects sieve, the second uses stream on the remote
host, and the third uses full32. All three can use the same CUDA source.
Use the same block boundaries when comparing the hashes. Audit mode
reads finished files and validates their structure and counts.

```sh
u=../../upper
python3 -B "$u/uniform_blocks.py" --until 10
python3 -B "$u/refine_blocks.py" --until 10 --limit 10000
python3 -B "$u/all_blocks.py" --until 2
python3 -B "$u/all_blocks.py" --first 2 --until 10
cat uniform-runs/a{0-2,2-10}.finish
cat uniform-runs/a{0-2,2-10}.done >pass-full09.txt
"$u/target/release/uniform-mass" pass-full09.txt
```
