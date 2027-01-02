# Local research V6: replacing parts of known scrambles

This experiment uses the frozen body 6576 ledger. It seeks additional corner
assignments while leaving the actual edge and centre colours unchanged.
It does not establish a global covering bound or an exact distance.

## Results

The solved-body collision experiment found 460 distinct corner actions
from short paths with matching visible bodies. Composing the resulting
return scrambles within 23 moves produced 10,433 of the 11,520 corner
assignments at the solved body. Each exported solution was replayed in
both models. These distances are constructive upper bounds. The other
1,087 assignments were not excluded.

The universal physical six-turn rewrite test produced three additional
states relative to the 8,691-row source. All three were in the frozen
first-pass ledger. A broader test allowed a replacement to depend on the
actual centre colours. It examined 152,241 windows, found 1,898
substitutions and 77 distinct states beyond the source. All 77 were
already in the first-pass ledger. Searching the 11,355 first-pass paths
again produced no states beyond that ledger. Neither test solved any of
the 74 listed holes. The local full-source conditional run took about
3.35 seconds, including compilation, generation and replay. This is a
CPU measurement on one frozen body, with no GPU extrapolation.

## Reproduction

Run from the repository root. Use fresh output directories.

```sh
python3 -B lower/h200/repeated_edge/corner_kernel_report.py /tmp/kernel-v6 --depth 6
python3 -B lower/h200/repeated_edge/generate_body_relations.py /tmp/BodyRelations.lean
cmp lean/Fto/Lower/BodyRelations.lean /tmp/BodyRelations.lean
base=lower/h200/results/global-checker-target-ownership-v1/body6576-projected/union.tsv.gz
old=lower/h200/results/family-wave/corner-kernel-v5
python3 -B lower/h200/repeated_edge/physical_rewrite_pilot.py "$base" "$old/targets.tsv" /tmp/physical-v6
python3 -B lower/h200/repeated_edge/conditional_rewrite.py "$base" "$old/firstpass.tsv.gz" "$old/targets.tsv" /tmp/conditional-v6
python3 -B lower/h200/repeated_edge/verify_conditional_rewrite.py "$base" "$old/firstpass.tsv.gz" lower/h200/results/family-wave/conditional-rewrite-v6/overlap-witnesses.tsv.gz
python3 -B lower/h200/repeated_edge/conditional_rewrite.py "$old/firstpass.tsv.gz" "$old/firstpass.tsv.gz" "$old/targets.tsv" /tmp/conditional-second-v6
```

The overlap witness file retains the 77 solutions and their source row,
window offset, replacement length and packed replacement scramble. The
verifier reconstructs each replacement and replays it against both
models. Novelty is measured against the supplied first-pass ledger only.

The Lean theorem in `BodyRewrite.lean` establishes the visible-body
substitution and solution-budget rule. `BodyRelations.lean` checks the
312 enumerated physical relations by kernel computation. Neither theorem
asserts completeness of the global search. The conditional candidates
are dual-replayed; their individual certificates have not been compiled
as Lean theorems.

A further seven-turn test used a 3+4 join indexed by the edge
permutation. Against all 11,355 first-pass paths, it examined 187,522
windows and 546,251,586 join queries. Its 4,080 qualifying substitutions
produced no additional states. The run took about 18 seconds on the
local CPU. This enumerates replacements of one contiguous window only.

```sh
python3 -B lower/h200/repeated_edge/conditional_join.py "$old/firstpass.tsv.gz" "$old/firstpass.tsv.gz" "$old/targets.tsv" /tmp/conditional-seven-v6
```
