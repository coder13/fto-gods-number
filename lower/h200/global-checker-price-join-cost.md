# Edge-join cost of the observed 21-turn profiles

For a board run priced d, project its exact-price subgroup actions onto
the edge trit. There are 8, 24, 64 and 81 possible trits at prices
1, 2, 3 and 4 respectively, on either board. The numbers of full
labelled actions are 8, 48, 288 and 1,728. A trit can therefore
retain multiple possible core actions.

For each of the five observed ordered profiles, price a straightforward
contiguous meet-in-the-middle on the edge projection. For a split at k,
the raw half-tuple count is the product of the trit-option counts in
the first k runs plus the corresponding product for the remaining
runs. Choose the split minimizing this sum. The figures per starting
board and goal frame are

| Profile | Best split | Raw half tuples |
| --- | ---: | ---: |
| B04 | 6 | 33,165,312 |
| B06 | 5 | 42,762,240 |
| B09 | 5 | 74,219,520 |
| B0a | 6 | 69,992,448 |
| B0d | 5 | 66,355,200 |

This is the work of an uncompressed enumeration, prior to edge
collision handling and the center/corner joins. It is not a lower
bound on a compressed algorithm. The five profiles are preselected
positive controls. No edge join or new solve was run.

Run `python3 -B global_checker_price_join_cost.py` in lower/h200.
The exact per-board options and counts are in
results/global-checker-price-join-cost.json. A prospective shared
implementation should first demonstrate reuse of edge-product buckets
across targets and charge their construction, then count the surviving
full-state intersections. Repeating these raw half enumerations per
target is not a scalable full-slice certificate.
