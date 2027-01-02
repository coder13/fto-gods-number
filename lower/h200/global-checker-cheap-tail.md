# Interleaved heads with a cheap final run

Let a run be a nonidentity element of one checkerboard subgroup, charged
its shortest labelled word length. The head may consist of alternating runs
with arbitrary individual prices. The final run costs at most C. We bound
the language with at most K runs, both starting boards, and all 12 goal
frames. The separate unrestricted five-run bound can be added by counting
only the six- through K-run tuples here.

## Normal form and count

Fix the endpoint, starting frame, starting board, run count and tail cap.
Choose a minimum-cost representation, then a lexicographically minimum
vector of run prices. For three successive runs p,q,r, if p has a right
descent a commuting with q, replace p,q,r by p a⁻¹,q,a r. When p and r
both cost at least two, the replacements are nonidentity, and total cost
does not increase. The first changed price decreases, contradicting the
choice. This test is applied within the head.

For a slide into the tail, require its current price e to satisfy e<C.
If e≥2, the same argument applies. If e=1, require a descending face of
p commuting with q that differs from the tail's face. Then a r cannot be
identity. The new tail price is at most e+1≤C. The dynamic program stores
the preceding eligible right-descent mask intersected with the last head
run's commutation mask, and the last eligible right-descent mask. It counts
only tuples surviving these necessary tests. It retains full labelled
subgroup prices and counts repeated endpoints with multiplicity.

## Bounds

The fixed-frame legal-product population is 376,897,600,550,338,560,000,000.
The following are tuple upper bounds, not achieved coverage.

| Budget | Language | Upper / fixed-frame population |
| --- | --- | --- |
| 21 | ≤5 arbitrary runs, or ≤8 runs with final cost ≤1 | 29.266078% |
| 21 | ≤5 arbitrary runs, or ≤9 runs with final cost ≤1 | 91.635924% |
| 21 | ≤5 arbitrary runs, or ≤8 runs with final cost ≤2 | 50.506595% |
| 23 | ≤5 arbitrary runs, or ≤6 runs with final cost ≤1 | 49.585353% |

For the additional class with head price ≥17, the bounds at budget 21,
final cost ≤1, are 6.585374%, 28.636503%, and 90.998665% for at most 7,
8, and 9 runs respectively. These bound potential additional endpoints
outside the ≤16-head plus one-run language. If normalization lowers the
head price to ≤16, the endpoint belongs to that earlier language. These
figures have the global fixed-frame denominator. They cannot be added
directly to a named-slice percentage from a different census.

At budget 23 the seven-run, one-turn-tail bound is already inconclusive.
Nothing here excludes longer interleavings or establishes unrestricted
distance. The price profiles and legal-product population are native
computational premises. The shallow audit checks 1,133,568 full-labelled
tuples through total price five, for three/four runs and tail caps 1–3.

From `lower/h200` reproduce with

```sh
python3 -B global_checker_cheap_tail.py
python3 -B global_checker_cheap_tail_audit.py
```
