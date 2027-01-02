# Reversible half-orbit graph

Run `python3 -B lower/h200/six_half.py --queue` from the repository root.
This regenerates the queue to check all six labels. Omit `--queue` to
test the embedded targets directly, or give base IDs such as `1074 10493`
to select tests.

## Distance and completeness

Let P be the twelve pure frame recolorings and K the 48 ordinary
actions fixing solved S. For a target with monochromatic center triples,
let t be its turn-commuting relabeling as in six_supergroup.md. The
script checks the legal corner poses, edge parity and center bijections.
It uses the following conditions from six_group_scan.half.

* L = P t P has 48 elements and lies in the ordinary orbit of the target.
* Its stabilizer K0 under K conjugation has order 24.
* Its left and right multiplication stabilizers coincide in H of order
  48, containing P. K0 normalizes both H and L.
* L is inverse-closed, H⁻¹ L = L, and t² belongs to H.

Use J = H K0. Since H t = t H = L and K0 preserves L, t normalizes J.
Its induced map on J-orbits squares to identity. Every arc lifts from
any representative by conjugating the turn through the action. Thus
the quotient distance between the two endpoint orbits is the minimum
ordinary distance between their members. Those orbits are H S and L S.
Applying h⁻¹ to both endpoints and using H⁻¹ L = L reduces this to the
minimum of d(S, l S) over L. Every such l S is an ordinary symmetry
image of t S, so each distance is at least the original distance to the
nearest solved frame. Conversely P t is included in L, and P⁻¹ S is
the entire set of solved frames. The minima therefore agree.

The reduced graph includes all 16 turns, even at solved. A fixed
first move for the full K action can miss a K0 orbit. A translated
arc may be oriented by ordering its endpoint edge IDs only when the
two frontiers being compared are the same and all relevant moves are
retained. Keep loops. A translated arc from x via m reverses by the
inverse move conjugated through its transporter, since t commutes
with turns and is an involution on the quotient. Independently
normalize both endpoints over every stabilizer tie.

## Integration

After `_, cs = twist_packed.model(tmp)`, append one payload with
`six_half.write(tmp, cs, target)`. Here target is the actual 60-byte
row. The C++ reader consumes `sixhalf::Spec` after the standard model,
then calls `graph.build(edges, moves, pos, col, spec)` on a fresh
`sixhalf::Graph`. Use `spec.expected` for the bucket count and
32-bit edge IDs. The layout follows six_graph.hpp with four lifts per
side. Codes `g` mean apply `spec.lifts[g/576]` as a relabeling, then
apply the ordinary action indexed by `g%576`. Only active ordinary
actions can occur. The first lift is identity. The second group of
four includes the target translation already. The pose table acts on
the moved corner before the ordinary action. The reference full-row
implementation is in six_half.cpp. For a verified flip companion,
flip the transported corner **before** minimizing over ties. Reusing
a graph for unrelated targets solely because their counts match is
unsafe.

Every ordinary edge representative is expanded by one action outside
P K0. Together these two seeds span the original orbit under P K0.
Both are then canonicalized under J and deduplicated. The build checks
the full even edge mass of 239,500,800 and independent Burnside counts
for both J and its translated coset. The test driver separately scans
all 1,152 actions per edge representative, checks every tie and minimum,
and verifies reverse links, incoming links and detailed balance.
Python enumerates raw turns to depth three and applies H and K0 directly
to compare full 60-site sets, including both translated sets.

## Measured counts

| Base and flip | Edge classes | Target-fixed | Translated move arcs | Oriented arcs |
|---|---:|---:|---:|---:|
| 33 and 34 | 208,696 | 960 | 3,339,136 | 1,668,716 |
| 1074 and 1079 | 208,696 | 960 | 3,339,136 | 1,668,716 |
| 10493 and 10494 | 208,740 | 0 | 3,339,840 | 1,668,610 |

