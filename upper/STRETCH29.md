# Testing 29-turn strategies for the Face-Turning Octahedron

**The global upper bound is still 32.** Lean now verifies a 29-turn result on both existing catalogues. For a global proof, the best next test is to find a way to check many related finishes at once. Splitting the moves evenly has not reduced the work in our tests.

## What Lean checked

[Certified29.lean](../lean/Fto/Certified29.lean) proves that every start in the original two lists and every start in the final 32-turn residual list can be solved in at most 29 face turns. The result extends to their symmetry images. The predicates refer to the original Lean states. No solver, table completeness or published terminal bound is assumed for these theorems.

| Existing list | Starts | Solutions of length 29 | Longer or missing |
|---|---:|---:|---:|
| Extended | 100,540 | 63,343 | 0 |
| Remaining | 56,714 | 37,121 | 0 |
| CensusPoints | 110,361 | 58,298 | 0 |
| **Total** | **267,615** | **158,762** | **0** |

The [independent replay](results/stretch29/check.log) checked all solutions against geometric 72-sticker turns and the native 60-site tables. It counted 267,615 distinct native starts before symmetry expansion. The [generator](stretch29.py) joins on those exact states since the published TSV and the Lean pages can differ in order. Lean checks the replacement frames and words on the original packed starts. See the [kernel build and axiom check](results/stretch29/lean.log).

These are selected lists. A solution of length 29 might have a shorter alternative. The ordinary slots covered in bulk in the 32-turn proof still need a new argument.

## Two distinct ways to use three phases

### TNoodle's move restrictions

