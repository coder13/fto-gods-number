# Boundary 1 unrestricted 21-turn decision

The fixed-side 2+21 proposal requires a 21-turn solution for every selected target. Boundary 1 is one specific target. The stored case is a paired-symmetry image of the original slice-12 boundary state, with a dual-checked 25-turn scramble. A ≤21 witness settles this target positively. A complete disjoint join gives a conditional native exclusion for this target and defeats that particular fixed-side proposal. Neither outcome proves the global 23-turn upper bound.

The native 10+11 join uses all 48 normalized target orientations and all 416,888 edge buckets. The driver splits the bucket range into 16 contiguous shards, runs two CPU threads per shard, checks receipts, and merges only after complete disjoint coverage. The six-hour cap includes archived shard wall times on resume. A timeout or partial shard is unknown. No paid compute is used.

The preflight sampled 32 stratified buckets in 15.16 seconds all-in, including setup and verification. Its 0.715-second native join does not certify absence. The full run can be much slower and is being checkpointed.

From the repository root

```sh
python3 -B lower/h200/center-fibers-audit/boundary1/preflight.py
python3 -B lower/h200/center-fibers-audit/boundary1/run_decision.py --execute
python3 -B lower/h200/center-fibers-audit/boundary1/audit_archive.py
```

The first command reruns the bounded sample. The second starts or resumes the full local decision. The third independently checks archived hashes, disjoint bucket coverage and the global arrival masses. Its result remains conditional on the native search and model. Native shard directories are retained in the system temporary directory for the driver's final merge. Compressed bucket receipts and logs are archived under `shards/`. Do not run a second driver while the first holds its lock.

## Result

The native search found a 21-turn witness in shard 02 after 57,324 disjoint buckets across the three shards. The run stopped on the witness. The remaining buckets were not searched. `mapped-witness.json` records the original slice-12 state, the inverse symmetry transport and its 21-turn solution `da0b857dc356739349638`. Both representations replay in the 60-site and 72-sticker models. Exact distance 21 remains conditional on the independent A22 exclusion and two-turn link. This resolves boundary 1 positively and does not solve the slice.

The driver and `audit_archive.py` check the archived native receipts. To replay the mapped witness run `python3 -B lower/h200/center-fibers-audit/boundary1/verify_mapped.py`.

## Reusable witness bank

All 2,097,152 subsequences of the witness were tested against the 24 selected named slices. Adding one arbitrary move to each subsequence yielded 472,838 distinct named states with ≤21 witnesses. The compressed files retain the best words from the enumerated family. Every new or shortened word was dual-replayed.

Against the named guard bank, overnight panel and its pullback improvements, 471,481 states have a new ≤21 certificate and 832 have a shorter certificate. Most paths are well below 21; the cost histogram is in `subsequence-extended.json`. This comparison uses only the named inputs and does not establish global novelty or full-slice coverage.

Run the following after `verify_mapped.py`.

```sh
python3 -B lower/h200/center-fibers-audit/boundary1/subsequence_bank.py
python3 -B lower/h200/center-fibers-audit/boundary1/subsequence_extend.py
python3 -B lower/h200/center-fibers-audit/boundary1/reconcile_bank.py \
  --panel /path/to/review/panel/witnesses.tsv.gz \
  --followup /path/to/review/followup/improved-pullbacks.tsv
```

The reconciliation records SHA-256 hashes of the two external review inputs.

## Bounded panel transfer

`panel_pullback.py` tested all 225 distinct actions of length at most two,
both side choices and the paired symmetries that normalize the resulting
palette to a named representative. None of the 48 frozen panel bodies
matched the boundary bank after transport. This gives zero additions to
the panel, even before cost filtering. Thirty-two planted one-move transports
passed dual replay. The result is scoped to this bank, these actions and
these 48 bodies. It says nothing about other solutions or full-slice coverage.

```sh
python3 -B lower/h200/center-fibers-audit/boundary1/panel_pullback.py \
  --panel /path/to/review/panel/witnesses.tsv.gz \
  --followup /path/to/review/followup/improved-pullbacks.tsv
```
