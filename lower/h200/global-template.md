# Pruning FTO suffixes across all families

The [follow-up experiment](global-frontier.md) extends the count through
eleven, tests two earlier rejection stages and constructs at least 5,045
distinct solvable completions per short projected pattern in Lean.

## What the index answers

A family fixes the 12 edges and 24 centre colours and allows 11,520
corner rows. An unnamed template also forgets which of the four colours
on each checkerboard occupies each triple. It retains the edge permutation
and both partitions into four triples. Up to 576 named families share
one template before spatial symmetry. There are 98,611,144,325,792
canonical templates and 56,800,010,473,823,856 canonical families.

Given a prefix, apply it to the template. If the resulting template is
outside the remaining radius, reject that prefix for **all** colour
assignments and corner rows. This can remove as many as 6,635,520
concrete inputs per test. A hit says some route solves the edges and
regroups both centre palettes. Its corner row and colour names still
need checking. The same starting family can have many other prefixes.

## Exact projected census

| Remaining turns | Templates within radius | Named families within projection |
|---:|---:|---:|
| 0 | 1 | 28 |
| 3 | 64 | 35,001 |
| 6 | 128,836 | 74,187,531 |
| 7 | 1,641,001 | 945,160,411 |
| 8 | 20,908,091 | 12,042,886,018 |
| 9 | 265,420,322 | 152,881,712,704 |
| 10 | 3,347,233,315 | 1,928,004,679,585 |

Even at radius zero, 28 named families project to solved. These
are counts of admissible suffix inputs. They give no additional credit
to the 23-turn solution ledger.

The code uses the existing 416,888 edge orbits. Each side has 15,400
partitions. Number blocks by first appearance, then rank the partitions
in lexicographic order. The two ranks fit in a 28-bit integer. Precompute
the effect of each move followed by its edge transporter on each rank
separately. If a transporter exchanges sides, exchange the inputs to
the two lookups. Minimize over the destination edge stabilizer.

Breadth-first search starts at the projected solved state. Every move
has an inverse and conjugation by a spatial symmetry permutes the moves.
Thus adjacent distances differ by at most one. Deduplicating the new
layer against itself and the last two layers suffices. Each stored
entry uses four bytes and its edge and distance come from its bucket.
The radius-nine binary file uses 1,076,689,252 bytes. Radius ten was
counted in streamed buckets without retaining its final layer.

For a template stabilizer of order h, there are 48/h spatial images
after allowing goal rotations. Each has 576 colourings and 11,520
corner completions. Count canonical named families separately by
averaging the number of fixed colourings over the stabilizer. An action
that preserves sides admits two independent four-name permutation tests.
For an exchange, the first palette determines the second and consistency
requires the square to fix the first. The independent Python control
enumerates every recolouring through radius three.

## Comparison on sampled search prefixes

For each remaining budget d, the native sampler drew 2,048 normal
prefixes of length 23−d per distinct body in the archived splice file.
It used the number of normal completions to weight each next move.
These 375 roots are selected cases. The counts do not estimate a random
position's distance.

| d | Prefixes | Edges alone | Eight separate triple tests, any naming | Exact common projected route |
|---:|---:|---:|---:|---:|
| 7 | 768,000 | 176,872 | 109 | 2 |
| 8 | 768,000 | 606,188 | 2,756 | 17 |
| 9 | 768,000 | 767,228 | 118,437 | 136 |

All sampled inputs were queried directly. The cheaper test passed
every exact hit. The exact index also passed 12,849 suffix checks
from 4,283 replayed solutions, plus 36,864 short recolourings.

The cheaper filter projects onto all edges and **one** named colour
triple. For each of 416,888 edge orbits, each side and each of 220
triples, four bits say which colours are possible. Combine the eight
necessary conditions by trying all permutations on each side. These
tests can use incompatible routes. The global count for named inputs
comes from splitting the 12 sites into two six-sets and counting the
valid ordered pairs of disjoint triples on each. The orbit calculation
checks each of the 2,054 nontrivial edge stabilizers, including exchanges.
Through radius nine the named filter admits 518,470,613,989,497
canonical families. The common-route test cuts that to 152,881,712,704.

