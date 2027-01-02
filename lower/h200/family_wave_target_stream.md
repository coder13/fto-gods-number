# Target-owned streaming experiment

The CPU prototype consumes Global Search's full-site canonical target
format. A body is 36 bytes and a corner index selects a bit in a
1,440-byte mask. Seen and proven bits are kept separately. Every distinct
supplied solution is replayed in both models before it is credited.
A repeated source adds zero bits and reversing source order gives the
same masks.

The [frozen fixture and measurements](results/family-wave/target-stream-v1/)
contain 1,180 seen targets and 732 proven targets. The sequential
consumer took 0.0288 s and the spawned producer pipeline 0.1430 s,
including decompression, replay and mask hashing. Shared corner setup
took 0.0595 s. This small fixture does not measure upstream generation
or GPU execution.

The separate [full producer test](family_wave_target_pipeline.py)
includes generation and verification for four seeds. It took 3.396 s
sequential and 3.436 s with a spawned producer, plus 0.060 s shared corner
setup. Both matched Global's ownership digest and the reverse-order
mask digest. Setup took about 3 s. No stable speedup was established.

```sh
D=$(mktemp -d)
V=results/family-wave/target-stream-v1
python3 -B family_wave_target_stream.py "$V/source-lists.tsv.gz" "$V/ownership.tsv.gz" "$D/stream.json"
```

The [fixed-edge GPU-layout CPU pilot](family_wave_partial_masks.cpp)
also tested partial hole intersections on three offsets of two packed
files. Each file has its own edge namespace and each lane is separate.
Serial and threaded times were approximately equal. The gains beyond
the best individual slice were 2,520, 2,519 and 4 lane-local positions.
These numbers cannot be added across lanes or treated as global credit.

The GPU path remains unchanged. A production test needs target-owned
cross-panel transport, a sustained GPU producer and independently
selected target shards. No new GPU rental was started.

The full producer comparison can be rerun with the project's frozen
`global-checker-packed-20261231.tar.gz` archive and the included
`reference4.json` report. The reference digest is checked before reporting
success. The mask-stream benchmark times file input and memory hashing,
with upstream generation and physical file output excluded.

```sh
V=results/family-wave/target-stream-v1
python3 -B family_wave_target_pipeline.py ../../data/global-checker-packed-20261231.tar.gz "$V/reference4.json" /tmp/target-pipeline.json
```

## Adaptive storage

[The storage-only test](family_wave_target_masks.py) compares dense masks
with sparse corner dictionaries that switch to dense after 256 corners.
On the frozen fixture, shallow container storage fell from 3,739,792 to
301,272 bytes. Both forms produced identical mask hashes. The synthetic
dense stress test also matched. These figures exclude shared keys and
integer objects, and the stress bits do not represent verified solutions.

```sh
V=results/family-wave/target-stream-v1
python3 -B family_wave_target_masks.py "$V/source-lists.tsv.gz" /tmp/target-mask-storage.json
```
