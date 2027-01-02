# Capacity of slack propagation

For a verified solution of length \(d\), a target reached from its state
by \(r\leq 23-d\) turns has a solution of length at most 23: undo
those turns and then execute the verified solution. Move-conjugating
symmetries transport the witnesses to canonical representatives.

Let \(B_r\) be the set of distinct permutations of the 60 labelled
sites realizable in at most \(r\) turns. The class count reached from
one seed is at most \(|B_r|\), since applying a fixed permutation to
one representative produces at most one class. Taking another
representative of the same seed cannot increase this set when the
symmetries conjugate the move set to itself. Hence the union over seeds
is bounded by the sum of their individual ball sizes, regardless of
overlap.

The script enumerates labelled permutations for radii 0, 1 and 2 and
obtains 1, 17 and 225. In the frozen 64-seed experiment there is one
length-21, twenty length-22 and forty-three length-23 witnesses.
The bound is therefore 225 + 20×17 + 43 = 608. The independently
replayed neighbor union contains exactly 608 classes. Thus this
particular experiment attains the capacity bound, and its individual
seed balls have no mutual overlap in the full symmetry quotient.
This conclusion concerns only these seeds and their allowed balls.

For scale, if every seed has at most two spare turns, covering the
654,336,112,126,691,174,304 full symmetry classes by this mechanism
alone requires at least 2,908,160,498,340,849,664 seeds. This is an
optimistic counting bound, not a runtime estimate. Seeds with shorter
verified solutions can have more slack, so this bound does not apply
to unrestricted seed lengths or other coverage mechanisms.

Reproduce from the repository root:

```sh
python3 -B lower/h200/global_checker_slack_capacity.py \
  lower/h200/results/global-checker-target-ownership-v1
```

The permutation enumeration and comparison are computational checks.
The generic witness extension is proved in `lean/Fto/Lower/TargetSlack.lean`.
No new global coverage is claimed.
