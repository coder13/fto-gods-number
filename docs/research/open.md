# Open problems and deciding experiments

[Guide](README.md) · [Prior work](experiments.md) · [Report catalogue](catalogue.md)

These are proposals as of 2 January 2027. “Untried” here means no completed test of the specified scope appears in this snapshot. Check the newest records before launching a search. All move budgets include the cost of reaching the chosen representative.

## 1. Can we repair interacting exceptions?

**One class repaired. Multiple classes open.** Start from the [B03 bypass](../review/followup/B03_PATCH.md). For each start x let E(x) contain the selected endpoints reachable within two turns on the chosen side. For a set of excluded endpoints D, the starts needing direct repair are exactly those with E(x) contained in D. Enumerate predecessors of D by reversing the 225 distinct actions, deduplicate the starts, then check every exit. This suffices because each start had at least one entrance originally.

**Next experiment.** Add a second disjoint symmetry orbit as a deliberate holdout. Recompute the joint losses and report the difference from the union of separate losses. Test a small instance against brute force. A deliberately omitted state is not evidence of distance above 21.

**Success criterion.** A certificate partitions the affected starts into a retained affordable entrance or a directly checked ≤23 word, including any newly stranded starts. A surviving entrance needs a verified finish before it earns coverage.

## 2. Can different parts of one fibre share a calculation?

**Partial catalogues tested. Complete coverage open.** Use the [slice-12 centre pair](../../upper/construct23/Fiber12Preflight.md) outside B03 as a fixed control. The two existing catalogues together cover 584,739 states. Keeping different edge and corner costs could avoid the [uniform source restriction](../review/followup/UNIFORM_CENTER_FLOOR.md).

**Next experiment.** For one fixed edge, partition all 11,520 corners by the cheapest valid route among several genuinely different sources. Pull each destination mask back to the original corner order. Compare the exact union against the best single source at 21, 22 and 23. Then reuse the calculation on held-out opposite palettes without changing the selection rule.

**Stop criterion.** Reject any expansion that only rediscovers known states or whose generous capacity bound falls below its declared target. Completing a corner set for one edge leaves the other edges open. [Previous obstruction](../../lower/h200/global-checker-body-corner-12.md) · [Portfolio theorem](../../upper/construct23/NamedSlicePortfolio.md)

## 3. Can we solve every residual of a complete stripe?

**Partially tested.** The [depth-eight experiment](../../lower/h200/overnight-guided-two-run/README.md) reached 1,445,520,834 of 4,257,792,000 states on one stripe. Some transfers improve that count. A projection solved on every edge still leaves centre and corner obligations.

**Next experiment.** Freeze one unseen edge and named palette before tuning. Combine the verified transfer methods, record at least one witness per covered state or a checked symbolic family, and export the exact complementary set. Try short-run witnesses first and direct repairs on the complement. Retain enough information to replay both the partition and the prices.

**Success criterion.** All 369,600 opposite palettes × 11,520 corners accounted for at ≤23, with total time and peak memory. An incomplete stripe is useful evidence if its remaining states are exactly identified. It cannot support a whole-puzzle cost estimate by itself.

## 4. Is there a position at distance 24?

**Several selection rules tried. No verified example.** [The 128-position pilot](../../lower/candidates/FTO-24-pilot.md) and the 192-position subset both closed at 23. The failure of a construction is weak evidence of distance.

**Next experiment.** Intersect failures of unrelated procedures on one held-out cohort. Compare the rate of finding ≤23 witnesses against controls matched by symmetry and edge class. Exclude known positive orbits first. Keep legal scrambles, all goal frames, the precise search configuration and all receipts.

**Success criterion.** A legal state, an independently replayed 24-turn word and an audited complete exclusion through 23. A timeout, a failed grammar and a partial partition are inconclusive. [Single-target engine](../../lower/h200/single_target.md)

## 5. Can we reduce 32 independently?

**Restricted catalogues improved. Global 31 open.** Choose one unresolved family in the [31-turn work](../../upper/LONG31.md). Preserve the existing hypotheses, find a complete short finish or prove an exact partition of its exceptions, then replay the exceptional words. Report which global case is discharged. An improvement in the average length alone leaves the maximum unchanged.

## How to leave a usable result

Record the question, fixed input and baseline, allowed moves and frames, exact denominator, previous overlap, contribution at each price, residual, check command and unresolved assumptions. Keep generated tables under local `data/`. Update the [register](experiments.md) and [ledger](../../spec.md) when a result changes a decision. Avoid changing a frozen historical report to make an old forecast look current.
