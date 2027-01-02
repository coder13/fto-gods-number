# Full-state probe of selected guard slices

The control A has distance 23 conditional on the native depth-22 exclusion.
We enumerated its 96 distinct two-turn endpoints in the selected slices,
shuffled with seed 22312, and tested the first 24. The bounded solver used
four threads and 2 seconds per endpoint, with a 21-turn early-stop limit.
It returned no 21-turn witnesses in 48.547 seconds including 0.474 seconds
of setup and 16 successful one-turn controls. These timeouts leave all 24 distances unresolved. They give no
exclusion and are not a representative sample of the whole slices.

The helper relabels colors by a proper rotation to put the reference corner
in the fixed-corner frame. Its returned moves are checked on the original
stickers and independently through the native 60-site model. The helper is
positive-only. The accompanying bridge experiment also found no witnesses
among all 96 endpoints using one bounded splice of the recorded control path.

Files `target21_probe.rs` and `guard_fullstate_probe.py` implement the
experiment. Build the Rust helper with the same dependencies as
`upper/target_cpu.rs`, using `max_length = Some(21)`. For the local build
used here, the existing release dependency artifacts were linked with
`rustc --edition=2021 -C opt-level=2 -C panic=abort -C lto=fat` and the
`omelettehedron` and `rayon` release libraries. The Python command was

```sh
python3 -B center-fibers-audit/guard_fullstate_probe.py \
  --solver /path/to/target21 --tables ../../data/upper/local-tables \
  > center-fibers-audit/guard-fullstate-probe.json
```

The bridge command was

```sh
python3 -B center-fibers-audit/control_guard_bridge.py \
  center-fibers-audit/guard-cover-local12.json --depth 5 \
  > center-fibers-audit/control-guard-bridge.json
```

A solved endpoint would provide a single positive full-state witness.
A complete 21-turn source or a counterexample remains open.

## Exact projection screen

`guard_projection.cpp` computes distances to the nearest of the 12 goal
projections by multi-source BFS. Each projection tracks four labelled edges
and the three centres of one colour. The six patterns each reached 2,613,600
states. The maximum distance to a goal projection was 8 in every pattern.
The largest lower bound across the 96 control neighbors and all patterns
was 7. None was excluded at 21. Radius-two distances were independently
checked using native full-state moves. These small projections discard too
much information to resolve the full states.

Run from `lower/h200`

```sh
c++ -O3 -std=c++17 center-fibers-audit/guard_projection.cpp -o /tmp/fto-guard-projection
python3 -B center-fibers-audit/guard_projection.py --binary /tmp/fto-guard-projection \
  > center-fibers-audit/guard-projection.json
```

## Local Chalkboard review

Team `fto`, run `3aad25a90bd7`, pair Ada and Bo. The run stopped after two
rounds. A mixed projection certificate must use the same word and goal
frame for both projections. A capped search cannot certify universal
coverage. The exact quotient screen above implements the proposed
counterexample check at small scale and found no obstruction. No RunPod
jobs were submitted. The claim about a common goal frame is recorded in
the Chalkboard ledger as `5cc94ca345f5`.

## Longer local search

With the same seed and first two targets, 60 seconds per target produced
one independently replayed 21-turn solution in 3.830 seconds. The other
target timed out after 60.002 seconds. Total wall time was 64.377 seconds
including setup and controls. The result is in `guard-fullstate-60s.json`.
This establishes one full-state witness. Conditional on the recorded
distance-23 exclusion for control A, the successful neighbor has distance
exactly 21 because it is two turns from A. The timeout remains unknown.
The command above can reproduce the test with `--count 2 --ms 60000`.

## Symmetry transfer around the control

The paired actions fixing A number 48. Its 96 selected two-turn neighbors
split into two orbits of 48. One 21-turn witness transfers to all 48 members
of the first orbit. Each word was independently replayed in both models.
The witnesses are in `guard-neighbor-transport.json`. This is one independent
project orbit, and it does not cover a full selected slice.

Four representatives of the other orbit timed out at 30 seconds each.
A 120-second search of another representative produced no witness and
reported a proven lower bound of 19, weaker than the conditional bound
of 21 from A. A second 120-second search supplied that conditional bound
to the optimal-mode solver. It returned no witness and reported 18.
The known bound is valid only if the recorded depth-22 exclusion for A
is valid. Neither run excludes a 21-turn solution. See
`guard-other-orbit.json`, `guard-bound-other.json` and
`guard-guided-other.json`. The bound-aware helpers are
`target21_bounds.rs` and `target21_guided.rs`. The latter accepts a
per-request known lower bound and must only receive 21 for verified
two-turn neighbors of A. The Python driver sends 0 for the controls.

The length-five rewrite pilot found 944 equal-action relations among
trace-normal words. Its bounded search from the two recorded geodesics
found no additional path or neighbor. The result is in
`guard-geodesic-rewrites.json`. This does not exclude other rewrites.

Reproduce the transfer from `lower/h200`

```sh
python3 -B center-fibers-audit/guard_neighbor_transport.py \
  center-fibers-audit/guard-fullstate-60s.json
```
