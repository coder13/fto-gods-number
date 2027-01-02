# What we tried

[Guide](README.md) · [Open problems](open.md) · [Evidence checks](verify.md) · [Full catalogue](catalogue.md)

Use this page to decide whether to repeat an experiment. **Established** means the stated result follows under its recorded assumptions. **Local** means the result covers a specified population. **Ruled out** means a particular strategy cannot meet its stated goal. **Open** means the evidence does not decide the question.

## Hard positions and global bounds

| Status | Approach | What we learned | Where to look |
| --- | --- | --- | --- |
| Established, computer-assisted | Exhaust one body through 22 | CPU and GPU records agree. Of 11,520 corner rows, 11,516 have shorter solutions. Four remaining rows in two symmetry classes have 23-turn witnesses. | [Argument](../../lower/proof23/argument.md) · [Replay](../../lower/proof23/README.md) |
| Established, conditional | Split the puzzle into a trapezoid and a finish | The 32-turn result uses the published trapezoid result, 766 rank-ten blocks and a finite treatment of the exceptional joins. External hypotheses are explicit. | [Cases](../../upper/STATUS.md) · [Lean](../../lean/Fto/Run32.lean) |
| Local | Improve the upper bound to 31, 30 or 29 | A 30-turn search solved all 157,254 starts in one catalogue. It does not exhaust the legal population. The 31-turn work still needs all residuals. | [31](../../upper/LONG31.md) · [30](../../upper/THIRTY.md) · [29](../../upper/STRETCH29.md) |
| Local | Hunt for 24 among hard cases from an older upper bound | All 128 pilot positions were solved within 23. This selection rule gave no counterexample. | [Matched pilot](../../lower/candidates/FTO-24-pilot.md) · [Other candidates](../../lower/candidates/) |
| Local | Solve all corners of selected bodies together | The frozen 1,438-family audit checks 16,565,760 positive rows. The symmetry expansion still misses a legal one-turn position. | [Audit](../../lower/FTO-LOWER-VERIFICATION.md) · [Coverage probe](../../lower/h200/results/selected-coverage-probe-v2.json) |

## The two-turn entrance experiment

The original proposal selects 24 representative centre palettes. With side-preserving symmetries these yield 6,912 assignments. Each start can enter a selected slice in at most two moves in the native model. **Every** selected assignment has a predecessor with a forced entrance. This makes the demand for a 21-turn finish much stronger than a typical sampling test suggests. [Forced entrances](../review/upper-here/README.md)

1. **Control A passed.** A witness for the boundary case, plus symmetry and the other witness, gave solutions within 21 for all 96 selected neighbours. [Words](../review/followup/A-selected-96.tsv)
2. **Control B exposed a hole.** Its 96 neighbours represent six classes. Five supplied 80 positive witnesses. For B03, all 416,888 buckets of the native 10 + 11 join were accounted for with zero matches. Its 23-turn word places it at **22 or 23** conditional on the search. This rules out the original fixed-side obligation. [Receipts](../../lower/h200/center-fibers-audit/boundary-b/README.md)
3. **One exception was repaired.** Remove all 576 images of B03. Among 225 distinct actions through two turns, 219 starts retain an entrance and six need a direct bypass at the representative. Transport gives 1,728 lost starts per side. Every bypass replays within 23. The 273 move spellings in Lean include equivalent actions. [Native replay](../../lower/h200/center-fibers-audit/coordinator-b03-patch/README.md) · [Formal classification](../../upper/construct23/B03Classification.md)
4. **Still open.** A proof needs the remaining supply of short solutions or a further repair. Removing two classes can strand starts that could escape either deletion alone. [Conditional theorem](../../upper/construct23/B03Puncture.md) · [Joint test](open.md)

## Constructive search at a fixed move budget

