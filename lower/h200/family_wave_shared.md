# Finding shared corner requests without reading the answers

A short prefix can replace several missing rows from different families
by one request with a tighter budget. The reference data contains two
snapshots. The earlier one tests whether such sharing can be found. The
later one tests whether the saved work leads to more completed families
on a different set of bodies.

## Selection

The [scheduler](family_wave_shared.cpp) uses a fixed split on the low
bit of the first SHA-256 byte of the 36-byte canonical body. Zero selects
the training set. For each family, take one shortest route of up to D
turns to every reachable known complete body, using only complete bodies
after the first step. Completion through 23 makes a body eligible for
consideration. A fresh solution through 23 − D is still needed for any
projected corner without a sufficiently short answer.

Each arc carries a turn and a symmetry taking its endpoint into canonical
form. For each candidate destination, map the missing corner representatives
through the chosen paths. Merge corners related by symmetries fixing the
destination. Rank by training families served per distinct requested row,
breaking ties by larger training coverage and then input order. The rank
does not use the test rows, known solutions, or an estimate of the cost
of finding a shorter solution. The scorer ignores candidates reached by
fewer than two training families.

The [verifier](family_wave_shared.py) expands each successful solution by
destination symmetries, reverses the transports and prepends the actual
turns. Every lifted solution must pass both native and physical replay.
Completion here means that all missing representatives recorded in the
input have answers. It relies on the original archive for the other rows.
The test does not certify that the original gap masks were complete.

## Held-out results

The [first snapshot · local file](../../docs/research/local-data.tsv#L308) has 1,389
near-complete families and [1,815 complete bodies · local file](../../docs/research/local-data.tsv#L307).
At D = 3 the scheduler selected the one-turn neighbour of solved from
366 training families and 23,364 missing representatives. There were
22 distinct requests at budget 20. The held-out 360 families in this
neighbourhood had 22,980 representatives, all served by the same 22
requests. The other families are outside that selected neighbourhood.

The [saved evidence](results/family-wave/shared-evidence.tsv) contains
13 previously available solutions and nine from the
[neighbour search](GLOBAL_RETURNS.md). The scheduler sees those solutions
only after selection. A control rebuilding the bank with
`global_return_seam.py` and replaying all projected answers took 3.30 s
on the Mac. Using the frozen 22 answers took 2.32 s. These are replay
times. The original cost of solving the nine cases is excluded. All
726 families were already in the second snapshot, so this replay earns
zero new completions.

Removing [the 726 rows](results/family-wave/shared-removed.txt) by
zero-based line number and adding their bodies to the completed list
reconstructs the later files byte for byte. This leaves 663 candidates
and 2,541 complete families. The highest ranked two-turn request now
combines nine representatives from six training bodies. A single
21-turn answer would also cover six representatives across five held-out
bodies. The one-turn alternative needs two 22-turn answers. All three
tests use the same five held-out bodies.

| Approach | Requests | Setup, s | Solver, s | Total, s | Additional complete families |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct through 23 | 6 | 0.56 | 31.09 | 31.66 | 0 |
| One shared turn | 2 | 0.56 | 30.77 | 31.34 | 0 |
| Two shared turns | 1 | 0.66 | 31.21 | 31.87 | 0 |

[Timing record and exact inputs](results/family-wave/shared-benchmark.json).
The three methods ran sequentially, each with two CPU threads and 30
seconds of total search allowance divided evenly among its requests.
Setup includes the same scheduler pass on all methods to select the
comparison set. Solver time includes startup and loading the same local
tables. Total time includes input conversion and result checks. No
solution was returned, so there was no additional successful replay
cost in these three trials. Compilation and common one-time model
serialization are excluded. Observed new families per compute-hour
were zero throughout. A capped miss says nothing about minimum distance.

## Run

From `lower/h200`, the first command needs only Python and C++17.
It checks the historical replay digest, family sets and projected requests.
For timed searches, first build the existing release target CPU worker
in `upper` and provide its two pruning tables. The helper build reads
the existing release libraries and compiles variants with limits of
21, 22 and 23, leaving the worker unchanged. Use a new output directory.

```sh
python3 -B family_wave_shared.py
(cd ../../upper && cargo build --locked --release --bin target-cpu)
python3 -B family_wave_helpers.py ../../data/family-helpers
python3 -B family_wave_shared.py --helpers ../../data/family-helpers --controls
python3 -B family_wave_shared.py --helpers ../../data/family-helpers --ms 30000
```

The default table path is `../../data/upper/local-tables`. Use
`--tables` to override it. The controls independently compare the
72-sticker conversion on 100 deterministic scrambles and require a
verified short solution from each helper.
