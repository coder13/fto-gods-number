# Full-edge distance projection

The 12-edge projection has 239,500,800 legal even permutations.
Under the 576 move-preserving symmetries these give 416,888 classes.
A multi-goal BFS to the 12 solved frames has maximum distance 11.
Exactly 288 projected permutations (one symmetry class) attain 11.

The program builds the full quotient adjacency, verifies reversibility,
checks descent and the distance inequalities, and weights each class by its
orbit size. The Python driver independently checks move conjugation and frame
preservation, replays an 11-turn projected solution, and compares raw BFS
layers through depth four.

```sh
python3 -B lower/h200/global_checker_edge_distance.py
```

The deterministic result is in
`results/family-wave/edge-distance-projection.json`. Runtime is omitted
from the saved result because it depends on the machine.

## Scope

This is a computational projection result. It ignores centres and corners.
Together with the corner projection maximum of 6, it rules out a proposed
additive heuristic that independently minimizes corner-only and edge-only
costs, with nonnegative combined cost at most one per turn. Each minimum is
bounded by its unweighted path length, so their sum is at most 17. This
ceiling applies to that heuristic, including arbitrary per-turn allocations.
It is not an upper bound on full FTO distance. Coupled abstractions or
other admissible bounds can escape the ceiling. No new global coverage is
certified here.
