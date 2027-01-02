# Exact costed coverage of archived entry pairs

The input contains two physically aligned entries in the same B block.
The script recovers each entry's actual solving word from its source token
and independently replays both words. The recorded relative action is
checked on all 60 sites.

Write the entries as x and xh, and a target as xg for g in the B subgroup.
If the entry costs are c and d, the two sufficient solution costs are
c + length(g) and d + length(h⁻¹g). The lengths here are shortest
B-only words. The script checks every one of the 933,120 distinct
group actions, taking the lower of those two costs. Corners and edges
identify the core and trit factors, and the full-site alignment check
ensures the two entries really lie in the same block.

For the first eight distinct recorded relative actions, both entries cost
13. Each pair covers 933,120 of 933,120 states at budget 23. At budget
21 each covers 861,203 and leaves 71,917 holes. These are exact counts
for the two supplied entry words and B-only tails. They do not establish
coverage by other words, novelty against other catalogues, or a full
selected-slice proof. The script dual-replays 16 fixed-seed target samples
per block as well as both entry words.

From `lower/h200`, run
`python3 -B center-fibers-audit/entry_pair_certificate.py --limit 8`
and compare with `center-fibers-audit/entry-pair-certificate.json`.

## Entire archived panel

All 29,988 archived rows use two 13-turn entries and have only 23
distinct relative actions. The script checked each action separately.
The aggregation independently reconstructs every entry word and checks
that the 29,988 fixed-frame B-block keys are distinct.

At budget 23 the supplied pairs cover all 27,982,402,560 positions in
these blocks. At budget 21 they cover 25,826,339,101 and leave
2,156,063,459 outside the two recorded routes. Every block has some
holes at 21, between 29,192 and 71,917. These are not necessarily
holes in the global catalogue. No comparison against the selected
center slices or historical proofs is included.

Reproduce with

```sh
python3 -B center-fibers-audit/entry_pair_certificate.py --limit 23 > /tmp/fto-actions.json
python3 -B center-fibers-audit/aggregate_entry_pairs.py
```

The first output matches `entry-pair-all-actions.json`. The second
matches `entry-pair-aggregate.json`. The aggregator reads the pinned
all-actions report and checks its input receipt hash.
