# Paired-corner receipts

The seven records in `verified.json` and three in `joint-verified.json`
were supplied by independent audits. The local importer reconstructs
each 60-site state from the indexed body and corner, checks its full
576-action canonical hash, and replays the word in both models.

All ten are distinct from each other and the four symbolic rewrite
targets. The named indexed hit, repair and completed-body files through
stage 282 contain no matches. Historical partial inventories remain
unreconciled. The Lean files certify the ten full-state solutions.

```sh
python3 -B upper/construct23/paired_receipts.py --output /tmp/fto-paired
python3 -B upper/construct23/paired_receipts.py --joint --output /tmp/fto-joint
cd lean
lake env lean -j1 ../upper/construct23/PairedReceipts.lean
lake env lean -j1 ../upper/construct23/JointReceipts.lean
```

The [live audit](live-audit.json) and [joint live audit](joint-live-audit.json) reran the named inventory check. All ten witnesses were already formalized in this repository, so the rerun adds zero new receipts. Unnamed historical partial inventories remain unaccounted for.
