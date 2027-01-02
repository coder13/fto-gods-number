# Bounded symbolic reachability experiment

The multi-valued decision diagram represents sets of complete states as a
union of paths through invariant site-orbit coordinates. A move permutes
each coordinate, and union coalesces identical suffixes. The optional
piece encoding uses position sets for all but the last colour in each
orbit. The implementation computes complete balls only through the last
reported depth. Resource exhaustion discards the incomplete next layer.

For the single solved frame, the orbit order `aebc` gives 1, 17, 225, 2,913,
37,665 and 486,001 states at radii 0 through 5. Depth 5 uses 371,146 reachable
nodes and 857,146 arcs. With an 800,000-node cap the next layer did not
finish. The explicit set is checked through depth 3. The depth-5 counts
are computational output, not a Lean theorem. The saved order sweep is
a small depth-4 comparison, not evidence of scalability to radius 23.

```sh
python3 -B lower/h200/global_checker_mdd.py --order aebc --depth 6 --max-nodes 800000 --max-arcs 6000000
python3 -B lower/h200/global_checker_mdd.py --encoding pieces --order ceab --depth 4
```

This representation does not yet compress the global search sufficiently.
In particular, a node count is not a bound on the cost of later layers.
