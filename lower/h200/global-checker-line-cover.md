# Whole-palette search capacity

Fix one edge representative and all twelve colours on one centre side
(four colours used three times each). One line leaves 369600 choices on
the other side and 11520 corners free. Grant every selected line complete
coverage at zero internal proof cost, including all 576 paired images.

For an edge with stabilizer G take K, its subgroup preserving sides.
Partition the A and B palette choices into K-orbits separately. A line
then selects a whole row or column of this grid. Even if K acts diagonally
and individual cells split into finer orbits, every cell is populated by
the legal product assumption. With no exchange, missing rows times missing
columns give exactly the missed cells. Hence the minimum is the smaller
axis size, attained by choosing that entire axis.

When G exchanges sides, K has index two. Any exchange bijects the two
axis sets because K is normal. Its square is in K, so after relabelling it
acts as transpose. One line buys its row and corresponding column. Every
diagonal cell requires its own label. With r labels missing there are r²
ordered missing cells, r(r+1)/2 modulo transpose. These are lower bounds
on missing body orbits, not necessarily equal to the finer orbit count.
PaletteLines.lean checks the general cover conditions and repair arithmetic.
Physical linkage and census remain native.

Run python3 -B global_checker_line_cover.py EDGE_INDEX using the SHA-256
pinned index in global_checker_target_schedule.py. The histogram columns
are stabilizer size, exchange, smaller axis, larger axis and number of edges.
Per-axis Burnside counts use fixed_centres with the unused palette fixed
pointwise as a permutation and divide by 369600. An independent whole-group
Burnside sum on (edge, side, fixed palette) agrees on 307360460064 line
orbits. Of 416888 edges, 736 permit exchange. All measured axis counts
agree within each edge. The minimum is 153806620544 lines, including
153322646400 on free edges alone. The 720-hour budget permits 16.85
microseconds per line on average including all costs. This is a count
obstruction for explicit single-line scheduling. It does not bound the
cost of shared proofs spanning many lines or paths crossing between them.

Run python3 -B global_checker_line_control.py DIRECTED_VALIDATION to
check edge 63142750a89b. Its nonidentity stabilizer exchanges palettes.
At the crossing body the induced involution fixes 64 corners. The frozen
dense mask misses 21 corners there and the exchanged mask repairs all
21. This is a native mask check only. The body was already closed earlier.
No new coverage counted. Even a perfect row plus its transpose would
still leave 369599 squared ordered palette pairs on this edge.

## Transfer with a reserve of r turns

PaletteRadius.spread proves on the physical Fto.Model that a complete
line within n transfers to every line reached in r moves when n+r ≤ 23.
Undo the moves from an arbitrary legal target. Fixed sites remain inside
the fixed set, hence it lands on the source line. No bijection on
indistinguishable centre labels is needed. This theorem is conditional
on complete source coverage and does not assert that such a source exists.

Run python3 -B global_checker_line_radius.py. For either choice of fixed
palette, the four turns from that side commute pairwise on the projection
(edges plus fixed palette). Opposite faces still commute. The native check
tests all signs. Choose the shortest then lexicographically least spelling
of any projected action with face as primary sort key. After reading i,
ban i, retain previous bans commuting with i, and ban commuting j<i.
Indeed a later banned face could slide left across the commuting suffix
to combine with an equal face or make the first changed face smaller.
No claim of confluence is needed. Each allowed face gives two signs.
Full-site control matches the independent opposite-axis count through 11.

A source's paired images cannot generate more line orbits than the number
of accepted paths from that one source, since conjugation permutes turns.
Consequently even ignoring overlaps the 153806620544 required line
orbits imply the following necessary uniform budgets.

| Source bound | Reserve | Maximum lines per source | Minimum sources |
|---:|---:|---:|---:|
| 22 | 1 | 17 | 9047448268 |
| 21 | 2 | 201 | 765207068 |
| 20 | 3 | 2249 | 68388894 |
| 19 | 4 | 25049 | 6140230 |
| 18 | 5 | 278873 | 551530 |
| 15 | 8 | 384770393 | 400 |
| 14 | 9 | 4283507033 | 36 |
| 13 | 10 | 47686705497 | 4 |
| 12 | 11 | 530878521689 | 1 |

For mixed budgets sum the individual capacities before comparing with
the required count. At reserve four a direct unpruned projection BFS
counts 24953 raw neighbours including the source for the solved and
63142750a89b lines, and 24935 on a third line. After paired symmetry
these become 1050, 24953, 24935. Only the side-preserving half maps
between two fixed-B lines. Canonicalization requires first edge 24 and
checks against all 288 on eight controls per layer. The count bounds
are native, separate from the kernel-checked transfer. There is no
claim that any line here has the hypothesized 19-turn bound.

