# Cost-partition pattern bound pilot

We tested additive lower bounds from two projections: all 24 corner
stickers and six named edges. Each projected goal includes all 12 free
frames. A turn costs either zero or one in each projection, with
complementary face assignments. More generally, any nonnegative
per-turn prices at most one obey the ceiling below.

The unweighted corner graph has 11,520 reachable projections and maximum
distance 6 to a goal. The six-edge graph has 665,280 projections and
maximum distance 7. The program checks all arcs for the distance
inequality and checks a descending neighbour for every non-goal vertex.
Consequently the sum of independently minimized prices is at most 13:
each projection can use its unweighted path, whose price is at most its
length. This particular heuristic cannot certify distance 24, regardless
of the allocation. The ceiling is on the heuristic, not the FTO diameter.

The 4/4 face-cost sample is weaker still. Across six face-subset orbit
representatives and their complements, with the fixed named six-edge
pattern, the largest sum of the two separate maxima was 3. The corner
projection was zero throughout. The program does not infer results for
all other named edge patterns from these samples.

```sh
python3 -B lower/h200/global_checker_cost_sweep.py --edges 6
```

The saved output is `lower/h200/results/family-wave/cost-partition-sweep.json`.
The lower-bound pilot is computational. The Lean theorem
`CostPartitionCeiling.sum_ceiling` proves the generic cost inequality
conditional on projected path ceilings. No new candidate distance or
global coverage is certified. Stronger abstractions must retain more
coupling between pieces than these independently minimized projections.
