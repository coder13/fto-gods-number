# Local research V7: joining independently verified paths

A path can be split into a prefix from a solved frame and a suffix. If two
intermediate positions have identical edges and centres, either prefix can
be joined to either suffix. The suffix fixes the endpoint body. The corner
permutation determines the resulting corner assignment. The total path
length must be at most 23. The joined path is replayed in both models.

## Fixed-body controls

On body 6576, the join of all 11,355 frozen first-pass paths found no new
states. Allowing shorter paths improved nine existing solutions, to 21 or
22 moves. This does not establish any missing solution.

On the solved-body control, 10,433 corner assignments obtained by short
return loops grew by 193, then 4, through joins. A third join added none.
The 48 symmetries preserving that exact body gave another 274, reaching
10,904 of 11,520. A further join gave zero. The costed join shortened
3,469 paths, then 33 in a second pass. Concatenating the available
short loops added no states under the 23-move budget. These are
constructive bounds for one body, not a global diameter proof.

## Pooled, symmetry-aligned test

For different endpoint bodies, transport each intermediate position to a
canonical body frame, then join prefixes and suffixes in that frame.
Transport the resulting position and solution to the canonical final frame.
The implementation keeps one chosen alignment per occurrence and the
shortest stored representative of each relevant prefix or suffix action.
It is a positive search, and a miss proves nothing about distance.

The stride-24, offset-0 sample of the 477,326-class inverse inventory used
19,889 sources. Eight cross-pairs were available, seven met the move
budget and two distinct new classes survived canonical deduplication.
The run took 16.02 s on the local CPU, including 15.85 s of setup. The
offset-12 sample had no cross-pairs and took 13.76 s. The two new
witnesses were independently reconstructed and dual-replayed. Neither
overlapped the 502,263 original raw rows or the two supplied historical
scramble inventories under the 576 actions. Other historical overlap
and global coverage remain unmeasured. This yield does not justify
scaling the method or renting a GPU.

## Reproduction

Run from the repository root with fresh output paths. The frozen result
files and input order matter for provenance indices.

```sh
P=lower/h200/repeated_edge
D=lower/h200/results/family-wave
V=$D/body-meeting-v7
K=$D/corner-kernel-v5
: > /tmp/fto-empty-targets.tsv
python3 -B "$P/body_meeting_join.py" "$K/firstpass.tsv.gz" "$K/targets.tsv" /tmp/fto-fixed-join
python3 -B "$P/body_meeting_relax.py" "$K/firstpass.tsv.gz" "$K/targets.tsv" /tmp/fto-fixed-relax --include-single
python3 -B "$P/meeting_fixture.py" "$K/corners.tsv.gz" /tmp/fto-kernel-base.tsv.gz --base-state-first
python3 -B "$P/body_meeting_join.py" /tmp/fto-kernel-base.tsv.gz /tmp/fto-empty-targets.tsv /tmp/fto-join1
python3 -B "$P/meeting_fixture.py" "$K/corners.tsv.gz" /tmp/fto-kernel-1.tsv.gz --base-state-first --update "$V/round1.tsv.gz"
python3 -B "$P/body_meeting_join.py" /tmp/fto-kernel-1.tsv.gz /tmp/fto-empty-targets.tsv /tmp/fto-join2
python3 -B "$P/meeting_fixture.py" "$K/corners.tsv.gz" /tmp/fto-kernel-2.tsv.gz --base-state-first --update "$V/round1.tsv.gz" --update "$V/round2.tsv.gz"
python3 -B "$P/body_meeting_symmetry.py" /tmp/fto-kernel-2.tsv.gz /tmp/fto-sym
python3 -B "$P/meeting_fixture.py" "$K/corners.tsv.gz" /tmp/fto-kernel-sym.tsv.gz --base-state-first --update "$V/round1.tsv.gz" --update "$V/round2.tsv.gz" --update "$V/symmetry.tsv.gz"
python3 -B "$P/verify_body_meeting.py" /tmp/fto-kernel-base.tsv.gz "$V/round1.tsv.gz"
python3 -B "$P/verify_body_meeting.py" /tmp/fto-kernel-1.tsv.gz "$V/round2.tsv.gz"
python3 -B "$P/verify_body_meeting.py" /tmp/fto-kernel-sym.tsv.gz "$V/relax1.tsv.gz"
python3 -B "$P/meeting_fixture.py" "$K/corners.tsv.gz" /tmp/fto-kernel-relaxed.tsv.gz --base-state-first --sort --update "$V/round1.tsv.gz" --update "$V/round2.tsv.gz" --update "$V/symmetry.tsv.gz" --update "$V/relax1.tsv.gz"
python3 -B "$P/body_loop_relax.py" /tmp/fto-kernel-relaxed.tsv.gz /tmp/fto-loop-closure
python3 -B "$P/pooled_symmetry_join.py" "$D/inverse-inventory-v3/witnesses.tsv.gz" /tmp/fto-pooled --stride 24
python3 -B "$P/verify_pooled_symmetry.py" "$D/inverse-inventory-v3/witnesses.tsv.gz" "$V/pooled-24.tsv.gz"
python3 -B "$P/audit_pooled_novelty.py" "$V/pooled-24.tsv.gz" "$D/repeated-edge-v1" --prior "$D/scramble-orbit-v1/witnesses.tsv.gz" --prior "$D/scramble-extend-v1/witnesses.tsv.gz"
```

`BodyRewrite.splice_body` and `splice_certificate` give the generic
Lean rules for shared suffixes and move budgets. The per-row results
are independently replayed, with provenance retained for joins.
The results have no new certified global families.