## Universal obstruction through thirteen turns

A line fixes the 12 edges and 12 B sites. Its free coordinates are all
corners and the 12 A sites. Assuming the legal product factorization,
every legal line permits every legal free setting. Choose two free
settings (hex in results/global-checker-line-intersection.json).
For each, enumerate all normal solving sequences through 13 on those
36 sites, to any goal frame. On every projected hit invert the sequence
from that frame. This determines a unique 24-site line label. Only that
label can use this sequence for this probe. Continue the traversal after
a hit to include longer alternatives. The only pruning is the projected
distance and same-face elimination plus ordering commuting opposite
faces. Every shortest full solution has a spelling of this form by taking
the lexicographically first shortest solution with face as primary key.

The lists contain 156888 and 118180 distinct labels, with zero intersection.
Every returned representative was replayed in Python, and every 256th
also in the sticker model. A side exchange carries the obstruction to
the other orientation (288 checked actions). Consequently, conditional
on the native exact projected table, enumeration, frame convention and
legal product, no complete line admits a uniform solution bound of 13.
This removes reserve 10 and larger from complete-line propagation. It
does not exclude partial-line unions or prove a solution bound of 14.

From lower/h200 use the pinned corner-palette-v1 bundle, reproducible
with global_checker_corner_palette.py --samples 0 --bundle NEW_DIR.

    c++ -O3 -std=c++17 global_checker_line_intersection.cpp -o /tmp/line-probes
    python3 -B global_checker_line_intersection.py NEW_DIR /tmp/line-probes

Observed native phase 7.12 s plus 8.52 s replay excluding table build.
The driver aborts on the 40M node cap per probe and accepts no incomplete
result. Positive replays do not prove negative completeness. The Lean
theorem PaletteRadius.disjoint_probes checks the conditional implication,
not the numerical lists, enumeration, or legal product hypothesis.

### Partial lines and ten-turn transfers

Reproduce from lower/h200 after the build above.

    python3 -B -c 'from model import moves,frames,allow; import sys;sys.stdout.buffer.write(b"".join(moves)+b"".join(frames)+allow)' | /tmp/line-probes NEW_DIR 13 2 > /tmp/probes.tsv
    python3 -B global_checker_line_density.py /tmp/probes.tsv
    python3 -B global_checker_line_transfer.py

The 288 side-preserving actions take the two probes to disjoint sets of
288 and 72 free settings. For a probe orbit of size s and a line orbit
of stabilizer h, suppose m labels in this orbit occur on the probe list.
There are ms incidences by transitivity on settings, hence msh/288 on
each line by transitivity on labels. Summing both probes gives at most
six hits per line. Only 53,594,640 of 88,519,495,680,000 labels admit any.
Thus every line has at least 354 misses through 13 under the earlier
native assumptions. This is a lower bound on misses, not an approximation
to their count.

For each target-to-source prefix of length ≤10 transport the source
miss set back by its inverse. The exact residual is the intersection of
these transported sets. A full cover of N=4,257,792,000 slots by fragments
of sizes a and b requires a+b≥N and intersection size exactly a+b−N.
If their transported 360-probe sets share k elements, at least k−12
remain missing when positive. Equal probe sets require ≥60 arrivals.
Against identity on the free-edge example from the radius script, all
16 single moves have zero common probes. Of 208 normal two-move paths,
24 have 24 common probes (at least 12 misses), 184 have none. Zero common
probes gives no positive evidence.

The two lists alone as *positive seeds* give at most
275068 × 288 × 175861648161 incidences after all ten-turn transfers.
Over 414834 × 576 × 369600 raw free-edge lines this averages at most
157,753 slots, under 0.00371% of capacity. This grants every seed every
full normal prefix, even duplicates. It excludes using those lists alone
for universal coverage in this orientation. It does not bound other
13-turn witnesses or an individual line by that average.

For a single target, split a transfer at five, reversing the other half.
Normalize each half separately, preserving all site actions. At an edge
orbit multiply the two path counts by the midpoint stabilizer to count
aligned pairs. This allows redundant seams. The resulting inner product
is bounded by Cauchy. For any source, squared norm is at most 288 times
the raw edge histogram energy 9,910,017 since each orbit has 288/h
members and changing initial edge only relabels the histogram. The test
target has squared norm 11,111,757. Thus each source line has at most
178,083,962 aligned transfers, requiring at least 24 explicit source
slots even granting every transfer. This is deliberately loose.
For the solved source line, all 171,168 edge matches failed the fixed
palette check. Even granting that source all corners and colours on
the free side, it contributes zero to this target. Search took 7.52 s
locally. The density audit took 4.84 s excluding list generation.
These are native checks. No new complete line or unrestricted distance
exclusion follows. Side swaps change the fixed palette and require
separate intersection accounting.

