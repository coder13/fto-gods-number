# Short anchors for the interleaved certificate

We surveyed all 2,892 paths of length zero, one or two from the 12
solved frames, excluding successive turns of the same face. For each
side, 1,260 distinct palettes remained after keeping the cheapest
path for each palette, and 972 had a free orbit under the left core.
The frozen manifest contains 24 named palettes, all on side 0.

For each named palette we selected the single anchor with the most
distinct states at total cost at most 21. The certificate has the form
x h b a k, where x is the anchor, h and k are checkerboard actions,
and b a is a paid two turn middle. The cost includes the path to x.
The 49 retained edge double cosets identify the middle and the two
edge trits. The free palette identifies the left core and the corner
row identifies the right core. Thus the counted products are distinct
full states within each chosen family. The program checks these
conditions and independently replays an example for every named slice.

The sum over the 24 distinct named palettes is 3,542,635,289 states.
The previous three turn anchor gave 2,508,296,457, and the solved
anchor alone gives 2,789,050,170. Every named palette has a larger
single family in this survey than in the previous three turn family.
The ratio ranges from 1.235 to 1.958. The survey finds zero overlap
with the frozen 24,463 state witness bank. Other inventories and the
previous family may overlap. No union count or whole slice coverage
follows from these numbers.

Run from lower/h200

    python3 -B center-fibers-audit/short_anchor_survey.py
    python3 -B center-fibers-audit/short_anchor_interleaved.py
    python3 -B center-fibers-audit/short_anchor_overlap.py center-fibers-audit/short-anchor-survey.json

The overlap checker was also run against the previous three turn anchor.
It reproduced the independently reported 99 frozen bank states, including
the per slice counts. The control is in
`short-anchor-overlap-control.json`. To reproduce, run

    python3 -B global_checker_interleaved_fiber.py > /tmp/fto-anchor-control.json
    python3 -B center-fibers-audit/short_anchor_overlap.py /tmp/fto-anchor-control.json --baseline

## Capacity limit for all short anchors

The complete union of this template with anchors at most two turns
from any solved frame cannot cover even one whole named slice. Let
H[d] be the histogram of the 933,120 labelled actions of either
checkerboard group by minimum internal distance, and let
P(t) = sum H[i] H[j] over i+j ≤ t, with P(t)=0 for negative t.

For a prefix of j turns, absorb any initial left-group turn and
terminal right-group turn of the middle into their respective
groups. A middle of at most two turns then reduces to the empty
middle or one of 64 signed turns in the opposite order. Absorption
never increases total cost. Count all 16^j prefixes, both orders,
and 12 solved frames. For j from 0 through 2 the resulting upper
bound is

    24 sum_j 16^j (P(21-j) + 64 P(19-j))
    = 358,652,394,902,659,584.

One named slice has 1,019,744,590,233,600,000 legal states in the
native product census. Even if every counted tuple reached that one
slice without collisions, the bound is 35.17% of its size.
All 576 paired actions preserve the family because they permute
moves, preserve the solved frames, and preserve or exchange the two
groups. They add no extra factor. At prefix length three the same
bound is 4.6245 times a slice and gives no conclusion.

Reproduce with `python3 -B center-fibers-audit/short_anchor_capacity.py`.
The script rebuilds both distance histograms and checks the action of
all paired symmetries. This bound depends on the native group and
legal product census.

## Stronger bound using the named palette

The previous tuple bound can be restricted to a single named slice.
Every named palette has four colors appearing three times each.
All moves preserve the two sets of 12 sites. Thus any palette that
can match the target also has four blocks of size three. Enumerating
these partitions with bitsets gives a maximum stabilizer of 18 for
the active core on either side.
For each prefix, middle and pair of trits, fix the passive core
in any of its 11,520 actions. The selected palette then allows at
most 18 active core actions. This works in both orders because the
moves preserve the two site sets, and only one core acts on each.

Ignoring all cost restrictions gives the per named slice upper bound

    12 (sum_{j=0}^k 16^j) 65 (81^2) 11520 (2 × 18).

Here 65 accounts for the empty middle or one of 64 signed pairs.
At k=3 this is 9,272,602,975,334,400 states, at most 0.910%
of a named slice. At k=4 it is 148,363,769,968,128,000 states,
at most 14.550%. At k=5 the bound exceeds the slice size.
This rules out the complete family through four prefix turns under
the native group factorization. It does not rule out other methods.
The enumeration includes all partitions of the sites into four
triples, including patterns that may be illegal.

Run `python3 -B center-fibers-audit/short_anchor_palette_bound.py`.

## Bounds for the actual named palettes

A tighter calculation uses the stabilizer of each target palette after
pulling it back through the fixed middle and passive trit. The active
trit commutes with its core. For the order with the active core last,
the target stabilizer alone suffices. The other core fixes the selected
site set. The script sums these stabilizer bounds over the 65 middles
and 81 passive trits, and allows all 81 active trits and 11,520
passive cores. It ignores cost and collisions.

For the 24 named palettes, the upper bound at prefix depth five ranges
from 18.47% to 51.76% of a slice. Thus even the entire five turn
prefix family cannot cover any of these slices. At six turns the
bound exceeds the slice size in every case and is inconclusive.
The target-specific computation is in `short_anchor_target_bound.py`
and `short-anchor-target-bound.json`.
