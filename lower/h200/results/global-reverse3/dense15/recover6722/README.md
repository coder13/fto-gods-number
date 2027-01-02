# Batch recovery from saved job boundaries

This supersedes the 130-row test in ../stream-ids.md. Same 1024 jobs,
4096 palettes and 94,214,759 products. The 6722 additions are against
the incoming mask only. They do not add to the historical dense union.

From lower/h200 on Apple ARM64, set D to the external directed-validation/eight
directory. inputs.sha256 pins the scanner and tables (exact.tsv lives in
../stream relative to D). The reconstruction command does not need prior.bin.

    p=results/global-reverse3/dense15/recover6722
    mkdir OUT
    python3 -B global_checker_stream_ids.py "$D" OUT "$p"
    gzip -dc "$p/verified.tsv.gz" | cmp - OUT/verified.tsv

Omit the last argument to run the full comparison including prior.bin.
For independent Lean replay only, no external scanner files are required.
Use Lean 4.37.1 with compiled project modules on LEAN_PATH.

    gzip -dc "$p/verified.tsv.gz" > targets.tsv
    python3 -B global_checker_reverse3_proof.py targets.tsv Recovered.lean
    lean -j1 Recovered.lean

The recorded kernel check took 6.631s and used propext, Classical.choice
and Quot.sound. It proves within 23 for every concrete lane. The mapping
of lanes to scanner slots and the provenance decoder are native checks.

The ordinal stream is strictly increasing. Group consecutive IDs between
successive job starts. Visit each occupied job once, skip inner intervals
without requested IDs, and emit every selected offset in the rest.
599 occupied jobs. Full run and reconstruction-only run each compare four
outputs byte for byte (single, grouped, grouped, single). A new full run
also reproduced both binary files and the entire verified ledger exactly.
The two binary files total 61,968 bytes excluding shared inputs.

Recovery-only process took 1.393s including setup and all four passes.
Mean single vs grouped 493.4 vs 28.1ms. Separate dual replay 598ms.
Full scan medians 1.182s mask only and 1.212s with recording. All timings
exclude compilation and generating shared inputs. The speedup applies only
to reconstructing this subset, not to solving, replay or Lean checking.
