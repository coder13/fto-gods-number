# Frozen 92,115 checkpoint delta

The input replay-92115.tsv has SHA-256
`a8b8d97325d589ccfd47d0745be87bb2ec8f0e7b418985ade2d4d5ef444ab2ca`.
Compared with shared92020-audit, it adds 95 distinct fixed-frame states.
All 95 new words passed native and independent geometric replay and
individual Lean checks. The 45 remaining full states are in holes.tsv.
All eight missing-rank lists match replay-92115.json. No symmetry or
whole-puzzle novelty is claimed.

Reproduce with
```sh
python3 upper/construct23/compare_shared92020.py replay-92115.tsv --out /private/tmp/fto-92115-check --geometric-every 1 --lean
```
Then check each generated lean/Part*.lean with the repository Lean
environment. The input TSV is held by the coordinator. The audit records
hashes for the emitted Lean files and the fixed-frame outputs.

## Formal linkage

All 95 receipts have also been linked in Lean to their exact
`join body (corner rank)` states. Each bridge checks full site equality.
`bridge/Criteria.lean` proves the exact remaining-list filter and
the residual equivalence for each body, assuming a list of checked
92020 RangeBatch certificates with the prescribed shape. The complete
92020 range lists have not been kernel checked here. Task 0 has its
separate full-body proof in shared92020-audit/proof0.

`emit_shared92115_bridge.py` regenerates the bridges and criteria.
Compile Shared92020Masks and Shared92020Glue from the earlier snapshot,
then compile each lean/PartN.lean as SharedPartN.olean and each
bridge/BridgePartN.lean as BridgePartN.olean, in order. Finally check
bridge/Criteria.lean. All 16 receipt parts, 16 bridge parts and Criteria
passed locally with one Lean thread. No GPU was launched.
