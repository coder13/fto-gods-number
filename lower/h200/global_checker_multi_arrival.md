# Multiple arrivals in one checkerboard block

For one aligned B block choose an anchor y0. The right B action has
933,120 elements, indexed by the corner action (11,520) and the trit
action (81). The corner projection distinguishes the corner actions on
legal corner states and the edge projection distinguishes trit actions.
Thus each point in the oriented block has a unique coordinate h with
y = y0 h. Frame alignment and the physical product identification must
be checked separately.

An arrival is (h_i, c_i), where c_i is the length of a replayed scramble
to y0 h_i in the aligned frame. For each target h the exact cost
available from these arrivals is

    min_i [c_i + d_B(h_i, h)]

where d_B is shortest distance in the Cayley graph using the eight B
turns. In particular the two coordinates do not have independent
additive distances. A turn acts on both simultaneously. Discard a
duplicate coordinate only when retaining its cheapest arrival.

The covered set at budget 23 is the union of translated B balls of
radii 23-c_i for c_i ≤ 23. Equivalently initialize a distance array at
each h_i with c_i and run bucketed multi-source shortest paths with
unit edges, stopping above 23. Unreached entries are holes for this
inventory. Store a source and predecessor to reconstruct and replay
each certificate. Each block needs 933,120 byte-sized cost slots and
at most 8*933,120 outgoing-edge examinations in the settled region,
apart from initialization and witness storage. A bitset for one
threshold needs 116,640 bytes. These are costs per block, excluding
the construction of arrivals and global indexing.

The row-mask implementation in global_checker_multi_arrival_masks.py
translates each 81-bit row by four base-3 digit permutations. Given
validated relative corner indices and simultaneous-move ball masks,
union costs O(k·11,520) row operations for k arrivals. The separate
global_checker_multi_arrival_control.py checks a shallow physical
radius-two instance against direct full-permutation traversal. It
passed on 67 distinct actions. The default control does not validate a
full-radius distance table or establish global coverage.

The optional --full audit constructs the 933,120-coordinate distance
table using simultaneous moves, checks all 7,464,960 Bellman arcs and
descent witnesses, and matches the frozen histogram. Its distance-byte
SHA256 is 81b01d6aceb9c9f778aeb330899b77957c81750386340ee2244969f7cfa97984.
It compares 520 physical target queries against the translated masks,
including 17 covered targets and 503 holes in the deterministic control.
The factor audit checks all 92,160 core arcs and 6,561 trit products.
Run python3 -B global_checker_multi_arrival_control.py --full from
lower/h200. These are native computational checks.

For a B-preserving symmetry F stabilizing the aligned block,
F(y0)=y0 a and F(y0 h)=y0 a phi(h), where phi conjugates the B moves.
Check the physical conjugation and zero-cost frame alignment. Closing
the arrival list under such maps preserves prices. Then the cost
function is invariant. Count covered and missing orbits by canonical
representatives or Burnside on the invariant sets, including fixed
points. Do not divide by a constant stabilizer size. If a symmetry
swaps A and B, first transport the resulting full states to a common
full-state namespace and union them there. Partial inventories without
verified transports cannot be credited through that symmetry.

The accompanying Lean file proves the abstract budgeted union,
domination and transport statements. It does not prove the concrete
coordinate map, exhaustive arrivals, or a global cover.

## Necessary capacity for fixed B finish

The script global_checker_multi_arrival_capacity.py uses the frozen
block partition and B distance histogram. A trace-normal path can move
terminal B turns into the finish. Its remaining prefix is empty or ends
in a singleton A axis block. Counts of these prefixes by length start
1, 8, 96 and satisfy v_d = 12(v_(d-1)+v_(d-2)). Each prefix enters at
most one block. An arrival of length at least d covers at most the
radius-(23-d) ball.

The frozen exhaustive pair check excludes radii (9,8), and the triple
check excludes (8,8,8). A block with at most two arrivals therefore
needs a prefix of length ≤13 or two of length 14. A block with at most
three needs a prefix of length ≤14. With the existing prefix supply
and 33,659,265,024,000,000 blocks, at least 32,431,079,908,228,407
blocks require three arrivals and at least 31,379,254,240,329,015
require four. Layered charging gives a floor of
130,952,504,748,685,221 arrivals. The existing
GlobalCheckerBlocks.requiredEntries gives the stronger floor
132,167,048,413,689,765. These are fixed-side architecture bounds,
conditional on the native partition and obstruction results.
They do not apply directly to a scheme that chooses A or B per target.

## Real aligned control

The full audit also selects the first alignment longer than five moves
in mixed-aligned/receipts.tsv.paths, zero-based row 3243. Its B route
374f6bcbe matches the stored 60-site permutation and maps the first
13-turn arrival to the second. Forward propagation from both coordinates
agrees bit for bit with relative-action ball lookup at every radius 0–10.
The two methods share the physically checked trit translation routine.
At budgets 21, 22 and 23 the respective union sizes are 903,928,
933,110 and 933,120. At 23 the intersection contains 933,056 positions,
so the second arrival adds exactly 32. Repeating and reversing the list
at budget 23 gives the same union. This block was already certified.
The ten missing positions at budget 22 concern these two arrivals only.

## Shared alignment audit

For each of the 29,988 historical receipts the full audit replays both
arrivals and the connecting B action. Grouping by relative action and
both prices gives 23 keys. Compute only the first ball's missing rows
against the shifted second ball. All receipts cover at 23. At 22,
29,972 have 334 holes each and two cover completely, with aligned routes
6367b6bf and 436f6367. The script prints their original token pairs.
Appending one arbitrary turn to either complete 22-turn block preserves
the 23-turn budget. Images can overlap and need full-state ownership
checks before incremental credit. These counts are per receipt, with no
claim of distinct blocks or historical novelty. The 22-turn result is
native and the existing 23-turn kernel certificates do not prove it.

## Disjoint one-turn extensions

Run global_checker_arrival_fan.py for the two complete-at-22 receipts.
The identity and eight A turns give 1,458 different edge orbits over
both roots and 81 trits, including all 12 rotations when comparing.
Each has 11,520 distinct corners, giving 16,796,160 rotation classes.

The --full control also runs pack on the entire panel. This count uses
fixed frames. Normalize each B block by minimizing the edge row over
trits, then undoing the visible corner by its unique core permutation.
There are 29,988 distinct keys. Within each edge row count all these
disjoint slices and subtract radius-nine misses by trit. A fixed final
turn is bijective, so this count survives for each turn separately.
Keep all original blocks and select the largest single incoming slice
collection per other destination edge. This gives exactly 229,923,643,552
selected states including 27,982,402,560 originals. The full offered
union is between this and the multiplicity sum 251,761,534,632. No
deduplication against historical inventories or full symmetries is implied.

## Refinement by B-centre pattern

Across 82,113 contested fixed-frame edges, the B core fixes every B
centre site. The trit and final turn each permute the B palette. Its
12-byte colour pattern therefore separates offers even on a shared edge.
Keeping extra whole collections with disjoint patterns raises the selected
union to 243,157,549,452. Splitting offers by pattern raises it again to
249,838,701,191. The latter retains every original block. For each
remaining (edge, B pattern) take the largest incoming collection after
subtracting its trit-specific misses. For a given incoming turn the
predecessor edge is unique and the turn is bijective, so distinct source
slices remain disjoint within that offer. Across different turns no two
collections are charged for the same destination key.

The residual between the multiplicity sum and selected union is
1,922,833,441. It bounds the possible further gain from the same offers.
It is not a count of unreachable positions. This is fixed-frame native
accounting only and includes previous coverage.

## Disjoint tails through five turns

Run python3 -B global_checker_multi_arrival_control.py --cosets from
lower/h200. The largest cluster has 423 distinct B blocks with the same
normalized edge permutation e. Across each block the possible edges are
e T for T the group of 81 B trit permutations. A fixed tail w therefore
sends the cluster into e T w. Different sets T w are disjoint, and
left multiplication by e preserves disjointness. Within a selected tail
the full state map is bijective. This argument is for fixed frames only.

The traversal normalizes each of four disjoint edge triples by choosing
its cyclic relabelling that puts its smallest label first. This uniquely
identifies T w and commutes with right extension at the level of keys.
The normalized representative need not be the physical tail. Choose
one actual shortest path in the quotient for each key and use it for
every block in the cluster. The counts of new keys through depth five
are 1, 8, 72, 608, 4452, 29326. All unpruned physical tails through
depth two and all 81 initial trits reproduce the corresponding sets.

At depth d the two arrival masks per block have radius 10−d. Their
union sizes summed over the cluster are 394709760, 394568478, 364288869,
169763859, 41652387, 8078877. The disjoint weighted sum is 555354056250.
The result includes earlier positions. No other cluster, historical
inventory or full symmetry union has been added. ArrivalCosets.lean
checks abstract separation, the right-step rule and the arithmetic.
The physical inputs and key census are native.

## Limit on distinct edge tails

Start from one fixed solved frame and count outputs modulo final rotation.
Allow either checkerboard side. For each physical side block reached by
a prefix of length at most K, select at most one actual final scramble w
per left edge coset T w, with T the 81 trit edge actions of that side.
Allow all arrivals and every middle scramble on that side, with total
length at most 23. The selection can differ between blocks but must be
shared by all arrivals to the same block.

Normalize the prefix into alternating axes by combining same-face turns
and commuting opposite turns. Absorb terminal middle-side turns into the
middle, including the commuting half of a final double. This preserves
the block and the available tail. The prefix now ends in a singleton
of the other side or is empty. Its length-i spelling count v starts
1,8,96 and satisfies v[i]=12(v[i−1]+v[i−2]) from i=3 by prepending
one of three axes with four singleton or four double choices.
For each such prefix count every block offer anew, ignoring overlaps.
The contribution per tail is bounded by the middle ball at radius
23−i−length(w). Replacing length(w) by the minimum edge coset distance
can only increase this bound. Even a multiplicity of arrivals to a block
does not circumvent the sum over all normalized prefixes.

Run python3 -B global_checker_coset_capacity.py in lower/h200. The native
quotient traversal adds 166324 and 692253 cosets at distances 6 and 7.
Charge all 2063756 remaining possible cosets at distance 8, even if
farther or unreachable. The script checks a full labelled conjugation
exchanging sides and compares the first seven layers with Python.
At K=10 the sum of v[i] times the tail-weighted ball volumes is
14306263552894595535360 per side. Both sides together cover at most
91.099101% of the 31408133379194880000000 rotation classes under the
legal product census. At least 2795606273405688929280 are missing.
Each additional block-tail choice adds at most 933120 outputs across
all arrivals by bijectivity on the block, so retaining K=10 requires
at least 2995977230587373 extra choices. At K=11 even the single-side
upper envelope exceeds the census and gives no sufficiency guarantee.

This applies after normalizing starting frames only if the one-tail rule
still holds in those coordinates. Independent tables per starting frame,
extra paired symmetry images producing different tails, and arbitrary
per-arrival choices need separate accounting. ArrivalTailCapacity.lean
checks the convolution and extra-choice implication. The census, physical
normalization and histograms remain external assumptions.

## Multiple final continuations

Keep the same normalized frame and per-block selection rule, but permit
up to m actual tails in each edge coset. This is a maximum anywhere in
the schedule. It is neither an average nor a requirement at every key.

Normalize each tail independently, stripping leading middle-side turns
into the middle. This preserves the left edge coset and cannot increase
total cost. Duplicate normalized tails can be merged for each normalized
prefix because we have already granted the entire affordable middle ball.
Reversing the spelling shows at most v[l] distinct normalized tails of
length l. For a coset at distance d with g shortest paths, at most
min(g,m) tails can be used at d. Optimistically release all remaining
slots at d+1. Count all labelled shortest paths even if they commute.
For cosets beyond layer seven release all slots at eight.

For each prefix, cumulative usable slots by length l are at most the
minimum of cumulative releases and the previous cumulative bound plus
v[l]. Saturate this recurrence in increasing length order. Short tails
have weakly larger middle balls, so cumulative dominance bounds total
volume by summation by parts. The Lean lemmas greedy_step and greedy_cost
check those two implications. Physical counts and thresholds are native.

