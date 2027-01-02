# Indexed family 658 closure

The pinned `global-return-gaps.tsv` row 658 lists 67 canonical corner
representatives. Fifteen already had local receipts. The remaining 52
were solved on CPU, 33 in the 3-second pass and 19 in the 15-second
retry. All 67 words replay in the native and physical models. The body
stabilizer has order one, so the 52 additions are 52 fixed-body
oriented corners and 52 full-state symmetry orbits.

`../../round52_hits.tsv` stores the new indexed words. The corresponding
`../../Round52Gaps.lean` compiled with only propext, Classical.choice and
Quot.sound. This closes the **indexed gap list** for row 658. The conclusion
that the whole family is covered also relies on correctness and completeness
of the existing gap index and its non-gap coverage. It does not establish a
global 23-turn bound.

The new keys have zero overlap with the frozen local indexed bank, the three
frozen target panels, the frozen Global target11 universe, and the listed
complete-body inventories. Live external ledgers are outside this audit.

From the repository root, check the saved evidence with

```sh
python3 -B upper/construct23/body_pilot/row658_finish.py
python3 -B upper/construct23/body_pilot/row658_audit.py
python3 -B upper/construct23/gap_certificate.py --custom 52
cd lean
LEAN_NUM_THREADS=1 lake env lean -j1 ../upper/construct23/Round52Gaps.lean
```

The saved target and solution files suffice for verification. To rerun
search, use `residual23/direct.py` with the frozen `targets.tsv` and a fresh
output path, the project's `target-cpu` binary and pruning tables.
Timeouts have no distance-exclusion meaning.
