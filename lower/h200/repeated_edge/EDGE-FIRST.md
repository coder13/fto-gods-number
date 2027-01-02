# Edge-first canonical keys

The reference key minimizes the full 60-site state in the order edges,
centres, corners over all 576 project actions. An action with a strictly
larger edge image cannot minimize the full key. Retain **all** minimum-edge
ties, minimize centres within those ties, then minimize corners. The
edge minimizers can be cached by the exact 12-byte input edge. The
stabilizer size and first minimizing transporter are retained by the
same corner routine as the reference.

`lean/Fto/Lower/EdgeFirst.lean` checks the generic bounded-score
minimizer equivalence. It does not connect byte encodings, Python,
physical move actions or GPU code to that theorem. Those connections
still require separate verification.

The CPU control compares keys, orbit masses and transporters on 1,025
states including symmetry images and repeated states. The source-bundle
experiment compares identical 48-pair inputs, with 100,000 training and
100,000 held-out tokens per source, the latter starting at index 600,000.
The four alternating reference/edge-first runs retain identical selection
and yield fields. See `edge-first-repeats.json`.

| Local mode | Total seconds | Replay and canonicalization seconds |
|---|---:|---:|
| Reference, two runs | 57.64 / 57.62 | 39.00 / 36.95 |
| Edge-first, two runs | 45.60 / 45.96 | 24.86 / 24.44 |
| Edge-first plus prepared-pair reuse, one run | 31.56 | 10.62 |

Pair reuse retains the immutable inputs made for each scan instead of
regenerating them for each verification window. The four-pair replay
test compares decompressed witness and mask hashes with the reference,
using both physical models. Preparation is charged in total time.
The prepared run has not had alternating repeat timings. These are CPU
measurements on the selected fixture, with no new global coverage or
A40 throughput claim.

```sh
python3 -B lower/h200/repeated_edge/edge_first_bench.py /private/tmp/edge-control-new.json
python3 -B lower/h200/repeated_edge/source_bundle_holdout.py --tokens 100000 --holdout-offset 600000 --edge-first --reuse-preparation --report /private/tmp/edge-prepared-new.json
python3 -B lower/h200/repeated_edge/prepared_pair_test.py /private/tmp/pair-check-new.json --pairs 4
```

## Bulk preparation

The optional `--fast-setup` path uses a precomputed gather and byte
translation for each job's prepared body rows. All 96 jobs were compared
with the original, including every row and transporter. The isolated
reference took 4.97 / 4.92 s and the gather took 1.04 / 0.99 s,
including hashing. The full pipeline with prepared reuse and edge-first
keys varied substantially with host load. The two fast-setup runs took
24.64 / 15.56 s, while nearby prepared runs took 16.38 / 20.93 s.
The end-to-end benefit of the gather is therefore unresolved. All
reported yield fields matched. See `fast-setup-control.json` and
`fast-setup-repeats.json` for scope and stage times.

```sh
python3 -B lower/h200/repeated_edge/fast_setup_test.py /private/tmp/fast-setup-new.json
python3 -B lower/h200/repeated_edge/source_bundle_holdout.py --tokens 100000 --holdout-offset 600000 --edge-first --reuse-preparation --fast-setup --report /private/tmp/fast-pipeline-new.json
```

## Dense bodies

`BodyCached` additionally caches the minimizing centre images for each
exact body. On four bodies with all 11,520 corner actions, the edge-only
key path took 1.62 / 1.63 s and the body-cached path took 0.92 / 0.92 s.
All 46,080 keys, masses and transporters matched the edge-only path,
with 128 full-reference controls. This is key computation on a dense
fixture, not full replay or new coverage. Cache effectiveness depends on
body reuse. Run `body_key_bench.py` for the complete check.
