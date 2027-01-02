# Projected screening of the twist ball

Run `python3 -B lower/h200/twist_project.py` for the CPU experiment. It
builds exact balls through radius six and uses the zero-turn query plus
the oriented one-turn queries. No radius-11 exclusion follows from this
experiment.

## Certificate boundary

Canonicalize the entire state before projecting. The key order here
minimizes edges, breaking ties on the full row. The same edge-orbit
numbering, corner numbering and projection must be used for all passes.
The pilot assigns edge IDs on first encounter and shares its dictionary
across passes. Distributed workers would instead need a common dictionary.

1. Enumerate all radius-ball representatives. Deduplicate only exact rows
   during expansion. Store the set of their projected keys for lookup.
2. For each zero or oriented one-turn query whose projection occurs, save
   the **complete** canonical rank in an exceptions set. Keep all distinct
   exceptions sharing one projection.
3. Regenerate the stored full ranks and intersect them with exceptions.
   Check that every regenerated projection was in the lookup set. An
   empty exact intersection excludes a crossing conditional on complete
   enumeration and correct canonicalization and queries.

A true crossing necessarily has a matching projection and will therefore
be in the exceptions set. Even a constant projection would be sound if
every exception were retained. Truncating an overflow or expanding only
one row per coarse key can lose solutions. A nonempty intersection
requires examination of witnesses.

## Measurements

The radius-six ball has 130,406 full keys. The 130,406 zero and
1,049,678 oriented one-turn queries all miss under exact comparison.
The counts below are positive probes before replay, including repeats.

| Fields retained after canonicalization | Bits | Distinct stored | Zero | One |
|---|---:|---:|---:|---:|
| Edges and both center orbits | 56 | 130,290 | 127,781 | 207,988 |
| Edges and corners | 33 | 127,394 | 392 | 2,547 |
| Edges, corners, first color in A | 40 | 129,382 | 166 | 1,052 |
| Edges, corners, first color in each orbit | 48 | 130,096 | 0 | 0 |
| Edges, corners, complete A | 51 | 129,687 | 166 | 1,052 |
| Mixed rank, 20 bits | 20 | 122,863 | 15,482 | 123,132 |
| Mixed rank, 24 bits | 24 | 129,955 | 1,073 | 8,395 |
| Mixed rank, 32 bits | 32 | 130,405 | 6 | 31 |

The experiment also inserts one symmetric midpoint from the verified
24-turn word and a constructed one-turn pair. Every projection admitted
both crossings. The 20-bit exceptions replay recovered precisely the full
intersection at each depth, both with and without the injected controls.

## Scaling estimate

An exact mixed-radix code uses the 416,888 edge representatives, 11,520
corner rows and 369,600 assignments for each center orbit. Their product
fits in 70 bits. Each center rank records the first three colors by
successive combinations of three positions from 12, 9 and 6. The last
color is forced. The 48-bit physical projection in the table keeps only
the first combination of each orbit. Its zero observed false positives
should not be extrapolated to depth 11.

For a distribution-independent planning estimate, sample an invertible
70-by-70 binary matrix uniformly, multiply the rank bits by it, and
take the leading r bits. An unequal pair collides with probability
(2^(70−r) − 1)/(2^70 − 1), strictly below 2^(−r). This follows because
every nonzero input difference has a uniformly distributed nonzero image.
For fixed ball and query sets independent of the matrix, the expected
number of false positives among Q probes is at most QN/2^r. There is
no corresponding worst-case count guarantee for an individual matrix.
The pilot uses a fixed pseudorandom seed for repeatability.

With N ≤ 46,162,240,879 from `twist_radius_bound.py`, a sorted Elias–Fano
representation retaining r−36 low bits and a unary high-bucket vector
needs at most (r−35)N + 2^36 payload bits.

| r | Payload GB | Expected false positives at 9N probes, upper estimate | At most 17N probes, expectation bound |
|---:|---:|---:|---:|
| 44 | 60.53 | 1.091 billion | 2.060 billion |
| 46 | 72.07 | 273 million | 515 million |
| 48 | 83.61 | 69 million | 129 million |
| 50 | 95.15 | 18 million | 33 million |

These estimates exclude select indexes, construction buffers, exceptions
and the cost of regenerating rows. The pilot uses hash sets. It does not
implement or benchmark the compressed index.
