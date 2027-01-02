# Sharing the first thirteen turns across sixteen continuations

On two saved groups we can reach at least **367,094,771,703,582**
different position orbits in at most 23 turns. Only 198,692,040,960
of those orbits belong to blocks that this experiment finishes in
full. Discarding partial results would throw away over 99.9% of the
coverage. This does not count additional completed ordinary families.

## What was batched

Take the solved-side scramble lists from the [free palette experiment](family_wave_free.md).
Each list shares one edge arrangement. Append two A turns in both orders
for each of eight pairs. The [driver](family_wave_fan.py) lists the native
move IDs. Always charge two more turns, even in the presence of a
cancellation. Finish with B turns. The two A turns act on disjoint edge
triples, so reversing them preserves the edges. It can change the corners
and centres.

The [batched search](family_wave_fan.cpp) replays the original scrambles
once on 60 sites and 72 stickers. Undo the B action T(c) associated with
the corner row c and group the results by their B centre row. For each
continuation m and new corner row c′, the transformation on the normalized
A row is T(c) m T(c′)⁻¹. The B row only sees m. Precompute these maps,
then look up both source rows for each destination B row and sort the
transformed A rows within that small group. For identical resulting
positions keep the lowest supplied cost.

A [checkerboard block](family_wave_slice.md) has 11,520 possible corner
actions and 81 possible rotations of the edge triples. For each corner
action store the 81 rotations outside the remaining budget in an 81-bit
mask. Within a block all entries here have the same edges. The relative
action between entries therefore leaves the rotation index unchanged.
Translate the corner index into each entry's coordinates and intersect
the masks. Stop at the first common miss. The block is complete precisely
when every intersection is empty.

## Coverage and controls

| Quantity | Count |
|---|---:|
| Scrambles before extensions | 37,311,929 |
| Distinct positions before extensions | 29,990,854 |
| Starts processed across 16 continuations | 479,853,664 |
| Different blocks touched | 472,822,292 |
| Complete with a single entry through 12 | 152,476 |
| More complete with best supplied length 13 | 36,203 |
| More complete with best supplied length 14 | 23,246 |
| More complete with only length 15 supplied | 1,008 |
| **Complete in total** | **212,933** |

The forward orders finish 101,505 blocks, the reverse orders 114,676.
Subtract 3,376 counted twice. Only **128** more require combining the
orders, including zero of the length-15-only completions. The main
benefit comes from reusing work. These lengths describe the supplied
scrambles and do not establish optimal distances.

We chose the pairs so the 2 × 8 × 81 edge arrangements all have distinct
orbits of size 576. The driver verifies this condition. A symmetry relating
two counted positions would have to fix the same edge arrangement and
hence be the identity. Inside one edge arrangement, the normalized
centre rows and corner coordinates recover each position uniquely.
These counts therefore apply to the sample alone. We have not subtracted
overlaps with any other experiment.

| B turns available at best entry | Open blocks with one start | Other open blocks | Misses for one entry |
|---:|---:|---:|---:|
| 10 | 1,819,056 | 327,893 | 32 |
| 9 | 30,539,739 | 1,289,821 | 2,489 |
| 8 | 434,719,689 | 3,913,161 | 168,765 |

Subtract the final column once per open block from 933,120 times the
number touched to get a lower bound. For an upper bound subtract just
one miss for each open block with multiple starts, retaining the exact
count for each singleton. The result is **367,094,771,703,582 to
367,758,391,645,917** orbits, between 83.20% and 83.36% of positions
inside the touched blocks. At least 73,441,545,465,123 orbits in those
blocks still need another route. These misses give no lower bound on
their optimal lengths.

The [direct control](family_wave_fan_control.cpp) replays both extensions
in full, sorts by both complete normalized centre rows, then tests misses
one at a time. It shares the puzzle model, replay primitives, subgroup
table and corner arithmetic. All sixteen comparisons agree on the counts.
We compared aggregates, not lists of solved positions.

| Two CPU workers on the Mac, seconds | Batched | Direct |
|---|---:|---:|
| Initial test without singleton breakdown | 22.71 | 103.12 |
| [Repeat with singleton counts](results/family-wave/fan/result.json) | 14.38 | 121.30 |

The direct time sums eight separate searches per input. The batch pays
setup once per input. Both include replay and coverage checks. Timings
exclude compilation, generating the path lists, the separate edge census,
and formal verification. Generating the inputs previously took 13.58 to
37.38 seconds. The speedups of 4.54× and 8.44× apply to this comparison
on two selected inputs. The direct implementation is a control, not the
fastest known independent solver.

## Can complete blocks suffice?

The [edge census](family_wave_prefix.cpp) refines the
[complete block limit](family_wave_slice.md#can-a-bigger-rental-finish-this-search).
It counts prefixes through 15 ending in a singleton of the opposite
class, plus the empty prefix. Prepend a single turn or opposite pair on
a different axis from the current first axis. Prepending acts on the
left, so it respects the right quotient by the 81 finish rotations
and 12 frames. There are 246,400 edge classes per side. The program
checks subgroup closure, inverse arcs and the normal path recurrence,
then intersects the two classifications over 19,958,400 edges modulo
frames. Each class on either side occurs 81 times.

For one class let Q be the sum of its cumulative prefix counts through
12, 13, 14 and 15. The [four-unit charge](global-checker-cells.md#two-and-three-entries)
bounds the number of fully covered blocks on that side by floor(Q/4).
Each block contributes 11,520 positions at each of its 81 edges. For
each edge we add the two sides' limits and cap at 369,600². Even
ignoring overlap, the [sum](results/family-wave/fan/limits) is at most
1,293,804,050,132,694,556 out of 2,726,400,466,944,000,000 in units
of 11,520 positions, or **47.455%** rounded up. At edge
`019845ab3267` this bound drops to **36.13%**. These percentages use
positions modulo frames, before the additional symmetry reduction.

The restriction is specific to awarding credit only for whole blocks
finished on a single side through prefix length 15. Raw prefix counts
from both sides together exceed 369,600² on every edge. This test
leaves open the possibility of a cover combining partial results.

## What would justify scaling up?

The [full census](BODY_CENSUS.md) has 654,336,112,126,691,174,304
position orbits. A hypothetical $1 million at $0.60 per GPU-hour gives
six billion GPU-seconds. The required average is 109.06 billion
**newly verified** orbits per GPU-second. For one GPU in 720 hours it
is 252.45 trillion. Neither is a measured GPU rate. This batch covers
roughly 0.000056% of the census and does not measure diminishing returns.
Before extrapolating, measure the additional coverage from the other
face class on the same targets, including the cost of finding and
verifying remaining exceptions.

## Reproduction

From `lower/h200`, the first command checks the saved summaries and
edge orbits. The second recompiles and reruns both searches and the
edge census. Use a fresh output directory and factors from
`family_wave_free.py --run` on a little-endian C++17 host supporting
128-bit integers.

```sh
python3 -B family_wave_fan.py
python3 -B family_wave_fan.py --run ../../data/fan-repeat --factors ../../data/free-rebuild
cd ../../lean
lake build Fto.Lower.FamilyWaveSlice
```

[Lean](../../lean/Fto/Lower/FamilyWaveSlice.lean) checks the joint mask
implication, conditional edge ceiling and partial coverage arithmetic.
The group identification, native searches, counts and finite exclusion
tests remain external inputs. There is no new theorem about God's number.