| Status | What was tested | Decisive observation |
| --- | --- | --- |
| Local | [Six-run search](../review/family-here/README.md) | 455,252 of 552,960 frozen starts had a solution within 23. Extra openings and repairs completed four bodies. |
| Ruled out | [Few runs](../review/global-here/README.md) and [one long run](../review/followup/SHORT_RUNS.md) | Counting rules out a universal five-run catalogue at 23. Even with all checkerboard actions granted, a run of length at least ten can occur in a ≤23 solution for at most 9.3863% of the population. |
| Ruled out | [Head of at most 16 then one checkerboard](../review/followup/TERMINAL_PRICES.md) | At least 56.11% of every selected named slice lies outside this family at 21. The same count is inconclusive at 17. |
| Local | [Centre corrections](../review/followup/CENTER_BRIDGE.md) | All 624 tested joint corrections have shorter words of length 16–21. These are upper bounds on the words needed. |
| Local | [Variable heads and 15 fixed families](../review/followup/PROJECTED_PACK.md) | Their exact union is 215,856,054,360 literal states in slice 12 at ≤21. Their intersection has 8,865,612 states. This union has no automatic credit against older catalogues. |
| Ruled out | [15 fixed sources with charged prefixes](../../lower/h200/global-checker-priced-prefix-capacity.md) | Even the generous endpoint bound at 23 is only 0.7759542% of the named slice. |
| Local | [One centre pair outside B03](../../upper/construct23/Fiber12Preflight.md) | Of 15 fixed families only two match, giving 162 states. All 162 already occur in the [584,739 variable-head hits](../review/followup/projected-fiber12.json). The two banks leave 2,759,048,631,261 states unresolved here. The [transport proof](../../upper/construct23/Fiber12Transport.md) separates the 576 images. |
| Ruled out on B04 | [Align body then correct corners](../../lower/h200/global-checker-body-corner-12.md) | The [next depth](../../lower/h200/global-checker-body-corner-13.md) rules out alignments through 13 in any frame. The [independent nine-turn join](../../lower/h200/global-checker-all-nine-corrections.md) found 16 nonidentity corrections, all costing nine. This leaves only 14 + 9 at budget 23 for a nontrivial correction after reaching a goal body. The known direct 21-turn solution is compatible with this result. |
| Local | [Vary turn directions on one face sequence](../../lower/h200/global-checker-face-skeleton.md) | One of 11,520 corners, already known. Repeating this fixed pattern gives no new coverage. |
| Open | [Cheap internal triples](../../upper/construct23/PricedTripleRoute.md) | A necessary pattern in a supplied route is useful for indexing. It does not produce the route or prove that a narrower implementation includes every eligible triple. |
| Open, costly | [Uniform transfers of complete centre-pair fibres](../review/followup/UNIFORM_CENTER_FLOOR.md) | Only ten source orbits have enough words at 20. Even granting them in full leaves a requirement of at least 1,054,296 source orbits priced 21–23. Mixed routes are outside this bound. |

## Keep the denominators straight

The six-run count and the combined count below use **the same 48 bodies × 11,520 corners**. The combined count takes the union of the frozen witnesses at each price. The 192-target subset is contained in the panel. Adding it again would double-count.

| Maximum length | 48-body union | Of those, selected 192 |
| --- | ---: | ---: |
| 21 | 30,245 | 64 |
| 22 | 160,570 | 123 |
| 23 | 464,410 | 192 |

[Replay output](../review/audit/standalone.log) · [Frozen panel](../review/panel/summary.json) · [Source comparison](../review/REVIEW.md)

The earlier 61 of 192 at 21 came from a narrower witness inventory. The 88,550 misses at 23 in the larger panel are **uncovered by these methods**. No exclusion through 23 follows.

## Scaling and compute

A [four-block decision diagram](../../lower/h200/global-checker-factor-mdd.md) also tests whether the corner, edge and two centre coordinates admit a compact exact representation. The measurement concerns the tested depths.

The [first A40 calculation](../road-to-23/evidence.md) converted a warm 21.677-second measurement into 127.51 days of equivalent volume. The [sustained test](../research-evidence/a40-sustained-report.md) exhausted its eligible free-edge inventory. The [two-turn extension](../research-evidence/two-turn-volume-report.md) credited more positions per list. The [repeated-edge benchmark](../research-evidence/cpu-family-report.md) found additional families but left cross-batch overlap unresolved. None prices a complete schedule.

Before extrapolating, measure a predefined complete population with setup, transfers, overlap, verification and the last gap included. [Expanded chronology](../GOD-NUMBER-RESEARCH-CHRONOLOGY.md) · [Full inventory of reports](catalogue.md)
