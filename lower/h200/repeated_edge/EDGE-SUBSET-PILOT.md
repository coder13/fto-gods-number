# Eight-edge projection pilot

The table stores exact distances to the projected solved frames for the
positions of eight labelled edges. Its 19,958,400 entries occupy about 20 MB.
The builder checks every outgoing transition for Bellman consistency and a
descending move for every non-goal entry. The projected diameter was 10.

A second lookup uses the inverse of the full 12-edge permutation. Let G be
the projected move group, H the projected frame group, and |.| the unit move
length. The checks establish that H is a group and conjugation by H permutes
the move alphabet. Then

    d(g^-1,H) = min_h |g h| = min_h |h g| = min_h |g^-1 h| = d(g,H).

The middle equality follows by conjugation and the next by inversion and
reindexing H. The eight-edge table is a lower bound on either full projected
distance. This argument uses the unique edge labels. It does not justify
inverting a full sticker state with repeated labels. The native builder and
search are executable checks, not a Lean formalization.

The held-out 128 fixed-prefix CPU searches all exhausted without hits or caps.
Warm alternating medians were 3.219 s with the existing ratio/mask search,
3.237 s with the forward edge bound, and 3.152 s with both edge bounds.
Nodes were 8,787,076, 8,621,142 and 8,494,748 respectively.
The timing difference is too small to justify a production change on this
panel. Sixteen positive controls and 256 separate legal-scramble controls
passed dual replay. No new global coverage is credited.

Build with `c++ -O3 -std=c++17 edge_subset_pdb.cpp -o NEW_EXE`, then run
`NEW_EXE TABLE_DIR/moves TABLE_DIR/goals NEW_TABLE`. The expected table
SHA256 is recorded in edge-subset-verify.json. Run
`edge_subset_verify.py NEW_TABLE NEW_VERIFY_JSON` and
`edge_subset_search.py TABLE_DIR MASK MASK_REPORT NEW_REPORT NEW_TABLE
--seed 14920270104 --bodies 16 --corners 8`.
The table directory is created by ratio_mask_production_prepare.py.
