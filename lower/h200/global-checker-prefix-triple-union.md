# Exact bounded priced union with a changed pre-triple state

The baseline is the 15 pinned sources in decoded frame 3, followed by
any B word, with five access turns charged. The extra family starts at
source 0, takes move 0, then any three unit turns of type ABA or BAB,
then any B word. Retain only starts of the B suffix whose selected
center readings agree with frame 3. B preserves those readings.

The 1,024 literal triples are checked in both orientations. The 15
distinct accepted full-site actions produce 15 entries, each priced at
9 including access. Canonicalize each under the B core and trit factors.
The script checks freeness, reconstructs a shortest B bridge from a
baseline source to each extra entry, and replays every bridge. All 15
bridges start at source 0, and their charged prices are at most 7.
Appending any B suffix therefore has a baseline route of no greater
price. This proves containment at every budget for this grammar.

The independent finite price calculation within each canonical orbit
also gives the following exact full-state union.

| Budget | Baseline | New states | Improved existing prices | Union |
|---:|---:|---:|---:|---:|
| 21 | 13,996,800 | 0 | 0 | 13,996,800 |
| 23 | 13,996,800 | 0 | 0 | 13,996,800 |

The remaining named-slice population is 1,019,744,590,219,603,200 at
both budgets. This is the complement of these two families alone.
The test does not cover other prefixes, longer triples, changed
suffix boards or arbitrary physical routes. It supplies no distance
lower bound or global novelty claim.

Run from lower/h200

    python3 -B global_checker_prefix_triple_union.py

The recorded run took about 11.4 seconds locally, including the B
distance table, full-state canonicalization and price comparison.
The JSON result contains replayable bridge words and prices.
The bridge and price checks are native computational checks.
