# Shorter entries into checkerboard blocks

Two lists of 37,311,929 scrambles in total let us check **eight continuations
in one replay**. Across 230,034,313 touched checkerboard blocks, accounting
for the join increased complete blocks from 2,694,928 to 20,920,679.
A separate test on one continuation added another 12,352. These are
selected inputs. The counts do not carry over to a search that already
normalizes every join.

A [block](family_wave_slice.md) is the orbit under the four B faces.
It has 933,120 positions spanning multiple ordinary families. This
experiment supplies solutions through 23. It does not establish
optimal distances, close any named ordinary family in the ledger or
change either bound.

## How often did a 13-turn and a 14-turn entry work?

The [uniform calculation](family_wave_offsets.md) gave 94.31% with B
turns alone and 94.56% with conditional shortcuts. Using only the B
finish and charging the full incoming lengths, **510,496 of 711,312
mixed pairs worked (71.77%)**. These were blocks with exactly two
distinct entries on the same edges, one of each length. Thus the
observed shifts are far from uniform. Some are especially likely to
leave a common gap.

## Eight continuations

Append each of the eight A turns to each supplied scramble. For the
last two turns of the scramble, take the longest terminal segment
using only the appended face and its opposite. In that segment and
the new turn, commute the two faces and combine their exponents modulo
three. This costs at most one turn on each face. The remaining opposite
turn, if present, belongs to B. Move it into the finish and recompute
the entry's corner and edge coordinates. This changes the centre of
the reachable ball. Dropping the turn while keeping the same centre
would be unsound.

| Cost calculation | Complete from one entry through 12 | More by combining | Total complete | Positions still missing |
|---|---:|---:|---:|---:|
| Full appended cost | 1,149,613 | 1,545,315 | 2,694,928 | 519,878,666,149 |
| Merge commuting turns | 15,596,778 | 1,356,161 | 16,952,939 | 455,979,319,729 |
| Also move the opposite turn into B | 19,192,350 | 1,728,329 | 20,920,679 | 400,143,980,555 |

The [batch implementation](family_wave_fold.cpp) checks each initial
scramble against two puzzle models. Group by B colours before appending
the turn. For a fixed turn its B action is a permutation independent
of the other coordinates. Each group can therefore process all eight
choices locally. For each visible corner action c, precompute how the
A colours transform after removing the new corner action. Sort the
resulting A rows only inside the group. Preserve alternative entries
with different edge rotations when merging equal endpoints.

A 13-turn entry leaves just 32 exceptions. Translate each into the
coordinates of every other entry. For groups with only 14-turn entries
the previous fixed-edge pair table applies. At each of the three
stages we count every remaining gap. The [direct control](family_wave_fold_check.cpp)
replays each extension separately, sorts the whole list for each turn
and applies the moved B turn to the proposed continuation. It shares
the base puzzle tables. All 48 rows of counts and per-block checksums
matched. Both implementations use two replay threads. The batch version
also uses two workers for the grouped scan.

[Batch](results/family-wave/fold/run.txt) time was **13.01 seconds**
including setup versus [116.29 seconds](results/family-wave/fold/ref.txt)
for separate scans, an 8.94× ratio. This compares complete native
passes on the same Mac, including replay, grouping and counting.
It combines replay reuse, different sorting and different parallelism.
These are single trials with variable CPU load. Both start from the
[existing factors](family_wave_free.md) and exclude compilation,
factor generation, the following replacement search and Lean.

## Moving to a different entry even after normalizing

Consider a 14-turn scramble ending in P. Look for a shorter tail Q and
a B action h with the same endpoint after playing Q then h. Charge only
Q to the entry. For a remaining action x from the original entry, use
the shortest B representation of hx from the alternative. We never need
to pay for a separate shortest path to h followed by another one to x.

For example, these two sequences act identically on every site. The
digits are native hexadecimal move indices.

