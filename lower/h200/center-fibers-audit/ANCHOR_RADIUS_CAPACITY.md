# Capacity of all anchors through four moves

This extends the Global search's short-anchor capacity bound. Enumerate all
distinct full states within four face turns of any of the 12 goals. For each
anchor, count its minimum access cost and its stabilizer under the left core
on the selected center side. For each normalized middle word, use the largest
compatible left price histogram and the actual right price histograms.
Multiply by the anchor stabilizer and sum over all anchors and middles.
This deliberately counts overlaps and ignores unreachable target palettes.

The radius-three union has at most 91.2242% of any named slice at total
budget 23 with at most five middle moves. Thus this particular route class
cannot cover a whole named slice. At budget 21 the upper bound is 21.6615%.
Radius four gives 676.2320% at budget 23 and is inconclusive. Its bound
does not establish that even one full slice is covered.

| Anchor radius | Distinct anchors | Budget 23, middle ≤5 | Budget 21, middle ≤5 |
| ---: | ---: | ---: | ---: |
| 0 | 12 | 0.0433% | 0.0390% |
| 1 | 204 | 0.7353% | 0.4187% |
| 2 | 2,700 | 9.7790% | 3.0649% |
| 3 | 34,956 | 91.2242% | 21.6615% |
| 4 | 451,980 | 676.2320% | 118.2978% |

The calculation uses the native factorization and legal slice population
from the project. The route order is A-middle-B. This upper bound applies
to the specified family, not arbitrary solutions. The depth-two histogram
and capacity reproduce the Global search's earlier bound.

From `lower/h200`, run

```sh
python3 -B center-fibers-audit/anchor_radius_capacity.py > /tmp/anchor-radius.json
```

Compare the output with `center-fibers-audit/anchor-radius-capacity.json`,
ignoring the elapsed seconds field.
