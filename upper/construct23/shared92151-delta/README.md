# Frozen 92,151 checkpoint

Input replay-92151.tsv SHA-256
`ee4ae04eaacd41dd876f88c2423009d265aa87c87504e866e1a871c0e2328a09`.
Relative to 92,139, this adds 12 distinct fixed-frame states. All 12
passed native and geometric replay, individual Lean checks, and full-site
alignment to the body/corner join. Nine holes remain, distributed by task
as 0, 1, 0, 1, 0, 1, 2, 4. The lists match the input JSON.

The bridge criteria advance the earlier residual equivalences, conditional
on checked 92020 range batches. Task 2 is complete in the replay inventory.
Task2.lean packs the 11,520 physical lanes into a family certificate.
Its large validity computation is pending kernel evaluation. Only the
surrounding proof was typechecked with that computation temporarily
abstracted. The checked delta proofs do not use Task2.lean.

Reproduce the delta comparison with
```sh
python3 upper/construct23/compare_shared92020.py replay-92151.tsv --prior upper/construct23/shared92115-delta --prior upper/construct23/shared92139-delta --out /private/tmp/fto-92151-check --geometric-every 1 --lean --lean-namespace SharedStage3Trial
```
The bridge and family generators are
emit_shared92151_bridge.py and emit_shared92151_family.py. Compile the
prior criteria, then the receipt parts, bridge parts and Criteria.lean.
No GPU or paid work was launched.
