# Full-edge projection pilot

The table indexes the positions of ten of the twelve labelled edges. All
projected moves are even, so the last two positions are determined by parity.
The builder reached all 239,500,800 ranks and checked 3,832,012,800 Bellman
transitions. Its diameter was 11. The table occupies 239.5 MB and took
130.8 seconds to build and check on the test Mac.

A disjoint 128-root CPU holdout exhausted every fixed-prefix subproblem.
The existing ratio/mask search took a 3.342 s median. The forward edge
bound took 2.654 s, and adding the inverse lookup took 2.581 s.
The forward and inverse modes visited the same 6,863,154 nodes, as expected
for the exact edge projection with the frame conjugation property.
The small timing difference between these modes is noise. The baseline
visited 9,138,548 nodes. Sixteen positive controls and 256 legal-scramble
controls passed dual replay. No new solutions or global coverage were found.

This table has substantial setup and memory costs. The result is scoped to
fixed-prefix CPU suffix searches, and does not establish a GPU speedup or
a full-search completion estimate. The projected group argument is given in
EDGE-SUBSET-PILOT.md.

Build with `c++ -O3 -std=c++17 edge_full_pdb.cpp -o NEW_EXE`, then run
`NEW_EXE TABLE_DIR/moves TABLE_DIR/goals NEW_TABLE`. Run
`edge_full_verify.py NEW_TABLE NEW_VERIFY_JSON` and
`edge_full_search.py TABLE_DIR MASK MASK_REPORT NEW_REPORT NEW_TABLE
--seed 14920270106 --bodies 16 --corners 8`.

## Cross-gated follow-up

The stronger cross-palette search was tested on another 128 disjoint roots.
All exhausted with zero hits or caps. Its median was 3.397 s without the
full-edge bound and 3.138 s with it, a noisy 1.08×. Nodes fell from 7,508,838
to 6,546,896. This does not yet justify the table's cost for global use.
See `cross-edge-full-holdout.json` and `cross_edge_full_search.py`.
