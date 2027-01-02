# Shared priced trit join on slice 12

For each of the five saved positive bodies, fix the goal frame, run
order and exact run prices. Vary every trit in runs priced at most q,
while retaining the other trits. All compatible core actions remain
available at the exact run price. This permits changes to the selected
literal side during the route.

Split the variable positions to minimize the sum of the two raw
half-products. Bucket the left edge products, then query with the
inverse right product and the target edge product. Keep all trit
schedules in a matching bucket. For each schedule, independently
filter A-core assignments on B centers and B-core assignments on A
centers. Join the passes, deduplicate full corners and replay witnesses.

| Body | q=1 half sizes | Edge schedules | Corners | q=2 half sizes | Edge schedules | Corners |
| --- | --- | ---: | ---: | --- | ---: | ---: |
| B04 | 4,096 / 4,096 | 1 | 1 | 12,288 / 32,768 | 2 | 1 |
| B06 | 512 / 512 | 1 | 1 | 884,736 / 98,304 | — | — |
| B09 | 4,096 / 4,096 | 2 | 1 | 884,736 / 262,144 | — | — |
| B0a | 512 / 4,096 | 1 | 1 | 12,288 / 98,304 | 4 | 1 |
| B0d | 64 / 64 | 1 | 1 | 294,912 / 110,592 | — | — |

The cap is 100,000 raw tuples per half and 100,000 side assignments
or joined pairs per body. Dashes denote unsearched cases over the
half cap. All completed cases retain only their original corner.
Their replayed words change the selected side at 10–12 run boundaries.
These five bodies are in T minus the B03 orbit. The test supplies no
new corners or full blocks.

For a larger family, sum the center-pass products over all matching
edge schedules. This upper bounds distinct corners before dedup.
A full body needs 11,520 corners. A count below that threshold is a
stop gate for the specified family. Counts above it still require
full-site union and replay. The cost of building the edge buckets and
all visited center assignments must be charged.

Run `python3 -B global_checker_cheap_trit_join.py PATH 1` and
`python3 -B global_checker_cheap_trit_join.py PATH 2` in lower/h200.
PATH points to the review's B-selected-positive.tsv with B03.tsv
beside it. The script cross-checks a three-position edge join against
direct enumeration. Exact output is in
results/global-checker-cheap-trit-join-{1,2}.json. The observed
five-body result does not bound all possible trit schedules.
