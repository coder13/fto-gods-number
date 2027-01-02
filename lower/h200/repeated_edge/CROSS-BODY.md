# Cross-body midpoint splicing

For a target x with a known prefix U to meeting y, and a donor with
meeting z and suffix V, transport z into y's physical noncorner frame.
Undo U from the transported z. If the full noncorner body agrees with
x, U followed by the transported V solves that new state in at most
23 turns. All site and colour maps are applied together. The experiment
uses one minimizing body transporter per meeting and does not enumerate
all stabilizers. This is a positive-only search.

The frozen body6576 run used the 8,691-row projected target ledger and
all 16,669 supplied rows in neighbor-rank1, 2 and 3, at cuts 8, 11 and 14.
It took 35.56 s locally including preparation and dual replay. It
produced 97 distinct states beyond that old ledger. Independent
provenance reconstruction and dual replay passed for all 97. Of the 97,
only 2 were in the newer 74-state remaining list, whose digest is pinned
in the audit. The others had already been solved in that snapshot.
No global completion or GPU rate is claimed. The newest list may have
changed since the snapshot.

The evidence is `cross-body-v1.tsv.gz`, with source and donor indices,
cut positions and symmetry IDs. Its matching report and audit bind the
input files. The earlier single-body experiments found 3 withheld states
without symmetry and none in the sampled canonical-transporter variant.

```sh
P=lower/h200/repeated_edge
T=lower/h200/results/global-checker-target-ownership-v1/body6576-projected/union.tsv.gz
D=upper/construct23/body_pilot
python3 -B "$P/cross_body_splice.py" "$T" /private/tmp/cross-body-new.json "$D/neighbor-rank1" "$D/neighbor-rank2" "$D/neighbor-rank3" --donor-limit 12000
python3 -B "$P/cross_body_audit.py" "$T" "$P/cross-body-v1.json" /private/tmp/cross-body-audit-new.json "$D/neighbor-rank1" "$D/neighbor-rank2" "$D/neighbor-rank3"
```

An independently supplied remaining-list snapshot can be passed with
`--remaining`. Its raw-state intersection is not a global union.
Lean linkage for the new witnesses remains outstanding.

## Shared-prefix extension

The shared-prefix pilot allows any archived source scramble prefix to join any
archived donor suffix at the same canonical noncorner body. It retains a
physical transporter and reconstructs a complete scramble and solution for
each hit. The result is positive-only and is not a completeness certificate.

The frozen run in shared-prefix-v1.json used the 8,691-state body-6576
snapshot and three neighbor banks, with cuts at 8, 11 and 14. It found 99
distinct states outside that snapshot in 65.89 seconds including dual replay.
Only two match the later 74-hole snapshot, and both were already found by
the narrower cross-body experiment. The independent audit reconstructs all
99 from source rows and checks both puzzle models. No global credit is implied.

Run shared_prefix_splice.py with a fresh report path and the original target,
three donor directories and --remaining snapshot. Run shared_prefix_audit.py
with the same inputs and a fresh audit path to replay the exported certificates.

## Alignment and trace controls

Enumerating all body transporters instead of one left the same 99 raw
states. Allowing three extra turns before commuting reduction also left the
same set. Both runs used the same frozen input as the shared-prefix pilot.
This is not evidence of complete coverage.

The indexed bridge tested up to six turns from the 72 remaining raw states
against 663 indexed bodies. The frozen index contains 12,535 dual-replayed
positive witnesses. The six-turn run visited 9,267,121 prefix nodes and
found no body alignments. The positive controls caught an inverse-transporter
direction error in the initial implementation. The corrected version passed
130 transported controls and was rerun. This result only excludes routes
into the supplied indexed body set within the tested bridge depth.

The indexed bank and residual list are frozen alongside the reports.
To reproduce with a fresh output directory, run