On one low-priority Bespin CPU thread, the exact calculation including
setup reached radius nine in 17.6 seconds and counted ten in 61.1
seconds. The standalone lookup includes edge canonicalization.
No end-to-end GPU speedup has been measured. Generating all
4,532,738,665,807,872 normal length-14 prefixes separately would require
1.75 billion probes per second for a month **per starting template**.
The use case is a shared join or a small residual search. For comparison
the existing engine already has a Bloom filter for ordinary labelled
suffixes. This study does not establish a speed improvement over it.

## Candidate ranking control

The second experiment counts normal length-d routes satisfying the
entire edge row and one specified centre site. Let A sum the 16 turns
and C sum the 16 products of opposite turns. Each opposite axis has
four singleton choices and four double choices. Collecting nonempty
runs on one axis gives a factor whose inverse is
`((1+t)I−t X)((1+t)I−t Y)/(1+t−2t²)²`, where X and Y each sum both
directions on one face. This follows by multiplying out and using
`X²=X+2I`. Successive blocks must change axes. Summing their four
inverse factors and subtracting three identities yields the denominator
of the normal-path generating function. With D = 1+t−2t² the resulting
operator is

    D² [4(1+t)² I − t(1+t) A + t² C − 3D² I]⁻¹.

The native recurrence starts at all solved frames. It checks scalar
edge totals in signed 128-bit arithmetic and all 24 site sums at each
layer. A site count is bounded by the scalar total, so unsigned arithmetic
modulo 2⁶⁴ recovers the exact final counts when this total fits. A separate
normal join checks all 96 marginals at depth 12 on two selected edge rows.

For fixed edges, the sum of the matching centre incidences separates
into two assignment problems with four counts in 0..3. Dynamic programming
finds a minimum over all families. The unique raw minimizer at depths
22 and 23 has edge index 274517 and body stabilizer four. It is absent
from the two complete-family lists used here. This is a ranking only.

The same-budget test used 1,255 order-eight families with 24 archived
depth-22 shards. Ranking by the old pair score recovered 90 of the
125 families with fewest hits, compared with 59 by raw incidence and
78 by subtracting five times the edge count. Keep the earlier ranking.
All correlations refer to benchmark coverage, never optimal distance.

## Reproduction and verification

Run from the repository root on a little-endian CPU with C++17 and
Python 3.11 or later. Use separate working directories. The generated
tables take several GiB and are intentionally outside version control.

```sh
cd lower/h200
python3 -B global_condition.py ../../data/global/condition
python3 -B global_condition_audit.py ../../data/global/condition > ../../data/global/condition/report.json
python3 -B global_triples_audit.py ../../data/global/condition > ../../data/global/condition/triple.json
python3 -B global_triples_orbits.py ../../data/global/condition > ../../data/global/condition/orbits.json
python3 -B global_template.py ../../data/global/templates ../../data/global/condition > ../../data/global/template-check.json
cd ../../lean
lake build Fto.Lower.GlobalTriples Fto.Lower.GlobalTemplate
```

The query executable runs from the templates directory as `./lookup 9`.
It consumes native 36-byte bodies on standard input and returns one
byte per row, the projected distance or 255 for no entry through the
specified depth. The caller supplies legal rows. The generated
`hits.tsv` and the saved `results/global-template-hits.tsv` have five
tab-separated fields without a header. They are the starting native
body hex, prefix in native move nibbles, resulting body hex, remaining
turns and projected distance. The prefix replay is checked on all 155
samples. A suffix reconstruction must retain distinct corner and name
assignments even when the projected endpoint agrees. The sample uses
the native standard library's seeded random distribution, which can
differ between platforms.

Lean proves the recurrence and prefix rejection implications in
`GlobalTriples.lean` and `GlobalTemplate.lean`. The numerical tables,
orbit enumeration, native codecs and their implementation are outside
those proofs. The checked argument supplies no global negative result.
