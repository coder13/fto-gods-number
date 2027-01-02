# Charged mixed-run schedule supply

Five frozen positive words give five frame/order/trit/price profiles.
For each profile, fix its labelled edge and selected center coloring.
The opposite center coloring and corners are free. Each run is a
shortest full subgroup action. The native factorization separates a
run into its trit and core. Once trits are fixed, the core choices of
one board affect only the other board's center sites and the corners.
Enumerate that stream and retain choices matching the selected
center coloring. Cross it with all choices of the other board, compose
the corners in the original alternating order, and deduplicate full
states. Each retained state has a checked ≤21 solution in its stated
frame.

The exact-price version fixes every run price. The capped version
permits every core of the specified trit with price at most that
run's original price. The sum of caps is ≤21. A third version allows
three consecutive trits to change. It enumerates the first and
recovers the next two from the required edge product. The two
opposite-board trit actions have 6,561 distinct ordered products,
checked by the capacity script. It chooses one affordable triple
per profile by number of edge-compatible schedules, then lower
work. It does not take the union over all triples.

## Results

All five profiles completed. The exact-price version has 892 paired
orbits, of which 887 lie outside the 80 frozen positive receipts
and B03. The capped version has 1,396 orbits, 1,391 outside those
inputs, adding 504 orbits to the exact-price union. The three-trit
version adds zero to the capped union. All seed states were replayed
in both native and geometric models. The 576 transports were checked
on moves and goals, and 32 transported words were dual replayed.

After transport, for each of the 288 literal palettes of slice 12
on either fixed side, the capped family supplies 1,397 distinct
physical states including five frozen positives. The 1,392 others
include 505 beyond the exact-price family per literal palette.
The one B03 state per palette lies outside this family. Thus the
remaining T-minus-O obligation per such palette is at least
1,019,744,590,233,598,602 states before other catalogues are used.
The count is exact for this family and the B03 removal, not for the
union of all known certificates. Other named slices can also occur
as the second selected side of a transported state.

For the capped family, the either-side physical union is 804,096
states, of which 801,216 lie outside the frozen positives and B03.
The two fixed-side sets overlap. Canonicalizing full states before
transport and deduplicating within each orbit prevents double
counting. No global novelty is claimed.

## Reproduction

From `lower/h200`, set `input=results/global-checker-schedule-input/B-selected-positive.tsv`.
The adjacent `B03.tsv` is the pinned exclusion input. Run in order

    python3 -B global_checker_fixed_schedule_supply.py "$input"
    python3 -B global_checker_fixed_schedule_supply.py "$input" --capped-prices
    python3 -B global_checker_fixed_schedule_supply.py "$input" --triple

The JSON reports include input and uncompressed receipt hashes,
price profiles, trits, per-slice counts and stage timings. The
compressed TSV receipts contain label, slice, frame, full state and
solving word. Typical capped run took about 12 seconds including
board setup, reference indexing, dual replay and transport checks.
This is a bounded local experiment, not a full-slice algorithm.
The broader priced schedule gate is in
`global-checker-schedule-capacity.md`.

## Two free adjacent trits

The `--edge-pair` variant frees two adjacent trits and their edge
actions. All other trits and per-run price caps stay fixed. It selects
one adjacent pair per source profile using the number of possible
trit pairs, subject to a 40,000 active-stream work gate. The
opposite-board edge products are injective. Full-state composition
is capped at 3,000 joins per profile.

Four profiles completed. B04, B06 and B0a added no orbits beyond
the capped fixed-trit union. B0d added 48 orbits. B09 had 2,673
candidate edge schedules and 33,168 center-compatible joins, above
the composition cap. Its pair family is uncompleted and receives
no new credit. The four completed profiles plus the capped baseline
give 1,444 paired orbits, 1,439 outside the frozen positives and B03.
The new orbits transport to 27,648 distinct either-side physical
states beyond the capped union. For each literal palette of slice 12
on either side, they add 49 states. One orbit contributes two
incidences per palette, so orbit and palette counts differ.
The merged tested family supplies 1,446 states per literal palette.
After removing the one B03 state, its residual is
1,019,744,590,233,598,553 per palette. Other catalogues are not
subtracted.

