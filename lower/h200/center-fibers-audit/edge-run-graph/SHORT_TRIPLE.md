# Short internal segment for thirteen or more runs

Choose a shortest full-state solution, breaking ties by fewest runs.
Each run then has minimum board cost. In any positive integer sequence of
13 run costs with total at most 23, there is an internal triple with
middle cost 1 and outer costs summing to at most 5.

The small recurrence in `short_triple.py` checks the claim. Its state is
the last two costs, and it rejects an appended cost c when the last two
are a,1 and a+c≤5. Costs at least 6 may be capped at 6 without changing
the predicate or increasing the minimum. The minimum total avoiding the
triple is 24 for 13 runs. A longer sequence has a 13-run prefix, so the
same obstruction applies. Twelve runs can avoid it at total 22.

The resulting three-run segment costs at most six. Enumerating the
physical actions with both orientations gives 814,400 distinct actions
from 1,008,640 priced tuples. Of these, 107,648 have a representation
in at most two runs at no greater cost. They can be removed for a
shortest solution with the fewest runs. The resulting bank has 706,752
actions, with minimum represented costs 3/4/5/6 in counts
576/8,064/76,032/622,080. The script checks the complete shorter bank
through six turns.

For an unrestricted fixed middle turn b, the two outer board factors
range over a group A of order 933,120. The map (a,c) → a b c has
uniform fibers of size |A ∩ b A b⁻¹| = 108. The script checks this
intersection and the transitive action on the eight middle turns under
side-preserving symmetries. Thus there are 8,062,156,800 actions for
that fixed middle turn before imposing costs. The priced bank above
uses explicit full-site deduplication instead of dividing by 108,
which would be invalid for bounded-cost factors.

For a route of at least 13 runs, this bank supplies an internal segment
m of cost d≤6. A complete residual check still needs to find or exclude
all joins g u m v = x with |u|+|v|≤23−d, using full colored states
and every solved frame g. The split can be anywhere; both outer words
are unrestricted in this sufficient exhaustive test. Routes of at most
12 runs remain a separate obligation. The bank is not a solution
catalogue for full states and no speedup or distance-24 result follows.

```sh
d=lower/h200/center-fibers-audit/edge-run-graph
python3 -B "$d/short_triple.py" > /tmp/fto-short-triple.json
cmp "$d/short-triple.json" /tmp/fto-short-triple.json
```
