# Dense handoff

Both dense9 and dense11 are cumulative after the eight local controls.
Use just the latest set. The ninth opening supplied 35, tenth 30 and
eleventh 36. Full keys for all eight prior stages and complements match
the local controls, and inverse e solutions were byte identical.
The new 101 solutions passed both models and packed Lean replay. The
combined panel has 360 gaps in native set accounting.

    gzip -dc results/global-reverse3/dense11/added.tsv.gz >/tmp/039dense11.tsv
    python3 -B global_checker_reverse3_proof.py /tmp/039dense11.tsv /tmp/Check039dense11.lean
    python3 -B global_checker_nearest.py /tmp/nearest039d9 results/global-reverse3/dense9/added.tsv.gz
    cd ../../lean
    lake env lean -j1 /tmp/Check039dense11.lean
    lake env lean -j1 /tmp/nearest039d9/Partial.lean

The stage-nine fixture records 11,480 distinct solved starts and 40
remaining in body 3. The emitted Partial.lean passed kernel replay with
propext, Classical.choice and Quot.sound. This proves only explicit
lanes. Only a complete ledger emits the universal Family.lean theorem.
The targets file lists SHA256 of the 60 raw bytes, then the state hex.
The subsequent stage-eleven gap count for this body is 31.
