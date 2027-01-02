# Two-palette binary cost partition

This experiment asks whether splitting the cost of each face turn between
two independent centre-palette projections improves the existing search
heuristic. Each palette has 369,600 balanced colourings. A mask specifies
the faces free in palette A. Its complement is free in palette B. A paid
turn costs one. The sum of the two projected distances is admissible since
each physical turn is charged once. Each projection may use any of the
12 solved frames. Taking the maximum over move-preserving symmetries is
also admissible.

The zero-cost scan checks all 256 masks. Only 32 masks have a nontrivial
positive distance on both sides. For any other mask, one side is zero
everywhere and the other side cannot exceed its ordinary unweighted
distance. Therefore the weighted experiment needs only those 32 masks
and the two ordinary tables. The zero sets from 0–1 BFS are checked
against the separate zero-cost traversal.

On 896 deterministic nonrepeating-face walks, the additive bound exceeded
the ordinary centre-only bound 226 times. It never improved the maximum
of the existing two-edge/centre table and the ordinary centre bounds.
At walk depth 18, centre-only pruning rose from 35 to 67 of 128, while
the edge/centre bound already pruned all 128. This does not establish
dominance on all legal states. The tested decomposition provides no reason
to integrate this heuristic into the production search.

Across every entry of the weighted tables, the ordinary palette maximum is
7 and the additive bound is at most 8. The latter follows by summing the
two individual table maxima for each allocation. This is a bound on the
heuristic, not on the puzzle diameter.

Reproduce from the repository root with

```sh
python3 -B lower/h200/global_checker_cost_zero.py
python3 -B lower/h200/global_checker_cost_weighted.py --samples 128
```

Results are in `results/global-checker-cost-{zero,weighted}.json`.
The experiment uses native computational checks and sampled walks. It
supplies no full-state distance certificate or Lean proof.
