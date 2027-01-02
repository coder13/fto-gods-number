# A majority of each slice needs a long head and a short terminal run

Starting at any of the 12 goals, take an arbitrary head followed by a run on either checkerboard at total cost ≤21. For **every** selected named slice, heads of length ≤16 supply at most **447,531,290,168,902,588 of 1,019,744,590,233,600,000** states. At least **572,213,300,064,697,412** states (56.1133%) must therefore use a head of length ≥17 and a final run of cost ≤4 in any successful 21-turn catalogue. Read from the scramble toward a goal, this is an opening run of at most four turns.

| Head cap | Maximum fraction covered at 21 |
|---:|---:|
| 13 | 0.954% |
| 14 | 4.970% |
| 15 | 16.424% |
| 16 | 43.887% |
| 17 | Inconclusive |

The count at 17 is 104.891% of the census before deduplication at the worst slice. No extension of this obstruction to 17 follows. The result concerns the fixed 21-turn slice strategy. It gives no unrestricted distance exclusion or bound on the true optimum of a particular target.

## Why the improved bound holds

Keep the [previous head normalization](TERMINAL.md), which absorbs terminal-board moves from the final commuting axis into the tail. Replace the uniform cap on the number of affordable tails by the exact charge distribution for each projected permutation. For each checkerboard separate the 60-site generators into permutations supported on edges and that board’s centers and permutations on the complementary sites. BFS on the two projected groups gives sizes 81 and 11,520. A second BFS using the same move in both components reaches their entire product and prices every labelled permutation. Group the distances by that permutation's action on the 12 sites of the named palette.

For each target palette z, head length i, terminal board b and labelled price j, count all normalized heads reaching the inverse image of z under each price-j action, with multiplicity. The distance is invariant under inversion, so applying the actions to z yields the same sum. Sum over i ≤ head cap, i+j ≤21 and both boards. The full payment for a head spelling and a tail action gives a single endpoint. Different pairs can still reach the same endpoint.

## Verification and use

The native model and legal inventory are premises. Summing over all 12 prices exactly reproduces all 864 prior unpriced increments on the 24 slices. An independent direct 60-site BFS and explicit ordered head enumeration check 1,200 cases through four moves on each side. No Lean proof is asserted. Use the per-slice bounds to evaluate unions with other routes on the same denominator, such as heads ≥17 with bounded run count.

```sh
python3 -B followup/terminal_counts.py
python3 -B followup/terminal_price_audit.py
```

[Priced action BFS](terminal_prices.hpp) · [Head DP](terminal_counts.cpp) · [Per-price table](terminal-prices-12.csv) · [Per-slice deficits](terminal-residual-21.csv) · [Audit log](terminal_price_audit.log)