Run python3 -B global_checker_tail_prices.py. The quotient traversal
propagates path counts along all arcs to the next layer. Each labelled
sequence follows one deterministic path, and every prefix of a shortest
path is shortest. The first four histograms agree with enumerating all
physical sequences and comparing against all 81 label actions. Counts
of cosets with a unique shortest spelling through seven are
1, 8, 48, 288, 1104, 4104, 12384, 25776.

| Prefix limit K | Necessary maximum m | Both-side ceiling with m−1 |
|---|---:|---:|
| 6 | 2549 | 99.999781% |
| 7 | 198 | 99.979492% |
| 8 | 26 | 96.806993% |
| 9 | 5 | 86.271038% |
| 10 | 2 | 91.099101% |

Percentages rounded upward. At K=8 the exact upper count for 25 tails
is 30405269185871790228480. At 26 the envelope is 31529505852997804025856,
so coverage would require retaining over 99.6% of that optimistic volume.
No positive coverage is inferred. Independent starting frames and extra
symmetry images are subject to the same qualifications as above.

## Full distance audit superseding the truncated thresholds

Run python3 -B global_checker_tail_complete.py. The independent dense
traversal stores an actual representative of each visited coset. Its
key consists of the lexicographic rank of the sequence of triple names
(12! / 6^4 possibilities) and four cyclic orientation bits. Two orders
on three distinct labels agree up to cyclic relabelling precisely when
their second member follows their first in the same direction. Thus the
key forgets exactly T. Only half of the 16 orientations per sequence
have even parity. Every move is even and the traversal reaches all
2956800 even keys. The frozen TSV columns are distance, shortest path
count and number of keys. All multiplicity bins through seven match
the separate hash traversal. The new layer sizes from eight to twelve
are 1408578, 636210, 18948, 19, 1. In particular the last key is at
distance twelve in this fixed edge quotient, with no free frame change.

| K | Necessary maximum tails per key | Both-side ceiling at one fewer |
|---|---:|---:|
| 6 | 2595 | 99.979127% |
| 7 | 277 | 99.945784% |
| 8 | 33 | 99.254715% |
| 9 | 6 | 96.958160% |
| 10 | 2 | 86.218979% |

At K=8 and 26 tails the ceiling drops to 83.169619%. At K=10 with
one tail the deficit now requires at least 4638590507439157 additional
block-tail choices, even granting 933120 outputs per extra choice.
These are necessary conditions for the same shared normalized schedule.
K=11 remains inconclusive. Lean dense_limits checks both-side convolution
and comparisons at K=8,9,10 on frozen slot counts. The distance data,
slot generation, legal population and physical interpretation remain
computational or mathematical inputs. No global coverage is claimed.

## Constructive two-tail union

Run python3 -B global_checker_multi_arrival_control.py --paired. Select
the primary shortest tail by BFS in native generator order. When its
first two moves b admit an alternate pair a in the same left edge coset,
keep the same remaining moves z. A collision x a z = y b z requires
x a b⁻¹ = y. For the normalized 423 source blocks project to the twelve
edges and twelve B centres. The core fixes these sites pointwise, so
81 trits per block suffice to capture every projected possibility.
Retain an alternate source block only if all 81 projected images after
a b⁻¹ miss this entire projected bank. A forward control applies the
two pairs separately and checks every retain/drop decision. Rejected
blocks may still contain usable positions. There is no negative claim.

Each selected alternate is injective on its retained sources and cannot
meet another key by edge separation. The two 13-turn entries per source
use the original union masks at radius 10 minus the length of the tail.
The same 24 relative comparisons suffice for every common ending.

| Tail length | Paired keys | Additional distinct fixed-frame positions |
|---|---:|---:|
| 2 | 24 | 7,358,118,432 |
| 3 | 197 | 28,172,372,601 |
| 4 | 1,628 | 57,131,615,331 |
| 5 | 11,723 | 79,826,123,103 |

The chosen primary set of 555,354,056,250 and its disjoint addition of
172,488,229,467 give 727,842,285,717. This comparison fixes the primary
choice within this run. Other shortest representatives can change the
set. No historical or symmetry-quotient novelty is assumed. The data
use multiple goal frames and 13-turn arrivals, distinct from the K=10
capacity experiment. Lean paired and paired_total check the abstract
separation argument and arithmetic. The physical enumeration is native.

## All affordable layers and choice of shortest route

The same --paired command now also runs a dense traversal. At layer two,
set one bit for each of the 24 keys with two geodesic prefixes. For each
arc to the next distance layer, OR the parent's bits into the child.
Inductively a bit gives two equally short paths differing only on the
first two moves. Each step preserves their common key. Conversely every
such geodesic pair follows shortest arcs, so this finds all available
seeds of this form. To reconstruct, follow any decreasing neighbour
retaining the chosen bit and invert its move, back to the seed. A
different shortest child representative never changes its edge coset.

Select just one bit per key by maximum retained alternate volume at the
final depth, using the smaller prefix as primary. A key without a bit
uses one shortest path. This keeps primary volume constant but can
change its members. No gains from different choices at one key are
added together. The frozen histogram matches at every depth. A separate
Python set propagation checks both scores and both paired counts through
depth five. Lean extend_pair and ten_turn_total check the conditional
extension and arithmetic. The native DP and masks remain external.

Of 2,956,780 affordable keys, 2,471,158 get a certified second path.
485,622 lack this seed, and the 20 remaining edge keys cost over ten.
The same 423 blocks produce the following alternative fixed-frame counts
within 23 turns, with no historical or symmetry novelty claim.

| Policy | Distinct outputs |
|---|---:|
| One shortest tail | 1,016,118,772,497 |
| Pair the first shortest tail when possible | 1,374,922,122,168 |
| Choose a shortest tail with the best pair | 1,491,586,355,328 |

The last row includes 475,467,582,831 disjoint additions to its **own**
primary set. The difference between the last two counts is a size
comparison only. The sets are not known to be nested.

## Detours for previously single routes

The --paired run now also takes the unmatched keys at distances 1–8.
Replace the first A turn i with j i j⁻¹ for another signed A face j.
The edge action agrees because those A edge triples are disjoint.
Keep whole source blocks only when all their projected edge/B-centre
images avoid prior retained paths, then update the occupied set.
The six candidates per first move reuse their separation after any
common ending. Charge the alternate at length d+2. The old primary
and paired choices are unchanged. Of 485622 single keys, 478528 gain
a second path, leaving 7094. This adds 72376221725 fixed-frame positions
for 1563962577053 total. This native result is separate from the
following repeated-edge pilot and must not be added to it.

## Exact overlap on the same destination edges

Run python3 -B global_checker_multi_arrival_control.py --repeat.
Use the first physical entry from each of the 423 archived blocks,
cost 13, then a radius-eight B ball and either native tail 01 or 10.
These two tails have identical edge permutations. All 81 resulting
edge rows are free and mutually inequivalent by checking 81×576 images.
Thus fixed-frame counts here also count distinct paired-symmetry classes
within the sample. No claim of novelty vs other inventories or of
representativeness for the twelve A40 lists.

Each destination edge forces one trit per source. Index B-centre
colours after the tail and inspect only matching pairs. Undo each
source corner to give normalized x,y. For tails p,q put R=p q⁻¹,
and take the unique core h with R's corner action. Then x c p = y d q
forces d=c h. On A centres the remaining equality is exactly
x (c R h⁻¹ c⁻¹) = y. Group all 11520 c by this induced permutation,
giving 160 reusable bit masks. Intersect matching masks with both
radius-eight slices transported back into c coordinates. Within each
tail the blocks are disjoint, so pair intersections add exactly.

75 projected ties, one survives A-centre comparison with 144 corners,
88 survive both budgets. Direct 60-site set comparisons agree on the
positive pair and the four ties of the busiest edge. Per tail 323322165,
second marginal 323322077, union 646644242, including 670155 recovered
over dropping every tied second slice. Conditional on product legality,
81×369600²×11520 minus union leaves 127468073132555758 classes uncovered
by these two sources. Set FTO_REPEAT_STATE to a legal native 60-byte
hex target on one of the 81 exact physical rows for reverse lookup.
Empty membership only indicates a gap in this bank. All 88 two-tail
positives, 26 single-entry checks and one modified-centre gap passed.

One local CPU run took 4.82 seconds including source reading, subgroup
setup, validation and controls, 1.07 seconds after source selection,
0.071 seconds to build the conjugate masks. Original source generation
excluded. Native computational evidence only. No GPU extrapolation.

## 934 competing tails on one destination edge

Run python3 -B global_checker_multi_arrival_control.py --many. The target
is intentionally the ordinary physical edge 1c18231f1e1d1b2021221a19
with the positive overlap in the two-tail audit. This is a development
control. Take all A-side tails of length 2 through 6 without consecutive
turns of the same face that have the same edge permutation as 01.
There are 934 spellings. A unique trit per source lands on this edge,
independently of the spelling. The input is the same first arrival
from each of 423 archived blocks. At length d charge radius 10−d.

The native merge groups by all twelve B-centre colours, encoded in base
eight. Within a single-tail bucket, disjointness of source blocks means
slice sizes add. Otherwise sort by the 24 visible corner slots and 12
A-centres. Equal runs are exact full-state ties since the physical edge
is fixed. Credit the smallest source index for forward order and the
largest for reverse. These orders agree on the union. A deliberate
repeat of 01 at the end earns zero. The repeat is removed from the
following counts, including the multiplicity statistics.

| Tail length | Tails | Raw offers | First appearances |
|---|---:|---:|---:|
| 2 | 2 | 8,005,874 | 8,005,786 |
| 3 | 2 | 2,972,312 | 2,972,312 |
| 4 | 26 | 8,641,386 | 8,641,197 |
| 5 | 110 | 6,897,440 | 6,646,226 |
| 6 | 794 | 8,624,428 | 6,820,781 |

35,141,440 offers yield 33,086,302 distinct classes. 239,100 occur
at least three times. Pair subtraction would remove 2,337,760 instead
of the correct 2,055,138, undercounting by 282,622. The selected edge
has no symmetry stabilizer. Under product legality this leaves
1,573,679,890,113,698 classes missing on that edge. The first two rows
of the input reproduce the prior intersection of 88. The two-tail audit
includes this edge, so do not add the two results. No comparison to
other historical sources is implied.

FTO_REPEAT_STATE accepts a legal 60-byte hex position on that edge.
Reverse membership undoes each tail, strips the visible corner action,
and looks up the normalized source and exact budget mask. Nine planted
owners including four length-six examples are replayed. One local CPU
run took 7.55 seconds including compilation and all checks, excluding
original receipt generation. The native index and merge took 0.196
and 2.282 seconds including the repeated control. 31,148,262 offers
were physically expanded. This accounting still expands tied buckets,
so retention alone cannot imply an affordable global proof.

## Sharing the centre and corner comparison

The --many audit also runs a second merge on the same bytes. Set
FTO_FAST_FIRST=1 to reverse the run order. Both require identical
per-tail raw, forward and reverse counts, frozen owner SHA256
88248eee707d47d8e9fb10c9a9fe11b807b9d2c3080a7caeff33f6a9dc721ad3,
the natural multiplicity totals and the duplicate control.

In this panel every tail has the same A-centre site action (checked).
Extract the least A-colouring under the core and all core elements
taking each source to it. Use this colouring and the output B-colouring
as the bucket key. There are 60 A orbits in 423 sources, with transporter
counts 1:228, 2:138, 4:32, 6:12, 8:9 and 18:4.

Suppose sources i,j using core actions c,d and tails p,q coincide.
Since the A actions of the tails cancel, their pre-tail A colours agree.
Fix one transporter t of j to the minimum. Then s=c d⁻¹ t is one of
the stored transporters of i. Put g=t⁻¹ d. Thus c=s g and d=t g.
Write X,Y for the labelled corner permutations of i s and j t. All
these corner actions belong to the same group, which acts freely on
visible corner configurations. Equality implies X g p = Y g q on corners,
so Y⁻¹ X = g (q p⁻¹) g⁻¹. The two sides must have identical cycle type.
Compare all s, never just a preferred transporter. Different cycle
types exclude a collision for every corner and every budget at once.
A matching type alone cannot establish an intersection.

Within a bucket, identical source and tail corner action imply identical
output maps on the fixed trit slice, since both palettes are accounted
for. Their allowed core sets are nested by radius. If every other pair
is excluded, count these groups by successive differences in ball sizes,
including exact first, last and multiplicity counts. Otherwise fall back
to the full sort. This excludes no positions on an approximate match.

