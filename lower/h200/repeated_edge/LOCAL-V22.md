# Checked compact frontier startup

`Generator(directory, mapped=True, snapshot=path)` optionally loads a
locally built frontier. Call `create_snapshot()` explicitly once.
The adjacent metadata binds the snapshot digest to the generator
fingerprint. Loading verifies both before starting the process. The
snapshot and metadata must be kept in a locally managed, trusted
directory. They are not an authentication mechanism for untrusted files.
The original generator remains the default.

The compact reader stores only the words needed by mapped token
generation. It retains bucket occupancy for the existing path enumerator.
The builder still constructs the full frontier once. Snapshot creation
and compilation are separate costs.

Four alternating full requests covered all 12 frozen sources,
1,937,327,672 bytes per request. All output hashes matched across modes
and all available pins. A bad digest was rejected.

| Mode | Startup seconds | Request seconds |
| --- | ---: | ---: |
| Fresh | 13.715 | 7.249 |
| Snapshot | 3.592 | 7.994 |
| Snapshot | 3.732 | 6.511 |
| Fresh | 12.065 | 6.994 |

Snapshot creation took 22.06 s and the snapshot was 175,587,544 bytes.
The mean startup plus request was 20.01 s fresh and 10.91 s with a
snapshot. This panel suggests roughly three independent cold starts
are needed to recover the build cost. A persistent process or an
already populated source cache changes that comparison. Output hashing
was outside request timing and no GPU or new coverage was measured.

Reproduce with a fresh output path

```sh
python3 -B lower/h200/repeated_edge/snapshot_mapped_bench.py \
  /tmp/fto-snapshot-mapped.json
```
