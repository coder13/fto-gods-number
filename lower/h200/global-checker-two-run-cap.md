# Necessary opening length for two checkerboard runs

Start at a solved frame, take an arbitrary opening of length at most d,
then any A run and any B run, or the opposite order. Empty runs are
allowed. Total cost is at most 23. Free rotations can be moved to the
end because they conjugate turns within each checkerboard. Count modulo
the twelve goal rotations. The direction here is generation from solved,
or equivalently two runs followed by an arbitrary finish when solving.

For each endpoint and order choose the shortest feasible opening and
break ties lexicographically by (face, inverse bit). This preserves both
cost bounds. No adjacent same face or descending opposite pair remains.
Consecutive turns on one axis therefore form a singleton or two ordered
opposites. A nonempty opening must end on a singleton from the side
opposite the first run. Otherwise the first-run turn in the final axis
can be commuted to the end and absorbed into that run at zero extra cost.
This step does not replace the opening by an arbitrary coset representative,
which could increase total cost.

There are eight choices of final singleton. Prepending an axis other
than its neighbour gives twelve choices for either a singleton or a
double. Thus the opening counts per order at lengths 0,1,2 are 1,8,96
and then P(n)=12(P(n-1)+P(n-2)). For each length p multiply the sum
over orders by the number of ordered pairs of subgroup elements whose
shortest costs sum to at most 23-p. Count duplicates freely.

The stronger count rejects 1,648 verified labelled rewrite patterns.
Orient every identity with the same face-first order as the opposite
commutations. Using native hexadecimal order for one and face-first
for the other can reject both spellings. A longest-suffix automaton
counts admissible opening strings and retains the final singleton test.
Independent exhaustive enumeration through four turns checks the physical
shortlex actions and the two per-side counts. Both side histograms are
rebuilt by BFS using disjoint generator factors on all 60 sites.

| Maximum opening | Both orders, refined upper count | Fraction of population |
|---|---:|---:|
| 3 | 2,356,148,805,242,880 | 0.00000751% |
| 9 | 2,074,113,724,751,652,056,206 | 6.60% |
| 10 | 8,691,229,243,812,949,960,860 | 27.67% |
| 11 | 30,738,405,579,409,853,510,488 | 97.87% |
| 12 | 96,557,349,887,870,725,376,233 | inconclusive |

Even the local grammar alone gives 98.855% at 11. The refined deficit
is at least 669,727,799,785,026,489,512 rotation classes. A universal
proof of this form must allow openings of length at least 12. This
does not exclude additional runs, using both time directions together,
or unrestricted solutions. The numerical ceiling at 12 is no guarantee
of feasibility.

Run `python3 -B global_checker_two_run_cap.py`. Lean module
Fto.Lower.TwoRunCap verifies both convolutions and the conditional
complement lower bound. Grammar normalization, DFA counts and distance
histograms remain external premises for that interpretation.

## Fixed-edge price audit

Build global_checker_two_run_edge.cpp with C++17 -O3 -I pointing to
jan1-cover (capacity.cpp SHA256 cda84d0926f482e1e2c91fde5c36fb96cedfc54686b134d17f03b0576a7ae38a).
Run with arguments 413724 255571 273935 0 350 and stdin input2.txt
(dbccb27fe18da294934cb40f07170062b4b75d5797c427e5dabbdd02b11ae9b3).
The local single-process five-edge control took 1.58 s before adding
the price audit. Native inputs include the side/trit distance histograms
and the edge catalogue. The program checks aggregate histograms,
uniqueness of 6561 ordered trit products per side and prefix totals.

Fix a physical destination edge. Undo both run edge actions in reverse
order. Count normalized openings reaching that edge from any solved frame
by exact length and allowed next side, transporting the excluded axis and
side when changing representatives. The previous axis must differ from
the final singleton axis. For each trit pair the price is the number of
pairs of side actions at combined cost at most 23 minus opening length.
This upper bounds distinct positions even with repeated centre colours.
A nonempty normalized opening determines the order by its last turn.
For a fixed starting frame and opening the trit pair is unique if it
exists. Different frames can reuse a scramble, and an algorithm may
process many offers together.

| Edge | Through 11 | Through 12 | Required depth-12 framed openings |
|---|---:|---:|---:|
|413724|1141700223554284|3873969450200928|1026539374|
|255571|991490008825576|3529169283801464|1385564922|
|273935|1164862923349238|3933254757663460|971334696|

All five pass the depth-12 volume test. On 255571 the price excess
above 416682 summed across all 6276888180 offers is 4849951771156.
Giving this entire excess to any subset, plus all shorter openings,
still requires 1385564922 offers to reach 1573679923200000 positions.
TwoRunEdge.lean checks the implication given these bounds. The native
inputs and the physical counting argument are outside this Lean lemma.
This is a necessary representation size in normalized form, with no
lower bound on runtime or on unrestricted puzzle distance.

