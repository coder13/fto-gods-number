# Cost-coupled triples for twelve or more runs

For a word with 12 or more runs and at most 23 turns, some consecutive
triple has middle cost at most two and outer costs summing to at most five.
The recurrence in `priced_triples.py` gives minimum total costs avoiding
this pattern of 16, 17, 20, 21 and 24 for 8 through 12 runs. The last
number proves the statement for every longer word by taking a 12-run
prefix. Costs of six or more can be capped at six in this recurrence.

Choose a shortest solution with the fewest runs, then lexicographically
minimize its sequence of physical run actions. Fix a middle board action
b. Write A for the opposite board group, and H = A ∩ b A b⁻¹. Two
triples with this same middle action agree precisely when their outer
pairs are related by

```
(a, c) → (a h, (b⁻¹ h⁻¹ b)c),  h in H.
```

For each class, minimize the sum of outer board costs, then the number
of nonidentity outer actions, then the lexicographic pair. A selected
shortest/fewest-runs word uses this representative when both outer
actions are nonidentity. A cheaper replacement contradicts shortestness.
An equally cheap replacement that removes a run contradicts the tie
break. With no merged runs, an equal-cost, equal-run lexicographic
improvement contradicts the final tie break.

The physical group has order 933,120. The intersection H has order
108 for a one-turn b and 2 for each of the two symmetry classes of
two-turn b. Enumerating the fixed-middle classes gives 3,379,296
canonical triples per orientation, versus 3,530,240 raw tuples.
This is about 4.28% fewer tuples. Different middle actions can still
produce the same full action. No full-state coverage or runtime gain
has been measured.

The forced segment costs at most seven. A complete residual test still
requires g u m v = x on full colored states with |u|+|v| ≤ 23−d for
every retained segment m of cost d, every goal g, and all unrestricted
outer words. Routes with at most 11 runs remain a separate obligation.
The code checks the group sizes, the symmetry classes, and a direct
small-cost product enumeration against the fixed-middle calculation.

```sh
d=lower/h200/center-fibers-audit/edge-run-graph
python3 -B "$d/priced_triples.py" > /tmp/fto-priced-triples.json
cmp "$d/priced-triples.json" /tmp/fto-priced-triples.json
```