### A uniform fragment bound independent of the source catalogue

    c++ -O3 -std=c++17 global_checker_line_energy.cpp -o /tmp/line-energy
    python3 -B global_checker_line_energy.py /tmp/line-energy

Split any solution of length ≤12 into two halves of length ≤6 and
reverse the goal half. Normalize halves independently by same-face
reduction and ordering commuting opposite faces. Each matching pair
of projected halves with a specified goal determines at most one
full starting position by inversion. Count multiplicities throughout.

On the goal side, simultaneous recolouring acts freely on projected
labels since it acts regularly at the first edge. Normalize this edge
to 24. The 12 goal colours form a group, commute with site moves and
preserve the palette. Thus every normalized bucket of mass b from
one goal gives exactly 12 raw buckets of mass b across all goals.
On the starting side, forget the fixed palette. Arbitrary initial edge
labelling only permutes buckets. Coarsening either histogram can only
increase the sum of the largest k entries for every k. This also makes
unsigned overflow in the non-normalized diagnostic key harmless. The
normalized and edge-only encodings fit in 64 bits.

Sorting both mass lists descending and pairing in order upper bounds
the true dot product by rearrangement and summation by parts. The
native enumeration gives 761,335,636, tighter than Cauchy's 912,000,618.
Thus even five independent transferred fragments with source budget
≤12 leave at least 451,113,820 positions on every line under the legal
product premise. This allows transfer length 11 with full source budget
12, or any charged split with source budget ≤12 and sum ≤23. Count each
distinct transport separately, including different induced free actions
on a common projected route. A fixed opposite-palette line contributes
at most 11,520 positions at the crossing. Hence a mixed cover needs
761335636 r + 11520 c ≥ 4257792000 for r same-side fragments of this
kind and c opposite lines. No numerical Lean linkage is claimed.

Allowing a thirteenth move at the seam gives up to 16 permutations
of the starting histogram plus the empty seam. This bound then exceeds
the population. The 354-probe obstruction above remains applicable at
13, but does not establish a six-transfer requirement there.

### Thirteen-turn sources on distant edges

    c++ -O3 -std=c++17 global_checker_line_seam.cpp -o /tmp/line-seam
    python3 -B global_checker_line_seam.py /tmp/line-seam

Take a nonempty shortest normalized solution and put one turn at the
seam with ≤6 on each side. Use forward order from the source, reversed
order from the goal, and enforce the adjacent-face grammar across both
boundaries. Empty solutions are charged separately at distance zero.

For one signed seam move, source midpoint edges correspond bijectively
to goal midpoint edges. Group source halves by edge, forgetting palette.
Each half can meet only one goal palette there, so charge the largest
compatible goal bucket, retaining path multiplicities. As in the twelve
turn computation, normalization of goal colours gives twelve copies on
distinct raw edges. Ranking ten edge images is injective by even parity.

Let D be the edge distance to the nearest frame. For source edge bucket
minimum depth r and goal edge-plus-palette bucket minimum depth s, even
using minima before face filtering, a match implies D ≤ r+1+s. This only
uses projected edges. At each integer height pair i,j, count matches
where the source bucket has ≥i paths and its chosen goal bucket ≥j.
For any t these matches fit in the sum of the two inventories

* source edges with ≥i paths and r ≥ t
* goal edges with some bucket of ≥j paths and s ≥ D−t.

Use the smallest cut or either unrestricted inventory, whichever is
smaller. Sum over heights to bound the sum of products. The code groups
consecutive heights with identical inventories. The Lean theorem
PaletteSeam.cut verifies the cut inequality conditional on the two
inventory bounds. The encoding, physical linkage, histograms and
summation are native. Repeated runs agreed in all numerical counts.

For D=10 the cap is 4,139,453,340, leaving at least 118,338,660 missing
per source line. For D=11 it is 2,645,197,508, leaving ≥1,612,594,492.
The native edge-distance census has 499 and 1 symmetry classes at
these depths respectively. These bounds concern the source before
the transfer. A different transfer to the same destination may come
from a closer edge and avoid this large deficit. No inference about
unrestricted 23-turn coverage follows.

### Including the fixed palette in the distance cut

    c++ -O3 -std=c++17 global_checker_line_label.cpp -o /tmp/line-label
    python3 -B global_checker_line_label_control.py /tmp/line-label
    python3 -B global_checker_line_label.py /tmp/line-label