| Native stage, seconds | Reference first | Optimized first |
|---|---:|---:|
| Reference index + merge | 2.266 | 2.470 |
| Orbit and cycle index + merge | 0.354 | 0.358 |

The optimized run sums 18,775,582 single-tail offers directly and
18,781,154 by nested groups. It expands 1,587,641 vs 31,148,262,
including the deliberate repeat in both counts. Native timers include
input reading and orbit setup. Whole comparison scripts took 7.79 and
8.90 seconds including both paths, compilation and shared setup. These
are two local CPU observations on one selected edge, no GPU forecast.

## Exact residual intersections without full output sorting

The --many audit now compares the previous orbit/cycle shortcut plus
full sort against a corner-only residual join. Both have to reproduce
the pinned 935-row digest. Set FTO_CHECK_COLLISIONS=1 to additionally
compare all 60 physical slots on every accepted residual match.

For the conventions above write R=q p⁻¹ and D=Y⁻¹ X. The 11520
corner elements form 23 conjugacy classes in the native traversal.
For each representative r store every centralizer element z and one
transporter t_V satisfying V=t_V r t_V⁻¹ per class member V. If R,D
lie in different classes no match is possible. Otherwise all solutions
of D=g R g⁻¹ are g=t_D z t_R⁻¹. Substituting into c=s g, d=t g gives
both local indices. Test both distance budgets. The choice of s is
unique for an actual match since t is fixed and s=c d⁻¹ t.

When the smaller budget list costs fewer probes than the centralizer
times the source alignment count, scan it instead. Source corner
actions S_i and S_j force d=S_j⁻¹ S_i c R⁻¹. In reverse use R.
Test the forced budget and A-centre equality. Identical source and
corner action require just the smaller nested list. For each matched
local coordinate record whether any earlier/later offer was present,
and count later natural offers at its earliest occurrence for triples.
This handles overlapping pairs without subtracting the same point twice.
An initial inversion error in the smaller-list path preserved aggregate
totals but failed the frozen per-owner digest. The corrected direction
passed the digest and the additional full physical checks.

On the fixed real edge, pure transporter enumeration used 38,506,796
probes. Adaptive matching used 517,835, accepting 290,500 pairs including
control contributions from the residual buckets. No residual sort was
needed. In one optimized-first trial, native index plus merge took
0.265 + 0.047 seconds vs 0.259 + 0.151 seconds for the orbit/cycle
reference. A second run with every accepted residual pair physically
checked took 0.299 + 0.062 vs 0.275 + 0.153 seconds. Full scripts
including both modes took 6.85 and 7.08 seconds. The result remains
33,086,302 distinct classes on one selected edge, with no new coverage
credit. This is native evidence, with no GPU or global timing inference.

## Three other physical destinations

Set FTO_EDGE_PANEL=1 FTO_CHECK_COLLISIONS=1 with --many to use the first,
lower median and last lexicographic destinations among the remaining
80 edges. All four edge orbits including the original have 576 images
each and are mutually disjoint. The new panel compares the direct
full-state mixed sort with the exact conjugator join, checking every
accepted residual pair on all 60 sites. Forward and reverse ownership
arrays matched byte for byte, including the repeat control. Output
digests are pinned in global_checker_repeat_many.py.

| Edge | Union | Duplicates | Reference seconds | Join seconds |
|---|---:|---:|---:|---:|
| 1820191d1f1e1b1c2122231a | 32994470 | 2095524 | 2.611 | 0.317 |
| 1c181a1e1d1f1b2021221923 | 32998417 | 1992335 | 2.503 | 0.307 |
| 201c231f1e1d22181b211a19 | 33013620 | 2071020 | 2.600 | 0.319 |

Times include native indexing. The 16.49 second local run includes
compilation and both implementations. The three edges give 99006507
classes and leave 4721039670593493 gaps under product legality. The
four-edge scoped union is 132092809. Same source blocks, no inference
about unrelated lists, independent random samples or historical novelty.

## Unlimited-run obstruction on the original edge

Run --ceiling. Fix all 423 physical entries and the original ordinary
destination edge. Grant any B-only continuation followed by any A-only
continuation, without length limit. A side swap of the labelled moves
transports the full B group to A. The 81 by 81 edge-trit products are
all distinct. Each source therefore has exactly one trit pair for this
destination. Apply the B trit first. The A trit is identical for all
423 sources and commutes with its own core. Strip it from the right
as a common final bijection. It generally moves A centres and must
not be moved across the B core. There remain two independent 11520
element cores. This already gives an upper bound of 11520² per entry.

To count the exact unlimited union, quotient out the final A core.
Its action on visible corners is free. For each source, minimize B
colours under A and keep *all* minimizing transporters. They are
unchanged across the B core because B core fixes B colours. For each B
core element keep A colours and minimize corners over these transporters.
This is the lexicographic orbit minimum in order B colours, A colours,
corners, since A core fixes A colours. Equal keys represent identical
A orbits and unequal keys disjoint ones. Explicit 11520-element orbit
expansion passed an equal pair and a disjoint control.

The 4872960 inputs reduce to 4809076 keys with 61 B palette minima.
Multiplicities 1,2,3,4,6,8 occur 4752200,53540,96,3120,24,96 times.
Exact unlimited volume is 55400555520 or 0.003520447% of this edge.
Native counting including the budget audit took 0.77 s. At least 11857583
additional physical entries would be needed even granting each its
full 11520² capacity without overlaps. This is a fixed-frame obstruction
only. Other paired-symmetry lifts onto this edge, additional alternating
runs and new sources are outside the count. No claim of 23-turn reach
for the unlimited union and no unrestricted exclusion.

## Arbitrary entry placement and exact tiling

Run python3 -B global_checker_orbit_tiling.py and the --ceiling command.
This is an abstract placement problem on one fixed physical edge. Input
positions may be chosen freely and B then A runs are initially unlimited.
Every input has at most one compatible pair of trits. Require a common
final A trit across inputs so that the same palette partition applies.
Apply B trits before the cores, strip the common final A trit, and
choose palette representatives A0,B0.
Write G for the common labelled corner group (N=11520), H for the
stabilizer of A0 under the B core, K for the stabilizer of B0 under the
A core. The legal-product premise allows arbitrary colours and corners.

For one input, evaluate all pairs of core actions (c,d). Another pair
with the same output must have c'=h c and d'=k d. Corner equality forces
h=c k⁻¹ c⁻¹. Hence the multiplicity at (c,d) is |H ∩ c K c⁻¹|, using
the stabilizers at that input. Sum its reciprocal over c and multiply
by N to get the exact one-input volume. Changing input orientations
conjugates H,K independently, which permutes this sum. The script
cross-checks the reciprocal sum by counting distinct (H c,c K) pairs.
Divide each palette-pair population N³/(|H||K|) by its own capacity,
round up before summing. The minimum is **at least 12,004,268** inputs
versus the coarse 11,858,000. This does not assert attainability.
If final A trits vary across entries, only the coarse bound follows
here. The per-input budget convolution below still applies.

For a sufficient bank choose starts (A0,B0 t⁻¹,x) for x in X and t in T.
At target colours (A0 u,B0 v), the possible corners are X H u T K v.
It suffices that X H u T K = G for all u. One may take XH=G and T={1}
or X={1} and TK=G. Two other choices use the normal kernel V of order
32 fixing the six corner locations, with projection π onto G/V.

* Choose X so π(XH) fills G/V, and T in V so TK contains V. Then XH u V
  fills G by normality. The input cost is N/(|πH| |K ∩ V|).
* Choose X in V so XH contains V and T so π(TK) fills G/V. The cost is
  N/(|πK| |H ∩ V|).

Take the cheapest option separately per orbit pair. There are 66
orbits on each palette and seven stabilizer types up to conjugacy.
The script checks the transversal sets and a concrete complete corner
fibre per type pair. Summed cost 13,835,520 inputs suffices. For
1,347,658,186,752,000 positions (85.64% of this edge), the choices use
10,154,880 inputs and exactly attain the volume bound, so the products
are injective there. This describes an unlimited tiling, not available
short solutions. The calculation is native, with no Lean claim.

For a remaining move budget r, the --ceiling audit maximizes the
convolution of exact trit-slice distance counts over all 81² trit
pairs. This upper-bounds even an optimally placed single input.
At r=10 it is 103,960, so a fixed-edge bank charged 13 turns per entry
needs at least 15,137,359,785 physical inputs. At r=9 it is 33,507,
requiring 46,965,706,366 inputs. Independent symmetry lifts onto
the same destination must be counted as inputs. A single compressed
certificate may generate many inputs, and an input can serve other
edges. These are counts for the two-run schedule, neither computational
work floors nor unrestricted puzzle distance bounds.

## Costed saturation and correction

The earlier unlimited count 55,578,216,960 is withdrawn. Moving the A
trit through the B core changed the physical centre action. The old
placement also produced 545 too many positions in the six-turn control.
The corrected count above is 55,400,555,520. The tiling argument now
explicitly assumes a common final A trit for the refined lower bound.
The earlier direct 934-tail experiment used actual scrambles throughout.

Run python3 -B global_checker_multi_arrival_control.py --ceiling.
For each first arrival in the 423 blocks, the physical sequence is
B trit, B core, A core, A trit. The two simultaneous distances are
read using the exact forced trit of each side. A distances are B
distances transported by the checked side swap. The correct budget is
13 plus those two distances. A singleton canonical key in the unlimited
audit contributes the entire affordable A slice by histogram. For a
shared key, let v be its minimizing A transporter. A finish f gives
relative action v⁻¹ f from that common key. Group by the faithful
corner permutation of this relative action and take minimum total
cost per group. This accounts for arbitrary multiplicities. All
980,517 offers in shared keys were also sorted by full physical image
including the final trit, with equality checked in both directions.
The raw layer counts separately agree with distance convolution.

| B+A cost | Core products | First appearances |
|---|---:|---:|
| 3 | 100 | 100 |
| 4 | 740 | 740 |
| 5 | 4728 | 4728 |
| 6 | 34604 | 34604 |
| 7 | 223444 | 223444 |
| 8 | 1362920 | 1362915 |
| 9 | 7201726 | 7201637 |
| 10 | 31366262 | 31364796 |

The complete costed union for these entries and this physical edge is
40,192,964. Restricting the A distance to six recovers the pinned
33,086,302 exactly. Every such shortest A path is represented among
the 934 spellings, since adjacent same-face moves reduce, and replacing
a spelling by a shortest equal action preserves its output. Hence
7,106,662 additions are disjoint from that benchmark. The selected
edge has 1,573,679,883,007,036 positions outside this construction under
product legality. Other paths and historical inventories are untested.
Native counting 0.77 s, whole local audit 6.55 s excluding archived
source production. The exact cost concerns the specified two runs
from one entry per block, not optimal physical solution lengths.

## Sharing one union across final trits and competing arrivals

Run python3 -B global_checker_multi_arrival_control.py --ceiling.
Fix the intermediate edge just before the A run, varying its final
trit over all 81 choices. This panel varies the **A** trit. The older
two-tail panel varied the **B** trit instead. Do not sum the panels.
The 81 destination edges have disjoint 576-element symmetry orbits.
Consequently distinct physical outputs here represent distinct full
symmetry classes within this union. Prior inventories are untested.

For a second cost-13 entry x h in the same B block as x, the price of
x b is min(D(b), D(h⁻¹ b)). Both distances use simultaneous core and
trit moves. The code checks four physical products per source and
reuses the relative core action across arrivals with identical h.
A source's priced B endpoints are shared across all final A trits.

Count the raw convolution for each final trit. Only shared canonical
A-orbit keys can cause duplicate outputs. A row at B cost d and
normalizer v contributes relative coordinates v⁻¹ f at every final
trit t with D_A(f,t) ≤ 10−d. Left multiplying all these coordinates
by the same anchor preserves every equality and leaves t unchanged.
Use the sorted multiset of (d, anchor v⁻¹) as the cache key. For each
relative coordinate accumulate an 81-bit mask, charging the bits already
seen as duplicates before OR. An output with k producers thus incurs
exactly k−1 deductions. Multiply each deduction vector by its pattern
frequency. No A trit is moved past the B core.

