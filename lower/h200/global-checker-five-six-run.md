# Five-run target-first join and six-run control

The frozen panel is `center-fibers-audit/four-run-body-panel-manifest.json`.
Only slice 6 sample 1 and slice 23 sample 1 are used here. Both have no
four-run edge match. The corner coordinate is the lexicographic index of
the 11,520 visible solved-corner actions, as in the four-run ledgers.

## Five runs

For L R L R L write each subgroup action as core times trit. Join the
five trits by edge action using a three-plus-two index, retaining all
ties and all frames. Reject a tuple only if its minimum possible run
prices exceed the budget. The two R cores are determined up to a list by
the L-center palette equation. The three L cores obey
`s C(c) Q1 C(e) Q2 C(g) Q3 = y` on the R centers.

For each palette orbit under the 11,520-element core group H, store a
transporter t(x) from its representative and the representative's
stabilizer. For a choice c and g, the middle e exists precisely when
`z = s C(c) Q1` and `w = y Q3^-1 C(g)^-1 Q2^-1` share an orbit.
All choices are `t(z)^-1 h t(w)` for h in that stabilizer. This follows
by multiplying the transporter identities. Use actual subgroup distances
for all five factors, combine with the two-core list, and price before
computing corners. The corner product and frame determine one visible
corner. Keep its cheapest route. The code checks orbit-stabilizer sizes
and the injectivity used in the two-core lookup.

| Slice | ≤21 distinct corners | ≤23 distinct corners | ≤23 holes |
| --- | ---: | ---: | ---: |
| 6 | 123 | 2,239 | 9,281 |
| 23 | 89 | 2,311 | 9,209 |

These are exact for the five-run grammar and the selected fixed bodies,
using both starting sides and all frames. The input bodies are selected
controls, not a representative global sample. All 4,550 retained
words dual-replay. A separate depth-four full-state BFS control and
planted positives pass. Pi also independently checked shallow membership
through depth five in `center-fibers-audit/FIVE_RUN_SHALLOW_CONTROL.md`.
The full two-body run took 60.444s locally, including 4.162s setup,
28.102s target scans, controls and replay. The earlier projection-only
preflight took 30.39s. It is an upper bound on factorizations, not solves.

## Six runs

For L R L R L R each center side has three cores, with interposed
opposite trits. The same transporter identity applies independently to
both sides. The resulting priced triples are joined by total cost and
the corner product. This is a compositional exact join for a *fixed*
frame and trit tuple, not an exhaustive six-run result.

The three-plus-three edge preflight found the following counts with
trit-conditioned minimum run prices ≤23. Every edge match is retained.

| Slice | Order 0 tuples | Order 1 tuples | Distinct projection keys, orders 0/1 |
| --- | ---: | ---: | --- |
| 6 | 13,704 | 13,746 | 10,338+10,338 / 11,220+11,520 |
| 23 | 13,746 | 13,259 | 11,520+11,220 / 10,871+10,769 |

A direct two-side palette scan requires 23,040 initial entries per
tuple. Even caching by frame and opposing trits leaves roughly
238–262 million initial entries per order and body. This is a workload
estimate for this algorithm, not a lower bound on all algorithms.
The preflight took 8.164s for the two bodies.

The bounded control selected the cheapest edge lower bound per order
and body, breaking ties lexicographically. At ≤23 it found two corners
on slice 6 and one on slice 23. Both slice-6 corners were already in
the five-run ledger; the slice-23 corner was new relative to that ledger.
No additions at ≤21. The control took 39.532s including 4.670s setup.
All three words and both planted controls passed independent replay.
The remaining edge tuples were not searched. No global novelty is claimed.

## Reproduction

From `lower/h200` run

```sh
python3 global_checker_five_run_preflight.py > results/global-checker-five-run-preflight.json
python3 global_checker_five_run_join.py > results/global-checker-five-run-join.json
python3 global_checker_five_run_audit.py > results/global-checker-five-run-audit.json
python3 global_checker_six_run_preflight.py > results/global-checker-six-run-preflight.json
python3 global_checker_six_run_control.py > results/global-checker-six-run-control.json
python3 global_checker_six_run_audit.py > results/global-checker-six-run-audit.json
```

The join scripts also write compressed corner-indexed ledgers. JSON
records give their uncompressed SHA-256 hashes. Native computation
and physical replay are separate from a Lean proof. The global run-count
bound is in `global-checker-run-capacity.md`.
