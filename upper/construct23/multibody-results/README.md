# Nested multi-body certificates

[MultiBody.lean](../MultiBody.lean) proves the ordered corner–centre–edge
construction used by the upper-bound decomposition. An inner word fixes
all body coordinates, a middle word fixes edges, and an outer word
selects an edge projection. The cost is the sum of all three actual word
lengths. The disjointness theorem first distinguishes edge projections,
then cancels the common outer word and distinguishes body projections.

## Concrete regions

The outer bank has 17 words of length at most one. The middle bank has
97 distinct edge-fixing body projections represented by words of length
zero or four. The inner bank has 225 distinct states represented by
zero, one or two of the 16 previously certified nine-turn loops.
The two-loop words cost at most 18 turns. A further 144 distinct
corrections of cost at most 18 come from the previously certified expanded
corner bank. Another 54 come from the conditional corner-action bank,
whose words preserve the solved body colors even when they permute
individual center sites. The maximum total is 23.

`fullExample_covered` and `fullExample_injective` establish a
construction and injectivity on `(Fin 17 × Fin 97) × Fin 225`, giving
371,025 states. `wide_covered` and `wide_injective` extend the inner
factor to `Fin 423`, giving 697,527 distinct labelled-site states in
the fixed solved frame. This adds 326,502 states to the smaller explicit
product.
A second construction uses 160 additional edge projections reached in
two turns, the same 97 middle projections, and 161 inner corrections
costing at most 17 turns. `shortExample_covered` and
`shortExample_injective` certify 2,498,720 states. The theorem
`wide_short_disjoint` proves separation from the first region by
their edge projections. Together the constructions certify 3,196,247
distinct labelled-site states at cost at most 23.

The largest explicit construction now uses all 1,585 distinct edge
projections reached in at most three turns, the 97 middle projections
and the 161 short inner corrections. Its maximum cost is
16 + 4 + 3 = 23 turns. `depthThree_example_covered` and
`depthThree_example_injective` certify 24,752,945 distinct fixed-frame
states. The edge words are sorted by their encoded projection and Lean
checks strict ordering of those codes. The native audit also checks
that they exhaust the projections of all 4,369 raw words through
depth three.

The native overlap audit checks that the old outer representatives agree
word for word with their depth-three representatives and that all 161
short inner states occur in the 423-state bank. Together with the nested
separation argument, this gives an overlap of 265,489 states between
the wide and depth-three products, and a union of 25,184,983 states.
The two-turn short region is contained in the depth-three product.
The exact union count is not separately kernel-checked.

The constructions cover a subset of the full puzzle, with no assertion about distinct
symmetry classes or new coverage relative to other workers. The
independent native enumeration in [audit.json](audit.json) checks the
expanded-bank source and the 97 middle projections against all 69,905 raw words of length at most
four, checks the product cardinalities and replays 32 geometric controls.
The larger global region, its overlap with other certificates and its
complement remain to be established.

## Reproduction

From the repository root

```sh
python3 -B upper/construct23/multibody_audit.py --output /tmp/fto-multibody-audit.json
cd lean
lake env lean -j1 ../upper/construct23/MultiBody.lean
```

The recorded audit took about 2.8 seconds and the Lean check about
115 seconds on this Mac. The Lean check uses kernel decisions and reports
only the standard axioms `propext`, `Classical.choice` and `Quot.sound`.
Times vary with machine load.
