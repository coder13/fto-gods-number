# Joint unlabelled-centre distance

The two centre palettes each partition 12 sites into four colour triples.
This projection forgets the names of the four colours independently in
each palette. Each palette has 15,400 partitions, giving 237,160,000
joint states. Moves permute sites, so the projection is well-defined.
Every solved frame projects to the same pair of partitions.

An exact multi-goal BFS visits the entire product. It verifies inverse
arcs, distance inequalities and a descending neighbour at every non-goal
state. The maximum is 10, attained by four projected states. The driver
reconstructs a legal physical state and replays the 10-turn descent.
The saved state has exact physical distance 10, since the projection
provides a lower bound and the replay reaches a solved frame.

```sh
python3 -B lower/h200/global_checker_center_pair.py
```

The run uses approximately 1.2 GB for distances and the queue, plus
overhead. The saved histogram is in
`results/family-wave/center-pair-unlabelled.json`.

This relaxation is useful as a joint heuristic. It cannot certify a
24-turn state. In particular, an independently minimized nonnegative
cost partition between this centre projection and the full edge
projection has maximum at most 10 + 11 = 21, when combined turn costs
are at most one. This follows by pricing each projection's unweighted
path. It is a ceiling on that heuristic, not on full FTO distance.
The BFS and its histogram are computational, with no new Lean proof of
the concrete table.
