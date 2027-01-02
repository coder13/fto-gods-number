# Searching many families through a shared centre pattern

The [measurements](results/family-wave/product/product.json) test how cheaply
we can ask which families a collection of short solutions could cover.
A family fixes the edges and centre colours and leaves 11,520 possible
corner assignments. A family covered by the collection must have a solution
for **each** of any four chosen corner assignments. This gives a quick test
across all edge permutations, even before we know which families to target.

## What the search represents

Ignore the colour names within each alternating face class, keeping the
partition of its 12 centre sites into four triples. Choose a starting pair
of partitions O and an intermediate pair M. Take every normal 14-turn setup
from O to M and every normal finish of length 0 through 9 from M to the
solved pair. Allow any join between them, including moves that cancel.
Undo the concatenation from a solved frame to get the unique full starting
position for this solution and frame. Each setup works with every finish.

[Frame reduction](family_wave_names.md) lets us use just one of the 12
colour relabellings per combination. Mark two triples in the first palette
using the first sites labelled 36 and 37 in the input. Exactly one frame
returns these labels at the marked sites. The code checks this action on
all ordered pairs of distinct labels. With 24 × 24 colourings divided by
12 frames, one O addresses 48 × 239,500,800 possible bodies before any
remaining site symmetries. Most receive very few solutions from one M.

## Four necessary checks with one traversal

1. Split the setup into two groups of seven moves, each containing
   75,091,968 normal sequences. Join on the pair of centre ranks and check
   normal order at the join. Reuse the first list for every M with this O.
2. Move four corner assignments together. The initial tuple uses solved
   corners followed by the corner effects of native moves 0, 1 and 2.
   Generating its transition table visits exactly 11,520 tuples. For each
   tuple, mark which finishes in which frames can match at least one entry.
3. Each matching finish in its frame also requires the two marked sites to
   arrive at a particular ordered pair of triples of M. Store the union of
   those pairs in a 16-bit mask per tuple. Carry just the two sites through
   the setup for this test. Only a surviving setup needs full reconstruction.
   Match all corner sites and both markers again before emitting a solution.
4. For each full body, union its successful corner assignments across all
   intermediate pairs **before** checking the intersection of requirements.
   A missing assignment only excludes coverage by the chosen routes.
5. To inspect a small list of survivors across all corners, each body and
   framed finish force the setup permutation on the edges. Hash the first
   eight required edge images into a bitmap. Recheck the complete permutation
   and all centre colours after every possible hit. Collisions only add work.

The [Lean file](../../lean/Fto/Lower/FamilyWaveUnion.lean) proves the
length guarantee, the corner and body tests, the union over routes and a
conditional coverage theorem for an explicit list of starts. It also proves
a ceiling on coverage using the two factor lists. These lemmas do not certify
the native enumeration, timings or a global cover.

## Matched tests on the Mac

These are single CPU runs with C++17 and `-O3 -march=native`. Search timers
include generating the meet lists, probing and writing the answers. They
exclude compilation, fixed rank-table initialization, external audits and
Lean. Use the recorded counts for reproducibility. Timing varies with load.

| Same task | Previous | New | Solutions preserved |
|---|---:|---:|---:|
| Two corners, all 208 openings, 8+6 split to 7+7 with markers | 15.682 s | 2.458 s | 289,833 |
| Two corners, 7+7 without and with markers | 3.245 s | 2.458 s | 289,833 |
| All corners of 48 selected bodies, adding the edge filter | 7.910 s | 2.713 s | 754 |
| Four corners across six shared routes, adding markers | 27.872 s | 16.367 s | 1,954,582 |

The six [separate inputs](results/family-wave/product/inputs) use shuffled
balanced centre labels for M and a planted normal setup to obtain O by
undoing it. They test 114,752,594 setups and represent 6,828,276,924
combinations. The four-corner search took 27.47 s with the original 7+7
filter, plus 8.89 s to check all 2,277,020 emitted paths in the 60-site
and 72-sticker models. Across these six queries 193 bodies passed the
first two tests, one passed three and none passed four. These are sums
per query. The third and fourth probes were added after inspecting the
first two. This is an engineering comparison, not a random coverage estimate.