| Inputs | Raw after B merging | Duplicates | Union |
|---|---:|---:|---:|
| First entries | 2,995,857,877 | 96,466 | 2,995,761,411 |
| Both entries | 4,569,232,648 | 217,381 | 4,569,015,267 |

The second bank adds 1,573,253,856 classes. The original edge has
59,515,277 including its first 40,192,964. The native full-slot
comparison on that edge and independent raw convolution per trit
pass. All 81 combined raw and duplicate rows matched byte for byte
with anchor shifting disabled. The combined 56,876 shared keys reduced
to 1,233 patterns, 5,358,737 mask visits vs 56,339,942 without grouping.
In one local run native counting took 1.23 s for the combined bank vs
2.39 s using 5,155 unshifted patterns. The whole audit took 13.34 s
including compilation, both controls, shared setup and validation.
No original archive production included. Under product legality
127,468,069,210,184,733 classes in the 81 rows remain outside this
schedule. This is a native result, with no GPU extrapolation.

### Exact competing tails on the free edge grid

Run `python3 -B global_checker_multi_arrival_control.py --grid` with assertions
enabled. On the same 423 blocks consider all 81 intermediate B trits and
81 final A trits. Prioritize the previous 81-edge reference row, then
keep the first destination per free edge orbit. The 576 physical actions
leave 6,347 free representatives after skipping 203 repeats and 11
nonfree destinations. This counts the retained schedules only. A skipped
repeat could contribute other positions after symmetry transport.

At one intermediate edge a source has a forced B trit. Price its core
by the minimum of both routes as above. For two resulting states x,y
before B cores, seek x c h = y e with c,e B cores and h an A core.
A final trit cancels on the right. Group by the two separate palette
orbits. Fix transports s_y,t_y to their bases and vary all s_x,t_x,
including ties. The palette equations give c=s_x g, e=s_y g,
h=t_x t_y⁻¹. On labelled corners the remaining equation is
(X s_x)⁻¹(Y s_y)=g h g⁻¹, with X,Y the unique actions giving the
visible corners. Enumerate the whole centralizer for each matching
conjugacy class. This includes collisions within one source.
The 4,156,410 pairs include 75,596 in the reference row. The native
check compares all 60 sites for that row and every 997th pair elsewhere.

Order arrivals by B price then ID. A collision needs d(h) at most the
sum of their remaining budgets by the triangle inequality. For each
later arrival collect every earlier competitor surviving that test.
For example if y e is later, its A tail p needs h p at x c.
Keep precisely the bits of p's affordable final trits absent at every
earlier competitor. This assigns each endpoint once even in triple
intersections. Equal lists of relative actions and prices share one
calculation, weighted separately for each retained final trit.
The A core indexed by corner action is remapped to its conjugated
distance index before each lookup.

| Bank | After B merge | Distinct on retained edges |
|---|---:|---:|
| First only | 232,261,586,220 | 232,255,396,485 |
| Both | 355,864,733,273 | 355,852,328,795 |

Second arrivals add 123,596,932,310 within this schedule. Both tie
orders agree and both reference counts reproduce the earlier exact
81-edge audit. For both banks combined 3,727 patterns required
4,064,729 core visits, restoring 170,210,127 positions over discarding
all later arrivals with possible conflicts. Native combined counting
took 1.15 s locally, 9.97 s wall for all three runs including build
and common validation, excluding original receipt generation.
Under product legality the remaining gap on retained edge orbits is
6,347 × 369,600² × 11,520 − 355,852,328,795 =
9,988,146,116,698,071,205 classes. These are gaps in the schedule.
Historical overlap beyond the contained reference panel is unknown.
This is native counting without a concrete Lean census or a GPU forecast.

### Repeated destination bounds

The same grid command now counts every raw destination separately.
Both tie orders agree in all 6,561 cells. Group by minimum edge image
under all 576 actions. A fixed raw edge with stabilizer order h contains
at most h representatives of each full orbit, since a map between two
of its positions must fix that edge. Hence for destination counts n_i
in one edge orbit, the union is between ceil(max n_i / h) and sum n_i.
The lower bound does not assume disjointness within the edge orbit.

| h | Destinations per orbit | Edge orbits |
|---|---:|---:|
| 1 | 1 | 6,147 |
| 1 | 2 | 197 |
| 1 | 3 | 3 |
| 2 | 1 | 9 |
| 2 | 2 | 1 |

Among free edges, selecting the largest schedule instead of first
improves 100 edge orbits by 426,574,128 in aggregate, giving exactly
356,278,902,923 in that selection. The ten exceptional edge orbits add
at least 286,587,076. The first-only full grid has between 232,813,538,831
and 240,130,951,127 classes. Both arrivals together have between
356,565,489,999 and 367,862,243,421. Thus even allowing every unresolved
overlap, second arrivals add at least 116,434,538,872 classes relative
to first-only. The conservative increase over the prior retained union
is 713,161,204. These comparisons concern the frozen 423 blocks alone.

Run `python3 -B global_checker_grid_overlap.py` for a separate transport
check. Of the 206 unordered free destination pairs, 80 preserve palette
sides and 126 exchange them. The check composes the two symmetry maps
with final trits, verifies the intermediate edge and compares both
compositions on all 60 labelled sites. Exact cross-route intersections
remain open. The grid run took 9.65 s including compilation, three native
passes and setup, plus 1 s separately for the transport check.

### Exact intersection pilot for repeated free destinations

Use `FTO_GRID_JOIN=forward python3 -B global_checker_multi_arrival_control.py --grid`
or replace forward by reverse to invert both transports. The audit mode
only recomputes the row totals and accounting with frozen intersections.
The sample takes the first preserving and first exchanging pair in
reference-first edge order, without yield selection.

For each raw row remove its final A trit and align to the second row's
intermediate edge via the relative physical maps above. Each source
has a forced B trit. One palette then depends only on B core and the
other only on A core. For each palette index all priced core actions
that can afford the cheapest complementary action on that same source.
Join equal visible palettes across rows, accounting for side exchange.
Bucket the first matches by the ordered pair of source indices. Combine
only with second matches on the same source pair and enforce both
ten-turn budgets. Compare all sixty slots and deduplicate the resulting
states. A free destination edge gives unique representatives. Every
intersection has two affordable decompositions, so both constituent
palette matches survive the relaxed price test and meet in that bucket.

| Grid coordinates | Center-compatible pairs | Full intersection | Union |
|---|---:|---:|---:|
| (9,0) and (57,35) | 30,692 | 0 | 116,979,494 |
| (7,0) and (38,80) | 18,086 | 22 | 102,485,061 |

Both directions agree. Forward joins took 8.24 and 2.73 seconds,
reverse 5.29 and 1.85 seconds excluding setup. The second pair belongs
to a triple. The first accounting assertion expected only two rows
and stopped after both reverse joins. Corrected accounting takes the
maximum of pair union and best single across the entire group, including
(57,74). The two disjoint groups add 56,830,719 and 43,422,173 over
previous maxima. The full grid union is now bounded between
356,665,742,891 and 367,862,243,399. No interpolation to other pairs.
The first palette can produce 65,382,469 matches on this sample.
Scaling requires a more compact or streamed join. Native evidence only.

### Budgeted intersection ownership and exceptional edges

Each budget-compatible pair costs at most twenty across both routes.
Store its first palette match if that costs at most ten, else its
second palette match must cost at most nine. In the second pass require
the first cost above ten. These cases partition feasible pairs. Radix
sort by twelve two-bit labels within each palette, checking membership
before encoding. The stored matches use six bytes each inside source
pair buckets. Other memory includes two core lists and sorting scratch.

The two forward pilot joins reproduced 30,692 and 18,086 center matches
and 0 and 22 distinct intersections. Local join times 0.681 and 0.427 s
versus 8.24 and 2.73 s originally, excluding setup. Match vector capacity
390,156 and 537,012 bytes, native process peak RSS 377,307,136 bytes.
Single trials on Mac, no general solver prediction.

Set FTO_GRID_JOIN to the indicated mode with the same --grid command.

* triples exports all nine pair intersections and compares full states
  in each third row's coordinates. Pair counts (22,1,1), (20,0,1),
  (19,1,2), no triple overlaps. Exact unions 161,547,947, 154,020,681,
  164,673,247. Three groups plus prior disjoint pair give bounds
  356,926,679,774 to 367,862,243,354.
* exceptional computes eleven self intersections under the nonidentity
  stabilizer and both maps across the one exceptional pair. Self
  intersections are closed under the involution. Discount half the
  nonfixed intersection and keep all fixed points. Deduplicate the
  cross hits under the destination involution. Raw 621,693,596 minus
  127 internal and 20 common gives 621,693,449 distinct, 7.39 s in
  thirteen joins. Bounds become 357,261,786,147 to 367,862,243,207.
* pairs:0:2:out.json runs the first two of 196 remaining ordinary pairs
  and writes an exclusive slice. Indices are half open. The frozen
  global_checker_grid_pairs02.json has 1 and 3 overlaps. Use
  merge:global_checker_grid_pairs02.json:out.json to reconcile slices.
  Repeating the same slice twice gave 2 counted, 194 outstanding and
  bounds 357,377,084,500 to 367,862,243,203. Digest binds binary input
  and row order, with trusted native output and prior constants assumed.
  Full remaining scan deferred to coordinated CPU time.

Bounds describe only this schedule. No unrestricted negative inference
or globally incremental credit follows from a schedule gap.

### Sharing intersections across 80 competing tails

Group free destination pairs by both intermediate trits and the complete
relative site and color maps after removing the two final trits. Of 206
pairs, 80 share the same tuple (intermediate rows 7 and 38), with the
other 126 singletons. For each A core on each side take the minimum cost
across that side's final trits. This relaxes each column, so the two-pass
ownership test retains every true match even when different columns
realize the two minima. After full physical equality, use each original
pair of trits and both exact costs before inserting into that column's
set. Deduplicating before repricing could lose a cheaper decomposition.

The shared join visited 36,567,385 budget-relaxed combinations, found
11,135 equal pairs representing 11,130 distinct pre-final states and
reproduced 22,20,19 for the prior three triple controls. On the 77
previously unresolved pairs there were 1,658 duplicate classes.
Forward 9.50 s, reverse with six sticker precheck 5.59 s (separate
native timings excluding setup, no isolated speed claim). Both outputs
were byte identical. The new precheck also reproduced the two swapping
controls byte for byte. Peak native process RSS on reverse 522,436,608 B.

Use FTO_GRID_JOIN=shared:out.json and shared:rev.json:reverse with the
same --grid command. The shared slice occupies indices 19 through 95.
Together with global_checker_grid_pairs02.json the bounds become
361,470,734,506 through 367,862,241,545. Remaining half-open slices
[2,19) and [96,196) contain 117 pairs. No extrapolation.

### Swapped palette capacity test

For each matching palette half, fixing one core from both sources leaves
one core free on each side. The map from a free core to the resulting
corner configuration is injective, since it is a free corner action
surrounded by fixed bijections. Thus at most the smaller of the two
remaining affordable core lists can occur in the intersection. Counting
all half matches on one palette gave caps 113,507,438 and 74,638,530
on ordinary pairs 0 and 1, exceeding the smaller schedule in each case.
That first bound is retired.

Instead charge each complete match only to the first palette if the two
prices there sum to at most 10, otherwise to the second (sum at most 9).
For each potential owner match sum the smaller remaining list length.
The owner condition on palette two may admit extra candidates. This
still bounds the number of full matching decompositions before dedup.
The native join checks the inequality and reports both owner caps.

On pairs 2,3,4 the combined caps are 5,680,603, 5,548,773, 5,933,091,
versus 3,4,1 exact. This prunes the possibility of extensive overlap
but cannot replace exact counts. The same values bound work in a
different join that iterates the smaller core list and recovers the
opposite core by forced corner permutation. Actual full joins took
0.584, 0.541, 0.421 s excluding setup.

FTO_GRID_JOIN=pairs:2:5:out.json reproduces global_checker_grid_pairs25.json.
Together with pairs02 and shared the lower bound is 361,633,877,892
and the upper bound is 367,862,241,537. Remaining slices [5,19),
[96,196) have 114 unresolved ordinary pairs.

### Forcing the other core from five corner sites

