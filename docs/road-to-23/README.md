# The road to 23 on the Face-Turning Octahedron

*Research history through 1 January 2027 · regular FTO · face-turn metric*

How did we get from **quadrillions of GPU-years** to talking about **four or five months on one A40**?

We changed what we asked the computer to do. At first we priced a separate, exhaustive search for each set of positions. Later we found pairs of short scrambles that settle almost a million positions at once. Finally we found a conservative way to count solutions inside unfinished sets.

The old workload would have cost **4.09 quadrillion A40-years** if we had priced each body independently before applying the extra puzzle symmetries. That's a reconstruction from the original timing sample. The recorded estimate *after* symmetry was **747 quadrillion A40-hours**, or **85.3 trillion years**. The units matter.

The figure at the other end is **127.51 A40-days of equivalent coverage**. We timed **21.677 seconds** on selected inputs, then asked how long it would take to produce as many distinct results as the puzzle contains if every batch kept contributing at that rate. **We still need a way to reach every position and pay for the hard cases.** There is no four-month proof schedule yet.

[Replay the calculations](evidence.md) · [Try the two scrambles](#6-two-scrambles-that-cover-933120-positions) · [Jump to the A40 result](#9-where-the-four-months-came-from)

## How the estimates changed

| What we priced | Result | What changed |
|---|---:|---|
| Independent exhaustive searches, reconstructed | 4.09 quadrillion A40-years | Start with bodies, one search per set of corners. |
| One search per symmetry class | 85.3 trillion A40-years | Reuse every symmetry image. |
| Pair inverse edges and share centre assignments | 74.6 billion A40-years | Assume a batch costs as little as one search. |
| Start from centre groupings and reconstruct solutions | 699 million RTX 3050 kernel-years | Price a different exhaustive search. |
| Extend short scrambles into fully solved checkerboard blocks | 13.8 Mac-years | Switch to constructive coverage on two prepared lists. |
| Generate, check and count complete blocks on twelve lists | 1,296.45 A40-days | Include the work around the GPU scan. |
| Credit partial blocks on those same lists | 127.51 A40-days | Account for individual solutions after removing repeated edges. |

The rows track changes of method, machine and assumptions. Only runs doing the same work on the same inputs give a measured speedup.

## 1. What would settle God's number?

On regular FTO, either direction of a 120° face turn costs one move. Rotating the whole puzzle is free. The three centres of a given colour are interchangeable.

To prove that God's number is 23 we need two different results.

| Claim | What would establish it? |
|---|---|
| At least 23 | One legal position with **no** solution in 22 moves or fewer. |
| At most 23 | A solution of length at most 23 for **every** legal position. Different positions may use different routes. |

A 24-move solution can be a very useful lead. It gives us no reason on its own to exclude a 23-move solution. In one family the first solutions for three stubborn cases were **26, 24 and 24**. They came down to **23, 23 and 22**.

In May 2026 the [early verifier campaign](../../spec.md#lower-bound-status) searched 31,500,033,706,264 nodes in roughly 49.2 hours on an RTX 3050 to exclude solutions through 20 for one candidate. That established a lower bound of 21. The pattern databases helped prune the search by looking separately at edges, corners and centres. One move can improve several of those at once, so taking the maximum of their distance estimates is safe. Adding the estimates generally isn't.

In December the lower-bound search turned that problem around. Fix the edges and centres, which we call the **body**. Search for ways to solve those parts in at most 22 turns. Reversing a successful path from its solved frame tells us exactly which starting corners that path solves. One traversal can answer the question for **all 11,520 corner arrangements** on that body.

In the [distance-23 investigation](evidence.md#distance-23), the search covered 11,516 corners through 22. The four remaining rows fell into two symmetry classes. A separate CPU implementation recovered every required normalized GPU path. All four rows had 23-turn solutions. That is the computer-assisted evidence for **23 ≤ D**, where D is the diameter. As with any exhaustive search, exclusion depends on complete enumeration. The [published upper bound](../../upper/FTO-32.md) gives **D ≤ 32**. The exact diameter remains open.

## 2. The trick we brought over from the proof of 32

Chen Shuang's trapezoid target and [Arhan Chaudhary's 23-turn finish](https://gist.github.com/ArhanChaudhary/726b0670d9fcb5a1eafb2578d8dd42b0) gave a way to break a solve into two phases. A ten-turn entrance followed by a 23-turn finish gives 33. We could save a move whenever we found a nine-turn entrance, or a ten-turn entrance that left a 22-turn finish.

The key question was whether **the same position fails every route**. Suppose route A misses corners 2 and 5. Route B misses 3 and 7. Neither covers the family by itself. The intersection of the two miss lists is empty, so every corner can choose a successful route.

In the [32-turn computation](../../upper/FTO-32.md), the first empty-intersection test settled 24,592,273 of 25,085,166 entries in the ten-turn layer. Later stages handled the rest, including direct solutions for 110,361 distinct starts. The [Lean theorem](../../lean/Fto/Run32.lean) identifies the external assumptions.

Why jump straight to 23? Even [moving the same argument to 31](../../upper/THIRTY_ONE.md) exposed 2,127,853,753 entries in the next layer, **84.83 times** as many. We kept the idea of intersecting misses and looked for a much cheaper finish.

## 3. Where the quadrillions came from

There are 12 distinct edges and two sets of 12 centre sites. Each set holds four colours, three centres per colour. In the project's legal-state model the counts are

```text
even edge permutations            12! / 2 = 239,500,800
one centre palette         12! / (3!)^4 =     369,600
corner choices per body                         11,520

bodies up to free rotations = 239,500,800 × 369,600² / 12
                            = 2,726,400,466,944,000,000
positions                   = bodies × 11,520
                            = 31,408,133,379,194,880,000,000
```

We can also turn one solution into others by applying puzzle symmetries to the sites, colours and move names together. Call the resulting set of equivalent positions an **orbit**. The model uses 576 paired transformations, including the 12 free rotations already counted. Most positions therefore give a further factor of 48. Some transformations leave a position unchanged. Those positions have smaller orbits.

Counting by orbit size gives **56,800,010,473,823,856 body families** and **654,336,112,126,691,174,304 full-position orbits**. Multiplying the family count by 11,520 would overcount because a symmetry fixing the body can still exchange two corner arrangements. The [histograms and timings](observations.json) keep these units separate.

### The original timing sample

On 30 December, A40 job 1245 went from 24 openings completed at 86.907 s to 96 at 184.987 s. An opening is a short starting sequence that defines a branch of the search. Merge adjacent turns of the same face and put commuting opposite turns in a fixed order. That leaves 34,752 four-turn openings in the generic model.

```text
(184.987200 − 86.907192) / 72 = 1.36222 seconds per opening
34,752 × 1.36222 / 3,600      = 13.15 A40-hours per full family scan
```

We never timed 56.8 quadrillion searches. The following table applies that one rate to several proposed schedules. A shared traversal might cost more than an individual one. The last two rows optimistically charge them equally.

| Schedule | Search inputs | A40-years at that rate |
|---|---:|---:|
| Separate bodies up to rotations, reconstructed | 2,726,400,466,944,000,000 | 4.09 quadrillion |
| Identify symmetric families | 56,800,010,473,823,856 | 85.3 trillion |
| Keep hits in both directions | 28,779,218,471,614,428 | 43.2 trillion |
| Share searches across centre names | 49,963,930,438,166 | 75.0 billion |
| Refine the pairing for self-inverse edge classes | 49,706,853,773,504 | 74.6 billion |

For an upper bound we can stop as soon as every target has a short solution. On 1,276 selected families, many with extra symmetry, the search stage averaged **130.495 seconds**, with a median of 110.004. Even applying that mean to every symmetry-reduced family would take **235 billion A40-years**. This was a separate test of early stopping. The cost of a shared search remained an assumption.

## 4. What can a single search tell us about other scrambles?

**Run the word backwards.** If a scramble produces one position, reversing it and inverting its turns produces a position solvable in at most the same number of turns as the written scramble. Distinct edge labels let us pair the edge arrangements exactly. Of 416,888 edge classes, 205,509 pairs exchange under inversion and 5,870 map to themselves. Keep one side of each pair and every singleton. The catch is that identical centres hide which physical piece went where. We have to retain the actual words, including alternative words reaching the same visible state. Stopping at the first solution can lose answers on the reverse side.

**Forget colour names temporarily.** Picture each set of centres as four triples. There are 369,600 / 24 = 15,400 ways to group them without assigning colour names. A move permutes sites regardless of their names. We could search up to 24 × 24 = **576 assignments** together, then recover the exact colours and corners that each successful path solved. We never assumed all 576 had the same distance.

**Match the centres first.** A breadth-first search of 15,400² = 237,160,000 grouping pairs found that just four pairs needed ten turns to regroup. For a fixed prefix, enumerate endings that regroup the centres. Replaying each word backwards determines the edges too. This eliminated a separate loop over edge arrangements. We cached 284,004,191 short ending words for 4,946,728 representative pairs.

The cache made the lookup about **105 times faster**. Then the cost moved. On one RTX 3050 sample, applying prefixes and retrieving endings took 0.63 ms per 32,768 queries. Reconstructing full states took 31.63 ms. The proposed exhaustive schedule still had roughly 22 sextillion queries.

| RTX 3050 experiment | Extrapolated years for the indicated work |
|---|---:|
| Query 15,400 second palettes at once, for every normal 14-turn prefix | 6.10 billion |
| Guide endings by centre distances, sharing across edges | 772 million |
| Cache endings and reconstruct full states | 699 million |

These are [different GPU workloads](evidence.md#the-centre-experiments), with different omitted costs. Multiplying their speedups would give a fictitious estimate.

## 5. The turning point was to count whole sets without writing every state

One early approach saved words that returned to a home grouping of the centres. A short setup could then transport a whole list of verified positions to another grouping. Choosing a different setup depending on the colours, and later one edge, increased the guaranteed counts.

| Construction | Positions with solutions through 23, modulo rotations |
|---|---:|
| One setup per grouping | 71,143,469,403,816,674 |
| Adapt the setup to centre colours | 88,222,880,976,162,985 |
| Also use one edge | 109,721,308,655,827,277 |
| A later construction using both checkerboards and multiple routes | 116,531,917,796,031,839,108 |

The last figure is **0.371025%** of the puzzle. In that calculation we kept a second route into the same block when possible and grouped twelve related corner choices. These are overlapping guarantees. Even the most generous accounting for the fixed lists used in the one-edge approach capped that method at 0.003802%. Here is why the last row is so much larger.

The [Cube20 team](https://kociemba.org/math/20moves/cosetsolver.html) could mark many positions inside a coset by extending a move sequence with turns that stay in a subgroup. The closest useful analogue here is a **checkerboard**. Colour the eight faces alternately. Each half has four faces that never share an edge. Pick one half and allow turns only on those four faces.

We call **D, R, L and B** side B. A B-side move can turn any of those four faces. Their turns generate 81 settings of four rotating edge triples and 11,520 corner actions. Both factors also move centres. All combinations occur, giving a **933,120-position block**. Its size equals 81 ordinary families. Its membership cuts across families because the centres move with the corners.

## 6. Two scrambles that cover 933,120 positions

Try these from solved in the [physical notation](../../upper/convert.py) of the 32-turn report. A prime means counterclockwise looking at that face. They share the first five turns.

```text
X   F U' B BL L' R B' D' R' D B R' U'
Y   F U' B BL L' R' D R L R' D L' U'
```

Do X, then play the following sequence using only D, R, L and B. You have reached Y.

    D B R B' L D' R' D' L'

This bridge puts X and Y in the **same** block. We use it to align the two distance tables. The final solve pays for just one 13-turn entrance, never for the bridge as an extra phase.

A breadth-first search inside that block gives the cost of reaching each position from an entrance. Because moves are reversible, it also gives the cost of getting back to that entrance.

| Turns spent entering | Turns left out of 23 | Positions outside that finish |
|---:|---:|---:|
| 12 | 11 | 0 |
| 13 | 10 | 32 |
| 14 | 9 | 2,489 |
| 15 | 8 | 168,765 |

X misses 32. Y also misses 32. **They have zero misses in common.** From any position in the block, get to X or Y in at most ten moves and undo its 13-turn scramble. That proves the bound for every member. [Run the example](block.py) with `python3 -B docs/road-to-23/block.py` from the repository root.

We can do even better than running both searches for every pair. Imagine shifting a second copy of the same 32 misses around the block. It can collide with the first only when the shift carries one miss onto another. There are 32 × 32 such pairs. They produce just **145 distinct bad shifts** among 933,120 possible shifts. The script checks all of them. Once we know the relative shift between two entrances, a lookup settles the block.

The distribution matters. For a 13-turn and a 14-turn entry on identical edges, 10,864 of 11,519 nonidentity corner shifts work. That gives 94.31% if the shifts are equally likely. Only 510,496 of 711,312 observed pairs on matching edges worked when charged their full lengths, or **71.77%**. For two nine-turn finishes on the same edges, matching the edge setting first reduces 2,489² possible pairs of misses to **109,125**.

The hard part is *finding* enough short entrances into the right blocks. A native count of possible entrances from solved shows that with at most 13 setup turns followed by only one checkerboard, even allowing either side and arbitrarily long finishes, this restricted construction reaches at most **1.022%** of the puzzle. At 14 the ceiling is **13.186%**. A fast local certificate alone cannot finish the proof.

## 7. Eight ways to continue each scramble

The other four faces, F, BR, U and BL, form side A. Each can turn in two directions. We appended each of these eight turns to every scramble in two lists, **37,311,929 scrambles** in all. Each continuation opens up blocks we can explore with B turns.

We were replaying the same scramble eight times. Instead, group the scrambles by the colours on the B side and replay each once. A fixed continuation permutes those colour sites the same way for every member of the group. We can handle all eight choices while the group is in memory. On the same Mac, separate passes took **116.29 seconds** and the grouped pass took **13.01 seconds**. The counts and checksums agreed. Sorting and parallelism also changed, so the 8.94× ratio belongs to the whole pass.

Then a familiar cubing trick made the very same inputs much more productive. If the new turn and the last turn are on the same face, they cancel or merge. If a turn of the opposite face intervenes, commute it out of the way. That opposite turn belongs to B. We can let the finish handle it **if we move the start of the distance calculation too**.

| How we counted the join | Blocks fully solved out of 230,034,313 touched |
|---|---:|
| Charge the full appended length | 2,694,928 |
| Commute opposite turns and combine same-face turns | 16,952,939 |
| Also transfer the opposite turn to the finish | 20,920,679 |

This made the choice of metric painfully clear. Divide the rotation count by 48 and then by 933,120 to get about **701 trillion blocks' worth of positions**. At 13.01 seconds per batch, counting every touched block would suggest 459 days. Counting only completed blocks gives **13.8 years** on that Mac. Both estimates assume disjoint batches and omit the cost of finding the starting lists.

## 8. What the A40 actually timed

A further search replaced some tails with shorter ways into the same block. With these rules the two control lists closed **21,006,233 blocks**. Their warm GPU scans took just **0.2988472 seconds** in total. Scaling the scans alone to the ideal volume gives **115.47 days**. That tempting first answer left out 2.29 seconds to generate inputs and 10.19 seconds to replay and pack them on the CPU, plus transfers and final checks.

So on 31 December we measured the whole pipeline on **12 held-out lists**, selected before looking at solutions. The panel included small, medium and large lists, each with at most 32 million inputs and plenty of previously unseen edge arrangements. That selection matters when we try to generalize.

Four CPU threads had spent 60.71 seconds replaying and packing the 242,165,959 starts. We assigned a group of 32 GPU threads to each scramble. They traced both the forward and inverse permutations in the 60-site and 72-sticker models, checked agreement, edges and corner rank, and reused tables already on the device.

| Warm cost for the 12 lists | Seconds with GPU replay |
|---|---:|
| Generate starts | 14.729753 |
| Device work, transfers and allocation | 4.048507 |
| Verify certificates and hash outputs | 2.8988742 |
| **Total** | **21.6771342** |

GPU replay itself took 0.379 s and the main scan took 1.965 s, both included in the device row. Input generation now takes **68%** of the total.

The same lists took **83.2669856 seconds** with CPU packing. The warm speedup was **3.84×**. With compilation, setup and both controls included, the estimated cold comparison was 163.38 versus 88.48 seconds, or **1.85×**. These [measurements](timing.csv) come from one paired trial. Both paths matched the CPU reference across all 112 list/turn combinations, including the controls.

## 9. Where the four months came from

Imagine ten blocks of 100 positions each. One is complete. Each of the other nine lacks one solution. Counting only complete blocks gives you 100 solved positions. Counting the individual successes gives you **991**. You still owe nine solutions.

On the A40, we touched **1,398,501,854 blocks** and finished **137,329,928**. Just **9.82%** were complete. Yet **99.81583% of the positions inside the touched blocks** had solutions. This percentage says nothing about untouched blocks.

We needed a way to count the successes just once. Each block has 81 edge settings, each with 11,520 positions. One **slice** here means selecting one of those settings across all blocks in one list and continuation.

1. Reduce the edge permutation to its smallest image under the 576 symmetries. Visit the two controls first, even though we give them no credit in the numerator.
2. Keep the first occurrence of an edge class only if no nonidentity symmetry fixes that edge arrangement. Otherwise two different positions on the same edges might be equivalent.
3. Within a single continuation the different blocks at a fixed edge are disjoint. We can count their 11,520 positions apiece. Across retained slices, distinct edge classes guarantee distinct full-position orbits.

Of 12 × 8 × 81 = 7,776 slices, **7,683** survived. We discarded 84 repeats and nine with extra symmetry. The [per-continuation data](lanes.csv) let us compute the two answers on exactly the same run.

```text
Complete blocks only
  sum(complete blocks × retained slices × 11,520) =   126,629,346,228,480

Include the successful parts of unfinished blocks
  sum(touched blocks × retained slices × 11,520)  = 1,289,943,424,673,280
  minus every remaining gap in all 7,776 slices   =     2,403,345,389,718
  guaranteed distinct within this comparison     = 1,287,540,079,283,562
```

Subtracting even the gaps in discarded slices errs on the safe side. This count assumes the recorded block and gap counts. It removes overlap with the controls under the same rule, but it cannot guarantee novelty against every earlier experiment.

```text
equivalent A40-days = (full-position orbits / credited orbits) × seconds / 86,400
                    = (654,336,112,126,691,174,304 / 1,287,540,079,283,562)
                      × 21.6771342 / 86,400
                    ≈ 127.51 days ≈ 3,060 hours ≈ 4.25 months of 30 days
```

| What gets credit | Equivalent A40-days | Multiple of 720 hours |
|---|---:|---:|
| Only complete blocks | 1,296.45 | 43.21× |
| All successes, with the deductions above | **127.51** | **4.25×** |
| Every slot, even holes and duplicates, a deliberately generous ceiling | 125.80 | 4.19× |

**No code ran faster between those rows.** The 10.17× change in the first two estimates came from recognizing work already done. Even giving ourselves every slot would add only about 1.35% more credit. [Recompute this table](check.py) before comparing a new approach to it.

## 10. The first rule we had to abandon

There are only **414,834** edge classes with no extra symmetry. Spending 7,683 previously unused ones per panel lets us repeat the first-use argument at most **53** full times, even starting from an empty ledger. At the measured yield we would need **508,207** panel equivalents. The method of counting runs out long before the puzzle does.

The key observation was that two lists can have exactly the same edges and solve different positions. Imagine the edge arrangement is a directory, the centre arrangement is a file, and the corners are 11,520 bits in that file. Seeing a directory twice tells us very little about which bits are set.

### Why the first test found zero

We chose 32 ordinary edge representatives and sampled 256 centre pairs per edge, with all corner choices. That sounds like a large test, **94,371,840 positions**. But only 194 slices from the 29,988 stored block entries aligned to those edges. Even across *all* centres that gave only 2,234,880 potential hits.

If the source list was fixed independently of the centre draws, the expected number in our sample was at most 2,234,880 × 256 / 369,600² ≈ **0.00419**. The probability of any hit is bounded by the expected count. Zero was at least **99.58% likely**, even if the hits came in clusters. The test did recover all 16 deliberately planted targets. A different source bank from the A40 inputs gave 517 occurrences and **454 distinct solutions** in 148 bodies on the same region.

### The repeated-edge experiment

Among the twelve held-out lists we found 48 ordinary edge classes shared by different lists. After moving the edges to a common frame the two contributions came from opposite checkerboards. We chose the lowest such edge ID, 24967, before looking for hits. We sampled 4,096 centre pairs and all corners. A bitmap for those 47,185,920 targets needs just 5.625 MiB.

| Input order | New hits on the first list | New hits on the second | Replay the first |
|---|---:|---:|---:|
| 223564 then 341135 | 4,682 | 5,579 | 0 |
| 341135 then 223564 | 5,579 | 4,682 | 0 |

Both orders produced the same bitmap. You can [replay both lists](evidence.md#repeated-edge-replay) here. **Every one of the second list's solutions would have been discarded by the old rule.** The combined 10,261 hits touched 2,435 bodies and finished none. With only 0.02175% of this region filled, the absence of overlap was hardly surprising.

The follow-up extended to all 48 pairs. **502,263 occurrences** gave **502,236 distinct positions**, still distinct after applying the full symmetry test. These counts describe that experiment alone. They cannot be added to the panel total.

A second A40 trial used three preselected pairs, 0, 1 and 38. It replayed 10,261 + 5,372 + 9,304 = **24,937 distinct raw positions**. Serial processing took 40.383 seconds, overlapping the stages took 36.770 seconds, and reusing cached inputs took 11.942 seconds. The GPU scans occupied only 0.473 seconds. This trial located and checked individual solutions on chosen targets. The 21.677-second trial counted solutions implicitly across blocks. Dividing their output counts by their times compares different jobs.

## 11. What changed when we checked the overlaps and the last few holes?

### Counting a position twice

One early filter compared literal centre colours before undoing the corner action. Turns on the opposite checkerboard also permute those centre sites. The filter could discard genuine duplicates and make coverage look larger. The first correction reduced a subtotal from 690,763,363,104 to **690,763,306,752** positions modulo rotations.

We then counted both checkerboard orientations for the packed inventory. Each side gave 671,555,266,560 rotation classes. The [12 shared representatives](collisions.tsv) have weights 48 or 24 because two have an extra symmetry. Each has a solution from both sides.

```text
two sides less their intersection   2 × 671,555,266,560 − (10 × 48 + 2 × 24)
                                  = 1,343,110,532,592
428 additional representatives    +    19,169,886,240  after overlap
82 complete families              +        38,154,240 − 288
conditional subtotal              = 1,362,318,572,784
```

This recount depends on the input certificates and the exhaustive intersection test. It applies to a small separate collection that might overlap the 0.371025% construction. We cannot add the two. The A40 estimate already identified both orientations under symmetry.

We could still skip most comparisons safely. Undo the corner action on the centres too. On each side the centre rows fall into 66 groups under the action. If both group IDs agree, align one row and test at most 18 ways to preserve it against the other. This left **3,379** final checks from 4,466,131 candidate pairs, compared with 1,614,297,600 direct action probes. The two methods agreed on every one of 156,153 ordinary edges. Time on a local CPU fell from 36.07 to 3.14 seconds for this sparse overlap check.

### Finishing one ordinary family

Body 6576 let us watch the last holes disappear. One intermediate report combining several experiments left 74 corners unresolved. The direct search eventually covered **all 11,520**.

| Stage | Attempts | Newly solved | Still missing |
|---|---:|---:|---:|
| Reuse earlier words | 64 | 64 | 11,456 |
| 3-second limit | 11,456 | 11,291 | 165 |
| 15-second retry | 165 | 136 | 29 |
| 90-second retry | 29 | 28 | 1 |
| 300-second retry | 1 | 1 | 0 |

The workers checked the solutions in two models and produced a Lean certificate for this family. **7,338** recorded solutions used 23 turns. Their optimal distances could be shorter. In particular, candidates 10763 and 6796 had earlier 24-turn solutions and timed out in a separate test for 23. Both now have 23-turn solutions.

All 102 distinct solutions supplied by parallel experiments overlapped the finished family. The useful comparison is how early they could have filled holes. For example, editing two separated parts of an existing solution added 76 hits to a bank of 8,678, but just one solved a timeout from the first direct pass. [Several other experiments](evidence.md#which-ideas-stopped-paying-off) looked much stronger against an older snapshot.

The constructive team then took short solutions, changed a few turns near a join and passed the results to neighbouring families. Through round 72, that effort reported 2,385 distinct indexed hits and **45 complete family certificates** across three bundles. The smaller count of individual hits refers to previously missing representatives. The certificates also use solutions already in the index.

## 12. What a one-month proof would require

The [Cube20 work on selecting cosets](https://cube20.org/src/hcoset.pdf#page=36) makes clear why solving a block quickly and choosing a collection that covers the entire puzzle are separate problems. Here we have a strong local solver and some successful ways of combining blocks. The formal work already gives a way to assign each normalized target to exactly one job. Even a hash collision is harmless if the job keeps and checks both targets. Proving that the concrete jobs contain solutions for all their assigned targets is still open.

A month of continuous use is 720 A40-hours. Starting from an empty ledger, that means averaging **252.44 trillion additional full-position orbits per second**. At the yield in section 9, the allowance is **5.10 seconds** per panel. If just 80% of those results are new, it falls to **4.08 seconds**, before reserving any time for cleanup. In the timed run, input generation alone took 14.73 seconds. Even removing the entire device stage would miss the budget.

The next experiments should answer three questions, in this order.

1. **Can every position be assigned to a job?** Specify a unique representative even when several symmetries fix the edges. Show that the allowed entrances and finishes can reach every required target, or route the exceptions to a separate solver.
2. **How fast does the union grow as it fills?** Freeze the starting inventory. Include deliberately overlapping inputs, highly symmetric edges and nearly complete families. Charge for constructing the inputs, checking the words and merging the results. Reversing the list order should give the same union. Replaying a list should add zero.
3. **What does the final fraction cost?** Record the missing positions and the cost of finishing them. Link the cover, the remaining cases and the move model to a checker that someone else can run.

The biggest advance was learning to settle hundreds of thousands of positions with two short scrambles. The four-month figure measures how productive that idea was on one selected batch. A proof of 23 needs an answer for the very last position.
