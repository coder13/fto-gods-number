# Sharing FTO meeting points across families

A family specifies all edges and both sets of centre colours. The 11,520
corner rows vary. A single traversal from the solved side can supply
matches to many unrelated families. On 56 test families, sharing that
traversal cut the 11+12 join from **35.42 to 22.68 seconds**. Both
returned exactly the same 13,299 solutions. Moving one more turn to
the shared side gave 12,717 solutions in **8.18 seconds** with a
different set of positions.

These are partial searches of four of the 416,888 possible edge meeting
groups. No family in the panel is complete, and no move minimum can be
inferred from a miss. An inexpensive way to certify many solutions still
leaves the harder problem of certifying all rows.

## What we measured

The main panel has 56 distinct canonical bodies. Each came from 160
independent choices of a face turn, including inverses, from a fixed
random seed. All lie outside the three-turn neighbourhood of solved
edges and centres. The construction guarantees legal samples without
assuming they are uniform or unusually difficult. For each body we
requested all rows. We used meeting groups 49,778, 149,320, 248,862
and 348,404. These are the odd-indexed entries of the eight-group
control below, chosen after inspecting the cost of group 7.

| Split | Families per table | Matching method | Search seconds | Distinct starts |
|---|---:|---|---:|---:|
| 11+12 | 1 | Centre filter | 35.420 | 13,299 |
| 11+12 | 56 | Centre filter | 22.681 | 13,299 |
| 10+13 | 56 | Full key deduplication | 16.810 | 12,717 |
| 10+13 | 56 | Centre filter | 8.183 | 12,717 |

Each run used one Apple Silicon CPU for the join. Timers include
constructing the meeting tables, looking up the families and emitting
receipts. Initial model loading, the common eight-turn search and
corner tables took 9.91–10.34 seconds separately per process. The
11+12 control ran serial then shared within one process. Reporting
startup once for each configuration would give 45.76 and 33.02 seconds.
Timings exclude compilation, input preparation, independent replay and
Lean. Other local work and cache effects can influence the measurements.

The 11+12 search scanned 1,471,417,109 target-side rows. Batching
cut solved-side rows from 463,201,760 to 8,271,460. The 10+13 split
shifted the balance to **113,186,913** and **102,846,828** rows.
A unit of work on the solved side now serves 56 targets. The filter
keeps all target positions found by the reference, though the chosen
solution can differ. In the two 10+13 runs the full-key table builds
took 10.18 seconds versus 4.54 for the deferred corner check.

Of 645,120 requested rows, the two splits together supplied **24,694**
(3.83%). They overlapped on 1,322. Per family the union ranges from
286 to 784 hits, with a median of 436.5. There are still **620,426**
unresolved requests within this particular panel. These four groups
overlap in ways that are hard to predict. Extrapolating their average
to a full family or to a rented GPU would be unreliable.

## Reverse lookup by edge image

Write site and colour maps in composition order. Let T be a target
state and V a site permutation from a target-side path with an initial
rotation. Let R be a solved-side endpoint in a chosen edge group.
The match we want has the form

    c_g T V p_g = R.

The edges of V are forced by the twelve distinct labels. Iterate one
symmetry g for each of 48 colour maps. The other site choices for the
same colour map differ by a pure rotation and can be absorbed into V.
On edges only, compute

    V_edges = T_edges⁻¹ c_g⁻¹ R_edges p_g⁻¹.

Find every edge transporter h sending this permutation into its
canonical group. The lifted action uses A_h satisfying
`solved A_h = c_h solved`. Thus U = A_h V p_h is in the source group
to query. Substitute to get

    (c_g T A_h⁻¹) U (p_h⁻¹ p_g) = R.

We can now compare all 24 centre colours and recover the unique starting
corner row for a successful match. The program checks the edge identity
for each incoming route. It keeps the site permutation of the centres
in the lift because identical centre colours at solved need not be
identical on a target. Symmetry ties on the source must all be tried.
The audit compares the source edge and normalized target incidences,
with destination tie multiplicities, against the result of sending every
source group and every target orientation forward.

## Shared tables

The [native search](family_wave_many.cpp) builds the lifted ball of
21,531,553 representatives through eight turns. Each side uses the
ball directly or adds a normal tail to its representatives. Opposite
turns commute, so the tail needs only one ordering. The engine builds
one solved-side table per selected group and scans the incident lifts
of every requested body. The C++ traversal processes the families
sequentially while the table is resident.

The full-key version deduplicates solved-side rows by the 48-bit centre
key and the corner row. The alternative records one bit for each
hashed centre key and defers the corner calculation until all centre
colours match. A bit collision only permits an extra comparison. This
helps when most probes miss. Repeated centre matches near solved make
full-key deduplication preferable.

