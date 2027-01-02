# Indexed pooled transfers and fast seed verification

The frozen 130-family schedule starts with 438 gaps after its one-turn
closure. Its 50 families without archived pre-direct inputs are assumed
complete. The indexed four-turn search resolves 161 gaps, including all
144 from the earlier two-turn pass and 17 additional targets. It leaves
277 gaps in 44 families. Four families, 46, 116, 178 and 233, become
conditionally complete. The 16 families added since stage 114 account
for 24 of 85 gaps resolved. This selected extension is not a uniform
holdout.

The 161 concrete targets have direct kernel-checked within-23 theorems
in `lean/Fto/Lower/PooledConcreteIndexed130.lean`. The export also
replays every solution in both puzzle models. The independent native
audit checks the source alignment and acyclic dependencies. The direct
Lean proofs establish the listed targets without relying on those
dependencies. They do not establish coverage of the global census.

A batch verifier builds the canonical seed inventory and checks every
selected witness in both models. On one cold CPU comparison with
identical 130-family inputs, all 1,411,444 selected witnesses and domains
matched the original loader exactly. The original took 108.266 seconds
and the batch loader 20.318 seconds. The original verifies candidates
before canonical deduplication. The batch loader verifies all selected
canonical witnesses after deduplication. This measures CPU seed setup
only. It does not imply a GPU throughput improvement.

The indexed search took 31.7 seconds cold and 15.9 seconds warm in the
recorded runs. The local cache binds source files, the builder and input
hashes, and checks its payload digest. Use a trusted local directory.
The cache is not authenticated against malicious modification.

On the same inputs, the two-turn pass resolved 144 targets in 4.4 seconds
warm, three turns resolved 151 in 4.5 seconds, and four resolved 161 in
12.2 seconds without the optional full-site prefix rewrite. The rewrite
did not improve the four-turn target set and increased warm time to
15.9 seconds. Prefer `--depth 4 --rewrite 0` for this schedule after
checking the resulting evidence. The committed certificates use
`--depth 4 --rewrite 6`.

Reproduce with fresh output and cache paths

```sh
s=lower/h200/results/global-checker-pooled-schedule130.json
b=lower/h200/results/global-checker-pooled-closure130.json
p=lower/h200/repeated_edge
python3 -B "$p/pooled_seed_bench.py" "$s" "$b"
python3 -B "$p/pooled_two_turn_closure.py" "$s" "$b" /private/tmp/indexed-new.json \
  --depth 4 --rewrite 6 --fast-seed --seed-cache /private/tmp/indexed-seed-new.bin
python3 -B "$p/pooled_two_turn_closure.py" "$s" "$b" /private/tmp/indexed-new.json \
  --seed-cache /private/tmp/indexed-seed-new.bin --audit
python3 -B "$p/pooled_concrete_export.py" "$s" "$b" /private/tmp/indexed-new.json \
  /private/tmp/PooledConcreteIndexed130.lean
```

The global 720 A40-hour objective remains open. No new GPU measurements
or global fresh-coverage estimates follow from this CPU experiment.
