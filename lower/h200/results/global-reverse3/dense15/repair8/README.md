Family 8 of the fixed eight-body panel. From repair4/left78.tsv, start.tsv contains all 24 missing family 8 positions. Local single-worker global_checker_nearest_repair.py with prebuilt tables, retrying only misses at 1800, 6000, 18000 ms, added 17, 6, 1 in 25.335, 20.748, 17.090 s. Solutions were 1 at 21, 7 at 22, 16 at 23. No minimality claim.

From lower/h200 with bash and a fresh proof directory, set LEAN_PATH to the compiled project and use Lean 4.37.1.

    d=results/global-reverse3/dense15
    q=$d/repair1
    w=$d/repair8
    python3 -B global_checker_panel_family.py $w/proof $d/added.tsv.gz $d/body3/direct3.tsv $d/repair7/added.tsv $q/p{1,2,3}/hits.tsv $q/refill.tsv $d/repair5/r{1,2,3}.tsv $d/repair4/r{1,2,3,4}.tsv $d/repair4/refill.tsv $w/r*.tsv
    lean -j1 $w/proof/Body8.lean
    python3 $w/check.py

Dual replay and kernel passed, 5.040s kernel time, only propext, Classical.choice and Quot.sound. Exact remaining panel complement is 27 each in families 2 and 6. The theorem covers every legal sameBase state in family 8.
