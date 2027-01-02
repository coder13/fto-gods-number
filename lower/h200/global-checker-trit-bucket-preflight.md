# Shared edge-product bucket preflight

For the B04 observed price sequence, start on board A and split the
12-run sequence after six runs. Build only the first five trit choices
from each end, reversing and inverting the right-side edge actions.
The raw prefix cap is 1,000,000 per side.

| Side | Raw five-run tuples | Distinct edge products | Largest bucket |
| --- | ---: | ---: | ---: |
| Left | 786,432 | 682,184 | 12 |
| Right | 331,776 | 211,653 | 128 |

The sixth trit has 8 left-side options and 81 right-side options.
Thus extending distinct keys has at most 5,457,472 and 17,143,893
key-option pairs respectively, before further collisions. This is a
projection-only preflight. Equal edge products can carry different
center and corner actions. A full certificate must preserve provenance
or equivalent full-action data for every contributing route.

The separate price-join-cost report gives exact average numbers of
matching trit and full-action tuples over all even edge permutations.
This average follows by counting each tuple once at its edge product.
It gives no guarantee for a particular target edge. A shared index can
reuse these buckets across targets with the same edge, profile and
orientation. Center/corner intersections and total build/query cost
remain unmeasured.

Run `python3 -B global_checker_trit_bucket_preflight.py` and
`python3 -B global_checker_price_join_cost.py` in lower/h200.
No six-run half expansion, full-state join or solver was run.
