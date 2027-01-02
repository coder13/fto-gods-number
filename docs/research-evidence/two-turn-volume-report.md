# How much does reserving the final two turns buy on FTO?

January 1, 2027 · Frozen A40 panel · Computational analysis

The same twelve selected lists support a conditional lower bound of **23,161,064,668,763,750 distinct full symmetry classes** within 23 moves. This is **17.99 times** the panel's earlier credited count. The increment comes from using different endings of the original scrambles. The counting argument excludes collisions with the original two controls and between its own layers. It does not remove overlap against other historical work. The result concerns the selected inputs only.

## Construction

Read the routes from solved outward. Reverse and invert the whole route to solve a target. The archived producer takes scrambles through 13 turns, adds a turn on side A and groups the resulting positions into blocks under side B. In this model A is U, F, BR, BL and B is D, R, L, B. Each face has two turn directions.

Every touched block consequently has an entry at cost at most 14, even before shortening. Within one list and one appended A turn, all raw entries have the same physical edge row. Distinct normalized block keys identify disjoint B orbits. These are assumptions from the producer, carried over from the archived panel.

| Layer | From that entry | B ball size per block | Additional full symmetry classes credited |
|---|---|---:|---:|
| Original | Existing budgeted B finishes and repairs | Varies | 1,287,540,079,283,562 |
| 1 | Up to 8 B turns, then one A turn | 764,355 | 7,657,106,991,571,617 |
| 2 | Up to 7 B turns, an A turn, then any turn on a different face | 283,888 | 14,216,417,597,908,571 |

In each new layer the maximum length is 23. A fixed ending is a permutation, so applying it to different members of disjoint source blocks preserves distinctness. Applying different endings might cause collisions. The next step deals with those.

## How the count avoids double credit

1. A B block has 81 edge arrangements, each with 11,520 members. These arrangements come from rotating four disjoint triples independently. For each source list, lane, ending and one of the 81 settings, compute the resulting edge row and its least image under the 576 project symmetries.
2. Discard every orbit of edge rows used by an earlier layer, including all original rows and controls. Discard any row with extra symmetry. Among the remaining offers for an edge orbit, keep just one, preferring a source with more blocks. Distinct states at this chosen physical row cannot be symmetry equivalent because the row has trivial stabilizer.
3. Suppose k of the 81 edge settings survive for a particular source lane and ending. Use the sum of the k smallest B ball slice sizes at that radius, multiplied by the lane's number of blocks. The entry might shift which slices survive. Taking the smallest k handles any such shift. No uniformity or independence assumption is needed.
4. The first extension keeps 54,943 of 62,208 potential slices. The second keeps 254,535 of 870,912. These are counts of distinct newly reserved edge orbits within the comparison. The earlier estimate used 7,683. Their cumulative total is 317,161.

The simpler [one-turn calculation](jan1-final-turn.py) subtracts 11,520 for every discarded slice from the radius-eight ball. It gives a 6.805× bound without detailed slice sizes. [The refined calculation](jan1-tail-layers.py) uses the saved B slice histograms and gives 6.947× through one turn and 17.989× through two. The two calculations overlap completely at the level of the selected routes. Use only the refined total.

## Why a month remains an open question

The 720-hour goal requires roughly 252.44 trillion newly covered symmetry classes per second over the 654,336,112,126,691,174,304-class census. The following allowances assume a continuous supply of disjoint contributions at the indicated volume.

| Cumulative construction | Panel equivalents needed at this yield | Seconds available per equivalent | Maximum panels using only fresh ordinary edge orbits |
|---|---:|---:|---:|
| Original | 508,207 | 5.10 | 53 |
| Through one extra turn | 73,154 | 35.43 | 6 |
| Through two extra turns | 28,252 | 91.75 | 1 |

The original A40 run measured 21.677 seconds warm. Counting both extensions locally from its records took about 10.19 seconds on a different machine. Adding these gives an illustrative 31.86 seconds. No combined production pipeline was timed. At that assumed cost the average unique yield would need to exceed **34.73%** of the expanded volume, including time for all remaining gaps and checks. At 50% yield the corresponding allowance is 45.87 seconds, leaving about 14 seconds beyond the illustrative cost. Any unbounded remainder invalidates the estimate.

There are only 414,834 edge orbits with trivial stabilizer. Each has 369,600² × 11,520 full symmetry classes. This calculation uses 76.45% of those orbits, but its credited lower bound is only 0.00464% of their combined capacity. The scale-up problem is to count distinct contributions on already used edges. All other symmetry cases also require coverage.

## A decision for the next experiment

Preselect recurring edge orbits. Split them by a centre pattern transported to a common frame. When two sources agree on that pattern, compare the other centre pattern and the exact set of allowed corners or a proved equivalent representation. Share the calculation across blocks whose relative B arrivals, budgets and coordinate changes agree. Charge a full position only once. Keep the list of missing cases independently queryable.

Track both remaining gaps and new classes per total second as occupancy increases. The critical comparison is between the first and later panels on the same destination region. Require one completely accounted region, including the cost of its last gaps. Enough total volume across other regions cannot establish coverage of this one.

## Reproducing the arithmetic

Run `python3 -B jan1-tail-layers.py` in the extracted directory. [Recorded output](jan1-tail-layers.json) includes input hashes. The final 81 rows of [input2.txt](jan1-cover/input2.txt) give exact positive B distances by edge setting. The identity contributes one additional point in the first row. [prepare.py](jan1-cover/prepare.py) documents their origin. The panel geometry and counts come from [plan.json](jan1-gpu/data/plan.json), [model.json](jan1-gpu/data/model.json), [edge-actions.txt](jan1-gpu/data/edge-actions.txt) and [pipeline.json](jan1-gpu/data/pipeline.json). The optional simpler script reads [the original summary](jan1-gpu/results.json).

These scripts count implications of the frozen records. They do not regenerate the original scrambles, prove the producer in Lean, check every witness independently, or establish a whole-puzzle runtime. No GPU was rented for this analysis.
