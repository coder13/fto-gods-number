# Compact costed corner fibres

For a center key z, let W_z(g) be the minimum recorded cost of a
middle scramble that fixes edges, produces z, and has labelled corner
permutation g. Let K contain the 225 recorded corner permutations and
their costs. The inner cost of corner permutation h is

    D_z(h) = min { W_z(g) + cost(k) : k in K, k*g = h }.

Keep h when D_z(h) plus the outer edge cost is at most 23. The
corner group has 11,520 labelled permutations and the same number of
distinct solved color images. Thus a permutation ID suffices for
equality of reachable corner colors. The multiplication table is
constructed from the physical site permutations. This avoids storing
a 24-site state for every candidate. A sparse list of (g, cost) per
center key and a scratch array of 11,520 byte costs implement the
min-plus union. Repeated (z,g) entries can safely retain the cheapest
cost. The generic union and dominance statements are in
`lean/Fto/Lower/CornerCostUnion.lean`.

For the 225-element K, summing |K ∩ K*g| over the whole corner group
gives 225² = 50,625: each ordered pair (a,b) in K² determines exactly
one g with a*g=b. The measured mean is 50,625/11,520 ≈ 4.395. This is
a uniform-group statement; actual middle actions need not be uniform.
The full overlap distribution is recorded in `bench.json`.

The codec union reproduces the full-site histogram in
`edge-fibre-v1/joint-union.json` for the frozen single-B input.
The timed union took about 8.7 seconds on this Mac, excluding codec
build and synthetic controls. A separate synthetic control groups
different actions under shared keys and repeats some rows; its result
matches direct physical-model composition. These synthetic rows are
not claimed as puzzle certificates.

The codec is a computational input. Its generator checks all 184,320
inverse transitions and the distinct color images. The generic
min-plus theorem and earlier factor injection are kernel checked.
A complete multi-action search and its global symmetry quotient remain
separate tasks. The unsharded native union holds the B rows in memory;
large runs should partition by center key and add the disjoint
histograms.

Reproduce with the archived A/B tables described in
`../edge-fibre-v1/README.md`:

```sh
python3 -B lower/h200/global_checker_corner_codec_bench.py --centers /tmp/a.bin --fibre /tmp/b.bin --output /tmp/codec-bench.json
```