Run `python3 -B global_checker_fixed_schedule_supply.py "$input" --edge-pair`
after the three earlier commands. The edge-pair JSON records the
censored profile and the compressed TSV contains only completed
profiles' dual-replayed seed states.

## Capacity of the two-free-trit template

Run `python3 -B global_checker_free_pair_capacity.py` from
`lower/h200`. One template fixes a selected side and palette, goal
frame, initial board, per-run caps summing to ≤21 and all trits
except one adjacent pair. The script verifies that each of the 24
named oriented palettes has 576 distinct images under the 576
paired actions. Thus at most one transport of a template's
designated palette can meet a given literal target palette.

For cap d, `a[d]` bounds the number of full subgroup actions at
one fixed trit and cost ≤d. `b[d]` counts all full subgroup
actions at cost ≤d. Multiply a for fixed positions and b for the
two free positions. A max-product recurrence over all cap vectors
and pair locations, with at least eight runs, gives at most
216,991,212,240 raw tuples per template. It ignores center and
edge matching and allows empty actions, so it is optimistic.

The hard-region gate needs at least **1,496,986** such templates
per literal named slice to supply its minimum
324,832,690,475,425,998 states. Covering the entire slice minus O
would require at least **4,699,475**. These bounds apply to
templates with designated-side transport and a fixed cap vector.
They do not rule out variable global budget allocation, more free
trits, or symbolic families representing many templates at once.

## How many trits must be free?

The broader recurrence in `global_checker_free_trit_capacity.py`
allows free trits at arbitrary positions, with at least eight runs
and per-run caps summing to ≤21. A template still fixes the frame,
initial board, selected palette, caps and all other trits. The
verified free action on the 24 oriented palette orbits permits at
most one transport to a literal target palette.

The following are optimistic upper bounds on states per template.
The final column is a necessary number of templates to cover the
hard region in one named slice.

| Free trits | States per template, upper | Templates needed, at least |
|---:|---:|---:|
| 1 | 2,742,505,740 | 118,443,760 |
| 2 | 216,991,212,240 | 1,496,986 |
| 3 | 9,136,499,201,697 | 35,554 |
| 4 | 106,624,196,950,473 | 3,047 |
| 5 | 1,060,317,908,098,425 | 307 |
| 6 | 10,131,990,582,740,625 | 33 |
| 7 | 96,114,613,994,015,625 | 4 |
| 8 | 905,148,930,047,990,625 | 1 |

For the entire named slice minus its possible B03 state, eight
free trits still require at least two templates. Nine free trits
are the first count not ruled out by this bound for one template.
The recurrence ignores center matching, edge matching and
adjacency of free positions. It establishes no existence result
at eight or nine. It also does not veto a generator with multiple
cap vectors or symbolic branching within one template.

The JSON includes all run-count rows and pins the input bound by
hash. The transport convention designates the selected side.
Incidental matches on the other side need separate accounting.

## Fully adaptive run prices

The next bound removes per-run price caps. A template fixes the
frame, starting board, designated selected palette and all but f
trits. Its run prices can be allocated in any way with total ≤21.
For price d, let m[d] be the maximum number of actions at one trit
and h[d] the number of all subgroup actions at that price. For k runs,
the sum of coefficients through degree 21 of

    (sum_{d>=1} m[d] z^d)^(k-f) (sum_{d>=1} h[d] z^d)^f

bounds the number of full-action tuples. The free positions are fixed
by the template, so the expression does not count choices of their
locations. The bound allows the maximizing trit to differ with price.
Maximize over 8 ≤ k ≤ 21, then cap by 81^f times the fixed-edge
mass 4,257,792,000. This still ignores center matching.

| Free trits | States per template, upper | Templates needed for hard region |
|---:|---:|---:|
| 0 | 4,257,792,000 | 76,291,348 |
| 1 | 344,881,152,000 | 941,869 |
| 2 | 27,935,373,312,000 | 11,629 |
| 3 | 2,262,765,238,272,000 | 144 |
| 4 | 183,283,984,300,032,000 | 2 |
| 5 | 14,846,002,728,302,592,000 | 1 |

A single such template with at most four free trits cannot cover
the hard region, even with adaptive price allocation. Five free
trits are not vetoed. This is a capacity upper bound, not evidence of
coverage. Run `python3 -B global_checker_budget_flexible_trits.py`
from `lower/h200` to reproduce the full table and input hashes.