The detailed test uses zero-based input 2, selected for its 100 finishes.
There are 19,150,335 setups and 1,915,033,500 combinations. The 8+6 and 7+7
searches agree on all 208 opening counts and the full multiset of two-probe
solutions. The first two probes reached 129,700 and 134,888 bodies, with
48 in common. The targeted filter retained 483,927 setups and recovered
12,649 edge candidates. Of these, 754 paths matched all body sites.
They yielded 350 distinct starts across the 48 bodies, with at most 79
in any one. Taking every reverse result before deduplication gave 411
distinct reverse starts. The [saved solutions · local file](../../docs/research/local-data.tsv#L104)
are replayed in both models and one solution per distinct state in each
direction is checked by the Lean kernel. The lengths are upper bounds.

The [shared inputs](results/family-wave/product/shared) reuse input 2 and
add five other intermediate pairs with the same O. Their 6,327,784,044
combinations overlap the previous experiment. The marker filter reduced
full setup reconstruction from 19,698,296 to 1,720,351 with byte-identical
receipts. The separate two-model audit of 1,954,582 paths took 7.20 s.
Exactly 188 bodies passed both initial tests on a single route.
After merging all six, **198** passed. The extra ten require combining
routes. One passed three and none passed all four. No complete family was
added. Scaling this test to every intermediate pair is still impractical.

## Checking the amount of coverage without writing all starts

For a smaller exact control, fix the first two moves of the planted setup
in each of the six separate inputs. A direct 24-site partition comparison
and a join on two 14-bit ranks agree on the two factor lists for every
query. Together these contain 566,128 setups and 357 finishes, giving
33,348,310 combinations when multiplied within each query.

Group setups by their induced maps on the eight centre triples, 12 edges
and 24 corner sites. Deduplicate finishes up to frame. This leaves 544,086
actions and 352 finishes, or 31,689,748 combinations. Within a normalized
colour bin, a singleton edge fingerprint proves the entire body occurs
once. Mark repeated fingerprints on the first pass, then explicitly
reconstruct and sort only those collisions. With 22-bit fingerprints this
expands 2,343,431 combinations. Direct sorting of every original full state
gave the same histogram and both probe sets. The per-query totals sum to
31,689,035 distinct starts in 30,849,575 bodies. Only 713 more combinations
disappear after action deduplication. Keep the original paths for inverse
recovery, since identical forward starts can have different reverse starts.

For each query let nᵢ count setups in each class with the same induced
action on edges and centre triples. Keep up to c per class and call the
number left over E = Σ max(nᵢ − c, 0). For a given body, a framed finish
forces that class. Conversely a setup forces the middle body. If m is the
maximum multiplicity of a middle body among framed finishes, at most

    12 × number of normalized finishes × c + E × m

distinct corners can be supplied for any one family. The best tested c
was 2 in all six queries, giving ceilings from 1,522 to 2,560. A separate
positive control has two different corner assignments of one body and
attains its ceiling of two. The bound applies to that specific collection
of solutions. It cannot establish a lower bound on puzzle distance.

## Reproduce

Use Python 3.10 or newer, a C++17 compiler and the repository Lean toolchain.
From `lower/h200` run the following commands. The last command creates a
fresh directory and writes about 1 GiB of scratch data.

```sh
(cd ../../lean && lake build Fto.Sliced Fto.Lower.Batch && lake env lean Fto/Lower/FamilyWaveUnion.lean)
python3 -B family_wave_product.py results/family-wave/product --replay
python3 -B family_wave_product.py ../../data/family-wave/product-new
```

The short replay checks the four fixture digests, all 754 rows, both
directions and the generated Lean source digest. Each row contains body
index, setup, finish, frame and 60-byte start in hex. A dash is an empty
finish. The full run rebuilds the searches, compares each faster variant
with its control and independently replays all emitted probe solutions.
Use `--audit` on the scratch directory to repeat the report comparisons
and the short replay using the existing native logs.
