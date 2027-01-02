# A ceiling for eight checkerboard runs

Under the repository's 60-site generators, checkerboard split and regular state count, at least **8,546,843,735,618,231,863,681** positions have no solution of ≤21 turns with ≤8 alternating runs. That is at least **27.21%** of all positions. This does not rule out solutions using more runs. It is a restriction on a search strategy and makes no change to the bounds on God's number.

## Method

A run uses only faces in A = {0,1,2,5} or only faces in B = {3,4,6,7}, in native move order. Normalize each run to a shortest representative of its **labelled** permutation in its own subgroup. This is safe for regular, indistinguishable centres because the labelled action implies the same visible action in every context. Merging adjacent runs on the same side and deleting identities never increases cost. Inverting a solution reverses the order and preserves the run count.

For a position accessible in at most K runs, among all such representations pick one with

1. minimum total cost,
2. then minimum run count,
3. then lexicographically largest vector of run lengths,
4. then starting side A if available,
5. then lexicographically smallest vector of subgroup BFS indices.

Each normalized list of actions yields at most one rotation class. Equivalently count the 12 starting frames and use the physical census 12 times larger. The frame changes permute the two checkerboards as a pair, preserving the run count.

Two consecutive singleton runs on opposite faces commute. In a list of at least three runs, swapping them joins at least one neighbouring pair, impossible by priorities 1 and 2. With just those two singleton runs, keep only starting side A.

Now consider three successive runs X, s, Y where s is a singleton. Let a be either direction of the face opposite s. The identity

    X s Y = (X a) s (a⁻¹ Y)

holds on all 60 sites. Write dx = d(X a) − d(X) and dy = d(a⁻¹ Y) − d(Y) for distances within the outer checkerboard subgroup. Both shifts are in {−1,0,+1}. The chosen representation must avoid all three cases below for both a and its inverse.

* dx + dy < 0 contradicts minimum cost.
* dx + dy = 0 and dx > 0 either removes Y or increases the run-length vector.
* dx = dy = 0 and X a has smaller BFS index than X contradicts the last tie-break.

Thus even *overlapping* triples can be filtered at once. No independence or disjointness assumption is needed. The weaker test in the output named `first` rejects only dy < 0, which always triggers one of the first two cases, together with the adjacent singleton rule. The `slide` column uses all tests.

## Counting

Exact breadth-first searches on the 60-site permutations give 933,120 elements on each side. For each length, incoming opposite face and prospective outgoing face, the C++ program counts the joint distribution of the two left cost shifts and the two right shifts, tagging ties on the right by the sign of the change in BFS index. The transfer program uses these joint counts. It counts each nonsingleton run either alone or with the singleton immediately following it. A singleton at the start or after another singleton is a separate transition. A state following a singleton stores that face and the two right shift tags of its predecessor. After a permissible pair of consecutive singletons, the new predecessor has both shifts +1 since the faces are not opposite. No gradient is needed after a nonsingleton unless its paired singleton is also emitted.

| Budget | Max runs | Unfiltered capacity | First-face test | Full shift test |
|---|---:|---:|---:|---:|
| 21 | 6 | 6.265% | 5.173% | 5.132% |
| 21 | 7 | 32.294% | 23.357% | 23.195% |
| 21 | 8 | 118.253% | 73.201% | 72.788% |
| 23 | 5 | 21.596% | 20.255% | 20.096% |
| 23 | 6 | 240.694% | 206.058% | 204.184% |

All table entries are rounded. Above 100%, the count is inconclusive. At 21 moves a program aiming for 75% coverage must admit at least nine runs. The calculation does not prove that nine runs are sufficient. The key gain comes from eliminating all possible first faces, so a simple implementation in other projections can capture most of it.

## Verification

From this directory, `python3 -B count.py` recomputes the table from the included `gradients.txt` using the Python standard library. `python3 -B count.py --build` regenerates that file with a C++17 compiler and the local project. Set the FTO_DIR environment variable to the root containing lower/h200 and lean/Fto for a non-default location. It independently enumerates all unrestricted 16-ary words through four turns on labelled sites and compares all cumulative run caps. The unfiltered transfer also matches the original histogram convolution for every length and every run count through 23. This is a computational bound, without a formal Lean linkage.

The auxiliary `edge_budget.py` tests a separate idea using 3+3 trit products weighted by the core cost polynomial at each trit. With no singleton constraints the six-run capacities at 23 are 2.989 times the edge fibre for the farthest edge of the projection, 2.366 times for slice 6 sample 1, and 2.295 times for slice 23 sample 1. This edge-only test remains inconclusive for these three targets. It is not a census of all edge choices.
