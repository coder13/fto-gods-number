# Capacity of one-turn middle fibres

Let A be one checkerboard subgroup and fix a one-turn middle b on the other
side. Put K = A ∩ b A b⁻¹. In the labelled permutation model the native
enumeration finds |K| = 108 for each of the eight possible middle turns.
For any right coset aK and left coset (b⁻¹ K b)c, all products a' b c'
with a' and c' in those cosets have at most |K| distinct values. Indeed,
write a'=ak and c'=(b⁻¹ l b)c. The product is a(k l)b c, with kl in K.

For each coset pair the number of products with outer turn costs at most
t is bounded by the smaller of |K| and the number of affordable pairs of
nonidentity outer elements. The script groups equal distance histograms
and sums these bounds. Successive differences give a virtual cost
histogram with cumulative capacity at least the true number of products.
Such cumulative domination remains valid under convolution with
nonnegative cost inventories. Disjoint triples can therefore be
multiplied to bound routes with at most six nonempty alternating runs.

Combining the new one-turn correction with the existing two- and
three-turn corrections lowers the six-run ceiling from
75,495,557,489,104,361,172,109 to
72,371,123,768,377,305,330,701 labelled products, or 2.304216 times the
rotation-normalized population. Five runs have ceiling 20.9458% of the
population. These are upper bounds on a restricted route language.
They neither cover all states nor exclude unrestricted 23-turn solutions.

The separate fixed-cost-profile experiment chooses disjoint triples
after fixing every run length. Its six-run ceiling is 2.361855 times the
population, weaker than the cumulative-cost result. It does not include
the earlier length-two and length-three corrections.

The native code checks every affordable product through six total turns
for each one-turn middle against the capacity bound. The generic
minimum-inventory argument is checked in CheckerMinInventory.lean and
the product slide is checked in CheckerCyclicFibre.lean. The concrete
group enumeration, distance profiles, and global counting linkage remain
computational checks.

Reproduce from the repository root with a C++17 compiler

```sh
python3 -B lower/h200/global_checker_middle_cosets.py
python3 -B lower/h200/global_checker_middle_compositions.py
(cd lean && lake build Fto.Lower.CheckerMinInventory)
```
