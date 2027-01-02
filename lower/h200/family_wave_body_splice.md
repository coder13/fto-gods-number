# Whole-body scramble substitution

This positive-only experiment starts from a frozen list of verified scrambles
for one body. It replaces a contiguous segment with another short scramble
having the same edge and centre result at that intermediate state, while
changing the corners. The unchanged suffix transports the changed corners to
a new target in the same body. The total scramble remains at most 23 turns.

The native generator uses the normal move grammar, filters alternatives by
the exact edge action, and checks all 36 body sites at the intermediate state.
It retains one best scramble per new full state. Each round uses only the
newly found states as sources and excludes all previously known states.
This is a bounded search for positive witnesses and does not exclude any
unresolved target.

## Reproduce

From `lower/h200`, compile the native program with a C++17 compiler.

```sh
c++ -O3 -std=c++17 family_wave_body_splice.cpp -o /tmp/fto-body-splice
python3 -B family_wave_body_pilot_audit.py audit results/family-wave/body-pilot-audit-v1
python3 -B family_wave_body_splice_bench.py \
  results/family-wave/body-pilot-audit-v1 /tmp/fto-body-splice /tmp/fto-splice-bench \
  --sources 1000 --offset 256
python3 -B family_wave_body_splice_closure.py \
  results/family-wave/body-pilot-audit-v1 /tmp/fto-body-splice /tmp/fto-splice-closure \
  --width 6 --rounds 12
python3 -B family_wave_body_splice_verify.py \
  results/family-wave/body-pilot-audit-v1 /tmp/fto-splice-closure
```

Output directories must be new. The verifier replays the base and additions
in both puzzle models, checks each source/window transformation, and compares
additions with the frozen materialized inventories. Global universe membership
is a conservative overlap check, not evidence that a position was solved.
The live worker and other live inventories may have advanced.

## Results

The base snapshot contains 2,020 verified positions of 11,520 in body 6576.
It includes 64 reused witnesses and 1,956 newly found witnesses. The latter
used 584.791 logged worker seconds including failed attempts, excluding startup
and untimed work. The audit snapshot records exact hashes and scope.

On a disjoint 1,000-source slice, segment limits 3, 4 and 5 yielded 4, 23 and
64 distinct new targets. The width-5 iterative closure yielded 144 additions.
Width 6 yielded 241 additions over four rounds (213, 24, 4, 0), including all
144 width-5 additions. The width-6 run took 2.36 seconds end to end on the
local CPU, with a single low-priority native process and dual-model replay.
The final provenance audit found no overlap with the frozen comparison
inventories. Live overlap is being reconciled separately.

The source library cost is essential to any forecast. The 241 additions are
conditional on having the 2,020 source witnesses and do not close the body.
These timings do not establish an A40 rate or a global proof schedule.

The compressed additions contain full state, solving scramble, round,
source-state SHA256, window start, and window width. The base contains target
SHA256, full state and solving scramble.

## Alternate scrambles

A second bounded experiment preserves one alternative scramble per existing
position when a width-six substitution can produce one. Applying substitutions
to both scrambles yielded nine additional dual-model verified positions from
the 2,261-position width-six closure. Reprocessing the original scrambles
yielded zero. There were 541 alternate scrambles. The recorded run took
8.78 seconds including compilation and replay. This measures one body only;
the cost of obtaining the original witnesses remains excluded. No global
coverage or proof credit is inferred.

Reproduce with a fresh output directory.

```sh
python3 -B family_wave_body_multipath.py \
  results/family-wave/body-pilot-audit-v1 \
  results/family-wave/body-splice-width6-closure-v1 /tmp/fto-body-multipath
```

The alternate rows contain target, solving scramble, source state, source
solving scramble, window start and width. Added rows use the same fields.
Both transformations and both puzzle models are checked during the run.