Set FTO_GRID_FORCE=1 for individual joins. After one price-owned
palette match, write the two aligned corner actions as L0 U0 R0 and
L1 U1 R1. The U factors are the two missing cores. For the left source
use the unique visible corner representative of its transformed base
followed by the inverse site map. Place the site map on the right of
the two cores. This conjugates the two cores into the common frame.
Absorb a known B core into L or a known A core into R, in physical order.
The aligned corner actions agree exactly when their visible states
agree, using the free corner action and symmetry normalization.
Enumerate the smaller affordable U list. Its mate must be
inverse(L_other) L_this U_this R_this inverse(R_other).

Sites 23,19,15,11,7 each have twelve possible images. The alphabet
depends on the site. The build checks all 11,520 five-site tuples are
unique. Use these five entries to look up the forced mate, recheck its
price and ownership, and compare all 60 physical slots on survivors.
The number of probes equals the earlier owner cap by assertion.
Shared-column mode continues to use the two-palette join.

Both pilot counts (0,22) and frozen pairs 2 through 4 (3,4,1)
reproduced. On 14 further comparisons, forced and two-palette runs
gave byte-identical JSON, 286 common classes across those comparisons,
5.928 vs 8.566 s native join totals, single local trials excluding setup.
This removes the stored match lists but still requires sorting palette
records. No full-solver speed estimate follows.

Use FTO_GRID_JOIN=pairs:5:19:out.json with the grid command to reproduce
global_checker_grid_pairs519.json. Together with pairs02, pairs25 and
shared the slices cover exactly [0,96) of the 196 ordinary pairs.
Current bounds 362,413,557,392 through 367,862,241,251. Remaining
[96,196) requires coordinated compute. Native result only.

### Compact price-owned palette index

FTO_GRID_COMPACT=1 selects the forced-core join with a direct balanced
palette index for individual comparisons. A palette is a length-12
string over four labels with three copies each. Rank the first six by
the number of valid completions of all earlier prefixes. The remaining
six have a forced histogram, so their local index within that histogram
gives the offset. Two arrays of 4,096 entries suffice for lookup. Native
startup checks every one of the 369,600 ranks in lexicographic order.

For the two ownership passes let K be 10 or 9. Store only records of
cost at most floor(K/2) on each side. Insert cheap left, then probe and
insert cheap right, then stream expensive left and expensive right
against the opposite cheap index. Two expensive records exceed K.
Each eligible pair is emitted once. Filtering by the exact combined
cost and recovering the missing core are unchanged.

On frozen pairs [5,19) the compact output matched both prior methods
byte for byte. Single Mac CPU process observations for the 14 joins
excluding compilation, input preparation and the separate grid count:

| Method | Native join seconds | Native process peak RSS bytes |
|---|---:|---:|
| Two-palette radix | 8.566 | 386236416 |
| Forced core radix | 5.928 | 506970112 |
| Forced core compact | 4.782 | 96780288 |

FTO_GRID_JOIN=pairs:96:106:out.json with FTO_GRID_COMPACT=1 reproduces
global_checker_grid_pairs96106.json. Ten fresh pairs had 24 overlaps,
2.872 seconds of native joins and 96,354,304 bytes peak process RSS.
Five frozen slices with identical input digest cover [0,106). Their
bounds are 362,956,928,474 to 367,862,241,227. Remaining [106,196)
is 90 ordinary pairs. Native counts only, prior comparison limits apply.

### Closed grid census

All 6,561 destinations now reconcile. Reproduce the last 90 comparisons
with FTO_GRID_COMPACT=1 FTO_GRID_JOIN=pairs:106:196:out.json. These had
938 overlaps, 31.1543 s total native join time excluding setup, and
99,139,584 bytes peak native process RSS. Single CPU process, normal
priority (local system declined nice), no GPU.

From lower/h200 run

```sh
FTO_GRID_JOIN=merge:global_checker_grid_pairs02.json:global_checker_grid_pairs25.json:global_checker_grid_pairs519.json:global_checker_grid_shared.json:global_checker_grid_pairs96106.json:global_checker_grid_pairs106196.json python3 -B global_checker_multi_arrival_control.py --grid
```

The verifier reconstructs each pair's coordinates and checks its two
counts against a fresh full matrix. Direct inclusion-exclusion gives
367,862,243,421 raw minus 2,918 ordinary pair duplicates, 67 triple-group
duplicates and 147 exceptional duplicates = 367,862,240,289 full symmetry
classes. The earlier maximum-route lower sum plus all improvements gives
the identical integer. The frozen triple, exceptional and initial pair
discounts are inputs, reproducible via the modes documented above.

Under the legal-product model each of 6,347 free edge orbits contributes
369,600² × 11,520 available classes. For each of ten edge orbits with
order-two stabilizer, average this with the fixed count of the nonidentity
element. The center cycle DP times the direct fixed-corner census gives
70,963,200 fixed states in seven cases and 23,654,400 in three.
Total region 9,996,014,872,450,252,800. Exactly 9,996,014,504,588,012,511
are outside this route inventory. This measures 0.00000368009% coverage
of the region and does not establish any negative distance result.
All counts are native, with no claim of global novelty or Lean linkage.

### Weighted two-exit obstruction on thirteen destinations

Run python3 -B global_checker_exit_floor.py PATH/TO/jan1-exits with
the Jan 1 exit archive (back.csv regenerated with 13 targets as in
RUN.md). Frozen output global_checker_exit_floor.json. Input hashes
are checked. This uses that archive's one-exit upper capacities,
canonical reverse incidence enumeration and source prices as premises.
It independently reproduces the earlier three-edge floors before
testing all thirteen. It does not certify those premises in Lean.

Grant the entire one-exit capacity. For target d the remaining demand
is at least deficit[d] fixed-edge positions. Source i can supply at
most cost[i] × 11,520 × incidences[i,d] of them where cost means input
count. This gives every trit all corners and ignores all overlap.
Multiply each demand inequality by a nonnegative integer weight and
sum. For k lists the largest possible weighted capacity is bounded by
the sum of the k largest weighted capacities. For token cost, sort by
weighted capacity per token, fill each list up to its input count, and
round the fractional last token up. Both bounds hold simultaneously,
even when proved by different weights. Weights were suggested by
raising the relative importance of undersupplied targets in trial
rankings. The exact checker uses the complete incidence inventory
and needs neither optimizer correctness nor optimality.

Across 849,060 incidences the two frozen weighting vectors prove at
least 177 eligible lists AND at least 3,177,846,615 tokens, compared
with 70 and 1,477,098,112 using only the first three targets.
Removing the 32M size and order-two eligibility limits still requires
160 lists and 3,135,578,147 tokens. These floors apply only to the
specified canonical two-exit producer repairing one-exit deficits.
They do not rule out the mixed schedule with unlimited sources, give
a runtime floor, or establish an unrestricted distance.

### Joint prices on the thirteen-edge test

Run python3 -B global_checker_exit_priced.py PATH/TO/jan1-exits.
This uses the same archive hashes as global_checker_exit_floor.py.
The native-model BFS over 933,120 joint B actions supplies the
affordable core count for each physical trit. Convert the producer's
little-endian base-three digits in faces 3,4,6,7 to actual edge
permutations and look up their BFS indices. All 81 are distinct.
The radius-seven total is 283,888 (3,020 to 3,588 per trit), and
the radius-eight total is 764,355 (8,851 to 9,564 per trit).
The two original frozen weight vectors are reused.

| B radius cap | Eligible list floor | Eligible token floor | All list floor | All token floor |
|---|---:|---:|---:|---:|
| 7 | 726 | 14,790,151,140 | 678 | 14,711,583,365 |
| 8 | 227 | 4,175,993,234 | 205 | 4,134,120,744 |

The cap applies separately to each input token and each incident
route, with one B starting point per token-route. For two exit moves
a 14-turn entry leaves seven and a 13-turn entry leaves eight.
Shorter or separately improved entries can exceed the fixed caps.
These are necessary counts for the canonical producer only.

For a variable-radius inventory of at most L eligible lists, first
credit the largest L whole-list capacities at the fixed radius.
Subtract this from the weighted demand. For every token let the
possible upgrade be the sum of weighted differences between 11,520
and the fixed trit count across its incidences. Fill the residual
with the largest upgrades, allowing even tokens from other lists
and fractional use of the last input. Round up to whole inputs.
This relaxes selection and thus gives a necessary upgrade count.
At L=200 at least 1,164,412,167 tokens must contribute beyond radius
eight, and at least 2,903,074,078 beyond seven. These counts can
overlap and must not be added. An upgraded token may reuse its
improvement on all incident routes. New lanes or different trits
outside the incidence table require a separate bound. Full results
are in global_checker_exit_priced.json. No inference of runtime,
sufficiency, or unrestricted distance.

### Variable budgets with a separately charged lane

Run python3 -B global_checker_exit_variable.py PATH/TO/jan1-exits with
the sibling jan1-cover folder. The checker pins the input files and
builds a temporary C++17 counter. Native results are conditional on the
archived model, route enumeration, prices and one-exit deficits.

Fix a physical source edge and count all normalized paths to it from
any solved orientation. Adjacent turns on an axis combine into one
single or one commuting pair. This cannot increase cost. A shortest
scramble may thus be taken in this form. For each axis let X,Y be
the two opposite signed face sums and D = 1 + t - 2t². Since
X² = X + 2I, the inverse of I + tX is ((1+t)I - tX)/D.
The axis series including empty is (I+tX)(I+tY). If F is the full
normal series and F_i restricts nonempty first blocks to axis i,
then F = (I+tX)(I+tY)(F-F_i). Summing the four inverse equations
gives 3F+I. Apply to the solved-edge indicator. This counts paths
per fixed physical edge from the solved frames because all axis
blocks are inverse closed and frame transport preserves the language.
The scalar recurrence and an independent axis-restricted recurrence
with explicit axis transport agree on all 416,888 edge classes in
bins through 9, exactly 10, 11 and 12. Weighted path totals also agree.

Each token represents one physical source state. In a fixed source
list, repeated states have the same available routes when allowed to
use their cheapest pre-lane scramble. Give distinct sources the
cheapest possible prices from the path bins, filling up to the list
size. A source of length d has at most 20-d checkerboard turns left
after a lane and two exits. Count the full joint ball at its assigned
trit. For d ≤ 9 grant all 11,520 corners. Monotonicity makes this a
capacity upper bound even when a shorter path is absent from the list.
The mixed case removes all d ≥ 13. The longer-entry case prices all
remaining inputs at d=13. This assumes the lane is paid separately.
Free lane cancellation, extra source orientations, or independently
shortened post-lane paths outside this representation need a new bound.

| Latest entry including lane | Source filter | Lists | Individually selected tokens | Whole-list input tokens |
|---|---|---:|---:|---:|
| 13 | eligible | 6,414 | 7,880,521,036 | 131,053,282,015 |
| 13 | all | 6,065 | 7,780,602,858 | 128,148,462,711 |
| 14 | eligible | 644 | 7,625,637,833 | 13,033,693,923 |
| 14 | all | 597 | 7,519,234,266 | 12,932,085,218 |

Each column gives a necessary minimum from the two frozen weighted
directions. Individual pricing permits selecting just the short tokens
inside each original inventory. Whole-list pricing charges every token
in a selected list at the archived size. Divide total weighted list
capacity by size, round the rate upward in units of 2^-24, then allow
fractional purchases in decreasing rate order. Both relaxations favor
the producer. The large difference suggests generating short entries
directly if testing the mixed schedule. A redesigned inventory must
be priced separately. No claim about elapsed search time or feasibility
of unrestricted solutions follows.

### Producer-independent support in the mixed schedule

Run python3 -B global_checker_exit_universal.py PATH/TO/jan1-exits.
Use the same sibling jan1-cover files and frozen edges.csv. All
calculations below are native, conditional on the supplied edge model
and legal-product counts. No archived token limits are imposed.

Allow arbitrary entries through 14 with zero or one exit and through
13 with two exits. Grant the first schedule and all two-exit entries
through 12 for free. For a remaining necessary witness normalize the
prefix by opposite axes. If its length falls, it was already granted.
A terminal turn on the checkerboard side can be absorbed into the run,
even in a double axis block by commuting. Thus the last block must
be a lone opposite-side turn. Likewise reduce the exit to two turns
on different axes with the first opposite the checkerboard side.
Any shortening or absorption there is in the granted one-exit schedule.

