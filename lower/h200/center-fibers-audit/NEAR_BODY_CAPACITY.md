# Routes through a body one turn from solved

The body consists of edges and centers. Extend the solved-body route class
to include any intermediate state whose body equals that of a solved frame
after one face turn, with arbitrary corners. The remaining moves may use
all pieces and reach any solved frame.

There are 192 distinct neighboring bodies. The paired symmetry action
transports the representative to all of them, preserves the corner
projection, permutes the moves and preserves the goal set. These properties
are checked in the script.

For each named slice, count locally normalized words from each of the 192
frame/turn pairs to its selected center palette. Multiply the count at depth
(j) by an upper bound on the number of corner rows correctable from the
neighboring body in (23-j) moves. Sum through the entrance depth (k).
Adding the solved-body bound gives an upper bound for the union. The counts
include collisions between words, corners and the two route classes.

A 5+5 meet-in-the-middle enumeration gives exact correction counts through
budget 10 for the representative body. The counts at budgets 0 through 10
are 0, 1, 1, 1, 1, 1, 1, 1, 4, 7 and 32. The 32 witnesses are replayed in
the native and independent geometric models. For larger budgets the
corner-only projection supplies a safe upper bound.

| Maximum moves before the intermediate body | Smallest union upper bound | Largest union upper bound |
| ---: | ---: | ---: |
| 18 | 7.3342% | 7.7140% |
| 19 | 94.9820% | 98.1204% |
| 20 | 1231.9186% | 1258.7895% |

These are fractions of each named slice's population. The union cannot
cover any entire slice if the intermediate body must be reached by move 19.
The bound at 20 is inconclusive. The result is conditional on the project's
legal-state product count and is computational evidence, without a Lean
formalization. It does not exclude solutions that reach this region later.

## Reproduction

From `lower/h200`, regenerate the solved-body result first, then the
neighbor result.

```sh
python3 -B center-fibers-audit/corner_route_palette_capacity.py > /tmp/solved-body.json
cmp /tmp/solved-body.json center-fibers-audit/corner-route-palette-capacity.json
python3 -B center-fibers-audit/near_body_route_capacity.py > /tmp/near-body.json
cmp /tmp/near-body.json center-fibers-audit/near-body-route-capacity.json
```

A C++17 compiler is required. The JSON records all per-slice integer bounds
and correction witnesses.
