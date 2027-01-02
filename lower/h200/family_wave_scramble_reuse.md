# Reusing verified scrambles

These bounded CPU pilots generate positive witnesses. They do not establish
that every state is covered, and they do not authorize a GPU rental.

## Cyclic shifts and inversion

A legal scramble from a solved frame can be rotated or inverted and applied
to that frame. The resulting state is generally different. The inverse of
the generated scramble solves that state in the same number of turns.

The first 256 sorted sources from the frozen body-6576 closure yielded 11,526
distinct canonical states in 7.94 seconds. Of these, 11,270 were beyond the
original 256. The states occupied 11,081 bodies, including 10,923 singleton
bodies. No new state matched the frozen independent-region bodies or Global
universe. This does not demonstrate a completed body.

```sh
python3 -B family_wave_scramble_orbit.py SNAPSHOT CLOSURE REGION NEW_OUTPUT --sources 256
python3 -B family_wave_scramble_orbit_verify.py NEW_OUTPUT
```

The exported columns are canonical key, raw state, solving scramble, source
state, source solving scramble, mode, and cyclic offset. The verifier checks
the transformation, both puzzle models and canonical uniqueness.

## One- and two-turn extensions

For source state `x` with solving scramble `s`, and extension `e`,
`play(x,e)` has solving scramble `undo(e) ++ s` within the budget whenever
the combined length is at most 23. The extension acts on the full state.

The 2,261 frozen source positions yielded 13,520 new canonical positions in
16 bodies at depth one and 46,176 further positions in 208 bodies at depth
two. Both depths start from the original sources. The two-turn enumeration
does not recursively expand the one-turn results. The largest depth-one
body had 845 positions and the largest depth-two body had 222. No match was
found against the frozen indexed positions, complete bodies, Global universe,
or independent-region bodies. The 35.57-second run includes canonicalization,
dual replay and frozen overlap checks. It excludes the cost of obtaining the
source witnesses. Independent replay verified all 59,696 exported rows in
6.05 seconds.

```sh
python3 -B family_wave_scramble_extend.py SNAPSHOT CLOSURE NEW_OUTPUT --region REGION
python3 -B family_wave_scramble_extend_verify.py SNAPSHOT CLOSURE NEW_OUTPUT
```

The exported columns are canonical key, raw state, solving scramble, source
state, source solving scramble, and extension. The frozen inputs are
`results/family-wave/body-pilot-audit-v1` and
`results/family-wave/body-splice-width6-closure-v1`. REGION is the
independent-region directory containing its manifest and bodies file.
The recorded extension run checked region membership separately in
`region-audit.json`. Source and export digests are in the reports.

The generated states are sparse across bodies. These timings cannot be
extrapolated to global coverage without accounting for source acquisition,
overlap, and the distribution of remaining gaps.

## Five-turn capacity census

The native census extends each original source by all sequences of length
one through five that fit the 23-turn budget. With symmetry enabled, it
canonicalizes full coloured states using the 576 paired actions. Body
capacities account for nontrivial stabilizers by enumerating the 11,520 corner
configurations. The Python wrapper independently checks 128 witnesses and
their native canonical keys per depth.

On the frozen 2,261-source bank, the census reached 1,303,967 canonical states
in 484,386 bodies. No body was complete. The largest body remained the
original 2,261-position body. Against the frozen independent region, only
that original body was touched. The native census took 4.79 seconds, 7.25
seconds including compilation and sample replay. This is a generated-state
census, with no global overlap check and only sampled independent replay.
It excludes source acquisition.

```sh
python3 -B family_wave_slack_bodies.py SNAPSHOT CLOSURE NEW_OUTPUT \
  --symmetry --region REGION
```

## Targeted body 6576 bridges

The body join builds a shared index of all two-turn extensions of verified
prefix cuts. It probes the index with two or three inverse turns from each
suffix cut. Matching body coordinates permit a full-corner reconstruction.
Only paths within 23 turns are accepted. The verifier independently replays
the resulting scrambles in both models and checks each cut and bridge.

The frozen four-turn run examined 65,388,512 affordable pairs and added
35 corners after excluding the prior four bridge results and the frozen
snapshot. It took 13.20 seconds end to end. A bounded five-turn run added
43 further corners in 80.10 seconds, stopping at the 100 million pair cap.
It is incomplete. The earlier direct worker found 1,956 new witnesses in
584.791 logged worker seconds, about 3.34 per second. These timings use
different methods and exclude source acquisition. They do not establish
GPU throughput or global novelty.

```sh
S=results/family-wave/body-pilot-audit-v1
C=results/family-wave/body-splice-width6-closure-v1
G=results/global-checker-target-ownership-v1
J4=results/family-wave/body-join4-v1
J5=results/family-wave/body-join5-v1
python3 -B family_wave_body_join_verify.py "$S" "$C" "$J4" \
  --exclude "$G/body6576-bridge/witnesses.tsv.gz" \
  --exclude "$G/body6576-snapshot/witnesses.tsv.gz"
python3 -B family_wave_body_join_verify.py "$S" "$C" "$J5" \
  --exclude "$G/body6576-bridge/witnesses.tsv.gz" \
  --exclude "$J4/witnesses.tsv.gz" \
  --exclude "$G/body6576-snapshot/witnesses.tsv.gz"
```

For a fresh run use `family_wave_body_join.py S C NEW_OUTPUT` with the same
exclusions. Add `--bridge 5 --pair-cap 100000000` for the bounded five-turn
run and exclude the four-turn output as well. Results are raw aligned joins.

The direct-solver snapshot captured at 2027-01-01 05:55 UTC contains 8,591
dual-replayed witnesses. The four-turn output overlaps it in 27 of 35 rows;
the five-turn output overlaps it in 33 of 43. Their union adds 18 to that
snapshot, leaving 2,911 unknown corners. The snapshot reads complete lines
from independently changing files and is not atomic. The net yield was
0.19 positions per second across the two join runs, excluding source creation.
This comparison is against a moving direct solver, so its current overlap may
be larger. The earlier direct-worker rate was 3.34 fresh witnesses per logged
worker second under a different workload. Further bridge scaling was stopped.

```sh
python3 -B family_wave_body_join_overlap_verify.py \
  results/family-wave/body-join-overlap-v1 \
  results/family-wave/body-join4-v1 results/family-wave/body-join5-v1
```
