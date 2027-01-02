# Ratio and common-move mask pilot

This is a CPU suffix-search experiment, not a GPU benchmark or global coverage certificate.
The same static weighted ratio gate and existing baseline rejector run in both modes.
Mode 2 additionally checks the unweighted common-move mask at remaining depths 8 and 9.
The mask only rejects if the two projected sides have no permissible common next move.
The test compares completed outcomes and replays any returned solutions in both models.

The frozen run uses eight bodies and four sampled corners per body, each followed by
a legal 11-turn scramble prefix. All 32 fixed-prefix 12-turn searches exhausted in
both modes without a solution. This gives no unrestricted negative certificate.
The alternating warm medians were 1.215 s without masks and 0.767 s with masks
(1.58×). Nodes fell from 3,333,862 to 1,912,040. The 16 separate positive
controls were solved and replayed. Setup after prebuilt tables took 0.986 s,
and verification plus controls took 0.278 s. Table construction took additional
time and is excluded from the warm ratio. The small panel and zero new solves
limit extrapolation. No global coverage is credited.

To reproduce, build the corner-palette bundle and descent masks with their
existing generators, and supply the weighted table with SHA256
`4be1ffdcbac5174c7decef245558c8b1b4443130ceabdb271f139918139f2676`.
Run `ratio_mask_production_prepare.py BUNDLE WEIGHTED NEW_TABLE_DIR` then
`ratio_mask_production_pilot.py NEW_TABLE_DIR MASK MASK_REPORT NEW_OUTPUT`.
Both scripts require fresh output paths. The preparation script rebuilds the
baseline pattern tables and checks their hashes. The pilot checks mask and
table hashes before running.

## Shared root experiment

The shared-root pilot factors palette images across all 11,520 corners before
running the same suffix DFS. The frozen panel contains two actual bodies and one
planted control, each with a fixed 14-turn prefix. Four control solutions replayed
in both models. There were no actual-body hits, and 12 searches reached the
5,000-node cap. Completed outcomes agreed. Warm medians were 1.186 s direct and
1.224 s cached, so this particular factoring did not improve end-to-end search
time. The cached root rejected 4,970 targets before entering DFS. No global
credit is assigned. Reproduce with `ratio_mask_shared_pilot.py` using the same
table and mask arguments as the suffix pilot.