## Which fixed splits survive?

Use opening length at most 12 and run caps n and 11−n in either order
of checkerboard sides. The first run is always the one adjacent to
the opening. For the corresponding solving direction reverse the order.
After absorbing t terminal moves into the first run, the shortened
opening p and shortest run lengths i,k satisfy p+t ≤ 12, i ≤ n+t,
k ≤ 11−n. Thus every eligible result is counted in the interval

    max(0,p+i−12) ≤ n ≤ 11−k.

This deliberately allows borrowing unused opening turns for the first
run. Bounding i by n after normalization would incorrectly discard routes.
For a menu of splits, count each normalized route once if any menu item
lies in its interval. Different routes may still coincide physically.
All intervals combined recover the earlier unrestricted cost convolution.

Run the same binary with just argument 255571 to export the 12 triangular
rows used by TwoRunMenu.lean. Among twelve single splits the best is
5+6 with capacity 1,089,461,164,403,944. At least 484,218,758,796,056
positions (30.77%) of this fixed edge are missed. The native per-order
maxima are equal at 544,730,582,201,972, so choosing one split separately
for each order also fails. With two splits usable in either order, only
the following first-run budget pairs pass the volume test on this edge.

| Budgets | Capacity |
|---|---:|
|4,5|1783109322901340|
|4,6|1853643950587716|
|5,6|1882539304297428|
|5,7|1732658275283072|

Lean checks the interval implication and the single maximum and pair list
from the supplied combined rows. The native recurrence, per-order maxima
and physical coverage implication are separate. This excludes fixed
schedules only. Adaptive splits, other run patterns and unrestricted
distance remain open. For a shared calculation the most promising pair
by gross volume here is 5+6 and 6+5. Measure their actual intersection
after full-state projection before extending to other edges.

## Reusing a pair of tail banks at fixed edge 255571

The first 40 rows of jan1-exits/priority.csv, in their existing order,
gave the same four surviving pairs. Edge 255571 minimized each of those
four ceilings in the sample. This is a targeted screen.

Run these commands from lower/h200 with Python 3.

    python3 -B global_checker_two_run_sample.py > /tmp/fto-test-menu.json
    python3 -B global_checker_two_run_separate.py /tmp/fto-test-menu.json
    python3 -B global_checker_two_run_separate.py

For each order, generate locally normalized 12-turn openings with a
terminal singleton on the opposite side. Use the first four or 32
matching (opening, starting frame, ordered trit pair) arrivals.
An opening can supply several arrivals. This is a deterministic biased
sample. Breadth-first generation stores one shortest representative
per labelled side permutation through six turns. Combine entries at
the required trits if their costs sum to at most 11, exactly the union
of 5+6 and 6+5 at opening cost 12.

For an arrival x and two tails p,q the endpoint is x[p[q[i]]].
On the palette of the second side q has fixed trit action, so p alone
indexes the visible colours there. On the other palette p has fixed
trit action and q stays inside the palette, so q alone indexes its
colours. The checker validates these properties against the actual
permutations and orders the two palette indices consistently across
side swaps. A repeated final state within a row needs a tie in both
indices. Equality with p or q fixed forces the other factor to agree
by cancellation on corners, since the twelve ordered corner colour
pairs are distinct, both actions permute those pairs, and the corner
maps in each trit bucket are distinct. Across rows, intersect the two
colour indices separately and test the remaining cost-eligible products
at all 60 sites. Charge each shared state once to each row after the
first containing it, even for three-way overlap.

The four-opening, eight-arrival explicit control had 786,008 states
only in 5+6, 768,270 only in 6+5, and 183,824 in both. All 1,738,102
distinct endpoints had the requested edge. Sampled inverse solutions
passed dual replay. The factored count agreed with 50 residual state
constructions. Replacing the last arrival by the first charged exactly
221,488 duplicates. At 64 arrivals from 22 openings, 16,484 internal
and 3,627 cross-row residual state constructions found no extra losses
among 13,468,542 products. Of 2,016 pairs, 559 had both palettes in
common. Local timings were 0.14 s bank setup, 0.91 s opening generation,
0.40 s counting, one trial. Cross-row tests here are quadratic in rows.
This does not price a dense full-edge union. Use an inverted palette
index or a target-owned partition before attempting large batches.

TwoRunResidual.lean checks generic collision implications under projection
and cancellation hypotheses. The physical instantiation and numbers are
native. Counts are for one labelled edge and raw visible states, without
symmetry reduction or comparison against historic receipts. They give
no global novelty or diameter result.

