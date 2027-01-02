# Capacity of the fixed full-B access rule

The frozen `FullBPhysical` family has 933,120 endpoints with a uniform
16-turn certificate. Consider all states obtained by an arbitrary access
word of at most seven turns, followed by recognition of an endpoint under
any of the 576 paired symmetries.

For each access word, symmetry and endpoint, there is at most one starting
state. Move actions and paired symmetries are invertible. To count words,
combine adjacent turns of the same face and sort adjacent commuting turns
by face. A shortest lexicographically minimal representative satisfies the
local adjacency rule. Its length is no greater than the original word.

The number of locally normalized words of length at most seven is
81,387,297. Thus the number of states in this access class is at most

```text
81,387,297 × 576 × 933,120 = 43,743,809,996,144,640
```

One named slice contains 1,019,744,590,233,600,000 states under the
project's legal-product count. Even if the entire upper bound landed in
one slice, it would cover at most 4.289683% of that slice. At least 24
families of this same maximum size would be necessary to cover one slice
under this counting argument. Overlaps can only increase the requirement.

This veto applies to a single fixed orbit with a uniform 16-turn charge
and at most seven access turns. It does not exclude variable-cost
endpoints, additional anchors, other certificate unions or general
23-turn solutions. Eight and nine access turns in the output are
capacity comparisons and do not give a 23-turn guarantee at that charge.

Reproduce from `lower/h200` with

```sh
python3 -B center-fibers-audit/full_b_access_capacity.py
```

The script checks the move normalization on 1,000 seeded words, verifies
the 576 native paired actions are bijective and records the recurrence
for the local adjacency grammar in code. The 576 factor also matches
`Fto.Symmetry.Index = Fin 12 × Fin 48`. The cardinality of the slice
uses the native legal-product premise. No global novelty is claimed.