The ordinary graph has 416,888 edge classes and a full comparison
uses eight translated lifts. This approach needs one translated lift
and can reverse comparisons. The smaller number of graph arcs does
not imply smaller full shells. In these tests the first four shell
sizes are 1, 2, 11, 112, compared with 1, 1, 6, 56 using the full K.
The counts are unweighted by bucket population. No deep search or
runtime speedup is claimed here. A recovered word must be transported
to the requested target and checked in both puzzle models.

## Positive-only sampler on ARM64

The separate `six_half_sample.py` worker keeps the eight exact packed
shells after solved, then streams three more turns on the translated
side and four on the ordinary side. For example, from lower/h200 use

```sh
python3 -B six_half_sample.py NEWDIR 10493 --take 192
python3 -B six_half_witnesses.py
```

The first command requires a fresh path. The second checks the frozen
samples in results/six-half against the full regenerated queue. Use
`six_half_witnesses.samples(q)` for a cheaper audit of the recorded
words in the native and 72-sticker models. Workers stop at two hits.
The order of hits and the exact work count can vary with thread timing.

In each selected meeting bucket, the left table stores exact payloads
with translation already applied. On the right, a center filter rejects
nonmatches before doing corner transformations. A candidate must match
the full payload directly or after the global corner flip. The sampler
skips tied midpoint edges, very large build buckets, and any jobs beyond
the selected range. It tests no lower bound. The scalar checks in the
worker compare the composed center shuffles with single-step transforms
at the first row of each nonempty streamed path.

Raw paths list the *ordinary* representatives before translation. To
recover a witness, follow the left path from x back to h S by turns a
and the right path from t x back to k S by turns b. Both h and k are in
H. The word inverse(a) followed by b takes t h S to k S. Applying k⁻¹
sends the endpoint to S and the start to an element of L S. Conjugate
the turns by the ordinary action taking that start to the requested
target. The replay checks the entire transported word independently.
The flip companion uses its own translation for this step.

For 10493/10494 the sampler stored 39,702,448 rows at radius eight.
It verified both 23-turn witnesses after 112 jobs, 471,126,144 table
insert attempts and 1,785,242,686 probes. Worker elapsed time was
14.51 seconds including 3.41 seconds to build the graph and shells.
This excludes compilation, Python model generation and independent
replay. It is a single sample, not a timing guarantee. The packed
radius-eight payload itself uses about 303 MiB. The ordinary sampler's
254,942,326 radius-nine rows alone would use about 1,945 MiB. Streaming
an additional move on each side costs more transformations per task.

The sampler also accepts another queue ID when both it and its
global flip belong to the queue and pass the same reversible-group
and common-graph checks. For these other IDs it rebuilds the queue
to bind the pair. Run `--skip N --take M` to select another range.
For 1074 and 1079, offsets 0 and 224 with lengths 224 and 384 gave
zero hits in 608 tasks. These runs performed 2,375,162,551 build
attempts and 7,712,774,388 probes in 89.60 worker seconds including
two setups.
The saved empty samples contribute no targets to the positive set.

## Pruned trials

Use the same CLI with the optional flag below. Each output directory
must be new. The internal check does not apply the proposed inward-face
test. It does not treat a miss as a proof.

~~~sh
python3 -B six_half_sample.py control 10493 --take 160 --prune
python3 -B six_half_sample.py new1074 1074 --skip 608 --take 640 --prune
python3 -B six_half_sample.py more1074 1074 --skip 1248 --take 1024 --prune
~~~

On the same 112 tasks, run 10493b recovered both original words with
244,074,524 builds and 864,102,780 probes in 9.46 worker seconds. The
original took 14.51 seconds. Elapsed times are individual observations.
The 1074c run skipped 4,396,137,651 of 9,507,506,131 planned build and
probe rows and recovered 1074. Run 1074d recovered 1079 and a second
word for 1074 in 515 tasks. All saved runs replay. The union uses just
one verified solution per index. See [the pruning rules](six_half_prune.md).

The later trials in `results/six-half/` with labels 1081a, 1083a,
1089a, 10512a and 10514a supplied eight additional starts in total.
The [frozen replay](six_half_witnesses.py) checks their actual paths.
