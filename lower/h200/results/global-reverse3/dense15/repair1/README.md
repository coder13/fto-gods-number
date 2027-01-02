# Family 1 and independent repairs to family 8

From lower/h200 with new scratch paths

    d=results/global-reverse3/dense15
    q=$d/repair1
    python3 -B global_checker_panel_family.py /tmp/verify1 $d/added.tsv.gz $d/body3/direct3.tsv $d/repair7/added.tsv $q/p{1,2,3}/hits.tsv $q/refill.tsv
    cmp /tmp/verify1/body1.txt.gz $q/body1.txt.gz
    python3 -B global_checker_reverse3_proof.py $q/refill.tsv /tmp/Refill.lean
    cd ../../lean
    lake env lean -j1 /tmp/verify1/Body1.lean
    lake env lean -j1 /tmp/Refill.lean

Both passed the kernel with propext, Classical.choice and Quot.sound.
Family theorem covers 11,520 corners in the fixed body and sameBase
images. Refill contains two independent B-run substitutions from the
external directed-validation/b-repair/for140.tsv. Both are outside
family 1, leaving 120 of 140 after all 20 receipts. Per body 0,28,0,21,
19,27,0,25. Family 6 corner 10333 (zero based, sorted visible corners)
has a prior solution 63ec7adc9b4bf6a87c74ab4 from four/splice.tsv.

The first trial compared the identity with pure colour relabelling
number 1 in native enumeration. Both queries ran on all 18 cases,
alternating order, 450 ms nominal per call. Distinct normalized inputs,
same nine successful cases, five identical solution sequences. For all
18 originals each returned solution was checked in both models wherever
available. No evidence of increased yield in this small sample.
Retry using global_checker_label_repair.py with arguments

    start.tsv /tmp/p1 450 0,1 --paired
    /tmp/p1/left.tsv /tmp/p2 2200 0
    /tmp/p2/left.tsv /tmp/p3 12000 0

Trials gave 9/18, 7/9, 2/2 in 15.138, 12.930, 8.673 seconds including
single-worker setup and solution checks, excluding imports and export.
Time limits make exact reruns variable. Kernel family check 7.904s with
prebuilt imports, excluding ledger generation.
