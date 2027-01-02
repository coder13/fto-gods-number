# Center guard design

The original guard accepts a state if any of 24 specified transported
center triples is monochromatic. A move can reach the guard if the
corresponding triple can be transported to a monochromatic triple.
This is a center-colour test only.

The script enumerates all 13 orbits of triples within the two sets of
12 center sites under the 576 paired actions. It checks every union
of orbits that contains the original guard. For each union it computes
the minimum distance to the guard for every unordered balanced palette
partition on one side. A paired action swaps sides, so the same counts
apply to the other side. Each partition has 24 color assignments.

The original guard contains 35.9273% of balanced palette pairs.
All but 576 pairs can reach it within two turns. The smallest
symmetry-closed extension in this orbit-union class adds the eight
whole-face center triples. All pairs can then reach the guard within
two turns. The enlarged guard contains 45.4320% of pairs. The
smallest such extension for one-turn access uses 80 triples in total
and contains 79.8667% of pairs.

If symmetry closure is dropped, one additional triple on one side,
at sites 45, 50 and 58, suffices for two-turn access. The guard then
contains 37.1019% of pairs. This asymmetric predicate has a different
proof obligation. Its images under the full group cannot be credited
without justifying transfer.

These results say nothing about the number of moves needed to solve
a full state in any guard. In particular, increasing the guard makes
its own costed solution obligation larger. Compare that obligation
against handling the original guard's eight exceptional center-pair
orbits.

Run `python3 -B center-fibers-audit/guard_orbit_design.py` from
`lower/h200` to reproduce the inventory and optimization.

## Selective side cover

A second approach chooses entire side partitions instead of using the
monochromatic guard. A side partition divides its 12 sites into four
unlabelled triples. A full-state certificate for a selected partition
must cover all 24 color assignments, every other-side palette, and
every legal edge and corner arrangement.

The saved 12-orbit cover has 288 partitions on each side. The 576
selected partitions are closed under the paired symmetry group.
Literal routes take each of the 30,800 side partitions to a selected
partition in at most two turns. The route certificate has 576 routes
of length zero, 7,776 of length one and 22,448 of length two. These
routes certify access, not solutions of the full states.

If every full state in each selected partition could be solved in at
most 21 turns, prepending the recorded routes would prove the global
23-turn upper bound. That premise is unproved. The recorded
23-turn control has no conflict with the selected partitions at zero
or one turn, conditional on the native depth-22 exclusion.

The cover was found by local search. Other saved covers and the
11-orbit partial search record exploration. No minimum orbit count
is claimed. The bounded Z3 run returned unknown.

## A 20-turn obstruction

No individual side partition can have all its full states solved in
20 turns under the audited legal-product census. Each partition
contains

```text
24 * 369600 * 11520 * 239500800 = 24473870165606400000
```

legal full states. Count trace-normal words of length at most 20 from
each of the 12 solved frames, projected to the side partition. The
dynamic program tracks the previous face and the current partition.
All frames have the same unlabelled side partition. The largest
projected word count, over both sides and all partitions, is
18,400,003,675,273,819,692. This is only 75.1823% of the number of
states in one slice, even before removing word collisions. Therefore
the full-slice 20-turn premise is impossible for every side partition.

At depth 21 the word-volume test does not disprove the selected slices.
The smallest upper bound for the saved cover is about 9.385 times
the slice population. This supplies no 21-turn solution guarantee.

Run these commands from `lower/h200`.

```sh
python3 -B center-fibers-audit/guard_cover_routes.py center-fibers-audit/guard-cover-local12.json --verify center-fibers-audit/guard-cover-routes12.json.gz
python3 -B center-fibers-audit/guard_cover_control.py center-fibers-audit/guard-cover-local12.json
python3 -B center-fibers-audit/guard_word_volume.py center-fibers-audit/guard-cover-local12.json --depth 20
python3 -B center-fibers-audit/guard_word_volume.py center-fibers-audit/guard-cover-local12.json --depth 21
```

The volume test depends on the project's legal-product census and
the face-turn grammar. It counts words with multiplicity and thus
gives an upper bound on the number of reachable full states.
