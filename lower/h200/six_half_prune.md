# Pruning K0 extensions for a shortest-path check

Run `python3 -B lower/h200/six_half_prune.py` from the repository
root. This compiles the helper test in a temporary directory, checks
the move language and recomputes the projections. It never generates
the radius-eight ball or modifies any evidence. The original frozen samples
were obtained without these helpers.

## Orders in successive frames

A maximal run of turns on the same axis has at most two turns in a
shortest path. Opposite faces commute. Two turns on one face cancel
or combine to one. For a double run, order its faces low first in
the frame **before either turn**. Each path link in the packed
sampler includes a move followed by an action changing the frame.
For consecutive links a,b in that order, the first face in b's frame
is `graph.undoMove[a.g % 576][a.m] & 7`. The inverse changes the turn
sense but leaves the face unchanged. Reject b if it repeats that face.
If b is opposite, check the low-first rule on a's original face in
a's input frame. Also reject two consecutive opposite boundaries.
Testing the order using the labels after the first transporter can
lose both choices, since the first transporter depends on the move.

For completeness, process runs left to right. The frame at the start
of a run is then fixed. When a double needs swapping, both orders
have the same endpoint before normalization. Transport all subsequent
moves through the updated actions. These actions preserve oppositeness
and equality of faces, so the remaining runs still exist. Thus one
order per double suffices while retaining the same final orbit.
No unrecorded intermediate tie is applied to the sampler's streamed
links. If that changes, the frame test must include the extra action.

## Boundary with the stored shell

For each radius-eight row keep one inward face in the canonical frame.
With winning incoming arc a and final normalization tie g (zero if
unchanged), use `halfprune::inward(graph,a,g)`. Any tied minimizer
giving that full row is valid. Store the face alongside the row or
group rows by face. A one-byte array for all 39,702,508 rows costs
about 38 MiB. A packed 64-bit row has 14 corner and 48 center bits, leaving
only two bits for the three-bit face number.

Reject an extension when its first run contains the inward face.
A path ending at the shell row can use the chosen predecessor. Lifting
that prefix through the quotient transports its final turn to the
specified face. Commute that face to the start of the extension.
It now cancels or combines with the predecessor's last turn. If the
full path were shortest this would be impossible. This argument
does not allow rejecting every opposite first turn.

## Optional integration into six_half_sample.cpp

Include six_half_prune.hpp after six_half.hpp. In left() and probe(),
immediately after forming the path in forward order, use the following
before plan(). No face metadata is necessary for this first step.

```cpp
const B rejectMask=halfprune::forbidden(graph,path);
if(rejectMask==255)continue;
```

For earlier rejection at outer loop levels, call boundary() on b,a,
then c,b and finally d,c. Reject an invalid boundary or two consecutive
pair statuses. Preserve the same rule in the second pass that locates
the matching left path. If inward faces have been recorded, also skip
a row before its shuffle whenever the corresponding bit is set.

```cpp
if(rejectMask & (1u<<inwardFace[rowIndex]))continue;
```

The old build and probe totals count **all** paths. Keep separate
skipped counts and verify attempted plus skipped equals the original
total for each complete task. The scoring proxy and capacity upper
bounds can stay unchanged. Compute row counts again if the task order
is changed. Earlier offsets then refer to a different sample.

These guards preserve shortest witnesses. A positive-only sample can
lose non-shortest witnesses when repetitions or reducible boundaries
are removed. The sampled result never proves absence. The existing
worker also skips tied or oversized meeting buckets. A complete
negative search must include them, retain all stabilizer lifts,
compare shorter lengths and account for every completed task.

## Whole-axis check for lengths 20 through 23

Use the nine-phase join in six_prune.md, now with extensions of
two or three turns from exact radius eight on both sides. Require
the **last extension face on both sides** to be off the central
axis. At length 23 take the maximal run containing the middle turn.
It is a singleton with outer lengths 11 and 11, or a commuting
double with outer lengths 10 and 11 in either order. For lengths
20, 21 and 22 use an empty central run and outer lengths 10+10,
10+11 and 11+11. Some axis always differs from both exposed turns.
This proves the extra off-axis restriction safe for both lengths of
extension. When both sides have length 11, require equal row or
column in the phase grid. Otherwise every phase difference fits.
For a full check use a separate join with zero or one outer extension
for lengths 16 through 19, and exact translated equality and one-step
intersections at each shell through radius seven for all shorter
lengths.

## Tests and cost

The C++ test uses actual move conjugations from the 24 K0 frames of
1074. It exhausts every extension through four turns under four
prefix-dependent frame schedules. It transports the surviving words
back into a common frame and verifies exact set equality with the
fixed-frame normal language, no duplicates, correct first-run masks
and all incoming-face counts. It also checks all 24×24×16 incoming
link and tie combinations. Python independently tests all 16,788
four- through seven-axis patterns without triple runs at the center.

| Extension | Unrestricted | Normal | One known inward face |
|---:|---:|---:|---:|
| 1 | 16 | 16 | 14 |
| 2 | 256 | 208 | 180 |
| 3 | 4,096 | 2,688 | 2,328 |
| 4 | 65,536 | 34,752 | 30,096 |

The two 1074 samples logged 2,375,162,551 left builds and 7,712,774,388
right probes in 81.80032 worker seconds after graph and ball setup.
For the projection divide total weighted work by that observed rate,
counting each probe once and each build once or four times. Four is
the ranking heuristic used by the sampler. Each axis incidence is
counted once and split evenly between building and probing.

| Method | Nominal full appearances | Hours, equal cost | Hours, build weight 4 |
|---|---:|---:|---:|
| Original at 23 | 2,764,565,037,056 | 6.23 | 4.29 |
| Normal at 23 | 1,486,461,899,520 | 3.35 | 2.38 |
| Normal plus inward at 23 | 1,287,314,119,392 | 2.90 | 2.07 |
| Axis 20–23 | 344,935,389,504 | 0.78 | 1.14 |
| Axis plus inward 20–23 | 298,721,670,192 | 0.67 | 0.99 |

The final line uses 3 × (180 + 2,328) × 39,702,508. The factor
three is the number of eligible central axes for each last turn.
These are nominal counts before stabilizer duplication in a
destination-driven axis implementation. Timings are illustrative
extrapolations from deliberately selected large jobs. They exclude
extra tie work, shorter shells, building new shuffle plans for
small buckets, changed table sizes, validation and proof generation.
They are neither runtime bounds nor observed full-search durations.

## Formal check

[HalfPrune.lean](../../lean/Fto/Lower/HalfPrune.lean) proves that at
least one shortest extension survives the internal rules under the
specified frame-transport assumptions. It also gives a separate
conditional proof for the inward-face rule. The actual sampler uses
only the internal rules. Its concrete transport, including ties, has
not been proved in Lean. A sampled miss cannot certify a distance.

## Next candidate pair

The [axis counter](six_axis_count.py) binds cases 1089 and 1090 to
the catalogue. Pass `--queue` to regenerate all 11,876 entries. Both
were open in the 548-word snapshot. For this pair, Burnside counting
gives 208,740 edge classes and 92,656 edge-axis classes after the nine
opposite-face shifts. Translation fixes 720 edge classes and no
edge-axis class, leaving 46,328 pairs of edge-axis classes.

This counts tasks for a proposed whole-axis comparison. It does not
count the payload rows inside each task. An exclusion still needs the
shorter depths, complete transport through every relevant stabilizer
tie, coverage of all remaining comparisons and a checked certificate.