At each of 13 fixed target edges undo both ordered exit moves and
each of the 81 settings of either side. Record the entry edge e.
Undo a final singleton on axis a to obtain edge p. The number of
normalized length-12 paths arriving at p that avoid a on their last
block is read from the transported axis recurrence. Multiply by the
joint radius-eight slice size. Accumulate by p-class and separately
by e-class. The complete 13th layer agrees on both sums. Removing it
from the archive's two-exit total gives the shorter-route capacity.
A second direct count using the terminal-side histograms at lengths
through 10, 11 and 12 reproduces that difference for all targets.

Even with the free credit, fixed edges 413724, 255571 and 273935 still
need at least 152,918,420,711,696, 153,769,630,176,908 and
145,085,063,418,063 positions respectively from the 13th layer.
Weighting all 13 residuals as before and taking the largest capacities
first forces at least 2,711 normalized penultimate edge classes and
502 entry edge classes. These are counts of support in the witnesses,
not lists that must be generated separately.

For each specific entry edge, any full-state symmetry orbit intersects
it in at most the order of its edge stabilizer. Sum that order times
the slice size over all weighted reverse routes to get a price per
entry orbit. Also cap the whole edge class by the weighted path sum
above. Round its permitted orbit count up to the next whole orbit at
full price. Selecting the most valuable orbits first then forces at
least 3,752,758,114 distinct entry position orbits. Grouping many
such orbits symbolically remains possible. This does not prohibit
the mixed schedule, establish actual coverage, or force a long
unrestricted scramble.

### All deficient edges and the necessity of turn 13

Run python3 -B global_checker_exit_universal.py PATH/TO/jan1-exits --all
and compare stdout with global_checker_exit_all.txt. This keeps the
same model and normalized schedule assumptions as the preceding test.
The program checks the frozen input hashes, every edge representative
and mass, and the two-exit through-13 total at every one-exit deficit.
It reproduces the earlier 13 raw residuals and all three support floors.

All 416,888 representative edges with either side can be addressed
through 11,267 rows of 81 trits. Starting from a row representative,
assign each resulting edge and transported side its first available
row and trit a. Walking backward from a uses the row's trit b with
relative index a inverse times b. The trit multiplication table is
computed on edge permutations. Repeated indices are retained with
multiplicity. Apply this map to the short and top counts, then undo
the two different-axis exits. Reverse the same additions with weighted
target demand to price entry support. Check the weighted capacities
sum to the forward supply at both entry and penultimate stages.

Of 54,583 deficient edges, 269 still have positive deficit after
all through-12 two-exit routes are granted. 220 of these are free.
The combined shortage is at least 231,127,325,745,936,384 positions
modulo rotations. Hence a universal schedule permitting through-14
entries for zero or one exit but only through-12 for two exits is
impossible under this count. This does not exclude unrestricted
23-turn solutions. The other edges may still have actual holes.

Sort the 269 by decreasing remaining shortage per fixed frame.
Weighting by rotation mass on the first 70 forces 2,930 normalized
penultimate edge classes. On the first 90 it forces 650 entry edge
classes and 4,319,081,857 entry position orbits under the full paired
symmetry. The inequalities all apply to a global mixed schedule.
These are maxima among tested cuts, without any optimality assertion.
The residual count uses the rotation quotient, unlike the entry orbit
floor. Native runtime about four seconds locally excluding compilation.
No Lean certification of the data or unrestricted distance is claimed.

### Distinct six-turn arrivals

Run `python3 -B global_checker_exit_unique.py /path/to/jan1-exits`.
The unfiltered pass checks all 416,888 rows of edges.csv for zero,
one and combined two-exit capacities at the mixed caps. The other
pass changes only the depth-six recurrence input. Results below give
deficient edge classes and missing positions modulo rotations.

| Allowed routes | Original | After merging |
|---|---:|---:|
| ≤14 prefix, zero or one exit | 54,583 / 55,035,019,688,791,723,344 | 71,212 / 74,676,248,704,790,027,136 |
| Also two exits with prefix ≤12 | 269 / 231,127,325,745,936,384 | 333 / 299,014,523,386,275,840 |
| Also two exits with prefix 13 | 0 / 0 | 0 / 0 |

At a complete axis-block boundary after six turns, fix the axis
of the next prefix block. Count each visible state only once among
predecessors avoiding that axis. Every remaining continuation acts
identically on equal states. If an arrival exists through five turns,
drop the six-turn copy entirely. To see why, choose a representation
minimizing prefix length. Replacing its first six moves by a shorter
arrival from any goal frame preserves the physical endpoint. Reduce
adjacent equal axes and strip any terminal checkerboard half into
the checkerboard run. Neither operation increases total cost or
prefix length. This contradicts minimality. Prefixes terminating by
six or crossing six inside a double remain overcounted.

The 12 goal colour maps commute with site moves. Exactly one sends
the first edge label to zero. Retain only normalized edges equal to
the actual catalogue representative, without dividing by stabilizers.
The raw counts match every representative and every forbidden axis.
The filtered sets transport under axis permutations since existence
of shorter paths and permission for a next axis are invariant. No
lexicographic choice of a path needs to respect those symmetries.
The upper counts still allow repeated endpoints across later routes.
Zero deficit at 13 only means this necessary test passes. These are
native conditional bounds for the restricted language. No global
distance or completed-family claim follows. About eight seconds
locally including compilation and both passes.

### Alternative last axes at the six-turn boundary

The third pass of the same command removes a depth-six state before
axis a if ANY six-turn arrival ends on a. To justify this, minimize
prefix length first. Replace the six-turn arrival by that alternative
and combine the adjacent axis blocks. A repeated face strictly shortens
the prefix, impossible at minimum length. The only other case combines
two opposite singletons into one double, moving the boundary from
six to five. This crossing case is counted separately by the depth-five
input to the depth-seven double transition. For a crossing double on
axis a, any five-turn alternative ending on a strictly shortens the
prefix (a double already uses both faces). Thus the depth-five input
can itself discard all such arrivals and merge identical states.
This argument never requires a bound on the number of blocks in the
alternative arrival. Both inputs are replaced together only after the
raw depth-six control has passed. Short terminal prefixes are unchanged.

| Allowed routes | Deficient edge classes | Missing rotation classes at least |
|---|---:|---:|
| Through 14 with zero or one exit | 78,782 | 84,208,159,933,772,451,456 |
| Also two exits through 12 | 362 | 331,720,181,866,782,240 |
| Also two exits through 13 | 0 | 0 |

The smallest final capacity remains at edge 255571. It falls from
2,426,678,665,668,888 raw to 2,420,642,249,845,376 merged to
2,418,219,114,132,148 after alternative-axis elimination. Demand is
1,573,679,923,200,000 per fixed edge. Certifying another
844,539,190,932,149 wasted slots in the last count would exclude
this schedule. This requires over 34.924% loss against the filtered
count, with no double charging of prior eliminations. A sample
collision rate cannot establish this. No unrestricted exclusion follows.

### Mandatory two-exit choices after symmetry

The third pass now prices all 192 endings (checkerboard side, signed
opposite-side exit, signed different-axis exit) on each deficient
edge. Grant every shorter exit for free, sort the remaining capacities
in descending order and stop at the first cumulative sum reaching
demand. Each capacity uses all permitted prefixes through 13.
The unfiltered two-exit totals match both separate archive columns
on every edge. The individual choice sums reproduce the filtered
totals independently of the final-axis accumulation.

| Target edge | Choices necessary | Edge stabilizer | Choice orbits necessary |
|---|---:|---:|---:|
| 255571 | 43 | 4 | 11 |
| 413724 | 40 | 2 | 20 |
| 273935 | 37 | 1 | 37 |

At 255571 even the best 42 choices plus shorter exits supply only
1,572,709,413,673,680 slots. At 273935 the best 37 reach just
1,574,100,070,901,356. Losing 420,147,701,357 slots from that
upper envelope uniformly over all size-37 selections would force 38.

For an edge of mass m, the 48 site symmetries act on rotation-reduced
edges with stabilizer order 48/m. For a fixed physical target edge the
label correction is unique because the edge labels are distinct.
Thus an orbit of (destination edge, ending) contributes at most 48/m
choices there. Summing the per-edge ceilings after division forces
241,373 such orbits, or 11,576,886 individual choices over the
rotation-reduced edges before symmetry. These are incidence counts.
A reusable producer may contribute many incidences. This is separate
from any bound on selected source lists, computation or proof size.

Either type of second exit alone still passes the necessary test
when shorter exits are granted. Same-side exits relative to the first
give minimum 1,879,451,927,953,396 and switched exits give minimum
1,857,457,274,008,594. Neither is certified sufficient.
See global_checker_exit_lanes.txt for the complete distribution.

### One common exit pattern across the entire catalogue

Keep all zero/one-exit offers. For two exits use a single ordered
noncommuting signed pair plus its full symmetry orbit. The pair
determines the checkerboard preceding it (opposite the first exit).
Native 60-site conjugation gives four orbits of size 48. The edge
calculation uses inverse moves to undo exits but classifies the
forward scramble pair. When undoing the last turn leads to a new
representative, transport that turn into the new coordinates before
pairing it with the penultimate turn. For catalogue site permutation
p the encountered edge is a relabelled representative times p, so
the transported move is p m p⁻¹. Axis and side checks pass on every
move. The two same-side and two switched-side sums reproduce their
respective independently accumulated totals on all tested edges.

| Mask bit | Native forward pair | Minimum slots | Edge | Loss share to reach demand |
|---|---|---:|---:|---:|
| 1 | 01 | 1,599,412,849,256,964 | 255571 | 1.60890% |
| 2 | 03 | 1,587,466,962,970,786 | 413724 | 0.86849% |
| 4 | 09 | 1,599,276,463,188,874 | 413724 | 1.60051% |
| 8 | 0b | 1,589,059,295,303,782 | 413724 | 0.96783% |

All 15 nonempty unions pass the necessary supply test. Minima are
global over the edge catalogue. Skip an edge only when zero/one-exit
supply already equals or exceeds all running minima and demand.
An independent run restricted to deficient edges gave identical
outputs. In particular the smallest nonempty symmetry-closed set
of endings is enough for nominal supply, a fourfold reduction in
two-exit patterns to test. This gives no measured runtime reduction.
For pattern 03, proving 13,787,039,770,787 additional wasted slots
at edge 413724 would rule it out. Duplicates must survive the
existing filters and be charged without overlap. These narrower
patterns concern normalized schedules only, without a claim that an
arbitrary restricted unnormalized ending retains its type.

### Costed terminal collisions on edge 413724

Run global_checker_exit_unique.py with the archive path followed by
`--terminal`. The extra calculation uses a fixed boundary after
nine turns for zero/one exit and eight for two exits. Consider only
prefixes with a complete block ending there and one through five
further prefix moves ending on a singleton opposite the checkerboard.
Group those final moves q by the full labelled right coset qH,
normalizing first the corner action and then four edge triples.
Equality after normalization implies equality of cosets because
every normalizing action belongs to H. This works for any incoming
physical position. Keep the earlier forbidden-axis test at the join.

For each trit of the first q and fixed pre-exit edge, undo that trit
and q to obtain the incoming edge. Every other member then requires
one specific trit (checked by lookup). Add the respective ball sizes
at the remaining budgets, excluding first blocks on the incoming last
axis. The resulting count for one incoming prefix can contain at most
11,520 distinct completions because the common coset with fixed edge
has exactly that many labelled actions. Multiply the excess by the
retained incoming count for this last axis. The incoming recurrence
already incorporates the depth-five/six cuts. A counted route has
one boundary, ending, member and trit, so subtracting these excesses
does not reuse a slot. No deduction is made for crossing doubles.

For 413724 the deductions are 1,025,011,906,026 zero-exit and
6,591,490,994,510 one-exit slots. Two-exit deductions in mask-bit
order 1,2,4,8 are 1,706,554,592,588 / 1,666,925,489,644 /
1,800,591,955,364 / 1,688,431,355,378. Pattern 03 therefore has
at most 4,503,611,380,606 slots above demand on this edge, down
from 13,787,039,770,786. This is a native upper count only.
Standalone probe averages ignore destination conditioning and are
excluded from the deduction. No other edge is charged here.

