# Research guide

[Home](../../README.md) · [Experiments](experiments.md) · [Open problems](open.md) · [Verification](verify.md) · [All reports](catalogue.md)

**Snapshot of 2 January 2027.** The computer-assisted interval for regular FTO is **23 to 32**. Our working conjecture is 23. We have neither a complete 23-turn cover nor a position established to require 24.

## Choose a route through the evidence

| I want to… | Read first | Then inspect |
| --- | --- | --- |
| Understand a hard position | [Physical scrambles](../../lower/proof23/RESULT.md) | [Exhaustive exclusion](../../lower/proof23/argument.md) |
| See why 32 works | [Report](../../upper/FTO-32.md) or [PDF](../../upper/FTO-32.pdf) | [Cases and premises](../../upper/STATUS.md) and [Lean statement](../../lean/Fto/Run32.lean) |
| Learn the search strategy | [Illustrated progression](../road-to-23/README.md) | [Detailed review](../review/REVIEW.md) and [later results](experiments.md) |
| Find an experiment by name | [Catalogue by topic](catalogue.md) | [112 rows of batch data](../road-to-23/lanes.csv) and [65 ideas with deciding tests](../research-evidence/research-map-2027-01-01.csv) |
| Audit a result | [Checks and assumptions](verify.md) | [Native audit](../../lower/FTO-LOWER-VERIFICATION.md), [formal scope](../../lower/LEAN.md) or [local data](data.md) |
| Estimate compute costs | [Timing reconstruction](../road-to-23/evidence.md) | [Sustained test](../research-evidence/a40-sustained-report.md) and [limits of extrapolation](../research-evidence/overnight-2027-01-02.md) |
| Start new work | [Shortlist of open problems](open.md) | [Negative results by idea number](../research-evidence/research-map-negative-results.md) |

## Count the same things

There are 31,408,133,379,194,880,000,000 regular positions after identifying free rotations. The search often works in a fixed frame. In that frame a full position chooses one edge permutation, two centre colourings and one corner arrangement. The [census](../../lower/h200/BODY_CENSUS.md) supplies the coordinate and symmetry counts.

| Term in a report | What stays fixed | What can vary | Framed population |
| --- | --- | --- | ---: |
| Body or corner fibre | Edges and both centre sides | Corners | 11,520 |
| Stripe | Edges and one centre side | Opposite centres and corners | 4,257,792,000 |
| Centre-pair fibre | Both centre sides | Edges and corners | 2,759,049,216,000 |
| Named slice | One centre side, also called a palette | Edges, opposite centres and corners | 1,019,744,590,233,600,000 |

A **projection** ignores some coordinates. Solving the projection can leave the full state unsolved. A **run** uses consecutive turns on one of the two checkerboards of faces. A full checkerboard subgroup has 933,120 actions. The **price** of a route is the number of turns actually charged, including entry, any change of representative that costs moves, and the finish.

A **symmetry orbit** contains all images under the specified transformations. Some states have fewer distinct images than others. For the 576 paired actions used here the census gives 654,336,112,126,691,174,304 classes. Never multiply a witness count by 576 without checking stabilizers and overlaps. A **residual** is the set left uncovered by particular certificates at a specified budget.

## What would finish the project?

1. **Prove 23.** Give a complete partition or overlapping cover of legal states. For every member, verify an affordable route to a solved frame. Resolve every residual and justify the transfers used to avoid explicit enumeration.
2. **Disprove 23.** Exhibit a legal position and exhaustively exclude every solution through 23 in all allowed frames. A checked 24-turn solution would then establish its exact distance as 24. This alone would leave the global upper bound open.
3. **Narrow the interval.** A complete 31-turn proof would improve the upper bound independently of the first two projects.

The [experiment register](experiments.md) takes precedence over older plans in the snapshots. Those snapshots preserve the original assumptions, including proposed tests later completed. Results marked “native” rely on the implementation and the stated finite computation. A Lean implication can still require a native census or a universal coverage premise.
