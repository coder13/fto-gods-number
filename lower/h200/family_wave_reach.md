# Reusing short FTO solutions across families

A body fixes the edges and both centre colours at every site, leaving
11,520 corner assignments. We work with one canonical body per orbit
under the 576 actions. A solution through 21 for every assignment at a
body makes it an *anchor*. Every body two turns away then has a solution
through 23 for every legal assignment. We may use a different solution
after each prefix, because the prefix determines the arriving corners.

## Checked coverage

The canonical image of orbit feed entry 1436 is such an anchor. Its
closed neighbourhood contains 1, 3 and 23 canonical bodies at radii
0, 1 and 2. Together these 23 bodies represent 10,368,000 positions
modulo site rotations. The first three bodies already occur in the
1,724-family [ring](results/global-ring-completed.tsv). The 20 at
distance two are disjoint from both that ring and the eight
[splice results](results/global-splice-proofs.jsonl). The union is
1,752 complete families. The [global audit](results/global-refresh-report.json)
already includes these 20. Some individual positions were covered earlier.

The compact [graph](results/family-wave/reach-graph.tsv) marks the
20 targets with 1. The [1,143 solutions](results/family-wave/reach-seeds.tsv)
record the body, zero-based lexicographic corner index and native solution
digits. They suffice to reconstruct all 230,400 target solutions and the
anchor. The [summary](results/family-wave/reach-summary.json) pins the
anchor ledger and generated Lean source. The
[proof records](results/family-wave/reach-proofs.jsonl) pin each target
ledger and the separate kernel proof generated for it.

The generated Lean theorem `anchor` replays all 11,520 assignments at
the anchor with a budget of 21. The theorem `radiusTwo` prepends up to
two turns to an assignment at any symmetric copy. The theorem `listed`
checks a specific route for every one of the 23 listed bodies. The route
check uses all 36 body sites and proves that the arriving body is
independent of the starting corners. This proof does not require the
native discovery algorithm to be complete. Body enumeration and
population counts are separate computational checks.

## Discovering anchors

[The native program](family_wave_reach.cpp) reads 16,680,960 supplied
solutions from 1,448 ledgers. It checks every endpoint. Stripping the
first turn gives a solution one turn shorter at a neighbouring body.
We keep stripping while the path stays in our graph and also try the
alternate first turn of commuting pairs. We close each body's costs
under its stabilizer, the actions fixing that body.

We then propagate through 158,060 directed arcs on 43,378 bodies.
Each arc specifies a turn and the symmetry taking the next body into
canonical form. It therefore induces a permutation of the 11,520 corners.
An incoming arc pulls back a solution at cost one more. We only need
to propagate the first successful cost for each row. If an even shorter
route supersedes a scheduled seed, its later event is discarded.

The sparse implementation buckets the newly solved rows by cost.
The [packed control](family_wave_masks.hpp) groups 32 poses for each of
360 corner layouts and verifies every bit permutation used on the graph.
A scalar control checks all target rows still missing at each budget.
All three agree on membership through 23 for 499,714,560 entries.
Sparse and packed also agree on every stored cost. A cost of 24 here is a
sentinel for missing evidence. No minimum solution length follows from it.

On one Mac CPU worker, graph setup took 1.15 s, initial replay 6.16 s,
sparse setup 0.247 s and sparse propagation 0.542 s. Packed setup and
propagation retaining the costs took 1.51 s. Scalar propagation took
23.52 s on a separate control run. The roughly 30-fold gain applies
to propagation. Extracting the 20 ledgers took another 2.48 s. The
restricted graph recovered 1,683 complete bodies, including the 20
additions. Different search methods cover different bodies.

[Extraction](family_wave_extract.hpp) follows strictly decreasing costs
to the first needed suffix, then rescans the original ledgers to supply
those suffixes. Reconstruction undoes the symmetries along each path
and replays the result. The small graph suffices for future verification.

## Propagating exceptions

The [priority list](results/family-wave/reach-priority.tsv) ranks 82
other bodies with complete solutions through 22. For each source, let H
be the corner assignments still lacking a solution through 21 in this
run. The list stores the least index in each orbit of H under the source
stabilizer. A route f applies two turns and a symmetry to map source
corners to destination corners. Its possible exceptions are exactly f(H)
for this test. For multiple routes take the intersection of the exception
sets. A missing solution in this test can still exist via another route.

