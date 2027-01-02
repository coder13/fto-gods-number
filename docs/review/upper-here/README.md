# The 24 selected FTO slices have unavoidable entrances

I used the 60-site model, twelve solved frames, and selected colored slice file from the FTO repository. These are reproducible native calculations. The geometric model, its effect on physical moves, and the legal product census are inputs. These results have no Lean certificate. They do not change the global distance bounds.

## A necessary and sufficient condition for the fixed-side plan

Let an assignment be the twelve center colors on checkerboard side 0. A slice is the set of full states with this assignment. Each slice has 369,600 × 11,520 × 239,500,800 = 1,019,744,590,233,600,000 states. Let T consist of the 6,912 assignments obtained from the 24 frozen representatives under side-preserving symmetries.

Consider any solver that first takes zero, one or two turns to land in T on **this fixed side** and then solves in the remaining budget of 23. It may choose the entrance using the whole state.

**Such a solver covers every state if and only if every state in T has a solution of length at most 21.** The new direction is necessity. The two-turn covering argument supplies sufficiency.

To see this, enumerate actions on all 60 sites. The 256 ordered pairs of turns yield 208 distinct actions after removing actions already possible with zero or one turn and counting identical permutations just once. For each assignment x, discard it if it reaches T in zero or one turn. Otherwise count all of the 208 actions mapping x into T. If the count is one, call x forced. This yields the following distribution.

| Distance to T | Assignments | Forced |
|---|---:|---:|
| 0 | 6,912 | |
| 1 | 93,312 | |
| 2 | 269,376 | 29,376 |

| Forced predecessors of a target | Number of target assignments |
|---:|---:|
| 2 | 576 |
| 3 | 1,728 |
| 4 | 1,152 |
| 5 | 2,304 |
| 6 | 1,152 |

Every target has a forced predecessor. For a target state y, choose such a predecessor assignment x. Let a be its unique action into T. The full state obtained from y by undoing a lies over x and is legal. Any solver with this entrance requirement must take precisely the action a, leaving y and exactly 21 turns. This proves necessity. Even one selected state outside the 21-ball defeats this plan. Its forced predecessors could still have short solutions through a different approach.

For slice 12 an explicit example comes from the source palette `2727282a282a2b2b2b282a27`. Its only eligible two-turn action is `fa` in native hex notation, landing at `27272827282a282b2a2a2b2b`. The direct calculation in [forced_direct.txt](forced_direct.txt) gives one such example for each representative. See the parent review for the latest status of the two existing [slice-12 boundary controls](https://github.com/coder13/fto-gods-number/blob/5fe4ae0b/lower/h200/global-checker-guard-slice-audit.md). One control orbit has witnesses. An exhaustive 21-turn exclusion for the other, if found, would be decisive for this proposal.

This proof allows a choice of entrance within one side. It does not allow the solver to pick between checkerboard sides after inspecting the full state. Such a choice could avoid a forced predecessor. A promising alternative is to design a different target set that guarantees at least two distinct full actions for every distance-two assignment, then test intersections of their pulled-back failure sets. The two actions need not produce different states for each legal input, so this needs real overlap checks.

## A restriction on the 21-turn finish

A run is a maximal nonempty sequence of turns on one checkerboard class. Suppose a state can be generated from a solved frame with at most eight runs and 21 turns. Choose a witness minimizing length, then minimizing the number of runs, then maximizing the vector of run lengths lexicographically. Each run is shortest for its labeled subgroup action. For any interior singleton run, the following run cannot have even one shortest representation beginning on the opposite face. Otherwise commute this first turn across the singleton and absorb it into the run on the left. This preserves length. If the following run disappears, the number of runs drops. Otherwise the left run becomes longer, violating the tie-break. This argument uses the scramble direction. Reversing a solution and inverting its moves preserves its cost and number of runs.

The counter enumerates the 933,120 actions on each checkerboard using all 60 labeled sites. It records the set of possible shortest first faces by breadth-first search and independently tests each possible first turn by deletion. It then sums tuples of actions passing the singleton test. Every tuple determines one full state, while distinct tuples may collide. Counting tuples gives an upper bound on distinct coverage.

To project to named slices, the table tracks checkerboard side, cost, run count, the palette orbit under the 288 side-preserving paired symmetries, and one forbidden first face or no restriction. A singleton past the first run sets this forbidden face to its opposite, transported into the new representative's coordinates. Every other transition clears the restriction. The 1,396 palette orbits are exact for this calculation because the symmetry permutes the goals and conjugates each move to one on the same checkerboard class, preserving the singleton test. Equal tuple counts within an orbit follow by symmetry. The code checks the group, move and goal actions, divisibility by orbit sizes at eight runs, and agreement with a direct shallow enumeration through four turns. The latter uses uniqueness of all reduced checkerboard words through four moves, as checked by the subgroup distance histograms. All counts fit in unsigned 128 bits. Even the unrestricted word count through 21 across all frames is under 2^89.

| Population | At most eight runs and 21 turns |
|---|---:|
| All states | ≤74.462% |
| The 24 target representatives together, weighted by orbit sizes | ≤74.451% |
| Best of those targets, slice 7 | ≤75.722% |
| Best among all 369,600 named side-0 assignments | ≤79.069% |

The last maximum is 806,295,212,165,078,832 tuples for a slice of size 1,019,744,590,233,600,000. Changing the named target cannot make eight runs sufficient for an entire slice. The global percentage here uses only this single restriction. It may be superseded by stronger global counting elsewhere in the review.

For a target orbit i let cᵢ be its tuple count divided by the orbit size and fᵢ the number of forced source assignments mapping into it. If V denotes one slice's size, then the fixed-side solver with at most eight runs after entry misses at least Σᵢ fᵢ(V − cᵢ) = **7,653,640,444,892,201,087,424 fixed-frame states**, or at least **2.03069%** of the inventory. Source slices are disjoint. The other starting assignments are all granted success. The estimate is an obstruction to this solver family only. It does not establish the existence of a state requiring 24 turns.

## Reproduce

Run these in this directory with assertions enabled. The frozen text model is sufficient. Python needs only its standard library.

```sh
clang++ -O3 -std=c++17 selected.cpp -o selected
./selected < model.txt > check.csv
cmp check.csv selected.csv
clang++ -O3 -std=c++17 forced_direct.cpp -o forced_direct
./forced_direct < model.txt > check.txt
cmp check.txt forced_direct.txt
python3 -B forced.py
```

The last script independently counts the forced source assignments by symmetry representatives and computes the lower bound on missed states. The C++ forced calculation directly visits every assigned palette. In [selected.csv](selected.csv), index −2 gives the global total and −1 sums the selected orbits. The other 24 rows per run count each refer to a full 288-assignment target orbit. The C++ program writes the extremal single-palette counts to standard error.

To re-export from the FTO checkout, run `python3 -B export.py /path/to/fto-gods-number > reproduced.txt` and compare to [model.txt](model.txt). The source manifest is `lower/h200/results/global-checker-guard-selected-slices.json`. Its SHA-256 is 2d5b65991afa493ae649a6c415125f12c57c249ff163b02851ef6a5a36bed0dd. The exported model SHA-256 is 31c9df5884d71c1f0b60ca9f50c89b13772ed07f8e23a92fd9cc458f662b465e.
