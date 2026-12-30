# What we can prove in 31 moves

[Certified.solved31](../lean/Fto/Certified31.lean) proves 31 turns suffice
for every symmetry image of every starting lane of the original two
catalogues. The start predicate is unchanged. Lean counts 157,254 lanes.
An [independent enumeration](results/words.log) gives 7,476,480 distinct
positions in the fixed-corner frame. This result does not use a published
terminal bound. Other positions are outside the scope of the theorem.

The original certificates contained 4,124 words of length 32. Instead of
building another set of starting positions, [the new proof](../lean/Fto/Tighter.lean)
reuses the original proofs of batches with maximum length at most 31, and
supplies new words and frames for the remaining batches. Those words are
checked at the original starts by kernel reduction. The [generator](tighter.py)
reuses 32,768 lanes and refreshes batches containing 124,486 lanes.
[The library build](results/tighter-final.log) also checks the symmetry step.

## Choosing a phase boundary

Given a legal position, compute the two face-class ranks. For an entrance
of length d, use at most 31 − d further moves. The [probe](probe31.rs)
tries exact lengths 9, 10 and 11 in that order. It tries A then B at each
length and skips a side when its rank exceeds the remaining entrance budget.
On a given side it explores moves whose reached rank fits the remaining
budget. There is no assertion of optimality. Once at a target, it examines
the stored reference words and their exact subgroup distances. Every
success is converted back to physical turns and replayed on the original
72 stickers. A failed search would give no lower bound.

With the published 23-turn finish, any rank at most eight already suffices.
In a draw of 1,048,576 legal positions, 285,640 fell outside that shortcut.
The following counts are [observed successes](results/probe31.log) in
search order. The rows label the smaller and larger ranks.

| Ranks | 9 + at most 22 | 10 + at most 21 | 11 + at most 20 |
| --- | ---: | ---: | ---: |
| 9, 9 | 278,969 | 0 | 0 |
| 9, 10 | 6,625 | 1 | 0 |
| 10, 10 | 0 | 45 | 0 |

Of the 278,969 tied rank-nine cases, the first A entrance solved 276,384.
Other A entrances solved 2,515 and B solved the last 70. [Native replay](results/probe31-random.log)
checked all 285,640 words. The sample contains no rank-eleven case.

Two separate checks exercise previously troublesome inputs. Do not add
their sizes or treat either list as a random sample.

| Input | 10 + at most 21 | 11 + at most 20 | Unsolved |
| --- | ---: | ---: | ---: |
| [Original 157,254 representatives](results/test31-probe31-thin.log) | 154,318 | 2,936 | 0 |
| [13,410 earlier survivors](results/test31-deep32-left.log) | 13,350 | 60 | 0 |

The first test includes 2,928 representatives at rank eleven on both
sides. [One cross-check](results/probe31-original.log) compares every start
with the previous Lean files. [The other](results/probe31-hard.log)
checks the original physical list. Individual solution lengths can differ
from those in the Lean build because some original batches were reused.

## Why finish the 32 census

With the same 23-turn terminal result, [the joint rank matrix](UNIFORM_MASS.md)
leaves 8,546,949,121,628,460,337,920 positions for 31, about 7,395 times the
two-sided remainder for 32. The [compressed rank counts](results/native-rank.log)
give 2,127,853,753 rank-nine slots compared with 25,085,166 rank-ten slots.
The latter ratio is 84.83. Neither ratio directly predicts running time.

In the [24-block timing sample](results/primary-timing.log), the six
primary stages took 121.895 seconds for 786,432 slots. At the same rate,
766 blocks take about 65 minutes. The [accelerated witness replay](results/trace-timing.log)
took 325 seconds, matching the two outputs from the [stock verification](results/stage16.log).
That gives about 70 minutes for these measured stages alone. Provisioning,
input transfer, compilation, the second pass over the unresolved slots,
the audit of all groups and exceptional solutions need additional time.
The sample covers blocks 8 through 408 at intervals and leaves 572 slots
for the second pass. It cannot guarantee a full runtime.

This estimate assumes prepared inputs and the [published 23-turn result](https://gist.github.com/ArhanChaudhary/726b0670d9fcb5a1eafb2578d8dd42b0).
It excludes reproducing that search or building a standalone Lean proof.
For comparison, applying just the measured primary filter at unchanged
throughput to all rank-nine slots would take about 34 GPU hours.
The useful next experiment for 31 is to count how many rank-nine slots
admit a common 22-turn finish certificate for all their lifts. Sparse
slots need a two-sided test or a longer entrance. A count of randomly
solved positions cannot substitute for that comparison.

## A pilot on rank-nine families

The [nine-turn test](nine31.py) samples 4,096 distinct slots uniformly by
rejection from the packed ranks with seed 310922. It adapts the entrance
search to nine moves, checks each 36-bit word in the native 3+4+2 replay,
and keeps the original depth-16 database for the remaining 22 turns. The
sample weights slots equally. Stabilizer sizes and admissible opposite
sides vary, so the percentages do not measure the proportion of positions.

| Maximum survivors to refine per slot | Covered on short pass | More on all-shape pass | Covered | Inconclusive |
| ---: | ---: | ---: | ---: | ---: |
| [10,000](results/nine4096.log) | 614 | 201 | 815 | 3,281 |
| [50,000](results/nine50k.log) | 701 | 149 | 850 | 3,246 |

Only 109 slots passed the short GPU intersection directly. In the short
family 410 had no entrance. Every one of those had an entrance in the
larger family. Raising the refinement limit by a factor of five gained
35 cases on these same inputs. Neither a missed entrance nor a nonempty
intersection gives a lower bound.

Run from data/upper in the H200 workspace. Use the job's Cargo and Rust
environment. Each pilot uses its own build and output directories.

```sh
python3 -Bu ../../upper/nine31.py --build
python3 -Bu ../../upper/nine31.py --count 4096
python3 -Bu ../../upper/nine31.py --count 4096 --limit 50000
```
