# One comparison for all 81 edge lifts

[uniform.rs](uniform.rs) tests a sufficient condition for a **single**
depth-ten AE slot. It can handle every opposite colouring, even those
that never arise in the joint depth-ten census. This is an external
comparison conditional on the depth-15 complete-key database and the
native coordinate identifications. It does not establish the global bound.

## Failure union

A zero first count in a key's four-word record means every shift is
covered within 22 turns. Form U from balanced opposite colourings for
which **some** short-family shape and **some** one of the 24 symmetries
yields a nonzero first count. In the nine-turn return table at prefix
depth 15, U has 95,247 elements out of 369,600. The checker derives the
shape membership test from the 81 labels per shape in anchors.bin.
The short label mask 526334 picks shapes 1–8, 10, 11 and 19.

Outside U every normalization of every short-family shape has a complete
key. Taking a union over all shapes and symmetries deliberately sacrifices
some successes. In exchange a single test can serve every exact lift.

## Transport

Use right composition of gathers, so (x p)[j] = x[p[j]]. For each ten-turn
word i reaching a short-family endpoint, let b_i act on the opposite
centres, including the endpoint change of frame. Let p_i be the endpoint
corner action from identity in that same frame. An initial corner action
c becomes c p_i by the product law checked in [transport.rs](transport.rs).
Write D_i = b_i p_i⁻¹. The normalized colour key before the shape symmetry is

    X b_i (c p_i)⁻¹ = X D_i c⁻¹.

Cyclic edge-piece relabelling commutes with every move. The checker tests
each of the 81 relabellings at each selected endpoint for membership in
the short family, existence of a normalizer and equality of D_i. Recording
the image of twelve distinct B site indices obtains the permutation b_i.
The indices only track the word's effect. All tests of X use ordinary
balanced colourings.

Every spatial inverse corner is uniquely f⁻¹ k, with f among the 960
fixed corners and k a site symmetry among the twelve rotations. The
checker compares these products as sets and checks closure of U under
each corresponding operation y ↦ L_k(y k), where L_k is the colour
permutation. These operations are bijections, so closure is equality.
If X D_i f⁻¹ k lies in U for all i, then L_k⁻¹(X) D_i f⁻¹ lies in U
for all i. Thus searching every X on the 960 rows suffices.

For each such c use z = X D_0 c⁻¹ as the unknown. A failure of this
sufficient test requires

    z in U
    z (c D_0⁻¹ D_i c⁻¹) in U for every later i.

The implementation begins with 95,247 × 960 = 91,437,120 candidates
and filters in place. The first route absorbs the arbitrary X. Later
permutations use three byte lookup tables on long lists and direct
two-bit gathers on short lists. Farthest-first ordering by Hamming
distance and the cutoff at 20 routes only affect how often the test
succeeds. Zero survivors certifies this slot under the stated assumptions.
Positive survivors can still admit complete keys, partial keys or a
solution from the other side.

## Reproduction

Use the existing phase1.bin, anchors.bin and
open-orbit9-repeat-away-counts15-96.bin in data/upper. From that directory run

```sh
RAYON_NUM_THREADS=1 cargo run --locked --release --manifest-path ../../upper/Cargo.toml --bin uniform -- 88630 119672 147148 226340 294192
```

The sample takes the first five entries of the mask files that have all
26 nonzero labels available. This is intentionally a favourable sample.
The histogram starts **after the second route**.

| Slot | Distinct short D | First zero after route | Survivors immediately before zero |
| ---: | ---: | ---: | ---: |
| 88630 | 103 | 12 | 3 |
| 119672 | 117 | 11 | 9 |
| 147148 | 117 | 12 | 2 |
| 226340 | 117 | 10 | 89 |
| 294192 | 117 | 12 | 4 |

The single-threaded sieve took roughly 0.26–0.50 seconds per slot on the
test machine, excluding setup, word search and lift checks. The sample
does not measure how many slots would pass in a full run.

## Transposing the corner test

Set y = X D₀ and hᵢ = D₀⁻¹ Dᵢ. For each balanced y, precompute a row V(y)
whose bit c records whether y c⁻¹ belongs to U. The same corner must
survive V(y) and every V(y hᵢ). A row uses 30 words of 32 bits for all
960 fixed corners. The CUDA version pads each row to a warp of 32 words.
It ignores the two zero words. Balanced colours can be indexed by
separating the first and last six positions. Given the high six colours,
the required multiplicities in the low half are determined. Within those
multiplicities, the rank of the low half is independent of the high half.
This gives two tables of 4,096 entries each.

[Transposed.words32](../lean/Fto/Transposed.lean) proves that empty
intersections of these rows suffice. The theorem permits extra set bits.
The [Rust planner](uniform.rs) checks lift families, caches the identical
rotation for all 81 relabellings, and exports relative permutations.
[The C++17 and CUDA implementations](uniform_gpu.cu) build the transposed
table from the raw union and corner actions. For both the depth-fifteen
and depth-sixteen databases, [all stage counts](results/check-uniform.log)
agree between the Rust sieve, the C++ transposition and the GPU. The fast
kernel agrees on the final counts. For depth sixteen the 78,975-colour
union left only 5,235 fixed pairs on one of the 128 sampled slots.
Refinement covered all of those.

The [first consecutive block](results/block0.log) starts at index zero
of mask0.bin and covers 32,768 projection slots. It has 30,229 empty
intersections, 2,538 positive counts and one slot without a short route.
The latter uses the sentinel -1. An empty intersection certifies a slot
only under the external data and physical correspondence hypotheses.
These slot counts are separate from the overlapping physical starts
counted in the spatial audit.
