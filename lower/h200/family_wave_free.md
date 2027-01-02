# Searching 8,870,400 FTO families together

Fix one edge permutation and a partition of the A centres into triples.
Allow all 24 ways to name those triples and all 369,600 balanced B rows.
The panel therefore contains 8,870,400 families, each with 11,520 possible
corners. Its edge permutation has trivial stabilizer under the 576 actions,
which the driver checks. No two families in this panel are equivalent
under those actions.

Two searches through different meeting groups supplied solutions in at
most 23 turns for **841,406,758 distinct starts**. This is 0.8234% of the
102,187,008,000 positions on this panel. No family closed. The panel was
chosen for reuse of a previous control. Neither the coverage fraction nor
the speed is a measurement of the hardest cases or a GPU forecast.

## How the search shares work

The [previous join](family_wave_colour.md) fixed both centre partitions.
This version fixes only one. A compatible pair of paths determines the
other palette directly. We can therefore count coverage without storing
a separate solution for each start.

The [path generator](family_wave_free_paths.cpp) uses the same 10+13 split
and inverse edge incidences as the [fixed-name search](family_wave_many.md).
It stores up to ten turns with a frame and two symmetry indices on the
target side. Each solved-side factor stores up to thirteen turns and its
frame. The two lists for both groups total 312,047,344 bytes. Storing a
24-byte receipt per distinct start in the union would take 20,193,762,192
bytes. The saved counts alone cannot reconstruct a solution. The factors
can be regenerated, and the [sample extractor](family_wave_free_sample.cpp)
shows one way to retrieve solutions.

Write a state as a map from sites to labels, and compose maps from right
to left. For a target T and solved-side endpoint Y, the matching equation is

    c_g T W p_g = Y,    W = A_h⁻¹ U p_h⁻¹.

Here U is the target-side path including its initial frame. As in the
earlier join, W is a sequence of legal turns followed by a free rotation.
The program checks this identity on all 60 sites. The edge image is fixed.
Let V = W p_g. One of the two palettes of Y is then completely determined
by the A naming, including when the symmetry interchanges the two classes.
For each of the 24 choices, look up only the endpoints with that palette.
Read off all remaining coordinates using

    T = c_g⁻¹ Y V⁻¹.

The formula forces exactly one B row and one starting corner assignment
per match. For the corners, act on Y by the inverse symmetry first, then
undo W using its corner permutation. For the B row, gather its twelve
labels through V⁻¹ and undo the colour permutation. The fast implementation
ranks this row in two six-site halves. The first half determines the
multiplicities in the second. The scalar control instead scatters through V
and indexes by the first ten labels and the order of the last two.

The [counter](family_wave_free.cpp) checks solved-side endpoints by
replaying each factor in the 60-site and 72-sticker models. Equal endpoints
in one group can be merged because every possible target-side factor
recovers exactly the same T from either copy. This is a forward coverage
calculation. Recovering every reverse endpoint would require retaining
alternative paths. The 15,433,778 and 21,878,151 solved-side factors gave
12,855,170 and 17,135,684 distinct endpoints respectively.

Each worker handles one naming of A at a time. It groups recovered starts
in ranges of 1,024 B rows and sets a bit per original corner assignment
in each range. The two bitmaps use the same numbering, so their bitwise
union removes overlaps both within and between groups.

## Results

| Meeting group | Pairs after endpoint merging | Distinct starts | Minimum missing | Median missing | Maximum missing |
|---|---:|---:|---:|---:|---:|
| 248,862 | 512,735,209 | 394,922,859 | 10,774 | 11,477 | 11,512 |
| 99,549 | 560,725,981 | 448,380,165 | 10,305 | 11,472 | 11,510 |
| Union | 1,073,461,190 | 841,406,758 | 10,252 | 11,429 | 11,494 |

The intersection contains 1,896,266 starts. The second group adds
446,483,899. Even within the best family these two searches solved only
1,268 of 11,520 starts. A miss does not rule out a solution in 23 turns.

The initial Mac run took 37.38 seconds to generate the factors and
39.88 seconds to verify, index and scan them with three workers. A fresh
rebuild took 13.58 and 34.49 seconds respectively. These are single
trials under variable machine load. Both exclude compilation, model
generation, the separate scalar and previous-method controls, sample
extraction and Lean. The previous panel took 76.13 seconds for two
groups and verification across 322,560 families. This new panel contains
27.5 times as many families but concentrates them on one edge and one
A partition. It trades explicit per-hit verification for verification
of the reusable factors. This is a throughput comparison across different
panels, not a 27.5-fold speedup on identical inputs.

[Counts and digests](results/family-wave/free/result.json) ·
[Coverage frequencies](results/family-wave/free/coverage.json) ·
[First timings](results/family-wave/free/timing.json) ·
[Rebuild timings](results/family-wave/free/rebuild.json)

## Checks and limits

* The scalar and vectorized calculations agree byte for byte on all
  8,870,400 triples of individual and union counts.
* The previous solver checked the original B partition and sixteen
  others generated from a fixed random seed. Its 434,215 and 491,928
  receipts replayed in both models. All starting corner bitmaps and
  per-family union counts agree across those 9,792 families.
* The [Lean reduction](../../lean/Fto/Lower/FamilyWaveFree.lean) proves
  the 10+13 bound for a recovered position, the body and corner matching
  condition, and invariance under replacement of a right list by one
  with the same endpoints. It assumes the identities with those factors.
* For the first group, the extractor picks one solution for each of
  15,400 B partitions using first-appearance names and the original
  A naming. The driver reconstructs the bodies independently. Lean
  checks the [15,400 explicit samples · local file](../../docs/research/local-data.tsv#L71)
  and 15,397 distinct selected reverse positions via `Fto.Sliced`.
  [Certificate manifest](results/family-wave/free/examples.json).
* The partition indexing, conversion between native factors and Lean,
  enumeration, panel identity and aggregate counts remain native checks.
  There is no proof of a distance minimum or of complete coverage.

## Reproduce

Use the pinned Lean version and Python 3.10+ with project dependencies.
The summary command checks arithmetic on the saved frequencies. Add
`--examples` to run the Lean sample verification.

```sh
cd lean
lake build Fto.Sliced Fto.Lower.FamilyWaveFree
lake env python3 -B ../lower/h200/family_wave_free.py --examples
```

For the full native rebuild use a fresh directory on a little-endian
C++17 machine with several GB of RAM and at least 2 GB of scratch space.
On Apple Silicon the main scan uses NEON. Other platforms use a portable
gather. The independent scatter control runs on both.

```sh
lake env python3 -B ../lower/h200/family_wave_free.py --run ../data/free-rebuild --examples
```

The [driver](family_wave_free.py) regenerates the inputs and checks both
searches, the previous solver's sample, the digests and the count summary.
The example option also regenerates and compares the sample receipts.
