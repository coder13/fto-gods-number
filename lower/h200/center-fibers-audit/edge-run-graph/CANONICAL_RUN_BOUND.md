# Local price constraints on eight through eleven runs

Take a shortest solution with the fewest runs, breaking remaining ties
lexicographically by the sequence of physical run actions. For a
consecutive triple with middle board cost at most 2 and outer costs
summing to at most 5, the fixed-middle canonical rule in
`PRICED_TRIPLES.md` is necessary. Its allowed count by total price
comes from `priced-triples.json`. Other triples are left unrestricted.

For each run count, tile the sequence with disjoint triples and leftover
single runs. Convolve their price histograms through 23. This gives an
upper bound on the number of selected shortest-word tuples. The
constraint can be applied independently on disjoint triples. The two
orientations have equal counts by the paired board-swapping symmetry.
Multiply by two starts and twelve goal frames for a loose global bound.

The resulting upper retains 92.90%, 82.58%, 75.49%, and 68.58% of the
unfiltered priced tuples for 8, 9, 10 and 11 runs respectively. Even the
smallest resulting global upper exceeds the fixed-frame legal population
by more than fifty times. It therefore gives no global coverage obstruction.
Distinct tuples can reach the same full state, and only one tiling of
triples is counted. No full-state residual solver was run.

```sh
d=lower/h200/center-fibers-audit/edge-run-graph
python3 -B "$d/priced_triples.py" > /tmp/fto-priced-triples.json
cmp "$d/priced-triples.json" /tmp/fto-priced-triples.json
python3 -B "$d/canonical_run_bound.py" > /tmp/fto-canonical-run-bound.json
cmp "$d/canonical-run-bound.json" /tmp/fto-canonical-run-bound.json
```
