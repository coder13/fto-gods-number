# Checking both ends of a 23-turn scramble

For a legal state X with a solution of length 23, append one turn to
a scramble from solved to X. Undoing the added turn proves a 24-turn
upper bound. If X has a solution of length 22, the child already has
one of length 23. If a child really requires 24, X must require 23.

[Lean proves](../../lean/Fto/Lower/Extend23.lean) a converse that makes
this useful in both directions. If some position lies outside the ball
of radius 23, take the first point outside it along a legal path from
solved. Its predecessor has exact distance 23, and this point has exact
distance 24. For a universal upper bound we would have to cover **all**
such predecessors or prove an equivalent covering result.

We also prepend a turn to the scramble. This gives a separate 24-turn
path. A shortcut to X need not transport to this endpoint. Paths that
agree on the coloured state may permute like-coloured centres differently.
All exclusions of candidates from this search use replayed positive
solutions for the actual endpoints. Symmetry deduplication uses all
60 native sites. A miss means only that the endpoint remains in the queue.

## Running the checks

Run from the repository root. Output directories must be new.

```sh
bash lower/h200/verify_extensions.sh
python3 -B lower/h200/extend23.py --six --out data/lower/trial
upper/target/release/target-cpu --in-memory 2 55 < data/lower/trial/solver.in > data/lower/quick.tsv
python3 -B lower/h200/extend23.py --six --cpu data/lower/quick.tsv --out data/lower/next
python3 -B lower/h200/extend23_candidate.py data/lower/next/pending.tsv 0 > data/lower/Pending.lean
(cd lean && lake env lean ../data/lower/Pending.lean)
```

The CPU screen is optional. Its time limit is per input in milliseconds.
Use the existing target-cpu binary or build it with
`cargo build --release --manifest-path upper/Cargo.toml --bin target-cpu`.
The final two commands require at least one pending row. They prove the
legality and upper bound of a candidate and state the missing premise.

* `--parents` takes label and native hex scramble, tab-separated.
  The bundled inputs A and B are transcribed from the two playable
  scrambles in the parallel review. A is the physical sequence
  `BL' B U R U BL BR L BL L B R' U B D BL L U' F D' L BL U`.
* `--ledger` takes one gzip FTO1 ledger in sorted corner order. The
  solved frame of each supplied solution is rotated back to frame zero.
  All 11,520 rows are checked. Only length-23 rows generate extensions.
* `--six` uses the frozen 728-word order-six set. Each repeatable
  `--bank` accepts a tab-separated native state hex and solution hex.
  Each `--cpu` accepts physical sticker strings and move names.
* `closed.tsv` and `pending.tsv` list parent label, side, native move,
  scramble, state and solution. Pending rows carry the 24-turn inverse
  path. Closed rows carry a verified word through 23. The pending list
  keeps one row per orbit. The solver input follows the same order.
* `aligned.tsv` and `aligned.in` select only pending rows whose
  24 corner stickers match one of the 12 solved frames. These rows
  are also in the complete pending queue. Count them only once.

## What the tests establish

A and B give 64 paths and 21 symmetry classes. Direct reductions solve
40 paths. The parallel review supplied the 15 extra solutions needed
for the rest. The [generated theorem](../../lean/Fto/Examples/Extend23.lean)
checks both sides and all 16 moves for each input directly, with no
assumption that either parent is optimal.

The [corner census](corner_layers.py) assigns all 11,520 corner rows a
distance to the 12 solved frames by breadth-first search. It checks
invariance under 576 actions and multiplies fixed corner counts by fixed
edge and centre counts in Burnside's formula. There are 960 relative
corner patterns. The aligned pattern alone has 681,600,119,607,728,040
full-state orbits. This is a search priority, never a completeness rule.

The [order-six replay](extend23_audit.py) also checks the supplied words
in the native and physical models. It feeds distinct positive endpoints
to Lean in batches. These exploratory results can overlap the existing
census and are accounted for separately. A negative conclusion would
need the outstanding hypotheses of `Extend23.certify` or another
complete exclusion proof.

## Frozen order-six experiment

The [report](results/extend23/six-report.json) records 340 length-23
paths, 10,880 extensions, 5,576 distinct symmetry classes, and 4,208
classes without immediate shortcuts. The two-thread, 55 ms screen
returned 752 verified solutions. The five aligned starts all survived
this pass. We gave each up to 20 seconds with three threads. The
last five rows of [the witness bank](results/extend23/six-bank.tsv)
are these five replies in input order. The following table uses the
zero-based index before either CPU pass.

| Queue index | Parent | End changed | Native turn | Verified solution length |
|---:|---:|---|---|---:|
| 538 | 385 | End | 6 | 23 |
| 544 | 385 | Start | 6 | 22 |
| 547 | 385 | Start | 9 | 23 |
| 597 | 408 | End | 2 | 21 |
| 601 | 408 | Start | 2 | 23 |

The 757 replies and 21 more classes closed by same-face shortcuts
leave 3,430 classes open. The bank and deterministic replay are the
evidence. Timed attempts can return different solutions or no answer.
Replaying the bank checks 5,560 distinct positive starts in three Lean
blocks. Counting paths gives 5,602 because some starts recur.

[The alignment proof](../../lean/Fto/Lower/CornerBoundary.lean) shows that
changing either end of an aligned scramble by one turn breaks alignment.
Conversely, an aligned state at exact distance 24 has a neighbour at
exact distance 23 whose corners are one turn from alignment.
[The two-turn example](../../lean/Fto/Lower/CornerCriterion.lean)
shows why the converse inference from alignment to large distance fails.
