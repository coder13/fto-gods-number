# Regular FTO · where a proof of 23 could come from

> Subsequent work settled the proposed boundary tests. Read the [B03 decision and repair](followup/B03_PATCH.md) and the [current experiment register](../research/experiments.md) before starting a new run.

**Research review • 1 January 2027, Pacific time • snapshot through 06:05 UTC on 2 January**

**Keep 23 as the target. Change the unit of work.** Use the six-run search to produce many witnesses at once, spend one or two extra turns where necessary within the same 23-turn budget, then solve the actual gaps. The mathematical problem worth concentrating on is how to certify many different center assignments with a shared calculation. Repeating even a very fast search separately for each edge-and-center arrangement cannot finish.

I would put the 24-slice shortcut behind one decisive test. Its premise is surprisingly strong. Every full state on every selected fixed-side slice really must be within 21, even if the solver sees all pieces when picking its entrance. I would give the solver permission to leave holes in that short catalogue and prove 23 directly for the starts those holes strand.

**The project’s defensible computer-assisted interval remains 23–32.** I found no verified state at 24 and no global upper bound below 32. The positive certificates, finite counting results, and conditional reductions below have different scopes.

| Decision | Reason | Next test |
|---|---|---|
| Promote the six-run join for direct 23 | 455,252 replayed solutions on 552,960 frozen targets. Two extra moves and direct repair completed four entire corner families. | Reuse the same edge and one center side over 256 unseen opposite assignments. Charge the last gap and the checker. |
| Test the fixed-side reduction once | The original target has a forced predecessor for every selected assignment. | Decide the second orbit of control A, represented by native prefix `03`, with an exhaustive 21-turn test. |
| Keep priced sheets and transfer proofs | They can share a calculation across centers. Nested and overlapping families need exact unions. | Compute which starts lose **all** affordable exits. Compare the size and cost of that set with direct solution. |
| Keep a small adversarial 24 search | Hard for a particular construction is a poor distance test. | Select across independent failure modes and matched controls. Demand an unrestricted exclusion through 23. |
| Keep the 31 work separate | A real worst-case improvement is valuable. The conditional mass already within 31 is high. | Close a whole remaining case or cut its worst cost. Further average gains have lower priority. |

## 1. What stands up to review

This is regular face-turning octahedron, with either direction of an outer face turn costing one, free rotations, and interchangeable centers of each color. A **body** fixes the edges and both sets of centers. Each body has 11,520 legal corner arrangements. A **slice** fixes only the colors on one set of 12 center sites. It has 1,019,744,590,233,600,000 states. Completing a body is far easier than completing a slice.

The census gives 239,500,800 edge permutations and 369,600 assignments per center side. The fixed-frame product is 376,897,600,550,338,560,000,000. Modulo the 12 rotations it is 31,408,133,379,194,880,000,000. Under the project's 576 symmetry actions there are 654,336,112,126,691,174,304 position classes. Some states have stabilizers. Dividing by 576 is justified only for a collection proved free. All percentages below name their population.

### Lower end

I reran the [archived verification](audit/replay.log). It checked 1,639 listed files, two sets of 1,536 partition receipts, the independent CPU comparison, and the agreement of the 60-site and 72-sticker representations. For the special body it recovers 11,516 corner rows within 22 and four absent rows in two symmetry classes of sizes one and three. The four have 23-turn words. The lower bound depends on completeness of the native exclusions. I audited the saved records without regenerating the large searches.

The existing work on high-stabilizer states, complete A/B neighbor families and 1,438 selected body classes is valuable evidence. In particular, the 15,196 classes with stabilizer at least eight already have positive 23 witnesses. The [matched 128-position pilot](../../lower/candidates/FTO-24-pilot.md) closed all 128 at 23 or better. A failure of an old 31/32 construction is a weak reason to send a state to an expensive exclusion search. A timeout contributes no lower bound.

### Upper end

