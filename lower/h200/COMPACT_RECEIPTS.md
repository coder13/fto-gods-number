# Compact receipt backup

The optional `runpod_compact_pull.py` observes an existing pod and stores new
immutable receipts in a compressed SQLite database under the snapshot directory.
It leaves existing loose receipts untouched and never stops or deletes a pod.
Use the same manifest, pod, name and destination as the original copier.
Only one copier may write to a destination at a time.

```sh
python3 -B lower/h200/runpod_compact_pull.py MANIFEST POD NAME SNAPSHOT
python3 -B lower/h200/compact_ingest.py --snapshot SNAPSHOT \
  --seeds SEEDS_TAR_GZ --results lower/h200/results/runpod-a40
```

The final exit marker is copied only after comparing the receipt hashes against
the pod. The ingestion command materializes one family at a time in a temporary
directory and uses the existing two-model ledger verifier. The compressed
database is a backup of the receipts, not a negative-search certificate.
Keep the original copier running until any replacement is ready. Stop only the
identified local copier when switching. Pod guards and search workers remain
untouched.

Run `python3 -B lower/h200/compact_pull_test.py` for the offline checks.
