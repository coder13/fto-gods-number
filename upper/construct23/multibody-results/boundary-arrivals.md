# Boundary fusions

For the correction-first `MultiBody` bank, consider `k ++ v ++ u` with
18-turn correction, four-turn middle, and a depth-two or depth-three
outer representative. Fuse the last move of `k` with the first of `v`,
and the last move of `v` with the first of `u`. Equal turns save one;
inverse turns save two. The two boundaries are disjoint because `v` has
four moves. A depth-two arrival needs one saved turn, and a depth-three
arrival needs two.

`BoundaryFusion.lean` proves endpoint preservation, the exact saving
formula, and coverage at the resulting budget. It also checks one concrete
word at each depth. `boundary_arrivals.py` checks the bank projections and
counts all triples accepted by this specific fusion rule using endpoint
histograms. It independently geometrically replays two example routes.
Run `python3 -B upper/construct23/boundary_arrivals.py --output /tmp/boundary.json`
from the repository root. The result is in `boundary-arrivals.json`.

Depth two adds 946,176 fixed-frame states and depth three adds 4,426,752.
The 5,372,928 states are distinct within this construction: outer edge
projections separate arrivals, middle body projections separate middles,
and applying a fixed suffix is injective on distinct correction endpoints.
The earlier depth-three product uses only corrections of length ≤16, whose
endpoints differ from the selected 18-turn corrections. The earlier wide
and reordered products use only depth-zero/one outer edges. This yields
30,646,549 states in the union of these specific earlier products and
the new states, including the prior 88,638 reordered additions.

These are native exact counts for the specified words and fusion rule.
The Lean proof is generic with two concrete examples; it does not kernel-check
the entire native count. Other inventories and symmetry overlap remain
unreconciled. This correction-first construction does not establish membership
in Global's arrival-first B masks.
