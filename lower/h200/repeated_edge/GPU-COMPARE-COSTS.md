# Cost interpretation of the comparison

The saved warm measurements give two distinct estimates. At the quoted
rates, the 4090's device-only cost per million-token scan was about 13%
lower than the PRO 4000's on both inputs. The PRO 4000's process wall-time
cost per scan was about 36–39% lower than the 4090's. The A6000 did not
beat the PRO 4000 on either measure. A4000 stock was unavailable at
creation, so there is no measured A4000 result.

These estimates multiply median warm time by the hourly GPU rate. They
exclude storage, boot, transfer, compilation, CPU verification and source
generation. Device events measure a short kernel workload. Wall time
includes launching a new process. Neither estimate measures a sustained
production batch or incremental unique coverage. Repeated scans of the
same input add no coverage. The saved provider billing audit reports
$0.03262463 for the three actual rentals, including reported disk charges.

Reproduce the estimates from the archived evidence

```sh
python3 -B lower/h200/repeated_edge/gpu_compare_costs.py \
  lower/h200/results/gpu-compare-v1
```
