# Side-changing mixed priced trit exchanges

This is a bounded extension of the fixed-trit fiber test. It retains
the 21-turn prices, alternating board order, goal frame and target body
of one saved positive per B label. It varies selected run trits and
all compatible full core actions. The five targets belong to named
slice 12 and lie outside the B03 orbit.

For a trit assignment, the edge product is fixed. To enumerate r
variable trits, choose r−1 of them and recover the final trit from the
edge product equation. The edge action of each trit is injective, so
there is at most one last choice. Reject it if its exact-price bank
does not contain it. Then independently filter A cores against the
B-center target and B cores against the A-center target. Join the
surviving assignments and deduplicate the full corners. The code
retains and dual-replays a witness for each resulting corner.

| Variable selection | Edge schedules per B04/B06/B09/B0a/B0d | Distinct corners per body |
| --- | --- | --- |
| 2 most expensive | 1 / 1 / 1 / 1 / 1 | 1 / 1 / 1 / 1 / 1 |
| 3 most expensive | 6 / 1 / 1 / 1 / 1 | 1 / 1 / 1 / 1 / 1 |
| 5 cheapest | 1 / 1 / 1 / 1 / 1 | 1 / 1 / 1 / 1 / 1 |
| 6 cheapest | 1 / 1 / 1 / 1 / 1 | 1 / 1 / 1 / 1 / 1 |

All cases completed within the 100,000 edge-test and side-assignment
caps. The retained witnesses change the selected literal side at
10–12 run boundaries. The six-cheapest test uses 32,768 edge tests per
case except B0d, which uses 98,304. These are exact scoped exchanges
at the chosen positions. They add zero distinct corners beyond each
saved positive.

For any fixed trit schedule, the product of the two center-pass counts
bounds the number of corners it can cover. Summing those products over
edge-compatible schedules gives a stop gate for a larger variable
trit family. A full body needs 11,520 distinct corners after dedup.
This test fails that gate. The result does not exclude other schedules,
other frames or other priced words.

Run `python3 -B global_checker_trit_exchange.py PATH N STRATEGY`
from lower/h200, using PATH to the review's B-selected-positive.tsv,
with its sibling B03.tsv. The tested combinations are 2 expensive,
3 expensive, 5 cheap and 6 cheap. The JSON files under
results/global-checker-trit-exchange-* record exact counts, target
membership, input hashes and replay words. No paid work or broad
search was used.
