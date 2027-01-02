# Full-state residual test for the endpoint cut

Let G be the twelve solved frames and x a legal full colored state. Let
S2 contain the two-run actions with board cost 2–5. Let S4 contain the
four-run tuples whose first pair costs 6–9, second pair costs 2–5, and
total cost is at most 11. Retain each action's cheapest represented cost
d. The two-run bank has 126,064 distinct actions. S4 has at most
67,389,825,024 tuples per starting board before endpoint collisions.

For each d, form F_d from all g in G by applying an action of S2 or S4
of cost d. Form R_d by applying those actions to x. If a state occurs at
multiple costs, retain its lowest cost. Check either of the following
with exact unrestricted full-state distances

- some y in F_d has distance to x at most 23−d
- some y in R_d has distance to G at most 23−d

Also check whether x has a solution of at most seven runs and 23 turns.
A positive result in any test gives a solution after replaying the joined
word. If all tests are complete and negative, x is outside the 23-ball.
To establish distance exactly 24, a separate 24-turn witness is required.

Completeness follows from the endpoint cut in the main README. Reversing
a word means reversing the order and inverting each turn. The residual
must use the same full colored state at the join, including corners,
edges and both center colors. A projection match or an incomplete
residual bank cannot certify a positive or negative respectively.

## Measured overlap and symmetry

`residual_cost.py` builds only the two-run endpoint sets for archived
B03. It takes about four seconds locally. No residual search is run.
The 126,064 actions give 126,054 distinct states from B03. From all
twelve goals they give 1,512,768 distinct states. Their direct intersection
is empty. This only rules out a direct join of these two short banks.

The paired symmetry group has order 576. B03 has trivial stabilizer and
576 distinct images. Thus the 126,054 target states have no within-target
symmetry reduction. The goal bank is invariant under the full group.
Its 1,512,768 states comprise 2,628 full-group orbits, including 2,626
of size 576 and two of size 96. The calculation uses one goal and its
48-element stabilizer after checking that the twelve goal banks are
disjoint.

These orbit counts do not divide the number of residual comparisons for
a fixed x by 576. A symmetry must transform the two ends of a distance
query together. One can reuse a representative across transformed targets,
or reduce by the stabilizer of x. For B03 the latter is trivial. In
particular, independently canonicalizing both ends can give false joins.

The four-run branch has not been enumerated or deduplicated. Before
collisions it has up to 134,779,650,048 tuples at a single endpoint,
and 1,617,355,800,576 across twelve goals. No practical runtime follows
from these counts. Its residual budgets are 12–15 turns, compared with
18–21 for the two-run branch. A naive depth-k tree has at most
1 + 16 sum(14^i, i=0..k−1) nodes after removing consecutive same-face
turns. At k=12 this is 69,777,122,923,441 nodes; at k=21 it is
1,441,668,401,174,138,119,197,617. These are loose word-tree upper
bounds, not measured state counts or work estimates.

## Reproduce

From the repository root

```sh
d=lower/h200/center-fibers-audit/edge-run-graph
python3 -B "$d/residual_cost.py" > /tmp/fto-residual-cost.json
cmp "$d/residual-cost.json" /tmp/fto-residual-cost.json
```
