# Nested invariant projections, constructive ≤23 pilot

Use the fixed-frame state `run (run (run solved k) v) u`. The outer
factor `u` ranges over one shortest path for each of the 239,500,800
even edge arrangements. The middle factor `v` fixes labelled corners and
edges, and ranges over 9,623,175 distinct pairs of center colorings.
It is constructed by conjugating ≤12-turn center-only labelled actions
by paths of length ≤2. The inner factor `k` fixes the noncorner colors
and ranges over 225 corner colorings made from zero, one, or two
nine-turn loops. Retain triples whose recorded costs sum to at most 23.

The projections onto edges and onto edges plus centers are move invariant.
Distinct edge projections separate `u`; once `u` is fixed, distinct
center projections separate `v`; once both are fixed, invertibility of
the moves separates `k`. Thus the cost convolution counts distinct
fixed-frame states in this particular ordered product. The generic
injection and constructive budget theorem are in
`lean/Fto/Lower/InvariantFactor.lean`. The arithmetic on the frozen
histograms is checked in `InvariantFactorCount.lean`.

The product contains **179,289,333,199,886** states. Dividing by the
maximum 576 equivalent fixed-frame states gives a conservative lower
bound of **311,266,203,473** symmetry classes in this set. This is not an
exact orbit census. Relative to the earlier selected symbolic region of
2,277,675 classes, at least 311,263,925,798 classes are outside that
region, conditional on the native counts. Other historical inventories
have not been reconciled. This is a small fraction of the full legal
space, and it does not establish global coverage or a new lower bound.

## Evidence and scope

* `edge-hist.json` comes from a native BFS over the even edge permutation
  projection and a check of all 3,832,012,800 directed Bellman arcs.
  Other pieces are unconstrained. A separate Python BFS checks depths 1–5.
* `banks-ab.json.gz` contains the base ≤12 center witnesses and the
  ≤18 corner witnesses. The count script replays each in the Python model.
* `center-conjugates.json` records the native histogram of the union of
  conjugates, keeping the cheapest recorded cost per pair. All 104,956
  input labelled actions are physically replayed by the generator;
  217 conjugates are additionally replayed in Python. This histogram and
  the edge BFS are computational inputs to the Lean arithmetic, and the
  full concrete banks and census are not kernel-linked.
* The identity is included in each bank. Costs are constructive upper
  bounds for these representatives, not unrestricted full-state distances.

## Reproduction

From the repository root, choose fresh output paths. These native
experiments require a C++17 compiler and roughly a few GB of RAM for the
edge BFS. The long BFS is optional if using the frozen histogram.

```sh
python3 -B lower/h200/global_checker_fixed_edge_hist.py --output /tmp/edge-hist-new.json
python3 -B lower/h200/global_checker_nested_factors.py --projection AB --output /tmp/banks-new.json
python3 -B lower/h200/global_checker_center_conjugates.py --output /tmp/center-conjugates-new.json
python3 -B lower/h200/global_checker_nested_count.py --output /tmp/nested-count-new.json
(cd lean && lake env lean Fto/Lower/InvariantFactor.lean)
(cd lean && lake env lean Fto/Lower/InvariantFactorCount.lean)
```

The final count command uses the frozen files in this directory. The
native runs can vary in timing and representative choice. The frozen
`count.json` includes hashes of the inputs used for its arithmetic.
