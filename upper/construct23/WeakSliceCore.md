# Selected slice 6, fixed entrance and trit

The kernel checks `WeakSliceCore.concrete` for 11,520 distinct legal
states in the literal selected side-0 palette 27272728282a282b2b2b2a2a.
Each has a solution within 16 turns. The cost is four entrance turns,
at most eleven B turns, and one exit turn. The B corner action varies;
the B trit is fixed. `complete_trit` proves that every B word with this
trit, at this entrance and exit, has an endpoint in the indexed family.
`segment_certified` links the construction to the general
`ChargedSegments.covered_with_exit` rule. The latter also allows arbitrary
ordered, independently priced segments on either side.

The physical control is the first exported state of the native slice-6
file. Its native solution is 1434b434b0d20. The Lean control checks all
60 sites. The independent native audit checks the A factors (694,43)
and (4,4), the B trit (4), the exact equality of the 11,520 generated
native states with the export, and replays every exported solution.
The native and Lean representations are checked separately. There is no
kernel theorem identifying their entire serialization or the native
numeric factor indices with Shell indices.

The native report records 36 overlaps with the retained forward catalogue
and none with its retained reverse or frozen banks. Thus 11,484 were
additional in that limited native comparison. The Lean proof certifies
the same scoped construction; it does not add 11,520 states to that native
union. Other inventories and global novelty remain unreconciled. This
is one fixed fiber of a selected slice. No full-slice or global 23-turn
bound follows. Access through an independently supplied physical match
can be charged by `after_access`.

## Reproduction

Build the project's `lean/` package first, then run from the repository root.

```sh
LEAN_BIN=/path/to/lean-4.37.1/bin/lean python3 upper/construct23/check_weak_slice_core.py
python3 lower/h200/weak_slice_core_audit.py
```

The script checks all local imports serially. Use `--list` to inspect
the build order. The checked Lean theorems use only propext,
Classical.choice and Quot.sound.
