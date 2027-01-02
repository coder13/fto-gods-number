# Boundary transfer experiments

The frozen source list in [transfer_sources.tsv](transfer_sources.tsv) identifies
59 fully verified family ledgers by their uncompressed SHA-256 hashes. The
native transfer moves one, two, or three face turns away from each source
state, simplifies the return word, and transports the word to the canonical
body and corner representative. Only words of at most 23 turns are offered.
Every saved positive is independently replayed in the native and physical
models and in Lean.

From the repository root, use a fresh scratch directory for each command.

```sh
python3 -B upper/construct23/family_transfer.py /private/tmp/fto-transfer-14
python3 -B upper/construct23/family_transfer.py /private/tmp/fto-transfer-15 --individual
python3 -B upper/construct23/family_transfer.py /private/tmp/fto-transfer-16 --two
python3 -B upper/construct23/family_transfer.py /private/tmp/fto-transfer-17 --two --individual
python3 -B upper/construct23/family_transfer.py /private/tmp/fto-transfer-18 --wide --individual
python3 -B upper/construct23/family_transfer.py /private/tmp/fto-transfer-19 --wide --two --individual
python3 -B upper/construct23/family_transfer.py /private/tmp/fto-transfer-20 --wide --three
```

The script uses only earlier numbered hit files for its baseline. Individual
mode additionally uses the earlier explicit gap receipts. Wide mode permits
commuting a turn through the entire commuting prefix before combining
same-face turns. Two- and three-turn modes exclude consecutive turns on the
same face and require each intermediate return word to fit the budget.
The search is therefore incomplete even within these boundary distances.

| Round | New canonical gap entries | Rows touched | New fixed-body oriented corners |
|---|---:|---:|---:|
| 14 | 23 | 6 | 36 |
| 15 | 0 | 0 | 0 |
| 16 | 133 | 33 | 133 |
| 17 | 0 | 0 | 0 |
| 18 | 0 | 0 | 0 |
| 19 | 0 | 0 | 0 |
| 20 | 7 | 2 | 7 |

None of these rounds completed a further family. Counts are incremental
against the frozen panel and the earlier listed receipt banks. They do not
measure global coverage. Zero-result rounds have no hit file. Native and
physical replay are performed by the script. To verify a nonempty round,
run the following for its number N, then check the checked-in Lean source.

```sh
python3 -B upper/construct23/gap_certificate.py --custom N
cd lean
lake env lean -j1 ../upper/construct23/RoundNGaps.lean
```

The family bundle records complete families separately. Its manifest and
compressed ledgers include subsequent targeted positive searches. Full-family
verification uses `family_proofs.py --check` from the Lean environment.

## Later families and targeted searches

The three additional ledgers for rows 383, 578 and 657 were used in a
separate frozen-source transfer.

```sh
python3 -B upper/construct23/family_transfer.py /private/tmp/fto-transfer-27 --wide --three --new-families
```

This added two canonical entries and closed no family. The source hashes are
in [transfer_sources_new.tsv](transfer_sources_new.tsv). Round 27 was
replayed in Lean. Targeted CPU searches and physical replay subsequently
completed rows 578, 657, 383 and 575. The final missing entry in row 575
required a 300-second budget. A separate six-orientation retry found no
solution in its allotted budgets. Those timeouts carry no exclusion credit.

The bundle now contains 63 distinct complete bodies, with 725,760
fixed-body corner rows in total. Each bundle entry has a native and physical
replay and a Lean kernel-checked family theorem. The 5 direct closures in
the frozen gap index are separate. This is partial coverage of the indexed
families and does not establish a global 23-turn bound.

## Further targeted certificates

Rows 319, 372, 275, 273, 337, 284, 340, 348, 369, 385, 400, 401,
527, 591, 378, 405, 613 and 615 were completed by positive-only CPU
search and full-family reconstruction. Rows 372, 378 and 405 required
additional archive-reconstruction words. The 90 supplemental words are in
`repair_words.tsv` and are covered by the full-family kernel checks.

The `--partial-only` option of `family_proofs.py` writes explicit question
marks for unavailable words in scratch ledgers. These can be passed to
`repair_families.py` for positive-only search. A timeout is unknown.
Run the normal full-family check after incorporating any repairs.

The bundle contains 81 distinct bodies and 933,120 fixed-body corner rows.
The original five direct closures remain separate. Individual search budgets
and exact positive words are preserved in the numbered receipts.

## Bounded batch search

`batch_families.py` selects indexed families with a specified number of
remaining canonical gaps, runs the positive-only solver, checks the saved
words in Lean, and attempts full-family reconstruction and repair. It
preserves unknowns and grants family credit only after a full kernel check.

```sh
FTO_TABLES=/path/to/pruning-tables python3 -B upper/construct23/batch_families.py /private/tmp/fto-batch-new --batches 2 --size 4 --gaps 11
```

Run from the repository root with Lean and Lake on PATH. Use a fresh scratch
directory. This command writes new numbered receipts and updates the bundle
and repair ledger. The solver's 15-second limit is per target.