```text
363e0  =  cb40  3474f4b
```

With nine earlier turns the left side reaches the block in 14 and
the right side enters it after 13. The 32 exceptions of the second
entry and the 2,489 of the first are disjoint after alignment.

The [generator](family_wave_fold_probe.cpp) indexes shorter tails by
the cyclically normalized labels in each of four edge triples. A match
forces the edge rotations and corner action of h. Compare the centre
permutations of P and Qh. If they differ, the colours must agree
around every cycle of the relative permutation. The
[search](family_wave_fold_land.cpp) tests those conditions on the
actual centre rows after P. For each successful alternative it intersects
the shifted 32 exceptions with the remaining original misses. The search
stops once one original scramble and its alternatives suffice.

We tested normal endings through six turns with final move 0 and no
opposite turn immediately before it. Of the 336,960 length-six endings,
3,039 had at least one shorter entry independent of colours. **1,575**
had a universally sufficient replacement in the [saved table](results/family-wave/fold/proof.universal),
including shorter suffixes. That is 0.4674% of the endings, with no
weighting by occurrence. The table lists 1,683 sufficient triples
P, Q, h across lengths five and six. A dash denotes the empty sequence.

| Additional complete blocks, extension 0 only | First list | Second list |
|---|---:|---:|
| One replacement reaching the block by 12 | 464 | 455 |
| One replacement reaching it by 13 plus original | 5,365 | 6,036 |
| Multiple replacements used | 2 | 30 |
| **Total** | **5,831** | **6,521** |
| Of these, original scramble already normal | 4,120 | 4,695 |

These blocks had 25,759,651 unresolved positions after the earlier
merge and transfer. The new keys are disjoint from the 272 earlier
[conditional completions](family_wave_offsets.md). We do not separately
add those 272 because some may already be covered by the merge.
Generating the alternatives took 1.48 s. Compiling them and searching
the two lists took 12.86 s in the [recorded pass](results/family-wave/fold/receipt.txt).
A repeat exporting the universal list reproduced the individual evidence.

## Evidence and limitations

The two files [proof0](results/family-wave/fold/proof0) and
[proof1](results/family-wave/fold/proof1) give the packed input token,
then one or more pairs of a shorter scramble and a B shift. The
original scramble appends 0 to the token's 13 moves. The
[Lean file](../../lean/Fto/Lower/FamilyWaveFold.lean) and generated
kernel checks certify all 1,683 universal site identities, the 12,352
original entries and the 12,384 alternative entries reached by undoing
their shifts. Lean proves the rule for combining these entries given
coverage of the remaining actions.

The [native audit](family_wave_fold_audit.cpp) checks all 7,464,960
subgroup transitions and the 4,188,987 exceptional cases for the
universal triples in both models. For the new blocks it checks all
30,744,128 original exceptions, including cases resolved by other
entries before the replacements. This audit needs neither the big
input files nor the candidate table. The exhaustive subgroup check,
the list census and the symmetry count remain outside Lean.

Across the 16 panels and 81 edge rotations, all 1,296 edge orbits are
distinct. One has stabilizer two, on the second list with extension 9
and trits (0,2,2,1). Each complete block on that panel has 11,520
positions in this slice. Allowing up to half of those to duplicate
gives **at least 19,523,770,346,880 position orbits** in the complete
blocks. This includes previously covered positions. The
[global census](global-checker-panels.md) is much larger.

## Reproduce

Use Python 3.10+, a little-endian C++17 host and the repository's Lean
toolchain in `lower/h200`. Use fresh output directories. The first
command checks the saved summary. The second verifies the small
evidence with both models and Lean. The third also regenerates the
search and direct controls from the two supplied factor lists.

```sh
python3 -B family_wave_fold.py
python3 -B family_wave_fold.py --run ../../data/fold-audit --lean
python3 -B family_wave_fold.py --run ../../data/fold-all --factors ../../data/free-rebuild
```
