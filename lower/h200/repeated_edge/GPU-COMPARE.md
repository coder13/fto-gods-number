# Runpod GPU comparison

Three Secure Cloud classes completed on 2027-01-01 UTC. The A4000 was unavailable at guarded creation time. Its availability changed between reads, so no A4000 pod was created. No A40 was rented.

## Measurements

Each run used the same two approved datasets (248862 and 99549), one million tokens each, with one cold and twelve warm scans per dataset. All 78 scans matched the independently generated CPU oracle. Repeats do not add coverage. Device times are CUDA-event scan medians, excluding process startup, file I/O and host verification. Wall times are per scan subprocess medians, excluding compilation and the final oracle hash check.

| Secure GPU | Price/hour | Device ms, 248862 / 99549 | Wall seconds, 248862 / 99549 | Whole rental elapsed |
|---|---:|---:|---:|---:|
| RTX PRO 4000 Blackwell | $0.57 | 4.785 / 4.107 | 0.279 / 0.272 | 55.38 s |
| RTX A6000 | $0.69 | 4.782 / 4.157 | 0.449 / 0.311 | 69.22 s |
| RTX 4090 | $0.89 | 2.670 / 2.327 | 0.280 / 0.284 | 52.47 s |
| RTX A4000 | $0.25 | unavailable | unavailable | no pod created |

The 4090 has about 1.78 times the device scan throughput of the PRO 4000 on these inputs. The PRO 4000 has the lowest measured price among available classes and similar per-scan wall time to the 4090. Choose the PRO 4000 for this short process-dominated workload. Prefer the 4090 for sustained device-bound scans if larger production batches confirm the advantage. The A6000 showed no device advantage here. No result establishes performance for the complete global search.

GPU utilization sampled every 200 ms was low (max observed 6%, 9%, 11% for PRO 4000, A6000, 4090). Short kernels can fall between samples, so these readings cannot measure peak occupancy. Maximum sampled memory used was 232, 278, 426 MiB respectively. Compilation took 3.17, 3.71, 2.87 seconds. Rental elapsed includes boot, upload, result retrieval and deletion. The GPU benchmark did not include fresh token generation on the pod.

## Cost and scope

The latest provider billing read returned $0.03262463 total for the three
completed pods, including reported disk charges. All three IDs were absent
from the inventory. The A4000 remained unavailable on the subsequent
Secure Cloud check, and the guarded attempt stopped before creation.
The controller reserved $0.575 for the three completed rentals, below the
$10 comparison cap. Billing may change if the provider posts adjustments.


Evidence and receipts are in ../results/gpu-compare-v1/ relative to lower/h200/repeated_edge/. The payload hash is recorded in each receipt. Build with build_gpu_compare.py; the controller requires the exact approved archive hash and file allowlist. The standalone runner is gpu_compare_runner.py. No additional upload or rental is required to inspect the results.
