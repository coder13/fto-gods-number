# Four-block decision diagram diagnostic

The visible state is split into corners, edges and the two center
sides. Each move acts separately on the four blocks. The reduced
trie stores the full relation among blocks, sharing identical suffixes.
Union removes duplicate full states; it never multiplies independent
projection counts. A move image permutes the values on each arc.

FactorReachability.lean proves that the physical block encoding is
injective and commutes with moves. It proves the equivalence of the
abstract block ball and within-budget reachability, and the global
23-turn gate. This does not verify the Python implementation.

The bounded diagnostic completed depths 0–3 with respectively 12,
204, 2,700 and 34,956 visible states. Literal enumeration agrees.
All 24 block orders were compared at depth 3. The best two orders
used 76,704 arcs, versus 100,560 for the initial order. The bounded
run stopped before depth 4 at the arc budget. No claim is made for
depth 4 or 23. The coordinator requested retirement of this global
expansion, so it is archived without a larger run.

Reproduce from the repository root

    python3 -B lower/h200/global_checker_factor_order.py
    python3 -B lower/h200/global_checker_factor_mdd.py --order 2130 --arcs 500000 --ops 10000000 --seconds 20

The reports are results/global-checker-factor-{order,mdd}.json.
