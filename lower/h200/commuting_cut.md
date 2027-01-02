# Commuting cuts of solution scrambles

A solution scramble induces a dependency order on its turns. Earlier turns
that do not commute must precede later ones. Every ideal of this order
can be moved to the front by commuting adjacent turns. Insert one turn
at that cut, and reverse the resulting scramble from the original goal
to obtain a new position with a solution of at most 23 turns.

The bounded pilot enumerated all ideals for the 766 eligible source
scrambles. It found 18,293 ideals, of which 922 were not ordinary prefixes.
The 14,752 insertions at those additional cuts produced 11,057 distinct
canonical positions beyond the previous interior, boundary and shortlex
baselines. All witnesses passed dual-model replay and independent provenance
checks. The audit found zero matches in the three frozen pilot indexes,
and the target-mask check found zero matches in either 8,192-body panel.
No global proof credit is established.

The frozen outputs are under `results/family-wave/commuting-cut-v1`.
Reproduce from the repository root with new output paths.

```sh
python3 -B lower/h200/commuting_cut_pilot.py \
  lower/h200/results/family-wave/body-pilot-audit-v1 \
  lower/h200/results/family-wave/interior-neighbor-v1 /private/tmp/cuts-new
python3 -B lower/h200/commuting_cut_audit.py \
  lower/h200/results/family-wave/body-pilot-audit-v1 /private/tmp/cuts-new
```

The target-panel intersection uses `interior_neighbor_targets.py` with
the output directory and the frozen `fto-shards-audit` panel directory.
The panel files are identified by decompressed hashes in the overlap report.
The insertion lemma is in `lean/Fto/Lower/InteriorNeighbor.lean`.