### Two switched-side singleton orbits fail at edge 413724

Run the same driver with `--six`. The native sorter first reproduces
all 2,732 multi-arrival groups from the five-turn Python enumeration,
comparing multisets of (initial axis, length, inverse edge action)
within each group. At six turns it sorts 2,921,672 terminal records
by all 60 labelled sites and finds 57,636 non-singleton groups.
The zero- and one-exit split now follows exactly eight prefix turns.
The earlier depth-six boundary filters therefore still apply. The
five-turn zero/one deductions are replaced entirely. The two-exit
calculation stays at five and can even be ignored for this test.

Zero-exit loss 2,063,769,748,018 plus one-exit loss 14,789,770,145,018
removes at least 16,853,539,893,036 slots at fixed edge 413724.
Grant every previously counted two-exit slot in the chosen orbit.
Pattern 03 still misses at least 3,066,500,122,250 positions and
pattern 0b misses at least 1,474,167,789,254. These are separate
alternative schedules, never additive. The result supersedes the
uncorrected supply test for these two single-orbit choices. The
subset lines in global_checker_terminal_six.txt are the uncorrected
baseline. The separate shortfall lines use the new deduction.

The counts are native and conditional on the physical catalogue,
legal product and checkerboard ball tables. The obstruction concerns
each individual switched-side pattern with the normalized mixed caps.
It leaves the same-side alternatives, combinations of patterns and
unrestricted solutions open. No lower bound on distance follows.

### Exact repeats and both remaining same-side patterns

Commit 425bd661 retains the prior six-turn comparison. The updated
`--six` run uses a depth-seven initial segment for two exits and
depth eight otherwise. Both the one- and two-exit cases therefore
have 14 moves left for the terminal segment and checkerboard combined.
They share one table of charges indexed by inverse edge action and
previous axis. The table is applied to different incoming counts.

Inside each labelled coset, equal corner and edge permutations imply
equal full actions by injectivity of those two coordinates on the
checkerboard subgroup. For each previous axis drop later copies
only when an allowed shorter or equal copy exists (ties by row order).
For that trit, subtract the gross count minus the smaller of the
remaining count and 11,520. This replaces the previous charge.

The signed margins in global_checker_terminal_same.txt are upper
capacity minus demand for the two single-orbit choices. Positive
margins remain on both edges. At 413724 pattern 01 has 7,052,989,080,232
slots to spare and 09 has 3,890,508,015,404. At 255571 the values
are 7,098,625,964,444 and 8,508,341,503,580 respectively. Thus
413724 is now tighter on both among these two edges. The switched
patterns are excluded at 413724 by 3,590,890,899,792 and
1,998,558,566,796 positions before charging any two-exit loss.
Zero entries in their two-exit loss columns mean skipped. No
assertion of a global minimum after these two targeted audits.

### Seven-turn initial boundary excludes a third singleton orbit

Use `global_checker_exit_unique.py /path/to/jan1-exits --seven --six`.
The initial cut now falls after seven turns, or six when crossed by a
double. The same alternative-axis argument applies one step later.
To build the new inputs, enumerate shortest six-turn states and append
a singleton, or shortest five-turn states and append a double, with
at least one predecessor ending away from the appended axis. A
nonshortest predecessor would shorten the whole scramble, so cannot
contribute a shortest arrival. Conversely the last block of every
normalized shortest scramble has one of these forms.

At the predecessor only representative edges are stored. Any actual
predecessor can be taken to its representative by a symmetry, carrying
the final block and its axis with it. After the extension, transport
the result back to its representative and include the entire stabilizer
there. These exhaust the transports because two transports differ
by a stabilizer. The full paired action uses inverse site permutation
relative to catalogue generation and a unique colour correction at
edge site zero. Check the resulting edge and all stabilizer orders.
Merge the full visible keys, discard all through-six hits and retain
all possible final axes. The analogous reconstruction at depth six
matches every direct count by edge and forbidden axis.

For a terminal cut exactly at seven, charge only states with a single
possible last axis. These contribute for every different next axis.
States with several last axes are left uncharged since the permitted
continuations depend on the full mask. At eight, the final block
already accounts for the seven-turn filtering, so all retained
incoming counts by last axis can be used.

At edge 413724 the 09 pattern has 1,593,966,390,178,010 slots before
terminal losses. Deduct 2,063,638,658,454 zero-exit, 15,297,271,876,614
one-exit and 4,316,794,821,388 two-exit slots. The resulting upper
count falls short by 1,391,238,378,446. Patterns 03 and 0b remain
excluded even without charging two-exit losses. Only 01 among the four
single orbits passes the current test on these two edges, with margin
1,650,072,236,754 at 413724 and 3,078,462,963,388 at 255571.
The necessary destination/ending orbit count before terminal losses
is now 334,318, including 38 at free edge 273935. This supersedes
the earlier floor. All numbers are native and specific to the
normalized architecture. Multiple-orbit schedules remain open.

### Exact two-member terminal intersections

Run the same driver with `--six --seven --pairs` for edge 413724.
For each labelled terminal coset with two members q,r, the two trits
are fixed by the incoming and outgoing edges. Enumerate the first
corner continuation x. The unique matching second corner continuation
is y = inverse(r) q x on the 24 corner sites. Edge and corner agreement
suffice within one labelled coset, since the remaining difference
belongs to the checkerboard group and has trivial projections on
both factors. Count x precisely when both distances at their respective
trits fit the two budgets. This replaces the previous pair deduction
only when both initial axes are permitted. Larger groups retain the
previous upper bound and the switched two-exit terms remain uncharged.

The native BFS visits all 933,120 simultaneous states and matches all
81 × 4 archived shell capacities. The 889 distinct relative actions
are transported along the corner BFS tree. Sampled direct permutation
identities and dominance over the prior deduction are asserted.
471,825 distinct intersection queries were needed.

Pattern 01 has 1,226,162,724,944 slots of surplus left at 413724
(about 0.078% of demand). This is 423,909,511,810 fewer than the
previous upper count. Pattern 09 now has deficit 1,818,948,216,052.
The proof scope remains a native bound on the normalized schedule.

### All four individual two-exit orbits fail at a single edge

Run `python3 -B global_checker_exit_unique.py /path/to/jan1-exits --seven --six --pairs --stride8 1`.
The stride 2 control applies the new cut only to even-numbered free
edge classes. Stride 1 applies it to all 414,834 free classes. The
2,054 exceptional classes retain the earlier counts.

For a selected edge, undo each last block. Take the six- or seven-turn
representative predecessor table according to block cost. Keep only
predecessors avoiding the axis in every shortest spelling. Undo the
representative symmetry, correcting the first edge colour by a unique
frame, and apply the last block. Check all twelve destination edge
labels and equality of the pre-merge count for each axis with the
previous recurrence. Sort by all 60 visible sites at this fixed edge.
For every equal-state group, store the set of observed last axes.

For continuation on axis a, charge one copy only if a is absent.
If a occurs, choose that arrival instead. The next block then either
shortens the prefix or forms a double crossing turn eight. In the
latter case its predecessor at seven cannot have an alternative last
block on a, since that would shorten the double. Thus the crossing
term already carries it. Equivalently start with a shortest prefix,
and at the cut prefer a crossing double if one exists. Earlier strict
filters retain a representative of any required singleton extension
or allow a crossing double at the earlier cut. No deletion relies
on the discarded eight-turn states being non-shortest. The new
table need only contain the retained arrivals, not every spelling.

For terminal losses, both branches now start after turn eight. Use
six following prefix turns for zero/one exit and at most five for
two exits. The latter replaces the old seven-turn split to prevent
double deductions. Only single-last-axis groups are charged on
merged edges. Larger last-axis masks remain fully credited for
each allowed continuation. The five-turn two-exit calculation uses
the coset cap alone. Pair intersections apply to six-turn groups.

| Forward representative | Shortfall at 413724 |
|---|---:|
| 01 | 739,970,809,762 |
| 03 | 13,372,574,898,360 |
| 09 | 3,537,037,310,966 |
| 0b | 11,757,258,971,582 |

The switched branches even grant all their two-exit slots. Stride
2 still left 1,265,067,687,178 excess slots on 01. Full results
are in global_checker_prefix_eight.txt and the half control in
global_checker_prefix_eight_half.txt. Subset lines are pre-terminal.
Before terminal deductions the incidence floor rises to 427,912.

Thus a fixed symmetry-closed menu of normalized two-exit endings
must include at least two orbits (96 signed pairs) for this mixed
architecture, even with every allowed zero/one route. A union of
two orbits is not proved sufficient. The argument does not require
96 endings at each edge in an adaptive schedule. This is a native
conditional capacity obstruction, neither a Lean proof of the census
nor a lower bound for unrestricted FTO.

### Arbitrary fixed physical menus

The 413724 obstruction extends to a list mixing the four orbits, even
without symmetry closure, if it must be used unchanged on every
physical orientation. Pull the schedule back to the reference edge
by each of 48 site actions, with compatible colour relabelling.
These are 48 inequalities, even if some transformed edges coincide.
Each must supply at least 280,143,725,971,846 positions after granting
the common zero/one-exit upper bound of 1,293,536,197,228,154.

Each list entry pulls back exactly once to each of 48 endings in its
orbit. The earlier deductions are additive by ending, since no
terminal group crosses an exit boundary. Thus one entry in the summed
inequalities contributes at most 279,403,755,162,084, or at most
268,386,467,000,264 for a switched-side entry. Even 48 entries of
the strongest kind fall short. At least 49 are needed, and at 49 at
most 22 can switch sides. There is no sufficiency claim. A menu
allowed to rotate with the destination, including a search solely
on canonical representatives followed by transport, is outside this
fixed-list test. Symmetry-closed menus still need at least 96.

Run global_checker_exit_menu.py for the inverse pullbacks, physical
goal and side checks and numerical reconciliation. ExitMenu.lean
kernel-checks the double counting and integer conclusions under the
row and column inequalities. It does not certify the native census
or produce those inequalities from physical FTO. The theorem uses
only propext, Classical.choice and Quot.sound.

### Fixed versus adaptive sharpness on 413724

The stride-1 command now additionally prints 192 offer rows. Extract
lines starting with "offer " into global_checker_menu_choices.txt and
run global_checker_menu_choices.py. Each row gives signed forward
moves in decimal, orbit index, gross two-exit supply and deduction.
Both moves are undone directly before canonicalization. The two
same-side loss sums match the intermediate-frame calculation and
all previous non-offer output remains identical.

For these necessary inequalities alone the thresholds are sharp.
The top 44 choices miss by 3,201,810,200,018, while 45 have surplus
2,845,272,744,941. The actual order-two edge stabilizer pairs the
192 choices with equal capacities, so an adaptive invariant list
needs 46, with surplus 8,892,355,689,900 for the best 23 pairs.
For a single unchanged physical list, taking orbit 01 and any one
additional exit passes all 48 pulled-back tests with surplus at least
3,991,914,974,988. This checks 144 candidate lists. The other
edges and actual intersections across different endings remain open.

The two switched orbits now have upper counts 265,112,243,015,722
and 266,706,680,418,912 after their own deductions. ExitMenu.lean
uses this tighter maximum, reducing 22 to 19 switched entries for
a fixed 49-entry list. The earlier global_checker_exit_menu.py
reproduces the older conservative cap. Neither test proves that any
list covers the entire physical edge.

### Kernel replay of the finite fixed-menu problem

Run global_checker_menu_lean.py to regenerate ExitMenuReplay.lean.
Build ExitMenu.lean then check ExitMenuReplay.lean with Lean 4.37.1.
The generated module packs 48 inverse move maps, and separate gross
and loss tables with 48 bits per signed pair. The kernel checks
192 nonzero gross entries, 48 distinct legal pullbacks per entry
with unchanged side type, deductions bounded by gross, and all
192 summed column inequalities. Replay.fixed consequently needs
only membership and the row inequalities on the concrete tables.
Replay.passes checks 03 plus the orbit of 01 gives 49 distinct
entries passing every row. Both facts are about the finite capacity
system. The derivation of its input numbers from physical paths and
the correspondence of the move maps with physical symmetries remain
native checks. No native_decide, sorry or added axioms are used.

### Physical exit transport