[Levi Gibson's search in TNoodle](https://github.com/thewca/tnoodle-lib/blob/86e2dd5b9cba84b6a74a61809cdd6dbbc4803b74/fto3phase/src/main/java/levigibson/fto3phase/Search.java) starts with all eight faces, restricts to R, L, B, D, U and finishes with R, L, B, D. It compares multiple first-phase candidates. We examined the more restrictive question of an independent guarantee at each checkpoint. Here the solved frame and D face are fixed.

* The [geometric search](split_audit.py) tracks the three D edges up to cyclic order and the unordered D centres. It reaches all 440 × 220 = 96,800 projections. Two need nine turns.
* The same program generates all 933,120 fixed-frame states reachable using only R, L, B and D. The largest distance in those turns is 11, attained by 32 states.
* At the D checkpoint the number of full states is (3 × 9! / 2) × (9! / 6³) × 369,600 × 11,520 = 3,893,570,253,619,200,000. The factors count edges, remaining centres on D's class, centres on the other class, and corners. Each fixed middle word can take at most 933,120 of these states to the last subgroup, since a word acts bijectively. Covering the entire checkpoint needs at least 4,172,636,160,000 different middle words.

A shortest middle word entering the last subgroup has to end in U or U′, unless it is empty. A trailing R, L, B or D turn can be removed. Opposite U and D turns commute, so a final block using both faces can also lose its D turn. Group successive turns by opposite axis. Each of R, L and B contributes a single turn when used, and a U/D block has four choices at cost one and four at cost two.

Let x(n) count reduced prefixes of length n ending on R, L or B, with x(0) = 1 for the empty prefix. Let y(n) count those ending in a U/D block, with y(0) = 0. Then x(1) = 6, y(1) = 4, and for n ≥ 2,

    x(n) = 4 x(n−1) + 6 y(n−1)
    y(n) = 4 x(n−1) + 4 x(n−2)

The number of middle words through length n is bounded by 1 + 2 times the sum of x(0) through x(n−1). Even ignoring all other collisions, this gives just 3,958,790,888,991 words at 15. **An independent middle guarantee needs at least 16 turns.** Adding independent maxima would cost at least 9 + 16 + 11 = 36. This says nothing about the three maxima occurring together.

There is a second obstruction even with adaptive entries. For the unrestricted first leg, the count of reduced words at exact lengths 0, 1 and 2 starts at 1, 16 and 208. Each subsequent opposite-axis block gives 12 choices at either cost one or cost two. This gives at most 13,602,945,825 words through length nine. Multiply by the 20,828,703 possible middle words through nine and the 933,120 finishes. That product reaches at most **70.15%** of the 12 × 31,408,133,379,194,880,000 oriented states. A fixed-frame TNoodle-style 9 + 9 + 11 strategy therefore cannot cover every oriented input. Allowing additional solved frames, changing the chosen axis or switching face classes changes this calculation.

### Trapezoids and stored solutions

Our [probe](probe31.rs) uses a different middle step. It spends d turns reaching a trapezoid, h turns transferring to an anchor using one alternating class of faces, and m turns solving that stored anchor. It tries both classes. A two-phase cap a+b requires d+h ≤ a and m ≤ b. A three-phase cap a+b+c bounds d, h and m separately. The flexible search checks only their sum. All searches use the same depth-16 anchor database.

Of 4,096 seeded draws, 59 had an entrance of at most six turns and the published 23-turn finish suffices for them. All trials below use the other **4,037 identical starts**, even for the 30- and 31-turn controls. Each stops at the first solution or after trying up to 32 endpoints per side at each allowed entrance depth through 11. Endpoint visits include repeats. The [audit](results/stretch29/split.log) verifies identical input sets, replays every returned physical solution and checks the total bound. Individual phase caps are enforced in the search code.

| Total cap | Phase caps | Solved | Missed | Endpoints visited |
|---:|---|---:|---:|---:|
| 29 | Flexible | 4,037 | 0 | 5,346 |
| 29 | 14 + 15 | 3,768 | 269 | 86,453 |
| 29 | 15 + 14 | 4,015 | 22 | 24,063 |
| 29 | 9 + 9 + 11 | 3,790 | 247 | 57,430 |
| 29 | 10 + 9 + 10 | 3,530 | 507 | 181,619 |
| 29 | At most 11 per leg | 4,019 | 18 | 65,154 |
| 30 | Flexible | 4,037 | 0 | 4,197 |
| 30 | 15 + 15 | 4,036 | 1 | 11,669 |
| 30 | 10 + 10 + 10 | 3,534 | 503 | 180,986 |
| 31 | Flexible | 4,037 | 0 | 4,061 |
| 31 | 15 + 16 | 4,036 | 1 | 9,407 |
| 31 | 16 + 15 | 4,037 | 0 | 5,088 |
| 31 | 10 + 10 + 11 | 4,012 | 25 | 62,881 |

At a cap of 31, the 16+15 search found a solution on every start, with 5,088 endpoint visits to the flexible search’s 4,061. At a cap of 29, the 15+14 search and the three-phase search capped at 11 per leg and 29 in total had disjoint sets of misses. The flexible search allows both options and other splits. It used fewer endpoint visits than either one alone. A miss means this search ran out of candidates. It establishes no lower bound.

## What limits a global proof?

With the [two-sided rank distribution](results/matrix.log) and the [published 23-turn trapezoid bound](https://gist.github.com/ArhanChaudhary/726b0670d9fcb5a1eafb2578d8dd42b0), the share needing extra work rises from 0.00368% at 32 to 27.21% at 31, 87.03% at 30 and 98.67% at 29. Those fractions measure positions, not runtime.

A key records a normalized ring shape and the opposite centre colours relative to the corners. The 32-turn proof often used a single key to handle 933,120 possible shifts at once. The [CPU profile](finish_profile.cpp) sampled 4,096 distinct keys uniformly and checked every one of their shifts at five budgets. All 4,096 missing-shift counts at 22 agreed with the original database. A corner row fixes the corner component and keeps all 81 edge shifts. The sample weights keys equally, so its percentages do not describe random physical positions.

| Turns left | Whole keys covered | Whole corner rows covered | Individual shifts covered |
|---:|---:|---:|---:|
| 22 | 3,419 / 4,096 | 94.42% | 99.01% |
| 21 | 245 / 4,096 | 49.32% | 93.11% |
| 20 | 58 / 4,096 | 16.71% | 64.24% |
| 19 | 13 / 4,096 | 4.83% | 30.95% |
| 18 | 5 / 4,096 | 1.30% | 11.63% |

There is also an exhaustive ceiling for this particular database. For each key, add the sizes of the shift balls available from its stored anchors, ignoring overlaps. A sum below 933,120 rules out complete coverage by these anchors. At 19 turns at most **46,874 of 9,979,200** keys can possibly be complete. At 18 turns that drops to **10,479**. See the [profile counts](results/stretch29/profile.log). Extra witnesses or different routes can change these ceilings.

**Next decision.** Start with the rank-nine problem for 31. Try several nine-turn entrances with a 22-turn finish. For misses, test ten-turn entrances with 21 turns left, keeping the corner row or exact shift where a whole key fails. Measure the remaining families and cost per certified slot on a fixed sample. A GPU rental only makes sense after the pilot includes verification and handling every residual case. The same test at lower finish budgets will show whether the method scales to 30 or 29.

## Reproduction

The compact Lean result needs no GPU or external puzzle databases. From the repository root, use the pinned Lean version.

```sh
(cd lean && lake build Fto.Certified29)
python3 -B upper/split_audit.py
```

For generation, follow the [31-turn setup](REPRODUCE.md#thirty-one-turns-on-the-original-catalogue) to obtain the rank table, extended.txt, remaining.txt and the ORW1 trace. The profile also uses relative.bin and the 22-turn counts from the original run. Run the following from the repository root. Use an empty output directory.

```sh
set -eu
cargo build --locked --release --manifest-path upper/Cargo.toml --bin anchors
cd data/upper
u=../../upper
bin="$u/target/release/anchors"
trace=../trace-benchmark/trace16/words.bin
mkdir stretch
cat extended.txt remaining.txt >stretch/original.txt
"$bin" --probe31 "$trace" --all-file stretch/original.txt 29 11 96 >stretch/thin.tsv 2>stretch/thin.log
"$bin" --probe31 "$trace" --all-file "$u/results/run32/points.tsv" 29 11 96 >stretch/points.tsv 2>stretch/points.log
python3 -B "$u/stretch29.py" stretch/thin.tsv stretch/points.tsv
"$bin" --probe31 "$trace" 4096 290101 29 11 32 flex >stretch/flex.tsv 2>stretch/flex.log
for cap in 30 31
do
    "$bin" --probe31 "$trace" --all-file stretch/flex.tsv "$cap" 11 32 flex >"stretch/flex$cap.tsv" 2>"stretch/flex$cap.log"
done
for spec in 29:11:14+15 29:11:15+14 29:9:9+9+11 29:10:10+9+10 29:11:11+11+11 30:11:15+15 30:10:10+10+10 31:11:15+16 31:11:16+15 31:10:10+10+11
do
    cap=${spec%%:*}
    rest=${spec#*:}
    depth=${rest%%:*}
    tag=${rest#*:}
    "$bin" --probe31 "$trace" --all-file stretch/flex.tsv "$cap" "$depth" 32 "$tag" >"stretch/$tag.tsv" 2>"stretch/$tag.log"
done
python3 -B "$u/split_audit.py" stretch
c++ -std=c++17 -O3 "$u/finish_profile.cpp" -o stretch/profile
stretch/profile relative.bin "$trace" open-orbit9-repeat-away-counts16-96.bin
```