[The implementation](family_wave_exceptions.cpp) compares routes from
the same source by their action on the 24 corner sites and eight colours.
Precomposition by a source stabilizer preserves H. Taking the least such
action therefore allows safe reuse. For a single remaining route the
answer is simply a reference to H with its transport. For multiple routes
we map the smallest list forward and check the survivors against the
inverse maps of the other routes. A separate control expands every
covered corner forward. After the timed section we materialize every
symbolic result and check exact equality against the control.

On the [82-source workload](results/family-wave/reach-exceptions.tsv),
21,360 routes reduced to 1,852. Of the 1,824 destination families
outside the frozen 1,752, only 28 needed intersections. The other 1,796
could keep a single reference. All 3,004,902 residual indices matched
among 21,012,480 possible indices. None of the 1,824 families was fully
covered by these routes alone.

| Work on one Mac CPU worker | Time |
| --- | ---: |
| Construct the two-turn routes, common to all methods | 7.71 ms |
| Expand all routes forward | 272.35 ms |
| Carry explicit exceptions on every route | 24.71 ms |
| Compute distinct actions | 2.69 ms |
| Expand the distinct routes forward | 50.24 ms |
| Keep single images symbolic and intersect the rest | 0.21 ms |

Thus 10.61 ms for a symbolic plan versus 280.06 ms for a full forward
scan including route construction, after loading the source data and
model. Timings exclude finding the source solutions, compilation, checks
against controls and writing or expanding the output plan. This is a
small radius-two experiment. A single surviving image passes its holes
on unchanged. Finding *different* short routes that remove those holes
remains the main obstacle.

The first five anchors have 54 missing corner representatives. Supplying
a 21-turn solution for each would cover 106 additional distinct bodies.
An alternative is to cover 5,870 residual assignments directly at 23.
Neither outcome is assumed. The [Lean lemmas](../../lean/Fto/Lower/FamilyReach.lean)
prove the frontier rule, soundness given valid arcs and seeds, the
stabilizer reuse rule, and the intersection argument given checked
prefixes and covered source corners. They do not certify the native
priority list or every exception in the timing experiment.

## Limits of a single fixed radius

Even with no overlap, one anchor covers at most the number of normal
paths through its radius. Every symmetric starting body can be mapped
back to the anchor by transporting its turns. Divide the
[body census](BODY_CENSUS.md) by this generous volume and round up.

| Radius | Required anchor budget | Most bodies per anchor | Fewest anchors for the entire census |
| ---: | ---: | ---: | ---: |
| 2 | 21 | 225 | 252,444,490,994,773 |
| 6 | 17 | 6,295,329 | 9,022,564,266 |
| 7 | 16 | 81,387,297 | 697,897,738 |
| 9 | 14 | 13,602,945,825 | 4,175,567 |

These are optimistic constraints on an approach using only complete
anchors at a fixed budget, before any additional reductions. They do
not show that enough such anchors exist. Radius two alone cannot reach
the billion-family target. No full-search GPU estimate follows.

## Reproduction

Use Python 3.10+, C++17 and the pinned Lean toolchain. From the repository
root, build the dependencies and check the generic lemmas.

```sh
cd lean
lake build Fto.Lower.GlobalFamily Fto.Symmetry Fto.Lower.Orbit
lake env lean Fto/Lower/FamilyReach.lean
cd ../lower/h200
python3 -B family_wave_reach.py --emit ../../data/FamilyWaveAnchor.lean
```

The default command checks the compact evidence and generated Lean proof.
It also rejects a bad final move, an overlong solution, duplicate or
truncated seeds, an empty seed file and a repeated graph entry. Use
`--all --jobs 2` to additionally check each derived ledger in both sticker
models and Lean. The optional output paths must be new files.

To repeat discovery, supply an existing orbit feed or create it once
with the first command. The discovery modes also reproduce the priority
and exception tables. The optional plan lists each destination body,
its residual count and one or more space-separated tuples. Each tuple
gives the zero-based priority row, two native turns and the index in
`group_actions()`, all in decimal. It maps from source to destination.

```sh
python3 -B orbit_feed.py ../../data/new-orbit-feed
python3 -B family_wave_reach.py --discover ../../data/new-orbit-feed --mode race --all --jobs 2
python3 -B family_wave_reach.py --discover ../../data/new-orbit-feed --mode compare --plan ../../data/routes.tsv
python3 -B -c 'from run import ways
for r in (2,6,7,9):
    volume = sum(ways(-1,i) for i in range(r+1))
    print(r,volume,(56800010473823856+volume-1)//volume)'
```

The `race` mode compares sparse and packed costs. The `compare` mode checks
packed membership against the scalar control. Without discovery, `--plan`
uses the checked-in priority list as input to the independent route tests.