The project improves on [Arhan Chaudhary’s 33-turn construction](https://gist.github.com/ArhanChaudhary/726b0670d9fcb5a1eafb2578d8dd42b0) using its 23-turn finish. I reran [the reconciliation](audit/reconcile32.log) and [independent sticker replay](audit/stickers32.log). They match 766 blocks, 97 groups, 25,085,166 slots and 112,691 occurrences reducing to 110,361 distinct starts. Every stored exceptional word replayed.

The live checkout matched 389 of the original 390 hashes. The sole mismatch was `lean/Fto/ResidualGraph.lean`, refactored in `b72f6f42`. [All 390 hashes match](audit/pinned32.log) at revision `10ebc386eef784762dcb58da03ebb5e3ca26e90d`. Pin that revision for the release. Lean's `Run32.upper32` takes four inputs, `Downhill`, `PhaseTwo`, `CompleteKeys` and `Partition`. The global result stays computer-assisted. I did not rebuild every native census or the entire Lean development.

The conditional 31-turn result covers at least 99.98631433% modulo rotations. The remaining allowance of 4,298,412,371,232,276,723 is an upper bound on the number outside 31. No such position is thereby exhibited. In label 23, shape 14, two extra turns gave the same contribution as seven. Prefer short cutoffs with a proof of which cases remain. The 29-turn catalogues are local.

## 2. The result that changes the search priorities

A **run** is a contiguous sequence of turns using only faces from one checkerboard half. In the project's native numbering these halves are {0,1,2,5} and {3,4,6,7}. Run count measures how often a solution switches sides. Six runs can contain 23 turns.

The existing panel fixed two bodies for each of 24 named slices before this experiment. I held the targets fixed and varied all corners. Every positive result was replayed in the native model and geometric sticker model. The archive also includes a self-contained third check of the 60-site words.

| Total turns | Six-run positives | Share of the 552,960 starts |
|---:|---:|---:|
| ≤21 | 25,508 | 4.613% |
| ≤22 | 141,747 | 25.634% |
| ≤23 | 455,252 | 82.330% |

The old four-run baseline solved 3,998 at 23. Every previous success was recovered at equal or lower cost. The new range was 7,628–10,854 per body, with median 9,624.5. Leaving out the two development bodies gives 82.224%. This is a conditional sample of named slices. It cannot estimate the diameter or give a global percentage.

For the separate 192 Pi targets the six-run search reaches 160 at 23. All 192 already have unrestricted witnesses. These 32 concrete misses show why longer words in runs must stay available. At 21, the union with the earlier receipts increases from 61 to 63. The first two [additional words](audit/pi-short.tsv) are for `s1_n0_c6682` and `s2_n0_c6887`. At 22 the union increases from 98 to 119. The comparison is in [the measurement log](audit/measures.txt).

### How to make six runs cheap

Each checkerboard subgroup has 933,120 actions indexed by a core with 11,520 values and one of 81 edge settings. The exact cost depends on both. Split the six edge actions three and three and retain every agreement, for each order and goal frame. For a fixed tuple of edge settings, one center side depends on the three cores of one checkerboard interleaved with fixed actions from the other. The second center side gives another triple. Keep the same tuple and frame when multiplying the two lists and checking corners.

1. **Split by actual cost.** Call the two triple costs L and R. If L + R ≤ D, one is at most ⌊D/2⌋. Search both sides to 11 first for D = 23. Discard a tuple when both lists are empty. Extend a side only to D minus the cheapest hit on the other side. This preserves every affordable product.
2. **Solve for the most expensive core.** Guess the leftmost run of maximum cost in the triple. Enumerate the two cheaper ones, pruning whole cost buckets. The remaining equation is z C = w. If r Tz = z and r Tw = w, the solutions are Tz⁻¹ Stab(r) Tw. Test the actual cost of each recovered C. Every triple has a unique first maximum. Equal costs are safe.
3. **Share the frame lookup.** Normalize each edge triple Q and each remainder P⁻¹t by the unique right rotation placing edge zero at site zero. An equal key identifies the required relative rotation. Keep all collisions and check the reconstructed equality. The faster implementation matched all 34 original tuple multisets, including ties.

On the two development bodies the cost-directed and independent first-core reconstruction returned the same 61,857 priced products. Pair tests dropped from 5,005,178,747 to 81,293,872, a **61.57-fold reduction**. Local join times were 89.48 and 2.93 seconds. These are join-only figures and both checks share the edge and cost preflight. On all 48 bodies the fast edge pass took 2.04 seconds, the joins summed to 77.57 seconds and recovered 1,712,098 products. Replay and preparation have separate costs. See [the join argument](family-here/README.md) and [the frozen panel](panel/summary.json).

### Complete families and the cost of the last cases

The next columns are cumulative at 23. The extra moves are appended on the solved-to-target path, so they are opening turns when solving. They are paid inside the 23. I used the 16 single turns and 208 distinct canonical two-turn actions with the indicated six-run search. This is a collection of successful paths, with no completeness claim for unrestricted seven or eight runs.

| Slice / sample | Six runs | Add one turn | Add two-turn options | Gaps left | After direct repair |
|---|---:|---:|---:|---:|---:|
| 6 / 1 | 9,708 | 11,347 | 11,517 | 3 | 11,520 |
| 23 / 1 | 9,821 | 11,285 | 11,504 | 16 | 11,520 |
| 4 / 1 | 9,795 | 11,272 | 11,514 | 6 | 11,520 |
| 20 / 1 | 7,628 | 10,482 | 11,437 | 83 | 11,520 |

The first two were selected for lacking a four-run edge match. For the last two I chose the body rejected by the Pi direct-search time gate and the worst six-run body. These are stress tests, not a random sample. The structured search reached 45,972 of 46,080 (99.766%). Across the last two bodies the build and initial replay took about 93 seconds and targeted repair took 49 seconds for all 89 misses. This excludes one-time table compilation, second replay and Lean checking. The weakest body alone accounted for 83 of all 108 remaining cases.

On the first two bodies I compared two repairs on exactly the same 408 gaps after one extra move. A two-second direct solver got 396, the two-turn construction got 389, and 379 overlapped. That leaves 17 unique to direct search, 10 unique to the construction and two still open. A longer search solved corners 6652 and 7856 in about three seconds each. Sixteen openings fitted to slice 6 solved 109 of its 173 gaps but only 61 of 235 on slice 23, against a random median of 52. The reverse direction transferred 45 against a median of 40. Choose openings by the remaining corners. There is little evidence for a universal short list.

**What is certified.** Lean 4.37.1 checked [four full-body bundles](certificates/) using the project's kernel-decided word certificates. Each family theorem covers every legal corner arrangement over the body's symmetry orbit within 23. The 46,080 positive rows require no conjecture about completeness of the join. Word lengths are upper bounds. No claim of optimality attaches to a length-23 receipt.

**What is distinct.** For each body let Nₖ be its count with a recorded word of length at most k. From these particular ledgers, inverse transfers costing at most two give

    576 × Σ bodies (N₂₃ + 16 N₂₂ + 208 N₂₁) = 1,092,455,424 fixed-frame states.

The [standalone check](check_results.py) explicitly verifies that all 518,400 body images are distinct and every symmetry preserves moves and goals. Thus this also gives 1,896,624 project classes in this construction. The arithmetic expansion is native. Its overlap with historical banks outside the panel is unpriced.

**What is new on the frozen panel.** The project's four-run, five-run, Pi and shortening records at `2d7c564c` give 8,739 distinct body/corner pairs. With the six-run ledger the union is 455,284. With the four completed families it is **464,410**, including 30,245 within 21 and 160,570 within 22. These totals already remove overlap. The Pi subset now reaches 64 within 21 and 123 within 22. The third extra short word is for `s20_n1_c1561`. See the [three short words](audit/pi-short.tsv) and [replay totals](audit/standalone.log).

## 3. Three restrictions we can now prove too weak

These are finite mathematical arguments with native counts under the project model. Only the general implications in [Transfer.lean](portfolio/Transfer.lean) have been checked in Lean. Each impossibility concerns a specific way of solving.

### A. A five-run 23 proof and an eight-run 21 proof both fail by counting

Choose a shortest representation with at most k runs, then fewest runs, then lexicographically longest early runs, with deterministic ties. Replace each run by a shortest word for its full labelled action. If a middle run is a single turn s, either turn a on the opposite face commutes with it. Hence

    X s Y = (X a) s (a⁻¹ Y).

If the right side is cheaper or wins the chosen tie-break, discard the left representation. Apply the tests simultaneously even for overlapping triples. A global canonical representative cannot lose any local test. Count the remaining lists with a transfer recurrence using the joint cost changes on the left and right of each subgroup element. This gives upper bounds even when different surviving lists reach the same state.

| Limit | Earlier unfiltered capacity | After the local tests |
|---|---:|---:|
| 21 turns, 6 runs | 6.265% | 5.132% |
| 21 turns, 7 runs | 32.294% | 23.195% |
| 21 turns, 8 runs | 118.253% | **72.788%** |
| 23 turns, 5 runs | 21.596% | **20.096%** |
| 23 turns, 6 runs | 240.694% | 204.184%, inconclusive |

The eight-run line crosses the threshold. At least 8,546,843,735,618,231,863,681 positions modulo rotations have no such ≤21 solution. Longer alternations remain available. The [full counting argument](global-here/README.md) includes shallow brute-force controls. A related, weaker recurrence retaining a center assignment gives a separate result. At 21 turns even the easiest of **all 369,600 assignments** has eight-run capacity at most 79.069% of its slice. Among the selected 24, the best is 75.722%. Changing named targets alone cannot repair this method.

### B. Fixed-side entrances really do require every selected state within 21

Let T be the 6,912 assignments obtained by saturating the original 24 representatives on one fixed side. The distance counts for zero, one and two moves to T are 6,912, 93,312 and 269,376. Of the last group, **29,376 have exactly one eligible full two-turn action**. Crucially, every target assignment has between two and six such forced predecessors. This counts distinct physical actions, so commuting spellings do not create spurious choices.

Take any full target state y. Choose a forced predecessor assignment x and let a be its unique action into T. Apply a⁻¹ to y. The result is a legal full state over x. Any solver committed to entering T on this side within two turns must now perform a, arriving at that exact y with 21 turns left. Conversely, if all of T is within 21, the two-turn cover suffices. **This proves equivalence**, even if the entrance selector can inspect edges, corners and every center. See [the enumeration and an explicit example](upper-here/README.md).

One exhaustive negative at 21 on a selected state would therefore end this fixed-side plan. Combining forced predecessors with the per-slice count already proves a miss of at least 2.03069% of all fixed-frame starts if at most eight runs are allowed after entry.

### C. Choosing either side helps, with a quantitative limit

For the original targets, 9,648 pairs of unlabelled center partitions force the **same** two-turn action from both sides. With colors restored this is 5,557,248 pairs. This fact alone does not imply that the adaptive solver requires every destination within 21.

A different count gives a stronger practical obstruction. On each side 11,224 out of 15,400 unlabelled partitions require two moves. So **53.1195%** of starts require two on both sides. For each selected target orbit i, count the reverse actions leading back to a source at distance exactly two on its side. The resulting degrees dᵢ range from 122 to 168. Write Cᵢ for the computed six-run, 21-turn upper count across that target orbit. Count both sides, allowing duplicate credit, and ignore every restriction on the opposite side.

    Starts requiring two turns on both sides       200,206,072,930,124,169,216,000
    Maximum served by the short pool, 2 Σ dᵢ Cᵢ  111,937,359,459,782,143,651,968
    Minimum missed                                 88,268,713,470,342,025,564,032

Thus even granting every zero- and one-turn case for free, the adaptive original targets with at most six subsequent runs miss **at least 23.4198% of all fixed-frame positions**. Seven runs make this particular count inconclusive. This is distinct from the observed 82.33% for a direct 23-turn search. See [adaptive.py](portfolio/adaptive.py) and [its output](portfolio/adaptive.log).

## 4. An alternative to solving whole slices at 21

The most useful change is to certify just enough short destinations for each starting state. If none work, the original start gets the full 23-turn budget. This retains useful partial results even if the A test fails.

### Two finite constructions

Forget color names temporarily. Each side is a partition into four triples, giving N = 15,400 possibilities. The site symmetries leave 698 orbits. I searched unions of those orbits, then restored **all** 24² color assignments per pair. That factor of 576 here comes from labeling centers, independently of the project's 576 symmetry actions.

Pick a set U of u partitions on each side. Define K by “at least one side is in U.” Its size in unlabelled pairs is 2Nu − u². Let f be the number of single-side partitions more than two moves from U. In the small construction the only starts outside reach are the f² pairs far on both sides. Hence it suffices to solve K at 21 and those f² pairs at 23. Optimizing this sum makes covering every single-side assignment optional.

| Construction | u | f | Named pairs assigned to ≤21 | Named pairs assigned directly to ≤23 | Share of full fixed-frame inventory |
|---|---:|---:|---:|---:|---:|
| Original targets, saturated on either side | 288 | 0 | 5,061,574,656 | 0 | 3.70529% |
| Small mixed set | 158 | 812 | 2,788,667,136 | 379,782,144 | **2.31944%** |
| Two choices outside fallback | 218 | 139 | 3,840,120,576 | 323,873,856 | **3.04822%** |

These are sufficient target populations if the prescribed solves succeed. They are not coverage achieved, minimum set sizes, symmetry-reduced job counts or cost predictions. Each named pair still has 2,759,049,216,000 edge/corner combinations. The smaller set reduces nominal obligations by 37.4% versus the saturated original. It also creates 46,080 unlabelled pairs forced to the same two-turn action, up from 9,648. This is why I prefer testing the third row first.

For that row, put a start outside K in the direct fallback whenever fewer than two distinct full actions of length one or two reach K. On one side there are g = 1,896 partitions outside U with just one action. If gₛ(w) counts those with unique action w on side s, the number of fallback pairs is exactly

    f² + 2fg + Σw g₀(w) g₁(w) = 139² + 2·139·1,896 + 15,872 = 562,281.

The last term matters because the same move can satisfy both sides. The construction gives two choices elsewhere outside K. They may have correlated failures. Both new target sets put control A into direct fallback. The exact representatives are in [portfolios.json](portfolio/portfolios.json) and [robust-certified.json](portfolio/robust-certified.json).

### The proof when the short pool has holes

Let H include every destination in K lacking a short certificate. For an edge-and-center body b and each allowed entrance p, compute its destination body bp and its induced permutation πₚ of the 11,520 corners. Store H at each destination as a 1,440-byte bit mask. The corners needing direct attention at b are exactly the intersection

    R(b) = ⋂ over p reaching K of πₚ⁻¹ H(bp).

An empty list of entrances means all corners need attention. With an overestimate of H this is a safe overestimate of R. Replacing H by budget-specific holes for 23, 22 and 21 improves zero- and one-turn transfers. Every corner outside R has a route and a checked word. Every corner in R must be covered independently at 23. This never assumes independent failures or silently multiplies counts from unrelated frames.

The [Lean file](portfolio/Transfer.lean) checks the general sufficient implications for mixed sets, paired choices, arbitrary residuals and forced entrances. The native incidence data and the required short and direct coverage still need proofs. When K has holes, the table's direct counts exclude extra repairs. Measuring the common misses is the experiment that matters.

## 5. Experiments I would fund next

### First decision • the other geodesic prefix

Take control A in the project's guard experiment. Its 96 selected two-turn neighbors form two orbits of 48 under the stabilizer of A. I independently matched the known prefix `18` to representative `09` and replayed the transported 21-turn word `da7d06b7c1651031b950a`. The other representative is **`03`**. The exact full states are in [control.log](portfolio/control.log). Digits here are native move IDs in hexadecimal, applied from left to right.

Assuming the 22 exclusion for A, a 21-turn word after `03` is equivalent to a shortest solution of A beginning with that prefix. The earlier short searches and 120-second timeouts did not decide it. Run the existing unrestricted 10+11 decision on that orbit alone, with `09` as a positive control. The [project preflight](../../lower/h200/global-checker-guard-slice-audit.md) counts 48 normalized orientations and 273,902,885,713 lifted arrivals before repeat reads per case. The timing of the unusually symmetric A22 join is a poor predictor.

* **Exclusion through 21** retires the original fixed-side 2+21 construction. It says nothing adverse about a direct 23 solution of the predecessor.
* **A witness** closes this orbit and keeps the strategy alive. It certifies no full slice. Before a large investment, test other forced destinations, particularly ones lacking even short mixed-run witnesses.
* **Timeout** leaves the question open. Do not recast the test as evidence for 24.

### Main experiment • one edge, one palette, many opposite palettes

The six-run calculation already isolates the reusable part. Fix an edge permutation, a named palette, a starting checkerboard order and a frame. For every matching edge tuple, cache the first palette's successful core triples by exact price and induced corner action. For the opposite palette, invert the enumeration. Emit which destination palette each affordable triple realizes and join once per distinct destination. Maintain the shared tuple key throughout. Discarding it would mix incompatible center witnesses. Compress identical corner sets with common cost and a reconstructible witness.

Use the following sequence of tests.

1. Freeze 256 unseen opposite palettes before tuning. Include ordinary and nonfree palettes. Compare against separate calls on the same inputs. Check exact corner masks and reconstruct words. Record setup, distinct tuples reused, bytes per new verified row, join time, repair time and the slowest body.
2. Run the two-choice construction on matched source bodies. Pull back the full masks. For each start count usable exits at costs 0, 1 and 2, with and without symmetry. Test whether the observed joint failures are rare enough that the saved search exceeds the cost of the transfer and its checker. Include the currently most expensive body, 20 / 1, as a stress control.
3. If sharing pays, finish one complete fixed edge × fixed palette × all 369,600 opposite palettes × all corners. This is **4,257,792,000 starts**. Require either checked coverage or an explicit, reproducible uncovered set. Repeating a large ledger on this one edge still needs a second compression across edge classes. A full named slice includes 239,500,800 edges.

**Stop rule.** If the storage, checking and repair costs grow roughly linearly in the number of independent bodies, keep this as a local repair tool. Move the main effort to proving that whole groups of destinations share the same corner action sets. If the short catalogue leaves most starts with no successful exit, spend the work on direct 23 instead of expanding the catalogue blindly.

### Keep useful parts of the existing approaches

* **Constructive and group theory.** The 933,120-element one-side orbit of diameter 11, variable-price forests, cyclic separators and Lean infrastructure are good reusable proof components. The earlier 261 disjoint copies already account for 243,544,320 starts within 14. Even all anchors accessible within 12 followed by one checkerboard orbit have a global capacity ceiling of about 0.169666% at 23. The full symmetry group is already absorbed. Allowing longer arbitrary prefixes requires depths of at least 15, 11 and 8 for one-, two- and three-run endings respectively before the [capacity bound](../../lower/h200/center-fibers-audit/ALTERNATING_SUFFIX_CAPACITY.md) even permits full coverage.
* **Global search.** Priced two-core sheets share many positions. In the latest [mixed bucket](../../lower/h200/global-checker-priced-sheets.md), adding one right trit raises the exact 21-turn union from 259,701,933 to 522,914,999. The intersections with named slices 12 and 19 each stay at 11,520. Optimize the distinct intersection with a required region. The same issue appears in the empty-seam capacity ceiling of 4.5944% globally at 23 with prefix depth at most eight.
* **Pi and shortening.** In the [body-preserving loop audit](../../lower/h200/center-fibers-audit/BODY_PRESERVING_CORNER_LOOPS.md) the single-board loops added zero to the earlier 8,739-row union. Allow intermediate changes of body. A replacement that preserves the final body only and changes its corner permutation is a more promising test. Check actual corner gains at fixed price.
* **Faster families.** Keep exact duplicate accounting. One repeated-edge fold gave 325,796,588,422 extra classes over the best one-seed-per-orbit count of 23,839,786,214,205. The marginal gain, ownership cost and rate on reused edges matter more than gross token generation. The earlier counts do not add to the new family totals without cross-ledger reconciliation.
* **Adversarial 24.** Sample starts where mixed transfers, the six-run construction and an unrelated direct solver all struggle. Match controls on edge class, symmetry and search budget. Measure enrichment before escalating to full exclusions. Retain a 24-turn word and an independently audited exclusion of every word through 23 to call a state exactly 24. A certified exclusion alone would already raise the lower bound.

### Cost judgment

There are 56,800,010,473,823,856 body classes. A method visiting each once would need about **21.9 billion complete body classes per second** to finish in 720 hours. Even the smaller center portfolios leave huge multiplicities. The [three CPU folds](../research-evidence/cpu-family-report.md) credited 15.25–20.94 trillion classes each in 53–73 seconds in their own scope. Those are symbolic expansions. Their disjoint supply and the cost of the last uncovered cases remain open. The old A40 projection also spent nearly all 414,834 fresh free edge classes within eight rounds.

I would withdraw the four-to-five-month and 720-hour completion estimates as planning commitments. At the old rate of $0.59 per A40-hour, 720 hours would cost $424.80 in compute alone. There is no calibrated P50, P75 or P90 completion time. Run a measured held-out block including proof checking and exact union first. No external compute was rented for this review.

## 6. Evidence trail

I matched 27 research threads and related records to the [65-idea map](../research-evidence/research-map-2027-01-01.csv), [negative results](../research-evidence/research-map-negative-results.md), coordinator ledger, the lower-bound release, project source and experiments. Two thread entries were empty. For long threads I used the available thread history, selected earlier messages and durable records. The projects were active while I worked. The results above refer to a snapshot, with the final panel comparison at `2d7c564c`.

Key local records include the [lower-bound writeup](../../lower/proof23/RESULT.md), [state census](../../lower/h200/BODY_CENSUS.md), [upper status](../../upper/STATUS.md), [Lean statement](../../lean/Fto/Run32.lean), [31 analysis](../../upper/LONG31.md) and [control probe](../../lower/h200/center-fibers-audit/GUARD_FULLSTATE_PROBE.md). Links beginning with `../2026-` or `../2027-` refer to the original local workspaces. The [reproduction guide](REPRODUCE.md) describes which checks run with just this package.

All experiments for this review ran locally in the review workspace. The checked words, source, counts and logs are supplied so the project can reuse the positive results without accepting the strategic recommendations.
