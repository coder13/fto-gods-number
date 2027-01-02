# Frozen 92,139 checkpoint

The input replay-92139.tsv has SHA-256
`a8e064136470b4eaea809d27480e715bbf7bb48ebdd7311181d093c6edc414de`.
Against the 92,115 checkpoint it adds 24 distinct fixed-frame states,
leaving 21 holes. All 24 new words passed native and geometric replay,
and their individual proofs and full-site join alignments passed Lean.
The exact remaining lists agree with replay-92139.json.

The bridge criteria advance the earlier conditional range-bank criteria.
They still require checked 92020 RangeBatch lists of the stated shapes.
Task 4 is now complete in the replay inventory. Task4.lean packs all
11,520 lanes into a physical family proof using GlobalFamily. Its large
`valid` kernel computation remains pending. Its source was typechecked
with that one computation temporarily abstracted, so that check does
not establish the theorem. The checked delta proofs do not depend on
this unverified packed source. See task4-manifest.json for hashes and
the word-length histogram.

Reproduce the incremental comparison using
```sh
python3 upper/construct23/compare_shared92020.py replay-92139.tsv --prior upper/construct23/shared92115-delta --out /private/tmp/fto-92139-check --geometric-every 1 --lean --lean-namespace SharedFinalTrial
```
Run emit_shared92139_bridge.py to regenerate the bridges
and emit_shared92139_family.py to regenerate Task4.lean from the pinned
deltas. Full Task4.lean kernel evaluation is a separate resource decision.
No symmetry or whole-puzzle novelty is claimed.
