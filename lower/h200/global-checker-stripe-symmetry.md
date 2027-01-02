# Side-preserving symmetry reduction of checkerboard blocks

The native calculation gives 10,568 edge-group orbits and
1,402,469,524,110,848 block orbits. The latter is 41,163,238,769,152
below the cost of keeping all center pairs on one representative per
edge orbit. The counts include stabilizers. Side exchanges are excluded.

## Counting argument

Start with the Lean population results in BlockStripe and StripeSchedule.
Choose solved corners on every edge row. Such states are parametrized by
an even edge permutation and two balanced colorings of twelve sites.
Inside one B block the solved-corner section has 972 representatives,
one for each edge action from the 81 triple shifts and 12 physical frames.
Existence follows by restoring corners at fixed edges with B commutators.
Uniqueness on the same row follows from BlockStripe.rigid. The native
program generates the 11,520 commutator actions, verifies uniqueness by
visible corners, and checks closure of the 972 lifts and pointwise corner
fixation. This avoids any assumption that equally colored centers are
distinguishable.

Exactly 288 paired actions preserve the B generators. After absorbing
the 12 physical frames, 24 paired actions fixing solved suffice. Their
positional parts normalize the 972 lifts. The combined group has 23,328
actions, verified on all sites. A paired image with positional part p
and label part c sends an edge permutation x to c x p. Fixed edges
satisfy x p x⁻¹ = c⁻¹. Different cycle types give zero. Otherwise the
number of even conjugators is half the centralizer size, because each
encountered type has an odd centralizer element (an even-length cycle or
a swap of equal odd-length cycles). Both scripts check this condition.

| Paired elements | Edge color cycle type | Matching lifts per element | Fixed edge groups per element | Fixed blocks per element |
|---:|---|---:|---:|---:|
| 1 | 1^12 | 1 | 246400 | 33659265024000000 |
| 6 | 1² 2⁵ | 162 | 640 | 65536000 |
| 3 | 2⁶ | 27 | 640 | 1048576000 |
| 8 | 3⁴ | 160 | 160 | 1866240 |
| 6 | 4³ | 162 | 32 | 131072 |

Fixed counts above are summed over matching lifts and divided by 972.
Burnside averaging over the 24 paired elements gives the two totals.
For a fixed edge action, the center multiplicity is the product of two
independent counts. Each positional cycle is colored from a starting
label by following the inverse label action. A closed cycle has the same
multiplicities in either direction. Dynamic programming enforces exactly
three occurrences of each label.

## Checks and scope

Run these commands in lower/h200.

    python3 -B global_checker_stripe_symmetry.py
    python3 -B global_checker_block_symmetry.py
    python3 -B global_checker_stripe_symmetry_audit.py

The audit uses 288 paired elements times 81 trits. It recomputes center
fixes by counting labelled bijections conjugating a positional permutation
to each compatible lift of the color action, then dividing by (3!)^4.
All 24 encountered palette cases agree. The audit shares the native
model and corner-corrected section. These are computational results,
not kernel-checked Burnside counts.

Even with this reduction, a 720-hour explicit one-record-per-block
schedule needs at least 541,076,206 records per second. This is a
required rate, not a runtime forecast. A single symbolic certificate
can cover many such records. The calculation neither adds solved
positions nor rules out use of partial blocks from opposite sides.

## Kernel-checked transfer and lower limits

BlockRelabel.exactSide checks all 48 relabellings against the physical
move permutations and identifies the 24 preserving B. shift transfers
any certified complete B region at unchanged budget. BlockLedger proves
that the executable reducer on the expanded list preserves its exact
union, even for repeated or equivalent inputs.

BlockFingerprint.signature uses the sum over four edge triples of
the cube of the sum of powers of two indexed by their labels.
Each B move and each physical frame preserves this integer. Different
values prove disjointness even for entire edge groups. Equal values
give no conclusion. The full comparator remains available on ties.

BlockExpandedExample.expandedExample proves the two archived examples
and all 24 relabellings each give 44,789,760 distinct goal-rotation
classes within 23. These reuse existing inputs. StripeFingerprint's
examplePanel also proves that their 48 containing edge groups are
disjoint, of combined size 6,118,467,541,401,600,000. Only one block per
group is certified by this example.

Theorems requiredPanels and requiredBlocks establish unconditional
counting floors for these particular expanded lists. Covering everything
requires at least 10,267 edge group representatives, or at least
1,402,469,376,000,000 block representatives, respectively. Overlaps
are allowed. The stronger numerical Burnside counts above remain native.
All printed theorem dependencies are among propext, Classical.choice,
and Quot.sound.
