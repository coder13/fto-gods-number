# How long must the head be before a final checkerboard run?

Start from solved or one of the 12 allowed goal frames, then take any head of at most d turns and a final run on a single checkerboard. A and B are the native boards. The head can already use both boards in any order. The two-board entries below allow a different final board at every endpoint.

| Goal frames | Final board | d | Total budget | Upper bound on any of 24 named slices | Compared with |
|---|---|---:|---:|---:|---|
| solved only | A | 12 | unlimited | 36,635,989,346,937 | 41.388% of bases |
| solved only | either | 15 | unlimited | 156,895,188,460,452,306 | 15.386% of states |
| all 12 | either | 14 | unlimited | 146,354,917,573,882,152 | 14.353% of states |
| all 12 | A | 15 | unlimited | 909,676,598,232,612,780 | 89.207% of states |
| all 12 | either | 16 | 21 | 824,342,700,394,184,841 | 80.839% of states |
| all 12 | A | 17 | 21 | 982,143,018,870,229,836 | 96.313% of states |

Each slice has 88,519,495,680,000 distinct center-and-edge bases and 1,019,744,590,233,600,000 full states under the native census. The number of full endpoints bounds the number of reachable bases. Even the weaker one-witness-per-base test fails for a fixed start, any head through 12 turns and a free A action. 

For the 21-turn slice plan, at least **195,401,889,839,415,159 states per slice** require head length ≥17, if solvable within 21. In the direction from a goal, each such solution must have a terminal checkerboard run of at most four turns. In the solving direction this is the opening run. Measure the actual union contributed by these long heads and short tails separately. A short-head matcher can still be useful for other targets. This bound says nothing negative about unrestricted ≤23 coverage.

## Why the counts are upper bounds

Reduce consecutive turns on a common opposite-face axis to one single or one commuting double, deleting identity blocks. If the last block contains a face on the terminal board, commute that face to the end and absorb it into the tail. Repeat until the head is empty or ends in a single on the other board. Each absorption reduces head cost by one and increases allowed tail cost by one. A cheaper equivalent tail is allowed. This remains valid for an arbitrary head under a total budget, even if the normalized head would leave a particular schedule.

For head cost i and terminal board b, count normalized spellings from the specified goals ending on each of the 369,600 possible named palettes. The recurrence tracks the last axis, as in [the inserted-run count](SHORT_RUNS.md). For a named target z, sum these counts over its b-orbit and multiply by 933,120 divided by orbit size. Orbit-stabilizer gives the number of unrestricted labelled tail actions mapping each source to z. Each pair of spelling and action produces at most one physical endpoint.

Under a total price D, each tail action determines a unique preimage palette of z. An independent cap at head cost i is the largest head count for any palette times the number of affordable tail actions. The latter is at most the smaller of 933,120 and 1 + Σ 8·6^(j−1) for j from 1 through D−i, because consecutive uses of the same face reduce. Take the smaller bound separately at each i and board, sum, then take the largest of the 24 results. Collisions can only reduce coverage.

The calculations assume the project's native model, group orders and legal inventory. All 576 paired symmetries preserve the full 12-goal language with either final board, as checked on moves and goals. The fixed-start and A-only rows have their stated narrower scopes. No Lean verification or individual exclusion is asserted.

## Reproduction

From the review workspace run

```sh
python3 -B followup/terminal_counts.py
python3 -B followup/terminal_audit.py
```

[DP](terminal_counts.cpp) · [Fixed start](terminal-1.csv) · [All goals](terminal-12.csv) · [Audit log](terminal_audit.log)

The audit independently enumerates lexicographically ordered commuting words through four head turns. It checks both boards, each of the 24 targets, the all-palette maximum and the per-length peak for both choices of initial frames. The DP also checks the total mass before and after orbit expansion at each depth through 17.
