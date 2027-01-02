# Batch receipt reconciliation

`batch_receipts.py` accepts a frozen coordinator JSON union with full states,
row/corner coordinates, canonical hashes, words and goal frames. It rebuilds
each state, checks its symmetry key and both replay models, and rejects
duplicate keys. Repeated `--baseline` arguments add independently replayed
unions to the comparison.

The named inventory comparison uses complete physical states under all
project symmetries, plus the pinned complete-body and residual inventories.
It records hashes and individual matches. A missing match only establishes
freshness against those named inputs. Historical partial inventories may
still overlap.

Example from the repository root

```sh
python3 upper/construct23/batch_receipts.py \
  upper/construct23/lift118-audit/join118.json \
  --baseline upper/construct23/lift102-audit/join102.json \
  --sha256 8a91578a43cd8622c1fc019e60339f2a17986cdd30bcaee4f15de7f6496de978 \
  --out /private/tmp/fto-batch-example --lean --check-lean
```

Choose a new output directory when emitting Lean. The checker uses one
thread and the existing Lean 4.37.1 toolchain. It emits certificates only for
the fresh subset. The 118/102 example reproduced 16 fresh witnesses and
kernel-checked their three generated files. The existing versioned audits
retain all original receipts and provenance.
