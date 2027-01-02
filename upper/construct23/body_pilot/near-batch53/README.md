# Near-family batch 53

The frozen selection contains rows 579, 627, 441, 443, 450, 469, 605 and
630. These had one or fourteen outstanding indexed representatives each.
The 86 targets were solved on CPU.

| Budget | New witnesses | Remaining |
|---|---:|---:|
| 3 seconds | 78 | 8 |
| 15 seconds | 5 | 3 |
| 90 seconds | 1 | 2 |
| 300 seconds | 2 | 0 |

All 86 new witnesses replay in the native and physical models. The
corresponding Round53Gaps Lean theorem compiled with only propext,
Classical.choice and Quot.sound. All eight indexed gap lists are closed.
The 86 distinct full-state symmetry orbits cover 137 oriented corners in
their fixed body frames. Counts use each body's actual stabilizer.

The saved audit finds zero overlap with the frozen local indexed bank,
three target panels and Global target11 universe. It excludes other live
ledgers. Whole-family coverage relies on the existing non-gap coverage
and completeness of the index. No global diameter claim follows.

From the repository root, verify the saved evidence with

```sh
python3 -B upper/construct23/body_pilot/near_batch.py finish
python3 -B upper/construct23/body_pilot/near_batch_audit.py
python3 -B upper/construct23/gap_certificate.py --custom 53
cd lean
LEAN_NUM_THREADS=1 lake env lean -j1 ../upper/construct23/Round53Gaps.lean
```

The first command rewrites the indexed hit file from the saved words.
The direct solver outputs and timing logs are preserved. Timeouts are
unknown distances. The search can be rerun with `near_batch_run.py`
on a fresh copy after preparing the batch and supplying the pruning
tables at the configured path. The last two 300-second retries were
run separately using `residual23/direct.py`.
