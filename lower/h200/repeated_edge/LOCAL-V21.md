# Native batch quotienting

An optional C++ adapter caches edge minimizers within each batch and
returns the full canonical key, chosen symmetry and stabilizer. It uses
the same 576 paired actions as the Python reference. Enable it in
`grouped_verify.py` with `--native-quotient`. The reference remains
the default.

All 24,937 rows from the three frozen pairs matched the reference
byte for byte. Sixty-four transported controls and a truncated-input
control passed. The isolated warm median was 0.0097 s native versus
0.0389 s Python, excluding compilation and setup. The first native
invocation took 0.364 s.

In two order-reversed CPU replay pipeline trials, the medians including
compilation and process startup were 9.85 s native and 9.27 s Python.
The output reports and canonical hashes matched. The native path
therefore offers no demonstrated end-to-end improvement on this panel.
The baseline is the three archived serial pairs, not the complete
historical inventory. No generation or GPU scan was timed and no
new coverage was added.

Reproduce from the repository root with fresh output paths

```sh
P=lower/h200/repeated_edge
A=lower/h200/results/family-wave/repeated-edge-trial-v2/evidence.tar.gz
python3 -B "$P/quotient_native_test.py" "$A"
python3 -B "$P/quotient_batch_bench.py" "$A" /tmp/fto-quotient-batch.json
python3 -B "$P/quotient_pipeline_bench.py" "$A" /tmp/fto-quotient-pipeline.json
```
