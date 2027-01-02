# Costed mixed-piece joins

The edge bank supplies short words that fix corner sites and restore the
solved center colors. The complete corner bank supplies words that fix
edge sites and restore those colors. A conjugated word need not restore
the center colors on its own.

For the shared-opening construction, choose a frame, a word `g`, an
edge word `e`, and a corner word `c`. Starting from solved, the
sequence `g e c inverse(g)` is admitted when the two intermediate
center color rows after `g e` and `g inverse(c)` agree. The
corner and edge actions can then be combined, and the full result is
replayed. The charged cost is `2 length(g) + length(e) + length(c)`.

For independent openings, use the words `g e inverse(g)` and
`h c inverse(h)` in either order. Match the forward center colors
of the first to the inverse center colors of the second. The cost is
`2 length(g) + 2 length(h) + length(e) + length(c)`. Both bank
words are nonempty in this test. Their minimum costs are 8 and 9, so
the sum of the two opening lengths is at most 3 under the 23-turn
budget. The script checks the complete projected state for every
admitted product.

Both joins fix a solved center row and frame. They count distinct
visible corner and edge pairs, with no free symmetry expansion or
preliminary alignment. A separate prefix can be charged if its
actual endpoint matches a certified state. The sets do not establish
coverage of an entire center fiber or of the whole puzzle.

From `lower/h200`, run the following commands to reproduce the
counts and dual-replayed samples.

```sh
python3 -B center-fibers-audit/mixed_piece_join.py
python3 -B center-fibers-audit/independent_mixed_join.py
```

The independent-join script also recomputes the shared join to compare
exact state keys. The shared join compares against the earlier pinned
bank join. Center permutations can differ between words that have the
same visible effect at the solved state, so overlap is measured.
The saved JSON files record hashes, counts and sample words. These
are native computational checks with dual replay of samples, not a
kernel proof of the full enumeration.

## Capacity of the fully charged templates

The pinned mixed templates cannot supply a global proof, even with an
arbitrary preliminary prefix. The two nonempty bank words cost at least
8 and 9 turns, leaving at most 6 turns for the prefix and twice the
conjugating openings. The capacity script counts trace-normal words
for each charged slot, ignores the color guards and collisions, and
sums all products within the budget. It includes both orders.

Across all 12 solved frames the shared template has at most
127,987,194,816 starting states and the independent template at most
141,090,902,976. Their union is at most 269,078,097,792.
Allowing every paired symmetry image increases this upper bound by
at most the 48-element fixed-frame stabilizer, to 12,915,748,694,016.
This is at most 3.427e-11 of the audited legal population.

The bound applies to the pinned words and the sum of their full
charged lengths. It does not cover new words, empty bank slots, or
a policy that admits over-budget concatenations after reducing them.
Those require separate accounting.

Run `python3 -B center-fibers-audit/mixed_template_capacity.py`
to reproduce the bound.

## Measured coverage

The shared-opening join finds 813,115 distinct states. The earlier
461-corner-word join finds 709,000. Their overlap is 705,163 and their
union is 816,952. The independently conjugated join finds 713,464
states. It overlaps the new shared join on 517,976 states, so those two
joins together certify 1,008,603 distinct states in the fixed fiber.
The last union does not include any additional states from the earlier
join. The full fiber contains 2,759,049,216,000 states.

The independent join deduplicates a loop by its target-piece action and
its forward or inverse center-color row. These data determine the
visible combined state because the other piece sites are fixed. All
products admitted by the join are checked on the full native state.
The saved samples also pass the geometric replay.
