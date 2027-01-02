# Exact edge-only checkerboard run distances

This projection asks how often a word must change checkerboard. A run uses
only faces in `A = {0,1,2,5}` or only faces in `B = {3,4,6,7}`. We retain
the permutation of all twelve labelled edges and ignore corners and centers.
The goals are the edge projections of all twelve solved frames.

## Results

| Minimum runs | Edge permutations |
| ---: | ---: |
| 0 | 12 |
| 1 | 1,920 |
| 2 | 153,192 |
| 3 | 9,888,708 |
| 4 | 206,640,888 |
| 5 | 22,815,216 |
| 6 | 864 |

The 864 six-run edges form four orbits under the paired move-preserving
symmetries. Their unrestricted edge-only turn distance is exactly 10.
The tradeoff is

| Edge orbit size | Minimum runs at 10 turns | Minimum turns at ≤6 runs |
| ---: | ---: | ---: |
| 576 | 6 | 10 |
| 48 | 6 | 10 |
| 144 | 8 | 11 |
| 96 | 9 | 11 |

Consequently a full-state word ending at a goal with one of the last 240
edge projections cannot use ten turns and six runs. At ten turns it needs
at least eight or nine runs respectively. At eleven turns the edge-only
restriction permits six runs. The 864 edge projections correspond to
1,359,659,453,644,800,000 full states in the project's legal product census,
or 3,678,732,288,000 states per literal selected side palette. The B03
exception does not have one of these edge projections.

The result gives a necessary condition on a route with a specified remaining
turn budget. It gives no unrestricted 23-turn exclusion. Most of the pieces
are ignored, and the hardest full states need not have these edges. The
displayed words certify the edge projection alone.

## Why the graph works

On edges each checkerboard is four disjoint 3-cycles. Its group `H_A` or
`H_B` has 81 elements. A run acts as any element of its group. Construct
the bipartite graph with vertices `g H_A` and `g H_B`, for even edge
permutations `g`. Each `g` is an edge connecting its two cosets. Start BFS
at both cosets of each goal. For a non-goal `g`, its minimum runs is one
plus the smaller distance of its two endpoint vertices. A graph path
supplies the successive group actions, and any alternating run word
supplies such a graph path.

There are 2,956,800 vertices per side. The implementation ranks cosets by
the first three oriented triples of the four board blocks. The last
orientation is forced by even parity. It visits all 5,913,600 vertices, then
counts each of the 239,500,800 permutations once using its `H_A` coset.
The graph is a projection of physical moves, so a full-state word inherits
its run lower bound.

## Independent checks

The shallow auditor directly enumerates through three runs using a separate
full-permutation rank and bitset. A 3+2 meet-in-the-middle audit independently
rejects every five-run route to all 864 hard edges, with 24 planted controls.
The six-run price uses the number of nonzero trits as the exact price of
each edge-group action. A separate five-turn-per-side search checks the
unrestricted ten-turn distance and the minimum run count among shortest
edge words. All 576 paired actions are checked to preserve or exchange
the boards, map moves to moves, and preserve goals. Both sets of words are
transported to all 864 targets and replayed in the 60-site model and the
independent 72-sticker geometry.

`hard.tsv` contains edge, turn count, goal frame and a goal-to-edge word
at at most six runs. `shortest.tsv` contains edge, shortest turn count,
minimum runs at that count, goal frame and a goal-to-edge word. Moves are
single hexadecimal indices. The words do not solve the other pieces.
The counting conversion to full states depends on the existing legal
product census. These are native computational checks.

## Reproduce

From the repository root, with Python assertions enabled and a C++17 compiler

```sh
d=lower/h200/center-fibers-audit/edge-run-graph
python3 -B "$d/run.py" /tmp/fto-edge-run-graph
cmp "$d/summary.json" /tmp/fto-edge-run-graph/summary.json
cmp "$d/hard.tsv" /tmp/fto-edge-run-graph/hard.tsv
cmp "$d/shortest.tsv" /tmp/fto-edge-run-graph/shortest.tsv
```

Each subprocess has a 40-second cap. The driver uses a temporary directory
for binaries and intermediate data. No GPU or network is needed.

## Joint edge and center projection

The four hard-edge representatives also have explicit six-run trit
sequences in `joint-input.json`. Each sequence can be expanded by freely
choosing a core action on each center side in its three runs. The resulting
reachable colors cover all 66 core orbits on each side. This is a
simultaneous statement for both sides, since the two core choices are
independent at fixed edge trits. Thus every balanced center pair is
reachable with six runs for each of the 864 edges, after transporting the
four certificates by symmetry.

The independence check uses physical face commutators. On the active
center side their conjugates generate the entire 11,520-element core group.
On edges and the passive center side the commutators are identity, since
the face actions commute on those projections. The same check is performed
for both boards. A fixed edge trit can therefore be combined with any
active core action without disturbing the other center side. The code
enumerates all 369,600 balanced colorings per side and checks saturation.

This is an unpriced result. The 12–15 turns in the displayed trit words
cover their edge projections only. Additional core actions can cost many
turns and change corners. There is no 23-turn upper bound for the joint
projection or the full state from this certificate.

