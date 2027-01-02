# Sharing the checkerboard calculation across the archive

The [block filter](family_wave_ball.md) originally rebuilt a directory per
free block. The [shared index](family_wave_atlas.cpp) classifies all 369,600
colourings of one 12-site centre set once. Its 66 orbits have stabilizer
orders 1, 2, 4, 6, 8 or 18. The directory keeps every group element
carrying the orbit representative to each colouring.

Conjugate either alternating face class to the first. Its four disjoint
three-cycles on edges uniquely normalize the edge array, simultaneously
turning the adjacent centre triples. The other centre set transforms under
the 11,520-element factor. These factors act independently on the body.
The resulting key plus the list of transporting elements describes one
block even if multiple elements give the same body. Every symmetry taking
the source into that block is retained. All lifts of a target are tested
against transported source corner rows. Duplicate bodies are removed only
when reporting the resulting coverage.

For 1,448 supplied ledgers the 2,896 choices of source and face class
give 936 blocks, with 40,954 aligned source copies. There are 678,689,280
body slots before quotienting by puzzle symmetries. These are local slots
and can overlap between blocks. There are 704 free blocks. The other 232
require the extra lifts. The first pass selected a restrictive row among
64, followed by all remaining rows of the survivors. It returned 210
distinct candidate completions beyond the sources. All were in the
3,213-family snapshot. A second pass with 128 initial rows and that
snapshot excluded in advance reached the same conclusion. Only 146 of
936 blocks required any further row expansion in this second pass.
The [record](results/family-wave/atlas.txt) separates setup and loading
from the two scans, which used different filters.

## Allowing either class independently per corner

A body drawing routes from both classes lies in both corresponding blocks.
To enumerate those intersections, split each block into 81 parts by its
edge trits. Each part fixes all edges, all colours on one set and an orbit
of colourings on the other. A pair of parts using opposite classes
specifies at most one common body. The [join](family_wave_cross.cpp)
matches edges and both centre orbit types and checks the full native body
from each side. It then tries either class for each normalized corner.

The join found 131,607 pairs representing 13,028 canonical bodies. Of these,
1,448 were sources. Two of the remaining 11,580 were covered. Both were
also found in the single-class sweep. All 23,040 reconstructed solutions
passed native and 72-sticker replay. The count of distinct new families
beyond the snapshot is zero. A failed route is inconclusive about distance.

## Reproduction

From `lower/h200`, run `python3 -B family_wave_atlas.py ../../data/atlas-check`.
The output directory must be new. To reuse materialized inputs supply
`--archive PATH` with an `orbit_feed.py` directory or the cached
`bodies` and `complete.txt` from the first propagation experiment.
The driver verifies both input digests. It checks the archived result
sets and independently replays the two join completions. The large single
class pass is a computational control and produces no new proof credits.
The Lean transfer and filtering lemmas in `Fto.Lower.FamilyBall` do not
certify these native counts.
