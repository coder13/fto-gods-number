# Shared right-side searches over a lifted shell

All commands below run from `lower/h200`. The frozen evidence needs only Python.

```sh
python3 -B six_generic_witnesses.py
```

`six_generic_witnesses.samples()` returns a dictionary from native 60-byte starts to lists of 23 move indices after checking the decompressed word digest and validating the native and sticker models. `verify()` additionally reconstructs each initial state from the raw paths, checks the actual meeting, and checks the assignment counts. Both cover two sampled partitions. No unmatched case receives a distance claim.

## From eight orientations to 48

For a fixed target and a canonical left edge e, compute all target images under the solved stabilizer, modulo pure recoloring. For every image T and edge e form the transformed edge T[e], then record (e, image, transport) at the canonical destination f. This transpose gives one stream of right rows per f. Two different incoming records can originate at the same e. Retain both. A destination may have more records than there are orientations. The worker checks the stabilizer-weighted sum over its incoming records, namely the sum of |Stab(f)| / |Stab(e)| equals the orientation count.

The labelled left shell carries the center site permutation V rather than one arbitrarily selected route per colored state. Changing representatives by (p,c) replaces V by A V p, with solved A = c solved. In the transformed target product this replaces the target by c T A⁻¹. The pair (A⁻¹,c) fixes solved, hence the resulting target is still among the retained orientations modulo pure recoloring. Endpoint stabilizers on the right remain relevant. The eight-orientation test normalizes the entire transformed row over the ties at f. The generic positive sampler only runs ordinary right edges with trivial stabilizer.

```sh
python3 -B six_incidence.py
python3 -B six_incidence.py --shell
```

The first command compares all framed words of length zero through four for 10614 against the transposed lifted ball. Both give 6,291 distinct endpoints. The second uses the frozen right path to select edge 15633. It checks a full 11 + 12 intersection with and without internal ordering. The same exact archived meeting survived both. A separate recurrence tracks the last axis and which second faces can extend an ordered singleton. It checks each side's row counts independently.

| 10614, edge 15633 | Left visits | Repeated right | Shared right | Repeated seconds | Shared seconds |
|---|---:|---:|---:|---:|---:|
| All extensions | 2,370,283 | 60,236,872 | 7,529,609 | 1.95 | 0.38 |
| Internally ordered | 1,455,273 | 28,259,600 | 3,532,450 | 0.95 | 0.22 |

These are one-thread single-bucket measurements on ARM64. Exclusion would require every bucket, tied endpoints, overflow handling, every relevant shorter length and independent checks. The experiment supplies none of those global conclusions.

## Generic palette assignments

```sh
python3 -B six_generic.py --save six_generic_reproduction
```

Use a fresh path. The original samples are in `results/six-generic`. Each native input has an asymmetric edge. The 576 edge images reduce to 48 after normalizing the first edge label to 24. Both input partitions have the same edge, so their lists and incidence graph agree. The second example rotates two triples of center sites in the first.

Within each palette of twelve center sites, form four occupancy masks, one per color. Sort these four masks and assign digits by their ranks. This 48-bit key is identical exactly when both partitions into triples agree. A match forces a unique bijection of labels in each palette, since every label occurs. The two palettes thus permit 24 × 24 assignments without looping over them. Because the common edge has trivial stabilizer, no two distinct assignments with this edge are symmetry-equivalent.

The right table stores every raw projection and its source and path indices. A hit determines the entire input from the actual left and right paths. In the notation (pᵥ,cᵥ) for an orientation, (pɢ,cɢ) for its endpoint transport and L, R for framed path permutations, the equation is

    cɢ cᵥ X pᵥ L pɢ = solved R

Invert it to recover X, including the corner pose and the exact center assignment. Save the first route found per distinct X. The compressed raw rows are tab-separated partition index, orientation index, transport index, left token and right token. The compressed word rows give input hex and hexadecimal turns in the same order. The tokens encode one frame digit followed by 11 or 12 turn digits, with the entire integer written in decimal.

The saved run built 1,372,402 right entries in 0.123 seconds and scanned 5,824,634 left entries per partition in 0.779 seconds combined on edge 66. End-to-end native time was 22.12 seconds including graph and shell construction. It found 24,403 and 25,034 distinct inputs respectively, hitting all 576 assignments for each partition. Of those, 26 and 27 belonged to the two original unmapped assignments. The sample covers 49,437 of 13,271,040 possible starts in this pair of partitions.

The global ordered visit counts for one partition are 2,561,794,873,344 left and 690,007,250,112 shared right. Repeating the right traversal per incidence would cost 33,150,027,757,462 visits. These are counts from the recurrence, not searches performed. The right median is 1,454,360 and the maximum is 90,747,039. The sample uses a fixed workload band, checks row counts and rejects oversized jobs. An exhaustive implementation would need chunking or another storage scheme and full stabilizer treatment.
