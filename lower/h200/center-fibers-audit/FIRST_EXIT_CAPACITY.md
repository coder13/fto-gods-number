# Earliest entrance into the solved-body neighborhood

Let the region contain bodies equal to any solved frame or to that frame
after one face turn. Corners are unrestricted. Consider solutions of at
most 23 moves that visit the region by move k.

Choose a solution and entrance with minimal entrance depth j for each
starting state. Reverse the prefix from the entrance to the start and
normalize it by combining same-face turns and ordering adjacent commuting
turns. A shorter equivalent prefix would contradict minimality. No
positive-depth intermediate body of the normalized reverse prefix can
belong to the region, since that would also give an earlier entrance.
For j > 0 the entrance body must be a one-turn neighbor. An entrance at a
solved body would have passed through a neighbor one move earlier.

The script enumerates the first three reverse moves, requiring all their
bodies to lie outside the region. It then counts locally normalized
continuations with the last move retained at the seam. Shorter prefixes
are counted directly. For each entrance frame and neighbor, the number
of possible corners is bounded by the independently replayed correction
counts in NEAR_BODY_CAPACITY.md. Words and corner choices can collide,
so summing their products is an upper bound on distinct positions.
The depth-zero case is counted separately.

| Maximum entrance depth | Smallest upper bound | Largest upper bound |
| ---: | ---: | ---: |
| 18 | 6.0204% | 6.2911% |
| 19 | 77.9171% | 80.1612% |
| 20 | 1010.1903% | 1029.4466% |

No named slice can be fully covered with such an entrance by move 19.
At depth 20 the tuple bound is inconclusive. These are upper bounds on
coverage, conditional on the project's state count. They do not establish
the global diameter or exclude later entrances.

From `lower/h200`, generate the prerequisite files as described in
NEAR_BODY_CAPACITY.md, then run

```sh
python3 -B center-fibers-audit/first_exit_body_capacity.py > /tmp/first-exit.json
cmp /tmp/first-exit.json center-fibers-audit/first-exit-body-capacity.json
```

The C++17 counter is compiled in a temporary directory. The JSON contains
the integer bound for each named slice and entrance depth. This calculation
has not been formalized in Lean.
