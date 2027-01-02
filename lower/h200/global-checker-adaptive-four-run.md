# Target-first four-run membership

This is a restricted certificate algorithm, not a diameter proof. It takes a
fixed edge and center body, and recovers all corner coordinates reachable from
a goal frame by either A* B* A* B* or B* A* B* A* within the charged budget.
The stars permit empty runs. Each run is charged its exact shortest distance
in the corresponding labelled checkerboard subgroup. All 12 goal frames are
considered. The output gives a minimum-priced factorization and solving word
for each covered corner, and marks all other coordinates explicitly.

## Recovery and costs

Write each run as C(c) T(i), where C has 11,520 actions and T has 81.
The core and trit actions have disjoint labelled supports. For an order
L R L R, the four trits i,j,k,l determine the edges. For each frame, join
the 81² left-pair products against inverses of the 81² right-pair products,
keeping all ties. Discard a tuple only when the sum of its four minimum
trit-conditioned prices exceeds the budget.

On the R-center sites the remaining equation is
s C_L(c) T_R(j) C_L(e) T_R(l) = y. For each e, pull y back through the
last three factors and look up c in the 11,520-entry core palette index.
On the L-center sites the equation is
s T_L(i) C_R(d) T_L(k) C_R(f) = y. Index the palettes after
T_L(i) C_R(d); for each f pull y back through C_R(f) and T_L(k).
Combine the two lists of core pairs and charge all four actual subgroup
distances. The corner action is the product of the four cores. Apply the
frame, retain the cheapest result at each visible corner, and replay the
inverse word in the native and independent sticker models.

The equations follow by restricting the product to disjoint site sets.
Edges, both center palettes, and corners exhaust the visible state. Keeping
all matches and checking actual prices makes the test complete for this
language, under the checked core/trit factorization. It does not exclude
words with more than four runs. For any target the edge join has at most
12·81³ tuples per order, since three trits and the edge action determine
the fourth uniquely when it exists. For each surviving tuple the two
palette scans take O(11,520) lookups each after indexing. The finite audit
checks that the core images of the relevant solved palettes are injective
for every initial trit in both orders, so each pair list has at most
11,520 entries. Combining them costs at most 11,520² price checks per tuple.
This is a worst-case bound, not the measured work on arbitrary bodies.

## Selected body

The input is physical_samples[0] of
`results/global-checker-four-run-compressed.json`, in selected slice 6,
side 0. The body is recorded in both budget JSON files. Corners are indexed
by lexicographically sorted visible corner strings of the 11,520 core
actions on solved. The legal-product premise is used for the full corner
coordinate; positive entries additionally have physical replay receipts.

* At ≤21, 60 and 365 corners match the two orders, with 2 shared.
  The union is 423/11,520, leaving 11,097.
* At ≤23, 243 and 924 match, with 20 shared.
  The union is 1,147/11,520, leaving 10,373.
* Both budgets have 5 and 6 edge-compatible tuples respectively across
  the two orders, including all frames. There are 1,121 charged products
  at 21 and 2,260 at 23 before corner deduplication. The 423 entries at
  21 have the same minimum prices at 23.
* The independent depth-four full-state BFS control visits 37,665 states
  and agrees with the factorized result. Planted positive controls pass
  in both orders. Every retained word in both ledgers passes dual replay.

The ≤21 and ≤23 runs each took about 6 seconds end to end locally,
including setup, shallow control and replay. Their target scans took
about 0.75 seconds each. The separate audit took about 2.2 seconds.
These costs are for one body. The three-run A·middle≤2·B / reverse
baseline covered zero corners at ≤21 on this same body.

This body refutes a universal four-run ≤21 or ≤23 certificate for the
selected slice, conditional on the legal-product premise and the
factorization. It is not a distance-24 witness. Other interleavings may
solve every remaining corner. No novelty against historical partial
catalogues or global coverage is claimed.

## Reproduction

From `lower/h200` run

```sh
python3 global_checker_adaptive_body.py > results/global-checker-adaptive-body.json
python3 global_checker_adaptive_four_run.py --budget 21 > results/global-checker-adaptive-four-run-21.json
python3 global_checker_adaptive_four_run.py --budget 23 > results/global-checker-adaptive-four-run-23.json
python3 global_checker_adaptive_four_run_audit.py > results/global-checker-adaptive-four-run-audit.json
```

The first command also writes its compressed baseline ledger. Each
four-run ledger has one row per corner. A positive row contains index,
cost, order, factor indices, and solving word. A negative row marks the
restricted language only. JSON records hash the uncompressed ledger.
The audit independently decodes and physically replays the words, checks
budget nesting, and checks the finite palette injectivity condition.
The computation is native Python with dual replay. No Lean theorem of
the complete algorithm or global coverage is asserted.
