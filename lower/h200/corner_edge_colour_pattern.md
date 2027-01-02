# Coupled corner, edge and centre-colour projection

This exact projected distance tracks all corners, the position of one named
edge and the three sites of one centre colour. All 12 solved frames are
goals. Each physical move projects to a move of unit cost, so the distance
is an admissible lower bound. Taking a maximum over move-preserving
symmetries preserves admissibility.

The table has 30,412,800 bytes and diameter 9. The independent physical
scramble enumeration checks every projected layer through depth 3.
Random adjacent states also pass consistency checks. The companion
two-edge/centre table has 48,787,200 entries. These are native checks,
with no Lean proof of the new table.

In the 256-walk, 576-symmetry test at depth 16, the edge/centre bound
pruned 176 walks and the combined bound pruned 229. In the 16-symmetry
bounded DFS test with 50,000 starts at depth 15, baseline node counts
through depth 18 were 50,000, 646,860, 4,405,038 and 67,618. Checking
the coupled projection at depths 16–17 gave 50,000, 646,860, 3,219,414
and 1,428. Depth 18 is a frontier, not a solved set.

The median CPU times of three native runs were 1.9795 s for the baseline
and 1.9507 s for the depth-16–17 gate. This difference is too small to
establish a production speedup. Table construction and compilation are
excluded. The harness is not the production single-target solver.
No global coverage or distance exclusion follows from the sample.

Reproduce from the repository root

```sh
python3 -B lower/h200/corner_edge_colour_pattern.py \
  --samples 256 --depths 15 16 17 --all-symmetries
python3 -B lower/h200/corner_edge_colour_pattern.py \
  --samples 256 --depths 16 --native-probe --probe-starts 50000
python3 -B lower/h200/corner_edge_colour_pattern.py \
  --samples 1 --depths 16 --search-probe --native-probe --probe-starts 512
```

The final command compares the native trees with an independent Python
implementation. Frozen outputs are in `results/corner-edge-colour-{full,native}.json`.