Let D be the minimum distance from a source edge and its fixed palette
to any goal projection, ignoring free colours and corners. For a particular
source path, r now counts the shortest realization of its labelled edge
and fixed-site permutation. This replacement preserves the projected
midpoint on every input, even with repeated colours. The reverse bucket
uses solved colours and its minimum s still satisfies D ≤ r+1+s for a
match. Both permutations are even and fit together with depth and face
in 64 bits. Source and goal use distinct initial arrays. An early version
accidentally reused labelled sites for goal colours. The independent
depth-three control caught it and now agrees on all 293 nonzero bins
using explicit frames, raw site tuples and forward solution order.

For each seam move and midpoint edge, assign each source path the size
of its matching goal bucket, zero if absent. At height j count paths
whose assigned size is at least j. At height i count edges with at least
i such paths. Summing both heights counts every pair. For any threshold
t an eligible edge has at least i source paths of r ≥ t, or some matching
goal bucket of size ≥ j with s ≥ D−t. This is the Lean PaletteLayer.split
implication. Source counts add across labelled actions, goal counts use
the largest eligible bucket. Take the minimum cut separately per height
pair. Numerical enumeration and physical linkage remain native.

| Minimum D | Raw source lines guaranteed | Maximum slots through 13 | Minimum transfers if all sources qualify |
|---|---:|---:|---:|
| 11 | 87,947,255,214,036 | 4,021,284,674 | 2 |
| 12 | 82,148,953,419,732 | 1,956,337,216 | 3 |
| 13 | 17,598,595,985,364 | 888,350,262 | 5 |

These nested counts subtract twelve times the projected normal count
through D−1 from 88,519,495,680,000. The grammar forbids a face if it
could commute left to combine with itself or improve lexicographic order.
It applies only to projected distance. For the actual solution count
only full-site commutations are used. A line at D>13 supplies no slots.
Two D≥12 transfers leave at least 345,117,568 slots and four D≥13 leave
at least 704,390,952. A transport is a particular sequence of ≤10 moves
applied to a source fragment with budget 13. These deficits concern
one destination with all transfers restricted as stated. They do not
bound the fraction of destinations accessible from closer sources.

### Removing the closer-source exception for 10+13

    python3 -B global_checker_line_supply.py /tmp/fto-free-edges.tsv "$COORD/work/month/tracecap.tsv"

COORD is the local coordination workspace 2026-12-31/goal-your-job-is-to-follow.
The native table comes from its work/month/tracecap.py with the jan1-cover
input2.txt model. The edge index comes from global_checker_target_schedule.py.
Both inputs are SHA-256 pinned. This consumes an existing census. It
independently checks all five weighted depth masses, not each transition.

Fix a target edge. A target-to-source prefix of ≤10 moves produces one
source edge regardless of corners and both palettes. For a fixed source
edge e, let W(e) count all normal paths of ≤13 moves to any goal edge.
Each such path can solve at most one full state on e because its edge
permutation determines the goal frame uniquely. Inversion then determines
the whole coloured state. The table already counts all goal edges, so
there is no extra factor of twelve here. Normalizing a chosen solution
suffix alone preserves its action. The native recurrence uses opposite
axis blocks with four single and four double choices, excluding a repeat
of that axis. Its representative order agrees with the pinned minimum
edge index. Weighted by raw orbit counts, the rows sum to twelve times
the cumulative grammar count at every recorded depth.

The largest W is 1,651,007,929, even allowing the solved edge. Thus every
line requires ≥3 distinct prefixes, and every whole edge (all palettes)
requires ≥953,164. Restricting sources to free edges gives ≥6 and
≥1,946,084 respectively. No condition on projected distance remains.
The earlier palette-aware cap is still tighter in some distant cases.
For any target a prefix counts once for the union of all available
source witnesses, regardless of which palettes selected it.

Across all raw edges, each normal prefix permutes edges. Thus any one
source has at most P=175,861,648,161 incoming (target edge, prefix)
pairs, the number of normal prefixes through 10. Duplicate normalized
prefixes at a target can be merged by granting every suffix for free.
For k=448,179,751 the sum of positive excesses (W−k) over raw edges is
848,633,851,512. With n total pairs, capacity is therefore at most

    k n + P × 848633851512.

This forces ≥507,955,685,704,821 pairs, averaging over 2.12 million
per raw edge. Greedy filling by descending W agrees with the threshold
calculation. If all edges use one identical list, each prefix buys
at most 12 × 380,001,797,278,497 states globally, requiring ≥82,652,592
distinct prefixes. Counts include symmetry expansions. They measure
physical support, not independent proof objects, node visits or time.
A symbolic proof may represent many prefix instances simultaneously.
Prefix lengths above ten or suffix lengths above thirteen are outside
this accounting. The Lean file PaletteSupply.lean checks the general
threshold inequality and frozen arithmetic under the stated premises.
