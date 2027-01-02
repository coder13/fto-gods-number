# Ordered-product test on frozen residual targets

The panel is the 276 indexed residual states of ten wave-209 candidate
bodies after its recorded known-receipt prefill. Candidate 0 was already
completed and is excluded. This is a selected panel of hard family-search
residuals, not a random sample of the puzzle. Historical partial inventories
outside the frozen prefill have not been reconciled.

The tested construction starts with a body-preserving word of at most 18
turns, then applies at most five ordinary turns. The initial bank contains
225 corner states from the original local loops. The expanded bank contains
423 corner states at this cost. All 576 symmetry transformations preserve
the set of goal frames, and 576 planted controls passed.

No target body matched a radius-five body endpoint. An independent
unrestricted 3+2 meet checked 2,913 distinct forward bodies and 1,572,480
reverse probes, with zero matches. Thus enlarging the corner bank alone
cannot cover any of these targets under this particular ordered product.
The residual count is 276. This does not exclude other 23-turn solutions.

```sh
python3 -B upper/construct23/symbolic_targets.py --output /tmp/fto-targets
python3 -B upper/construct23/symbolic_target_mitm.py /tmp/fto-targets/targets.tsv --output /tmp/fto-targets/mitm.json
```

The JSON reports input hashes and measured search costs. The target and
residual TSVs preserve exact 60-site states. The solutions TSV is empty
because there were no positive joins.

## Translated sources and boundary reductions

`symbolic_translated.py` repeats the test using the 282 previously
certified bodies at stage 282 as possible sources. It reads 16,544 stored
≤18-turn words across 211 bodies. A 3+2 body meet found 11,634 matching
source/route records. None matched a sufficiently short full-state source
word for the panel. No new witness resulted.

`symbolic_boundary.py` also considers all recorded ≤23-turn source words
and applies the sound same-face/commuting simplifier to the concatenated
route and source word. It found no ≤23 solution. This tests the supplied
words and this simplifier, not all alternative source solutions or all
possible cancellations. The per-source ledger hashes are preserved in
`translated/sources.json` and `boundary/sources.json`.

```sh
python3 -B upper/construct23/symbolic_translated.py upper/construct23/symbolic-targets/targets.tsv --output /tmp/fto-translated
python3 -B upper/construct23/symbolic_boundary.py upper/construct23/symbolic-targets/targets.tsv --output /tmp/fto-boundary
```

## Labelled-site word rewrites

The short rewrite table contains 6,624 normalized six-turn words with an
equal labelled-site action in at most five turns. Applying these rules and
commuting reductions to the translated-source routes yielded two additional
23-turn solutions, for 6:1422 and 8:1154. The other 274 targets remain
unresolved by this test. The 154 successful route records collapse to two
full-state targets. No overlap was found in the named indexed hit and repair
files checked by `rewrite_receipts.py`. Other historical partials remain
unreconciled.

[RewriteReceipts.lean](../RewriteReceipts.lean) kernel-checks the two
full-state witnesses. Their precise routes, source words and symmetry
indices are in `rewrite/solutions.tsv`. The native and geometric models
also passed.

```sh
python3 -B upper/construct23/symbolic_rewrite.py upper/construct23/symbolic-targets/targets.tsv --output /tmp/fto-rewrite
python3 -B upper/construct23/rewrite_receipts.py --output /tmp/fto-rewrite-audit
cd lean
lake env lean -j1 ../upper/construct23/RewriteReceipts.lean
```

## Seven-turn and state-specific rewrites

The native labelled-site enumerator checked 75,091,968 normalized seven-turn
words against 6,258,409 endpoints through six turns. Filtering out words
already shortened by the six-turn rules left 78,624 additional rules.
Using both tables produced four panel solutions in total. Two were new
relative to the six-turn run, at 10:765 and 1:7640. They passed native,
geometric and Lean checks in [LongRewriteReceipts.lean](../LongRewriteReceipts.lean).
The named indexed inventory had no matching receipts. Historical partial
inventories remain unaccounted for.

A state-specific 6/7-turn window test on two preselected 24–25-turn words
for each of the remaining 272 targets found no shorter window. It produced
no additional solutions. This bounded search is not a distance exclusion.

The source-ledger rewrite pass examined 3,248,640 recorded words and
shortened 600,888 by exact labelled-site equality. The compact ≤18-turn
bank contains 41,313 words across 269 bodies. A separate target-owned
search with routes of at most 5–7 turns found 68,326 exact body joins
and zero affordable full-state solutions for the 274 targets in that
snapshot. The native hash index is only a filter, and every join is
checked on the full body. Source generation and search costs are recorded
separately under [shortbank](../shortbank/).

```sh
python3 -B upper/construct23/symbolic_rewrite.py upper/construct23/symbolic-targets/targets.tsv --long-rules upper/construct23/long-rewrites/rules.tsv --near --output /tmp/fto-long
c++ -O3 -std=c++17 upper/construct23/state_window.cpp -o /tmp/fto-window
python3 -B upper/construct23/state_window.py /tmp/fto-long/near.tsv upper/construct23/symbolic-targets/targets.tsv --native /tmp/fto-window --output /tmp/fto-window-result
```
