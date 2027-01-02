# Complete first-move sweep for the selected forward construction

Order after b was 5 e a 9 d c. Use the per-slice steps in eight-prices
with those predecessors. The projected files are already frozen there.

    python3 -B global_checker_eight_merge.py results/global-reverse3/eight-merge16 0 3 6 4 7 8 1 2 f b 5 e a 9 d c inv3
    python3 -B global_checker_eight_portfolio.py
    for m in 5 e a 9 d c; do gzip -dc results/global-reverse3/eight$m/added.tsv.gz; done | LC_ALL=C sort > /tmp/039-last6.tsv
    python3 -B global_checker_reverse3_proof.py /tmp/039-last6.tsv /tmp/Last6039.lean
    cd ../../lean
    lake env lean -j1 /tmp/Last6039.lean

All 877 new forward rows passed the kernel with propext, Classical.choice
and Quot.sound. The earlier inverse 3 retains 69 of the 915 forward gaps.
Subtracting its previous credit gives 792 incremental hits vs 1638.
Native remaining counts 115,119,82,122,101,116,89,102.

| Slice | Panel seconds | Forward fresh | Fresh after prior inverse |
|---|---:|---:|---:|
|5|6.59|160|149|
|e|7.14|135|122|
|a|9.26|135|125|
|9|9.39|187|168|
|d|10.32|157|137|
|c|9.92|103|91|

15.05 net per panel second, compilation and dual replay included but
projection generation, imports, final union and Lean excluded. Zero
empty slices or untouched bodies within a slice. All six estimates
equal measured probes and products. No full body closed.

For the forward-only 6481 gap universe, tag each position by its set of
successful first moves. A subset sum transform counts masks contained
in the complement of each proposed schedule. Direct set differences
check all 306 frontier points and every reported minimum by subset size.
Every first move is essential to retain all 5566 forward hits. This is
retrospective, restricted to these routes. Probe cost excludes generation,
verification and I/O. No global necessity follows.
