# Body 6576 — indexed certificate and remaining obligations

This is a frozen, single-body experiment. It does not establish a global
23-turn bound. A body fixes the edges and both centre palettes in the
independent-region coordinate system. Its 11,520 legal corner assignments
are indexed in the same order as `Fto.Fibre.corner`.

The reconciled snapshot contains 8,691 distinct targets with solving
scrambles of at most 23 turns. The other 2,829 have no witness in this
snapshot. Their distance is unknown. The compressed remaining TSV contains
rank, SHA-256 of the raw state, and raw state in site order. The bit mask
uses bit `i % 8` of byte `i // 8` for rank `i`.

`Body6576RankLink.lean` checks the correspondence between each packed
witness and its exact legal corner rank. Its `covered` theorem supplies
the bounded solution for ranks in the packed lists. Its `family` theorem
reduces every legal state with the same base to the remaining rank
obligations, using `Fto.FamilyCertificate.family`. It takes a proof of
those obligations as an argument. This is a conditional reduction.
Distinctness, the 8,691 count, and the exported complement are checked
by the Python generators and audits. They are not a separate Lean
cardinality theorem.

## Reproduce

From the repository root, the following checks regenerate and compare
the frozen artifacts. The refresh and projected commands recheck their
input digests and replay witnesses.

```sh
D=lower/h200/results/global-checker-target-ownership-v1
python3 -B lower/h200/global_checker_body_union_refresh.py "$D/body6576-refresh" --verify-lean lean/Fto/Lower/Body6576Refresh.lean
python3 -B lower/h200/global_checker_body_projected_delta.py "$D/body6576-projected" --verify-lean lean/Fto/Lower/Body6576Projected.lean
python3 -B lower/h200/global_checker_body_remaining.py "$D/body6576-remaining" --check
python3 -B lower/h200/global_checker_body_rank_link.py lean/Fto/Lower/Body6576RankLink.lean --check
```

Build the imported modules first using the project's Lean toolchain, then
check the rank linkage:

```sh
cd lean
lake build Fto.Lower.Body6576Union Fto.Lower.Body6576Bridge \
  Fto.Lower.Body6576Refresh Fto.Lower.Body6576Projected Fto.FamilyCertificate
lake env lean Fto/Lower/Body6576RankLink.lean
```

The checked theorem reports only `propext`, `Classical.choice`, and
`Quot.sound`. The recorded check output is in
`body6576-remaining/lean-rank-check.log`. The generated source SHA-256
is `fd8a762e6be60ce4da5b342a619048db2ff014bcae9c75d9110036da0aa0f502`.
The underlying source modules also check the packed solving scrambles.