A labelled corner row uniquely determines the permutation of its 24
sites. We build this correspondence from solved by breadth-first search,
checking every generator and frame. A table of 11,520² unsigned
16-bit entries gives the effect of undoing one corner permutation on
another. Its 253.125 MiB serve all bodies. Before emitting a new row,
the engine independently reconstructs its corner labels from both
full path permutations. The reference and filtered versions keep the
first answer at each starting position. They may discard paths with
other inverse endpoints. We make no claim of complete inverse coverage.

## What happens at width 560

The larger panel keeps the same first 56 bodies and continues the same
random stream for another 504. Each group gets a fresh process at
10+13 with the centre filter. We compare the original input corner
indices within each family after undoing all transports.

| Meeting group | Search seconds | Starts supplied | Missing, minimum | Missing, median | Missing, maximum | Families closed |
|---|---:|---:|---:|---:|---:|---:|
| 248,862 | 13.135 | 21,151 | 11,370 | 11,485 | 11,508 | 0 |
| 99,549 | 13.036 | 28,353 | 11,365 | 11,472 | 11,502 | 0 |
| Either | 26.171 | 49,407 | 11,324 | 11,435 | 11,475 | 0 |

The second search adds 28,256 answers after removing 97 common starts.
The intersection of the two sets of misses has **6,401,793** entries.
The second process used another 11.30 seconds of setup. Both setups
together took 26.52 seconds. The first group reached 2,057 rows of
the initial 56 bodies and 19,094 in the 504 additional families. Every
family received at least one answer from each group.

For the 56-family panel, 11+12 alone left a minimum of 11,094 and a
median of 11,291 rows per family. The 10+13 run added 11,395 answers
in 8.18 search seconds, plus 10.19 seconds of startup. Intersecting
misses lowered that minimum to 10,736 and median to 11,083.5. None
closed. The two panels have 2,171 reported starting rows in common,
so the combined count across the recorded 23-turn searches is **71,930**
distinct input rows. The 20-turn controls and reverse results are excluded.

## Controls and verification

The full-map check on the first 128 groups of the first near body
matched all 6,435 incoming incidences. On the first 256 groups of the
first long-scramble body it matched 12,303. The eight-group control
uses indices 7 + 49,771j for j from 0 through 7. At 9+11 it reproduced
identical receipts at widths one and 56 for both panels. The 56 canonical
bodies at body distance three gave 461,217 answers, versus only 57
for the longer scrambles. A separate first-body test at 9+11 on the
trivial-stabilizer groups among the first 128 reproduced all 10,679
starting rows of the independent pilot. These are positive controls.

The [driver](family_wave_many.py) reconstructs each returned solution
from the left and right paths, checks the frame labels and replays
the answer in the 60-site and 72-sticker models. For the four-group
test it checks all three output sets before merging duplicate starts.
It also takes the inverse results of the emitted paths before that
merge. The 10+13 methods selected different paths for 2,019 rows.
After deduplication there are 25,013 reverse results on the four-group
test. They may overlap forward results or other work.

The Lean kernel checks the packed batches generated from the saved
receipts with `Fto.Sliced`. Each theorem proves a 23-turn upper bound
for the explicit rows in its batch. The input generation, correspondence
to the test panel, exhaustiveness of route generation, comparisons,
timings and counts remain native checks. No absence claim relies on
this program.

- [Measurements and intersections](results/family-wave/many/bench.json)
- [Four-group proof manifest](results/family-wave/many/verified.json)
- [First wide group](results/family-wave/many/wide.json) and [second wide group](results/family-wave/many/second.json)

## Reproduce

Use Python 3.10+ with the project dependencies and the pinned Lean
toolchain. From the repository root, check the saved four-group and
wide results with

```sh
cd lean
lake build Fto.Sliced
lake env python3 -B ../lower/h200/family_wave_many.py
lake env python3 -B ../lower/h200/family_wave_many.py --scale
```

To rebuild, use C++17 on a little-endian machine, allow several GB of
RAM and use fresh output directories. From the same Lean directory run

```sh
lake env python3 -B ../lower/h200/family_wave_many.py --run ../data/many-test --controls
lake env python3 -B ../lower/h200/family_wave_many.py --run ../data/many-scale --scale
```

The full-key code declines a group with at least 2²⁶ solved-side rows,
as does the filtered version. That is a memory limit of this prototype.
A rejected group does not produce evidence. The measurements do not
establish an A40 runtime for complete coverage.
