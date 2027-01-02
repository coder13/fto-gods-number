# CPU benchmark of symmetry-reduced family coverage

## Result

**A complete 4–5 month proof is still unsubstantiated.** Three CPU tests credited
15.25–20.94 trillion distinct project symmetry classes per selected edge, using
a conservative symbolic seven-turn checkerboard expansion. The tests took
53–73 seconds each on this machine, including source replay, ownership
accounting and independent sample checks. The scoped rate was 0.266–0.288
trillion classes per second.

At those rates a straight-line calculation gives roughly **72–78 years on this
machine** for the 654,336,112,126,691,174,304-class census. This is an illustrative
volume calculation only. The tests do not establish enough disjoint cases to
finish, and they do not price the final gaps. The measured CPU rate cannot be
used as an A40 rate. There is no defensible full-proof completion time yet.

Four and five 30-day months require 63.11 and 50.49 trillion new classes per
second, respectively. The earlier A40 run measured a different, one-owner
accounting method and exhausted its fresh-edge inventory. Its 9.83–10.93 month
linear projections were also unsupported as full-proof estimates.

## Measurements

| Source fold | Destination edge | Scalar-replayed tokens | Distinct states at the edge | Distinct B orbits | Scoped class lower bound | Wall seconds |
|---|---:|---:|---:|---:|---:|---:|
| 0–71 | 16136 | 98,600,516 | 77,113,843 | 73,772,967 | 20,943,260,055,696 | 73.03 |
| 72–143 | 56290 | 67,941,587 | 55,682,561 | 53,712,408 | 15,248,308,082,304 | 53.01 |
| 156–215 | 295582 | 81,052,860 | 65,082,269 | 60,316,932 | 17,123,253,191,616 | 64.35 |

Wall time includes the native benchmark and independent replay of deterministic
samples. Input source lists are frozen artifacts from the earlier A40 run.
Producing those lists, compiling code, checking every implicit expanded state
independently, and merging against the full historical inventory are outside
these timings. Peak native RSS was approximately 3.4–3.6 GB in the three runs.

Each fold selected the first canonical edge with four distinct source lists
under the fixed one-to-three-turn tail policy. Selection used edge incidence
only. These are rare, deliberately eligible examples, not a random sample of
all puzzle states. No claim of novelty against the entire project ledger is
made. The folds are reported separately because their expanded sets have not
been globally reconciled.

## What was counted

1. Generate and scalar-replay every source token. Transport it to the same
   free edge and compare lossless corner and center keys. Each entrance costs
   at most 16 turns.
2. Split the B checkerboard action into a corner/other-center factor of size
   11,520 and an edge/B-center factor of size 81. Check the factors' projections
   and normalize each entrance by the unique corner action taking it home.
   Different normalized center keys at the same edge cannot belong to the
   same B orbit.
3. Enumerate the 283,888 B permutations through depth seven. Their 81 raw
   destination edges have 81 distinct free project edge classes in each
   tested case. Within one B orbit, those permutations yield distinct full
   states. Distinct B orbits cannot intersect. Thus one entrance per normalized
   key certifies at least 283,888 project classes through 23 turns.
4. Replay 56 deterministic entrances per fold in the independent 60-site and
   72-sticker models. An additional depth-seven continuation was independently
   checked for each sample. Scalar normalization controls test all eight
   B-core generators on regularly spaced rows. Direct enumeration of the
   56-entrance sample unions also bounds the symbolic count from above.

This is a scoped lower bound on covered classes. Several entrances in the same
B orbit can cover more than one ball. Nonfree edges, cross-fold overlap,
historical overlap, supply of future entrances and the final uncovered states
remain open.

## Reproduce

From the workspace root, using the saved model and source list in
`a40-sustained`

```sh
c++ -O3 -std=c++17 -pthread family-coverage-benchmark/repeated_family.cpp -o family-coverage-benchmark/repeated_family_norm
python3 family-coverage-benchmark/run_normalized.py
python3 family-coverage-benchmark/summarize.py
```

The saved selection files, full per-source measurements, replay receipts and
small exact-union audits are in the `norm-*` and `fold*` directories.
The [summary](cpu-family-summary.json) records the calculations and result hashes.