## Exact incremental union and its scaling limit

Run global_checker_two_run_index.py with 32 or 128 arrivals per order
and global_checker_two_run_controls.py with no arguments. The index
stores a list of prior arrivals for each physical palette value. Each
entry carries the shortest length in that bucket. When both palette
values coincide, independent minima summing to at most 11 are necessary
and sufficient for that body to occur in a row. Only compare corners
on bodies actually present in both rows. Union all earlier matches
before charging a repeated state. lookup returns the visible corner
dictionary with solving paths for a requested pair of palette values
at the fixed edge. The complement is the legal corner list minus its
keys. No table of all centre pairs is required.

* At 64 arrivals the index matched the earlier 13,468,542 states with
  1,456 cross-row state constructions after deduplication, down from
  3,627. Index insertion took 0.109 s, outside bank and row preparation.
* At 256 arrivals it counted 53,889,495 after 1,240 internal losses.
  Direct expansion of the 24 flagged rows reproduced those losses.
  The checker dual-replays a sample of collision witnesses per such row.
  There were 10,821 shared body visits with 22,641 cross-row states
  and zero cross-row losses. Setup 0.12 s, sampling 3.18 s, row split
  1.24 s, forward insertion 1.02 s and reverse insertion 0.98 s, one
  local run. Reverse totals matched, identical repeats added zero.
  The 6.65 s harness includes sampled target lookups and dual replay,
  excluding the separate control script.
* A deliberately overlapping control moved three alternative first-side
  turns into an 11-turn stem. These are valid unnormalized arrivals.
  Gross counts 201080, 214722, 214722 added 201080, 165094, 155322
  respectively. Explicit full-site sets confirmed 521496 distinct,
  109028 redundant occurrences and 40450 states present in all three.

The paired-floor output of global_checker_two_run_edge.cpp bounds the
representation cost of splits 5+6 and 6+5 together. At depth 12 the
two trit buckets contribute only products with lengths at most six
and sum at most eleven. Subtract from the combined capacity the sum
of each depth-12 offer clipped at 202476, with multiplicity. This
leaves all shorter capacity plus all price excess, 620821303619260 on
255571. Thus at least 4,706,032,417 normalized framed offers are
necessary on this edge alone. At 712 or more side actions per bucket
a literal two-bucket traversal would visit at least 6,701,390,161,808
action occurrences. The same buckets can be reused. This is neither
a storage requirement nor a general time bound. Do not extrapolate
the sparse pilot to a dense union. Shared transport or symbolic
elimination of whole lists is essential for this design.

TwoRunPosting.lean checks the attained-minima rule, earliest-owner
existence and uniqueness, and the conditional paired price inequality.
The model, native counts and index implementation remain outside
those proofs. There is no additional symmetry or global novelty credit.

## Grouping costed arrivals by their final checkerboard block

Run python3 -B global_checker_two_run_blocks.py 128. Each fixed-edge
trit bucket has a reference action q0. Factor its other actions q as
q0 h, checking every h against the zero-edge subgroup. For a position
y after q0, apply the unique zero-edge action sending its corners to
solved. The entire resulting visible state is the key. After h the
same procedure returns the same key. This follows from uniqueness on
corners of the zero-edge action. Keep the corner of y, the trit and
the budget, charging the actual length of q, never the spelling q0 h.

A first insertion credits the size of the eligible bucket. Equal
starting corners and equal trits in a block use nested budgets, so
only the larger bucket is needed. Otherwise expand only the occupied
corner masks for that block. Retain paths to reconstruct witnesses.
The procedure indexes the two final sides separately. Cross-side
overlap still requires a separate check, here the preceding full-site
palette audit on exactly the same inputs.

On 256 arrivals, the two orders produced 100925 and 101103 distinct
keys in their own partitions. Only 30 and 78 keys required explicit
mask unions. The retained totals were 27088270 and 26801225, matching
the earlier combined result after its zero cross-side overlap check.
Local setup 0.60 s, sampling 3.51 s, grouping 0.36 s, 512 sampled
dual replays 0.06 s. The separate three-arrival control recovered
all 109028 redundant occurrences using 443 nested bucket encounters
and no explicit corner expansions. No global novelty is inferred.

TwoRunBlocks.lean proves for native FTO positions that a B-side key
exists, equality of keys is equivalent to B reachability at unchanged
edges, and the key plus corner determines the full position. Each key
has exactly 11520 legal slots. The schedule theorem equates upper n
with supplying a within-n witness for every slot of every legal key
with solved corners. A-side receipts may be assigned to those same
destination B keys. This is a partition theorem. It does not exhibit
all witnesses. The Python bank and the numerical pilot have not been
kernel-linked.
