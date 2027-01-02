From repair5/left101.tsv, start.tsv selects all 21 family 4 rows.
global_checker_nearest_repair.py on successive misses at 1800/5000/12000/45000 ms
added 19/1/0/1 in 14.423/7.871/12.739/22.712 seconds with prebuilt tables.
Between passes 3 and 4 global_checker_label_repair.py at 3000 ms on
labels 2,3,4 added zero in 10.007 s. All 21 replayed in both models.
External directed-validation/b-reverse/all120.tsv supplied three rows.
Two were fresh after direct repairs. Both in refill.tsv passed dual replay
and global_checker_reverse3_proof.py packed Lean check.
Regenerate from lower/h200 in bash with a new output directory.

    d=results/global-reverse3/dense15
    q=$d/repair1
    python3 -B global_checker_panel_family.py OUT $d/added.tsv.gz $d/body3/direct3.tsv $d/repair7/added.tsv $q/p{1,2,3}/hits.tsv $q/refill.tsv $d/repair5/r{1,2,3}.tsv $d/repair4/r{1,2,3,4}.tsv $d/repair4/refill.tsv

Lean 4.37.1 checked OUT/Body4.lean in 5.306 s with propext, Classical.choice,
Quot.sound only. All 11520 corners in this family are covered within 23.
left78.tsv exactly matches generated misses (27/27/24 for families 2/6/8).
Five complete families in this panel. No wider novelty asserted.
