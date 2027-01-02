# The revised exception gate

The B03 decision rules out the original universal 21-turn premise, conditional
on native search correctness. The revised sufficient criterion asks for a
21-turn solution for every state in the selected fixed-side set `T` except
the paired B03 orbit `O`. Starts that lose every two-turn entrance to `T \ O`
must have a separate 23-turn solution. The B03 bypasses supply those solutions.
The universal two-turn entrance theorem and the legal state census are inputs.

## Checking joint deletions

Let `A` be the 225 distinct full-site actions of length at most two. For a
start `x`, let `D(x)` be its endpoints in `T` under `A`. Deleting a union of
orbits `E` loses `x` precisely when `D(x)` is contained in `E`. The entrance
theorem gives `D(x)` at least one element. Every potentially lost start is
therefore an inverse image under `A` of a deleted endpoint. Enumerating those
inverse images and checking all their endpoints is exhaustive for this test.

The side-preserving group has 288 elements. The code checks preservation of
the goals and move set, builds the selected palette set from the pinned
manifest, and enumerates starts up to this group. It weights each representative
by its actual orbit size. A start with an endpoint in `T` outside the proposed
deletions survives. For the others, the bit mask of endpoint orbit labels
determines exactly which deletion sets lose the start. This accounts for joint
losses without assuming independence. A checked side exchange gives the same
result for the other fixed-side choice.

The six B controls are distinct full-state orbits. Their intersections with
`T` each contain one state per literal palette in named slice 12. Only B03
needs deletion for the current proposal. For a stress test, the other five
can also be deleted hypothetically. Each singleton deletion loses 1,728 starts.
Every proper subset of the six loses 1,728 times its size. Deleting all six
loses 10,404 starts, including 36 whose entrances hit all six orbits. The 36
have an entrance to a known 21-turn endpoint. The same is true of 8,640 other
lost starts. The remaining 1,728 use the B03 bypasses.

The program replays the six source bypasses, the five 21-turn words, and 37
side-preserving representative certificates in both native and physical
models. The checked group action transports the certificates to the 10,404
starts. The other five controls are already 21-positive, so deleting them is
only a test of joint accounting. New unpriced exception orbits need their own
joint check and direct certificates.

## A capacity obstruction after the deletion

The frozen review tables bound the union of routes with at most seven runs
and routes with a head of at most 16 turns followed by one terminal run,
at total cost at most 21. For each literal slice, subtracting the first
route's upper bound from the second route's outside lower bound gives a
lower bound on states outside both. Removing B03 subtracts at most one in
slice 12 and zero in every other named slice.

The minimum remains 324,832,690,475,425,998 states per slice, attained at
slice 7. Slice 12 retains a lower bound of 340,776,004,037,685,164. Hence
those two route classes together cannot cover `T \ O`. Any 21-turn solution
of the remaining states needs at least eight runs and a head of at least
17 turns before the final run, which costs at most four. This is a bound on
these route classes. It gives no unrestricted distance exclusion.

## Reproduce

From the repository root, run the following commands.

```sh
d=lower/h200/center-fibers-audit/boundary-b
python3 -B "$d/joint_exceptions.py" > /tmp/fto-joint-exceptions.json
cmp "$d/joint-exceptions.json" /tmp/fto-joint-exceptions.json
python3 -B "$d/revised_gate_bound.py" > /tmp/fto-revised-gate-bound.json
cmp "$d/revised-gate-bound.json" /tmp/fto-revised-gate-bound.json
```

The bypass words came from the review's `B03-six.json` and `B03-extra.json`.
The route bounds came from `upper-here/selected.csv` and
`followup/terminal-residual-21.csv` in the same review. Their exact files
are frozen in `bound-inputs`, with hashes checked by the scripts. The bound
depends on the prior native censuses and their linkage to legal states.
Neither this accounting nor the bypasses prove 21-turn coverage of `T \ O`.

## Reusable gate

`exception_gate.py` accepts a plan of legal full-state cases and optional
21-turn witnesses. The plan may also provide direct bypass words. It reports
all lost starts, the exact joint arrival masks, and physically replayed
representative solutions. An `unresolved` entry means the plan still needs a
direct certificate. The tool does not prove coverage of the remaining set.

```sh
d=lower/h200/center-fibers-audit/boundary-b
python3 -B "$d/exception_gate.py" "$d/gate-plan.json" > /tmp/fto-gate-all.json
cmp "$d/gate-all.json" /tmp/fto-gate-all.json
python3 -B "$d/exception_gate.py" "$d/gate-plan.json" --only B03 > /tmp/fto-gate-b03.json
cmp "$d/gate-b03.json" /tmp/fto-gate-b03.json
```

For another proposal, copy the plan and supply paths relative to that plan.
Each case must be a legal native TSV. A `witness21` file contains the same
`witness` object as the archived live witnesses. Each bypass file contains
`start` and `word` records in the format of the two frozen bypass inputs.
The tool checks the witnesses and the move/goal action of the paired group.
The current implementation checks fixed side 0. A side-exchanging symmetry
transports this result to the corresponding fixed-side-1 criterion.
