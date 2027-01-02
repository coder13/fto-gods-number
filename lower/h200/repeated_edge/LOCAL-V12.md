# Joint centre and edge pruning

The new tables combine three named edges with one unlabelled centre
palette. Each table has 20,328,000 entries. A multi-goal BFS uses the
aligned projections of all 12 solved frames. The native builder checks
inverse arcs, distance inequalities and a descent for every reached
entry. The Python driver checks physical transitions on all frames.

The comparison samples 256 evenly spaced witnesses from the frozen v2
serial archive. At each step with at most 12 moves remaining it tests
the other 15 moves. No known witness was rejected.

Against separate edge and single-palette projections, the joint
tables rejected 7,010 additional branches among 46,080 tested siblings.
Against the stronger baseline of corners plus four edges and paired
centre palettes, they rejected just **85 additional branches** among
30,720 siblings with at most seven moves left. The paired-centre table
is truncated after depth seven, with eight as the sentinel. That is
sufficient for those pruning decisions. The baseline rejected 29,424
of the 30,720 siblings, leaving 1,296. The new tables rejected 6.56% of
those survivors.

The stronger comparison makes the additional 40.7 MB of tables a
low-priority optimization. No search tree was completed and no new
positions were certified. The measured 159.8 seconds includes table
construction and the comparison. No GPU speedup is established.

Reproduce from the repository root with a fresh output path.

```sh
python3 -B lower/h200/repeated_edge/center_edge_pdb.py \
  lower/h200/results/family-wave/repeated-edge-trial-v2/evidence.tar.gz \
  /tmp/fto-center-edge-pruning.json --samples 256
```

The saved report is `lower/h200/results/family-wave/center-edge-pruning-v12.json`.
The native tables are temporary. These projections have not been
linked to Lean.
