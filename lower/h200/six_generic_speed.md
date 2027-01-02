# First-hit throughput for generic palettes

Run `python3 -B six_generic_speed.py` and `python3 -B six_generic_growth.py` in `lower/h200`. Both use one native ARM64 thread, temporary builds and the two frozen partitions from `results/six-generic`. Neither updates the evidence or census.

## Smaller probes

For a selected right edge f, invert f = c T e p. Since T and e fix label 24, only 48 actions satisfy c[24] = f[p⁻¹[24]]. Each of 48 orientations therefore needs 48 canonical edge lookups. Deduplicate (e, orientation) in the graph's site order to reproduce its chosen transport on ties. The inverse lists matched all 48,244 tested destinations, including every degree other than 48. Mean cost was 0.27 ms per selected bucket, versus 12.93 s to build the full forward map. The join itself still samples only ordinary destinations.

Four labels are two-bit vectors. All 24 label permutations are affine. In each palette, subtract the first site's two-bit value, then retain the minimum and maximum among the two bit planes and their XOR. The remaining plane is their XOR. This key feeds a compact table of 32-bit fingerprints and 32-bit path references. A 4 MiB blocked filter admitted 822,224 of 11,649,268 probes. Every candidate still requires exact equality of the original sorted occupancy masks. Split large source buckets into chunks of at most 16,384 rows.

| Edge 66 with both partitions | Table and filter | First pass | Reverse order |
|---|---:|---:|---:|
| Original | 64 MiB | 1.572 s | 2.120 s |
| Packed | 32 MiB | 0.954 s | 1.047 s |
| Packed and filtered | 36 MiB | 0.682 s | 0.859 s |

Timings include building the index, scanning both partitions and recovering the paths. They exclude shell setup and independent sticker replay. All six passes reproduced the same 66,689 meetings and every one of the 49,437 frozen first-hit routes. Absolute timing varied under load. An earlier run before adding the source chunk guard took 0.324 and 0.322 seconds for the filtered version.

## Bucket size and the tail

The growth test computes palette and corner slots directly at each meeting. It compares the entire provisional mask on edge 66 with both independently replayed Python ledgers. It resets masks for each band and keeps them across four jobs within the band. Every job has 5–6.6 million left rows per partition.

| Right entries per bucket | Meetings | Fresh slots | Seconds | Fresh slots/s |
|---|---:|---:|---:|---:|
| 1.3–1.6 million | 306,342 | 224,018 | 2.16 | 103,656 |
| 2.6–3.2 million | 545,678 | 379,634 | 3.91 | 97,026 |
| 5.2–6.4 million | 1,179,795 | 697,696 | 6.65 | 104,924 |

These provisional counts are neither verified words nor additive across bands. Favor the smaller index unless more partitions can amortize a large build. At 99% occupancy even independent uniform proposals would yield only one new slot per hundred on average. Correlated searches can fare worse. The measurements cover early growth only. Track fresh verified slots per second and consider targeted searches for the sparse remainder.
