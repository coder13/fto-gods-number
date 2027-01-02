# Radius 11 on A100 80 GB and A40 or L40S 48 GB

Use a Linux CUDA development host with one visible GPU, GNU patch, Bash and
Python 3.10+ with its standard library. No pip packages are needed.
The launcher needs GNU patch even for the extracted kit. Keep the kit’s
`upper/convert.py` and `upper/stickers32.py` for the tight opening audit.
Allow 100 MiB of working space for the trial and compiler temporaries.
The four archived job directories together use about 468 KiB.
From the repository root, choose one profile. For a pilot replace
`compile` with the actual positive hourly USD rate. Each invocation builds
an isolated tree under `data/midrange-*`. Keep that tree with the receipts
because the plans fingerprint both the patched engine source and binary.

```sh
bash lower/h200/midrange_trial.sh A100 compile
bash lower/h200/midrange_trial.sh L40S compile
bash lower/h200/midrange_trial.sh A40 compile
```

The same commands work in the extracted trial kit after copying
`midrange.patch`, `midrange_test.cu` and `midrange_trial.sh` into
`lower/h200/`. The script applies singleton-hash only if absent. Compile
mode never runs GPU code. A priced run compiles, checks scaled CPU and
GPU bitmaps and probes, runs the fast sticker differential, then starts
a fresh 96-shard sample with a 600-second fleet timeout. See `trial.log`
in the printed directory for allocation checks and raw timings.
`pilot_cost.py` requires the same jobs, shard boundaries, canonical words
and multiplicities as the archived H200 run.

## Space and expected work

| Profile | MiB at r9 / r10 / r11 | Probes at r9 / r10 / r11 | All filters MiB | Approx. free MiB needed before index |
|---|---:|---:|---:|---:|
| A100 | 768 / 7680 / 68400 | 8 / 8 / 8 | 76954 | 79535 |
| A40 / L40S | 768 / 5120 / 35840 | 8 / 8 / 4 | 41834 | 44415 |

The estimates include about 920 MiB for the edge index and model,
636 MiB plus eight bytes for depth 23 and batch 32768, and the engine's
1024 MiB reserve. Allow extra room for the CUDA context and allocator.
The in-engine free-memory check after index allocation remains authoritative.

The CPU test scales each filter to 32,771 blocks while preserving the ratio
of normal reverse words to blocks, counting all words as distinct keys.
It samples two million absent keys per row. These are synthetic estimates.
Real reverse words can share keys, and real forward probes can be members.

| Filter | Fill | False positives |
|---|---:|---:|
| H200 r11 probe policy | 51.68% | 0.0426% |
| A100 r11 | 48.50% | 0.536% |
| A40 / L40S r11 | 46.93% | 5.23% |
| A100 r10 | 36.70% | 0.0827% |
| A40 / L40S r10 | 49.63% | 0.628% |
| Both r9 | 29.79% | 0.0218% |

At about 12.93 children per survivor, accidental matches alone suggest
about 7% extra next-layer probes on A100 and 68% on A40 or L40S per initial
probe. This favors testing A100 first at similar prices. Wall times depend
on GPU throughput, host overhead and setup. The H200 steady reference is
2.451 seconds at $4.47/h. To beat it on compute, the 96 shards must take
less than 10.956 divided by the candidate's hourly USD rate in seconds.
At $0.59/h an A40 has 18.57 seconds to break even.
For short runs compare setup too, using 61.210 seconds of H200 setup.
These timings do not establish depth-23 cost or proof coverage.

## One-sided filter check

The patch changes block selection to the high half of a 64-by-64-bit
unsigned product on both host and device. Every writer and reader uses
the same block and deterministic bits. The two host-staged seeds retain
the probe count even though their temporary buffer has only one block.
Four probes select one bit per 64-bit pair, eight select one per 32-bit
word, and sixteen retain both original probes per word. Atomic OR only
adds bits. Querying starts after construction, with no eviction or change
to the reverse paths. Thus collisions can only admit extra forward work.

To repeat the low-memory CPU check in the printed trial tree, substitute
`FTO_L40S` for `FTO_A100` for A40 and L40S.

```sh
c++ -x c++ -O2 -std=c++17 -DFTO_A100 lower/h200/midrange_test.cu -o data/filter-check
data/filter-check
```
