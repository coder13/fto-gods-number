# Native price-two trit join on five slice-12 bodies

Extend the priced exchange by varying every trit of price 1 or 2.
The higher-price trits, board order, exact run prices and goal frame
remain fixed to each saved 21-turn witness. All full core actions
compatible with each trit and price are permitted.

The native helper enumerates the two edge-product halves, retaining
each mixed-radix path rank. A sorted edge key lookup matches the left
product to target times inverse right. The Python driver reconstructs
the matching trit schedules. It independently filters A cores on the
B-center target and B cores on the A-center target, then joins and
deduplicates the full corners. All distinct hits are dual-replayed.
The same edge join can be shared across targets with this fixed
projected edge and price schedule. It retains all path ranks.

| Body | Raw halves | Edge schedules | Center assignments tested | Center pairs | Corners |
| --- | ---: | ---: | ---: | ---: | ---: |
| B04 | 12,288 / 32,768 | 2 | 200 | 1 | 1 |
| B06 | 884,736 / 98,304 | 632 | 93,536 | 1 | 1 |
| B09 | 884,736 / 262,144 | 1,051 | 153,446 | 1 | 1 |
| B0a | 12,288 / 98,304 | 4 | 2,608 | 1 | 1 |
| B0d | 294,912 / 110,592 | 228 | 32,832 | 1 | 1 |

All five cases completed. The target is outside the B03 orbit and
belongs to slice 12. The retained words change the selected literal
side at 10–12 run boundaries. There are 2,691,072 raw half tuples,
1,917 edge schedules and 282,622 center assignments in total. The
single CPU run took about 18.5 seconds including compilation, group
setup, controls and replay. There is no new distinct corner or block.

The full-block gate is the distinct corner union of 11,520. Before
joining corners, sum nA*nB over the edge schedules, where nA and nB
are the two independent center-pass counts. Here the sum is one per
body, so this family cannot close any of the five blocks. This is a
scoped veto. It does not cover other higher-price trits, orders,
frames or arbitrary 21-turn words.

Run `python3 -B global_checker_native_trit_join.py PATH 2` in
lower/h200. PATH is the review's B-selected-positive.tsv with
B03.tsv beside it. The driver caps each raw half at 1,000,000,
edge schedules at 100,000, side assignments at 200,000 and joined
pairs at 100,000 per body. A capped row is incomplete. A three-position
native edge join is checked against direct enumeration. Exact counts,
source hashes and replay words are in
results/global-checker-native-trit-join-2.json.

## Price-three extension

Allowing all trits of price ≤3 remains within the raw-half cap for
B04 only. Its halves contain 98,304 and 262,144 tuples. The join
finds 93 edge schedules, 15,828 center assignments, one center pair
and one distinct corner. The other four bodies exceed the cap and
are untested at this price. See
results/global-checker-native-trit-join-3.json.

Run the same command with `3` as the final argument. The code
asserts the exact trit option counts at each price.
