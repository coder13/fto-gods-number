# Runpod Secure A40 benchmark

The [archive · local file](../../../../docs/research/local-data.tsv#L711) contains the matched 96 depth-22 shard
receipts, plans, timing log, patched CUDA source and reference data.
The A40 had 45,490 MiB available before allocation. The engine reported
43,674 MiB used after allocation and 1,815 MiB free.

| GPU | Hourly rate | Setup | Matched steady time |
| --- | ---: | ---: | ---: |
| H200 reference | $4.47 | 61.210 s | 2.451 s |
| Secure A40 | $0.59 | 91.356 s | 11.607 s |

The A40 used 62.5% of the H200's compute cost for the steady portion.
These rates exclude storage, billing rounding and independent replay.
Both runs supplied identical words and multiplicities for the matched
shards. This is a depth-22 comparison and establishes no exclusion.

To replay the comparison, extract the archive into a temporary copy of
the repository, replacing `lower/h200/engine.cu` in that copy only.
Then run

```sh
python3 -B lower/h200/pilot_cost.py data/trial trial.log 0.59 reference.json
```

The archive SHA-256 is
`bc39beb60e4fe7fb437c47324dd6310280ccb4d1dd4221502ccb358e506fe538`.

## Depth-23 sample

`depth23.tar.gz` contains the 96-shard sample and logs for family 1245.
Its SHA-256 is
`c13b67db443e9185c2ce879f7ec77304248c4672b5797a3fb3a0e5ebc56430ac`.
The independent sticker replay on Bespin found 11,510 covered positions
and 10 unresolved positions out of 11,520. A sample cannot establish
that any unresolved position lacks a solution.

`seed1245.tar.gz` contains the earlier positive-only pilot receipts used
to prioritize the full search. The search checks these solutions again
and searches the remaining openings. Its runner is
`lower/h200/runpod_search.sh`; `search_payload.py` packages the exact
sources and seed for a disposable Runpod container. The independent
`runpod_pull.py` copies immutable receipts and logs while the search
runs and cleans up the named pod after the final copy. A separate
`runpod_guard.py` watchdog and the server-side cutoff provide cleanup
if copying fails. The watchdog requires an awake, connected computer.

The full search uses a 9,900-second search cap. A successful run may
finish earlier if every position has an explicit solution. Any
unresolved positions require separate verification before a lower-bound
claim. GPU omissions alone do not certify absence.

## Completed family searches

The `search1245.tar.gz` and `search1408.tar.gz` archives contain the
receipts and logs from the completed A40 runs. Independent sticker
replay on Bespin verified all 11,520 positions for each family within
22 turns. The supplied solution lengths were

| Family | 19 | 20 | 21 | 22 |
| --- | ---: | ---: | ---: | ---: |
| 1245 | 40 | 1,360 | 8,866 | 1,254 |
| 1408 | 156 | 2,630 | 8,433 | 301 |

These are witness lengths, not necessarily optimal distances. The
replayed words are in `replay1245.tsv.gz` and `replay1408.tsv.gz`.
Neither family can provide a position at distance 24 or greater.

The archive SHA-256 values are

- `search1245.tar.gz` — `4d9d8b1a48942734fbccda4b0191c08b9dfe3972e56ea91dae98cb5094ac28ba`
- `search1408.tar.gz` — `97db5e844c004ab782842528c9e50a08f8d1a2809377d7098e2fda31da52756d`

## Next candidate batch

`lower/h200/batch_payload.py` stages nine families with the positive-only
pilot receipts in `batch-seeds.tar.gz`. The runner stops after the first
unresolved depth-23 family or after 9,600 seconds. It audits completed
positive coverage and preserves partial receipts. The paginated copier
`runpod_batch_pull.py` and independent `runpod_guard.py` manage the
disposable rental. The guard requires the local computer to remain
connected and awake. A missing witness still needs an independently
certified exhaustive exclusion before it can raise the lower bound.

The next batch in `next-batch.json` prioritizes the remaining families
with the most fixed pilot rows lacking a supplied 25-turn word.
`nextbatch_payload.py` packages their positive pilot receipts from
`next-batch-seeds.tar.gz`. This ranking is a heuristic. Earlier
high-ranked families all closed within 22 turns.

The first batch closed nine families within 22 moves.
`batch1-search.tar.gz` contains their receipts and progress records.
Its SHA-256 is
`0698f2eac2e18d8fc00c0a080f1ef58c95eb2b89eae340eac45ba843e281fd4e`.
`batch1-replays.tar.gz` contains the nine independently replayed
physical solutions. `replay1120.tsv.gz` records the Bespin result.
These are supplied lengths. See [distance counts](../../DISTANCE_COUNTS.md)
for the exhaustive histogram mode used by the follow-up batch.

`budget.json` conservatively reserves each rental's maximum charge,
including an allowance for its 20 GB disk. It does not represent
final billed spend. Run `python3 -B lower/h200/runpod_budget.py` from
the repository root to check the reservation total before another rental.