Reproduce the check with

```sh
python3 -B "$d/joint_unpriced.py" > /tmp/fto-joint-unpriced.json
cmp "$d/joint-unpriced.json" /tmp/fto-joint-unpriced.json
```

## Priced corner coupling for the six-run route

For each of the 864 hard edge permutations, a solution with at most six runs
must use exactly six. Enumerate all compatible alternating edge-trit
sequences from the twelve goals. For each board and trit, count the 11,520
possible corner actions by their shortest board-word cost. The cost table
comes from BFS on the 933,120 corner/trit pairs. The full-site board
factorization is checked explicitly. Its corner and edge projections
identify the core and trit actions.

For each sequence, convolve the six cost histograms and sum entries through
the turn budget. Sum over all sequences and goals. This counts endpoint
representations, so it upper bounds distinct full states even when they
collide. Compare with the legal census of
1,573,679,923,200,000 states per fixed edge permutation.

At budget 23 the 144-edge orbit represented by `0001080904050b0a02030706`
has at most 1,129,445,899,767,776 representations per edge. At least
444,234,023,432,224 states per edge, or 63,969,699,374,240,256 across that
orbit, lie outside the six-run, 23-turn route. At budget 21 all four
hard-edge orbits have a nonzero lower bound outside the route. See
`priced-corner-gate.json` for the exact counts.

These are full-state route-class obstructions. A word with seven or more
runs can still solve a state within the budget. The bound gives no
unrestricted 24-turn counterexample. It depends on the native legal
product census and the checked board action model.

```sh
python3 -B "$d/priced_corner_gate.py" > /tmp/fto-priced-corner-gate.json
cmp "$d/priced-corner-gate.json" /tmp/fto-priced-corner-gate.json
```

An independent C++ BFS on the full 60-site permutations of each board
reproduces every trit-by-cost histogram. It visits 933,120 full actions per
board. The driver compares those histograms with its corner/trit BFS.

## Seven-run extension

For the 144-edge orbit represented by `0001080904050b0a02030706`,
the 12 goal frames and 144 edges form five paired-symmetry orbits.
The seven-run gate enumerates compatible alternating trit paths using
a 3+1+3 meet-in-the-middle. Identity padding includes shorter routes.
For each path it convolves the independently audited board-cost histograms.
Weighting by the paired orbit sizes and dividing by 144 gives an upper
bound on endpoint representations per edge. Collisions can only lower
the number of distinct endpoints.

At budget 21 the upper bound is 261,744,524,535,112 per edge. At least
1,311,935,398,664,888 states per edge, or 188,918,697,407,743,872 across
this orbit, are outside the at-most-seven-run route. At budget 23 the
representation bound is 13,863,667,386,390,312 per edge and exceeds the
legal population, so it gives no exclusion. Neither result excludes
unrestricted solutions or establishes a 24-turn state.

```sh
python3 -B "$d/seven_price_gate.py" > /tmp/fto-seven-price.json
cmp "$d/seven-price-gate.json" /tmp/fto-seven-price.json
```

The native enumeration has a 50-second subprocess cap and uses temporary
files. No GPU is required.

## A cut for routes with eight or more runs

A run is a consecutive block of turns on one checkerboard. Consider a
shortest solution of at most 23 turns with at least eight runs. Its first
four and last four runs are disjoint, so one of those blocks costs at most
11 turns. Read the word from that endpoint, reversing and inverting turns
when necessary. Split its first four runs into two consecutive pairs.

If the first pair costs at most five, cut after it. Otherwise the first
pair costs at least six, and the second costs at most five. Cut after the
fourth run in this case. The first pair then costs 6–9 and the second
2–5, with combined cost at most 11. A shortest solution uses a shortest
board word for each run, since replacing a run by a shorter word preserves
the full physical action.

The two board groups have trivial intersection. The code checks this by
intersecting supersets obtained from their invariant site factors. Hence
for a fixed orientation, the product of two board actions has a unique
factorization into those board actions. The nonidentity two-run actions
of cost at most five number 63,040 per orientation. Their union has
126,064 actions. The 16 overlaps are exactly commuting single-turn pairs.

The four-run branch has 67,389,825,024 priced tuples per orientation,
versus 138,753,691,648 for all four-run tuples of cost at most 11.
These are representation counts, and four-run actions can collide.
The branch can be kept factorized as a 6–9-turn pair followed by a
2–5-turn pair. It need not be materialized as a flat table.

For a complete distance decision, also check the at-most-seven-run case.
For every candidate endpoint segment, the remaining word must be checked
against the full physical state within 23 minus the segment cost. Both
endpoint directions and all allowed goal frames matter. This reduction
does not supply that remainder check, establish a speedup, or prove a
24-turn state. In particular, a failed search with an incomplete remainder
bank is still unknown.

```sh
python3 -B "$d/side_change_seams.py" > /tmp/fto-side-change-seams.json
cmp "$d/side-change-seams.json" /tmp/fto-side-change-seams.json
```