Regenerate ExitMenuPhysical.lean with global_checker_menu_physical.py.
It imports Fto.Symmetry and ExitMenuReplay. The 48 packed codes
coincide in order with the prices' pullback maps. Each code is
realized by a concrete paired action. Check conjugation on every
move and site and the destination of every goal frame. Induction
transports a scramble of arbitrary length. Decoding a pair after
pullback agrees with mapping the two moves in their original order.
The same action preserves within bounds, fixes solved, and preserves
or exchanges the two face classes as a whole.

Physical.bound takes a row inequality for each orientation and
membership of the chosen endings. The remaining gap is to derive
these inequalities from coverage using a verified edge census,
prefix normalization and terminal union bounds. Transport alone
does not establish the numerical capacities.

### From physical coverage to the row inequalities

ExitMenuCover.lean imports ExitMenuPhysical.lean. Route starts at
any goal frame and uses a prefix, a single checkerboard run and
a final exit list. It requires 23 total turns, prefix at most 13
for two exits or 14 for zero/one, with the first exit on the other
side. Covers uses a fixed list of signed pairs over every legal
physical position. The kernel checks a legal preimage for every
orientation by lifting each move of a scramble from solved. It
transports Route, including side restrictions and lengths. The
union argument allows arbitrary overlaps in the offered lists.

Cover.necessary no longer assumes the 48 row inequalities. Instead
it needs a duplicate-free legal target list of at least demand size,
a bounded complete short-route list on those targets, and bounded
complete two-exit lists for supported pairs there. Unsupported pair
codes have no completeness obligation. These are logical lists,
not a prescription to store 1.57 quadrillion rows. A symbolic
construction of the lists and their bounds is still needed. This
theorem concerns the restricted physical schedule only.

### Symbolic reference fibre

ExitMenuFibre.lean specializes to physical edge 029185b6347a (413724).
The inverse rank formulas between two Fin 369600 coordinates times
Fin 11520 and Fin 1573679923200000 are kernel-checked. Uniqueness
of a legal state at fixed edge and key follows from LegalCoordinates.
Assuming Realized (each key occurs at this edge), the symbolic target
list is duplicate-free, has the demanded size, and contains exactly
the legal states there. Fibre.necessaryHere then uses only that
realization premise and the two types of route inventory bounds and
completeness. The list is a logical object and never evaluated.
Coordinate injectivity alone does not supply Realized.

### Physical independence of both centre palettes

VisibleCentreSwap.lean uses the kernel-checked CenterThree certificates.
To exchange different visible colours at a,d, choose a third site c
with the colour at a. The legal multiplicity of three guarantees c.
A cycle reading d,c,a into a,d,c exchanges the visible colours and
leaves c visibly unchanged. This claim concerns colours, not labelled
centre transpositions. Induction places the required colours in order.
The second palette preserves the first, and every noncentre site stays
fixed. The theorem legal_mix establishes legality for every balanced
recolouring of an already legal corner/edge arrangement. The explicit
288-turn allowance is only a reachability witness, not an improvement
of a diameter bound. Linking arbitrary balanced indices to the
permutation condition and realizing the corner/edge arrangements
are separate tasks.

### Exact physical palette indexing

ExitMenuPalettes.lean imports the verified visible swaps and the
reference fibre. The theorem bijection proves that, for any legal
fixed corner/edge arrangement, the two existing palette ranks
identify exactly the legal states there, with every pair realized.
The proof assigns decoded colours to their physical sites, checks
permutation by multiplicities, and uses two independent arrangements.
Thus the factor 369600² = 136604160000 is exact without an assumed
group order. The theorem reduce derives Realized from CornerSupply
at 413724. Only one legal representative per corner rank is needed,
with no constraint on its centre arrangement. This is a reachability
result, independent of the 23-turn budget.

### Exact population at any reachable fixed edge

Lean now discharges CornerSupply. CornerLadderData.stage0 (in the
CornerLadder namespace) uses 38 checked representatives in five stages
of sizes 12, 10, 8, 6 and 2. Each preserves every site outside the
corners. Distinct ordered colour pairs distinguish branches and the
remaining stages preserve those probes. Regenerate the data with
`python3 -B lower/h200/global_checker_corner_ladder.py` from the repo root.

In CornerSupply.lean, everyCorner uses injectivity and finite exhaustion
to reach all 11,520 catalogue ranks. Combining with independent palette
placement, exactRow proves existence and uniqueness at every index in
Fin 1573679923200000 for any fixed reachable edge arrangement.
The ten-turn native scramble 3138dbd6fb realizes the reference edge
029185b6347a (413724). exactReference proves the explicit legal-state
list characterization and length there. The kernel reports only propext,
Classical.choice and Quot.sound. Counts are fixed-frame, before symmetry.
This removes the population hypothesis for the reference edge. It does
not bound construction lengths by 23 or verify native exit capacities.

### Exact fixed-frame population and exhaustive coverage criterion

The Lean kernel verifies a bijection from Fin 376897600550338560000000
to the subtype of legal positions. In Fto.Lower.EdgeLadder, stage0
constructs an injective bank on edge rows using 75 representatives over
ten stages (12 down through 3 choices). Each stage fixes the earlier
edge probes. Regenerate with
`python3 -B lower/h200/global_checker_edge_ladder.py`.
Only the explicit representatives need verification.

EdgePopulation.lean maps every legal row into the existing odd layout
by relabelling the solved row with one adjacent swap of the layout's
flat ordering. Signed.map transports the even physical permutation.
EdgeNumber.encode retains 2,956,800 choices and pack retains all four
ternary offsets. Thus equal numbers imply equal edge rows. Finite
exhaustion makes the constructed 239,500,800-row bank exhaustive.

FullPopulation.lean combines this with exactRow. Theorem exactPopulation
gives injectivity and surjectivity, and exactCoverage gives equivalence
to upper 23 when every catalogue entry is certified. Only propext,
Classical.choice and Quot.sound occur. The catalogue is noncomputable.
No equivalence to an external index order, symmetry quotient or
23-turn witness availability is assumed or concluded.

### Exactly twelve orientations

RotationPopulation.lean fixes edge label 24 at slot 24. The remaining
nine edge stages supply 19,958,400 rows. Combining with exactRow gives
31,408,133,379,194,880,000,000 pinned positions. Rotating them through
the twelve physical goal frames is injective because the location of
label 24 recovers the frame, and exhaustive by exactPopulation.
Theorems complete, unique and reducedCoverage hold for the native
model. The last theorem works at any move budget.

Unlike the existential catalogue, normalize is executable. It finds
the frame from the edge labels and undoes it on all 60 sites.
normalize_iff proves that normalized keys coincide exactly for positions
related by a goal rotation. This is safe for overlap testing across
producers using this convention. Extra relabellings and side exchanges
require separate handling. No assumption of a free 576-element action
is made. Kernel checks use propext, Classical.choice and Quot.sound.

### Full symmetry key with exact per-position overlap

PinnedSymmetry.lean checks the index conversion between positional
rotations and goal frames. Its decomposition theorem reduces equivalence
under 576 actions to equality after pinning for one of 48 relabellings.
PinnedKey.lean takes the minimum of the 48 pinned ranks. key_iff proves
that equality of these executable keys is exactly full symmetry
equivalence. transport preserves the within predicate at any budget.

PinnedMass.lean proves injectivity of a token comprising pinned rank
and orientation. exactMass enumerates precisely the tokens in a legal
position's orbit, without duplication. Its size is 12 times the number
of distinct pinned ranks. These theorems use propext, Classical.choice
and Quot.sound. They give exact local weights, without evaluating a
global Burnside sum or establishing a 23-turn solution.

With the modules built, run `python3 -B lower/h200/global_checker_pinned.py`
with LEAN_PATH set to the compiled roots and LEAN_BIN set to lean.
Native 576-action expansion agreed with all 48 Lean ranks including
multiplicity, minimum, and exact mass for solved (12), scramble 1 (192),
3138dbd6fb (576) and 9a058203cd06c3921c7637 (576). Ranks use edge-first
ordering, so other canonical orders may select different representatives.

### Combining partial regions

RegionMass.lean measures regions in distinct goal-rotation classes.
HasMass uses an existential enumeration. Disjoint products and unions,
intersection subtraction, and the exact remaining complement therefore
compose without requiring the user to supply the full list of targets.
Sound separately requires a legal representative within the budget for
each counted rank. Theorem sufficient derives upper k when sound
regions reach 31,408,133,379,194,880,000,000. No such saturation is claimed.

RegionProduct.schedule proves the equivalent exhaustive obligation on
19,958,400 pinned edge rows with 1,573,679,923,200,000 inner slots each.
panelMass handles a different injective selection of slots per edge.
panelSound separately requires the pin and concrete solution premise.

RegionLedger.merge counts only new rotation classes in a second stream,
even with repeated symmetric arrivals. remaining reduces the global
goal to ranks whose full symmetry key has no match. These kernel proofs
use only propext, Classical.choice and Quot.sound. The naive executable
list implementation is a reference for small tests.

Run global_checker_region_control.py like global_checker_pinned.py.
From 64 representatives, Lean evaluation and native full expansion
agreed on 1, 17, 225, 2913 cumulative rotation classes through depths
0 to 3. Reversal with four duplicates gave 2913 again. This is a
computational cross-check, not a formal proof of the shallow census.

### Exact B-block partition in the legal physical model

The kernel now verifies 33,659,265,024,000,000 B-only blocks, each
containing 933,120 positions modulo the twelve goal orientations. This
count precedes any further paired symmetry reduction. It is independent
of the 23-turn bound.

* BlockLadder and BlockLadderData use edge-preserving B commutators
  and 38 stabilizer representatives to realize 11,520 corner choices.
  Regenerate with python3 -B lower/h200/global_checker_block_ladder.py.
* BlockEdges verifies 81 different B edge arrangements from any legal
  start, and excludes nonidentity rotations between any two B arrivals
  from that start. A rotation would have to preserve each of four edge
  triples, which the checked site permutations forbid.
* BlockPopulation proves exhaustion. A B continuation is determined
  on a fixed legal start by its four edge offsets and visible corner
  rank. Ordered corner pairs recover the tip action, so the checked
  sameB lemma determines even the center sites.
* BlockRegion proves exact mass, an overlap criterion, and soundness
  at cost n+11 from an n-turn solution, or at 23 from two qualifying
  aligned 13-turn arrivals. The construction proving reachability
  alone is never charged as a short solution.
* BlockSchedule proves the partition by removing whole equivalence
  classes from the exact pinned population. account and full23 give
  exact additive credit and a sufficient global test for pairwise
  disjoint blocks. Kernel axioms are propext, Classical.choice and
  Quot.sound. The schedule is existential. There is no proof here
  that every block has suitable short arrivals.

At 720 hours, explicitly processing the whole one-side partition
requires 12,985,827,555.56 blocks per second. This is a required rate,
not measured throughput. Symbolic grouping and additional symmetries
can bypass the individual-block schedule.

### Grouping by B edge orbits

BlockCompare.matches_iff proves that the executable matchesBlock test
recognizes B continuations modulo goal rotations. For each orientation
it tests the four cyclic edge triples together with the centers they
carry. Ordered corner labels identify where the other twelve centers
must land. The sufficiency proof uses independent prescription of all
81 edge offsets and 11,520 corner ranks. Ignoring either center check
would not justify a positive result.

BlockStripe.rigid proves that two states sharing edges and corners are
in the same block only when identical. sameEdgeChoice lets every state
on the same edge row enter a block representative with any chosen legal
corners while keeping the edge row. Thus, for each chosen edge and
corner arrangement, the 369600² palette pairs enumerate distinct
blocks. StripeSchedule.stripeCount proves there are exactly 246,400
disjoint edge groups, each with 136,604,160,000 blocks or
127,468,073,779,200,000 goal-rotation classes. This quotient is by B
action and goal frames only. It differs from the 416,888 edge classes
under paired symmetries. Grouping supplies no automatic short solution.

BlockExample.certified uses the two archived mixed-aligned receipt
routes 6367b6bf and 436f6367. Lean checks alignment, the 13-turn
entries, the nonexceptional relative actions and the negative block
comparison. It certifies 1,866,240 distinct rotation classes within 23.
This example reuses previous results and claims no extra global credit.
The four modules report only propext, Classical.choice and Quot.sound.
