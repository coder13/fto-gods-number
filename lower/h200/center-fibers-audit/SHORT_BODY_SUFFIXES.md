# Exhaustive short body-preserving suffixes

The cheapest known witness on each of the 48 frozen bodies costs between 18 and 22 turns. A suffix that preserves that body and extends any named witness within 23 can therefore cost at most five turns.

We enumerated all physical words through five turns, omitting consecutive turns of the same face. This is complete for distinct actions within the bound because a face turn has order three and such a pair can be shortened. The search visited 661,937 words including the empty word. The exact counts by length are in `short-body-suffixes.json`. There were 193 distinct permutations fixing the edge sites. On any one tested body, at most three distinct corner actions also fixed all center colors. Applying the resulting priced suffixes to the named witness ledger added no ≤23 states and shortened no witnesses.

This rules out body-preserving suffixes as an improvement to this particular ledger. It leaves body-changing routes, unknown cheaper seeds and longer paths from such seeds open. No full-slice or global distance bound follows.

From the repository root run

```sh
python3 lower/h200/center-fibers-audit/short_body_suffixes.py > /tmp/short-body-suffixes.json
```

Compare with `short-body-suffixes.json`. The script writes and dual-replays any improved witnesses.
