# Final reciprocal sweep and neighbour 3

The cumulative dense handoff adds 222 rows after the eight local
controls, including all 101 in dense11. State/solution pairs exactly
match the external after8.tsv after sorting. Reading eight mask rows by
balanced palette code independently returned 240 gaps, one already
closed by splice.tsv. The resulting 239 agree byte for byte with the
external left-15.txt. Counts 29,39,22,32,28,34,22,33. The two minima tie.
Use the first in frozen panel order.

    d=results/global-reverse3/dense15
    gzip -dc $d/added.tsv.gz >/tmp/039dense15.tsv
    python3 -B global_checker_reverse3_proof.py /tmp/039dense15.tsv /tmp/Check039dense15.lean
    python3 -B global_checker_nearest.py /tmp/recheck3 $d/added.tsv.gz $d/body3/direct3.tsv
    cmp /tmp/recheck3/family.txt.gz $d/body3/family.txt.gz
    cd ../../lean
    lake env lean -j1 /tmp/Check039dense15.lean
    lake env lean -j1 /tmp/recheck3/Family.lean

Both kernel checks passed with propext, Classical.choice and Quot.sound.
Family.lean applies GlobalFamily.family to every legal sameBase state.
The aggregate panel count remains native. The seven other bodies have
217 unresolved rows, exported as SHA256 of raw state bytes and state hex.
No global historical overlap claim.

Direct positive CPU repairs only, one worker with prebuilt local tables.
To retry in an empty directory, from lower/h200 use

    python3 -B global_checker_nearest_repair.py $d/body3/targets.tsv /tmp/run1 250
    python3 -B global_checker_nearest_repair.py /tmp/run1.left /tmp/run2 2000
    python3 -B global_checker_nearest_repair.py /tmp/run2.left /tmp/run3 10000

Timing limits may change outputs. The frozen logs and direct3.tsv record
9/22, 12/13, 1/1, taking 5.617, 12.357 and 3.838 seconds including
startup and replay. Final family kernel 7.033 seconds with built imports,
excluding ledger generation. All 11,498 shared receipts and 22 singleton
repairs have separate provenance. No exact-distance claim.
