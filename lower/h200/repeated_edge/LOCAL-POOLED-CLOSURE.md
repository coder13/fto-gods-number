# Conditional pooled transfer schedule

The frozen 114-family schedule has 519 targets lacking pre-direct witnesses.
The existing one-turn closure supplies 166, leaving 353. We searched routes
of two to four turns toward represented source bodies, preserving all
transporters and using only witnesses available before each round.

| Maximum route length | Additional targets | Remaining targets |
| --- | ---: | ---: |
| 2 | 124 | 229 |
| 3 | 131 | 222 |
| 4 | 135 | 218 |
| 5 | 135 | 218 |

The four-turn run conditionally completes four more families, 46, 116, 178
and 233. Forty families still have gaps. These are prospective transfers
among the frozen families. Fifty families without archived pre-direct
inputs are assumed fully available, exactly as in the one-turn seed.
The results do not add 135 globally novel positions or establish a full
schedule. The fifth turn added no witnesses.

The body index stores every inverse transporter for each represented
body. An edge-only necessary-condition filter avoids full body lookups
for impossible paths. The four-turn indexed search reproduced the
unfiltered 135 proofs exactly. A radius-four full-site prefix rewrite
through six source turns did not change the covered target set.

A locally trusted seed cache binds the input files and seed-loading
implementation and checks its payload digest. It is not authenticated
against malicious modification. It was 18 MB and took about 100 seconds
to build on this Mac. The cached, filtered four-turn run took 15.8 seconds
including setup and native checks. The five-turn run took 54.0 seconds.
These times do not measure GPU work. Stale and corrupt cache controls
were rejected.

The independent audit replays all 135 new solutions in both models,
checks their source alignment and round dependencies, and binds the
schedule and seed hashes. All 135 full-site action equalities were also
checked natively. Lean kernel-checks the general transfer lemma and
the 135 concrete action identities and conditional transfer theorems.
The concrete source-to-target alignment and seed availability are checked
by the native audit here. The Lean theorems do not yet bind those
alignments to the global physical census.

From the repository root, use a fresh cache path for a first run.

```sh
python3 -B lower/h200/repeated_edge/pooled_two_turn_closure.py \
  lower/h200/results/global-checker-pooled-schedule114.json \
  lower/h200/results/global-checker-pooled-closure114.json \
  /private/tmp/pooled-new.json --depth 4 --rewrite 6 \
  --seed-cache /private/tmp/pooled-seed-new.bin

python3 -B lower/h200/repeated_edge/pooled_two_turn_closure.py \
  lower/h200/results/global-checker-pooled-schedule114.json \
  lower/h200/results/global-checker-pooled-closure114.json \
  /private/tmp/pooled-new.json --seed-cache /private/tmp/pooled-seed-new.bin --audit
```

The committed evidence is pooled-closure114.json. The certificate generator
pooled_action_certificate.py accepts the schedule, seed, evidence and cache
paths. Its --lean-all option regenerates PooledActionCertificates.lean.
The global 720 A40-hour objective remains open. No rental was used.
