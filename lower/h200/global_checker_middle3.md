# Three-turn middle fibres

For a fixed middle b, choose a nonidentity k in the outer subgroup
such that k b = b l for l in the same subgroup. The transformation
(a,c) → (a k, l⁻¹ c) preserves a b c. Its cyclic orbits partition the
outer pairs. Each orbit is assigned the cheapest nonempty pair of
outer factors. Counting these orbits bounds the number of products,
even when distinct orbits yield the same product. The Lean slide and
iteration lemmas are in CheckerCyclicFibre.lean.

The 288 distance-three middles yielded 216 trivial intersections,
48 selected order-two witnesses and 24 selected order-three witnesses.
An independent small-cost enumeration checked the bound through six
turns. Combining these fibres with the previous length-two correction
on disjoint triples gives a six-run upper count of
75,495,557,489,104,361,172,109, or 2.40369 times the normalized
population. The earlier bound was 2.40443 times. This is still too
loose to rule out six runs or establish coverage. The finite group
enumeration and the histogram arithmetic remain computational checks.

Run from the repository root with a C++17 compiler

```sh
python3 -B lower/h200/global_checker_middle3.py
```

The default also regenerates the length-two report. The optional
`--two-report` accepts the JSON output of global_checker_two_middle.py
for a faster repeat.