```sh
P=lower/h200/repeated_edge
python3 -B "$P/indexed_trace_controls.py" "$P/indexed-trace-bank.tsv.gz" /private/tmp/fto-controls-new.json
python3 -B "$P/indexed_trace_bridge.py" "$P/indexed-trace-bank.tsv.gz" "$P/indexed-trace-remaining.tsv" /private/tmp/fto-bridge-new --depth 6
```

## Native trace-normal enumeration

The native body scanner orders commuting faces and omits adjacent same-face
turns after commuting. A depth-four oracle compared projected endpoints
against unrestricted enumeration, matching 151 of 151 sampled endpoints.
Three planted transported bridge cases passed full reconstruction and dual
replay. This is an implementation control, without a formal completeness
proof for the enumeration.

The frozen depth-eight scan visited 1,052,191,521 trace-normal prefixes in
62.9 seconds end-to-end on the local Mac. No indexed body matched. The
indexed bank covers 663 bodies, and the residual list contains 72 raw states.
This does not exclude solutions through other bodies. It adds no global
coverage. Run indexed_trace_bridge.py with --native and --node-limit
1200000000 to reproduce the scan.

## Shared meet-in-the-middle join

The native join shares one depth-four target prefix table across all 663
indexed bodies and enumerates depth-five paths from each indexed body.
It hashes projected bodies only for candidate lookup. Full projected equality,
source corner membership and dual replay are required before accepting a
solution. A shallow depth-two control compared every joined tuple with an
exact Python implementation.

The depth-nine pilot built 21,695,040 records and visited 322,844,535
reverse nodes. It took 112.0 seconds end to end on the Mac and found no
matching bodies or new solutions. This bound is restricted to the supplied
indexed bank. It provides no full-state distance lower bound or global
coverage. The hash join is a candidate generator, not a formal certificate.

```sh
P=lower/h200/repeated_edge
python3 -B "$P/native_join_controls.py" /private/tmp/fto-join-control-new.json
python3 -B "$P/indexed_join_bridge.py" "$P/indexed-trace-bank.tsv.gz" "$P/indexed-trace-remaining.tsv" /private/tmp/fto-join-new --forward 4 --reverse 5
```

## Full-site local relations

Exact enumeration found 944 five-turn substitutions and 11,408 additional
six-turn substitutions after trace normalization. Each replacement has the
same 60-site permutation and no greater length. The count automaton gives
93.1061% of the trace-normal candidate spellings at depth 23, and 96.3728%
at depth 14. These are spelling counts, not measured solver speedups or
distinct-state counts. The five-turn table and generic replacement theorem
are checked by Lean's kernel in LocalMoveRules5 and LocalMoveRelations.
The six-turn table has native and Python checks only.

```sh
P=lower/h200/repeated_edge
python3 -B "$P/local_relations_dfa.py" /private/tmp/fto-five-new.json
python3 -B "$P/short_relations_native.py" /private/tmp/fto-five-new.tsv /private/tmp/fto-six-new.json
```

The optional native scanner filter was measured on the actual indexed
depth-seven scan in alternating runs. It reduced nodes from 81,387,297 to
80,594,065. End-to-end times were 11.41 / 12.15 s without the filter and
11.67 / 11.63 s with it, including validation and compilation. All 299
sampled positive endpoints agreed. The measured timing benefit is
inconclusive, so the filter remains opt-in. No A40 saving is claimed.

## Colored projection census

A depth-six fixed-frame census found 6,258,361 full colored states,
6,252,577 edge-plus-centre states, 6,114,017 corner-plus-edge states,
6,028,719 centre states, 748,965 edge states, and all 11,520 corner
states. Each count is the union through depth six, not the exact sixth
shell. The native sort also records multiplicities among trace-normal
spellings. An edge key is a useful coarse filter but cannot certify the
other projections. The independent unrestricted depth-three BFS matched
all six projection histograms. No global speedup is inferred.

```sh
python3 -B lower/h200/repeated_edge/colored_ball.py /private/tmp/fto-colored-new.json --depth 6
```
