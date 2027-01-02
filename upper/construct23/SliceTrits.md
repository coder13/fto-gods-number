# Exact selected-slice intersection

For the frozen frame 1, head [8,10,5,8], and exit [9], consider
all physical endpoints obtained with an arbitrary intervening B word.
The literal slice-6 condition is equivalent to that word having B
trit 6. Lean checks the 81 canonical trits and proves that the selected
twelve reads depend only on the trit, including when colours repeat.

`SliceTrits.intersection` identifies this intersection exactly with the
11,520 distinct legal states of `WeakSliceCore.concrete`.
`slice_bound` prices each at 4 + 11 + 1 = 16 turns.
`access_23` permits up to seven further charged access turns and a
paired symmetry, provided the resulting full state matches this family.
It does not establish that every state of the named slice can reach it.

The general `read_on_rings` and `classify` rules apply to any frame,
head, exit and selected sites whose pullbacks through the exit lie on
B trit rings. `priced_projection` charges the head, at most 11 B turns,
and the exit for each actual full-state endpoint. Each new literal
projection requires its own 81-entry fit check.

The finite classification and physical implications are kernel checked.
This extends the characterization, adding no new states to the previously
certified 11,520. The earlier native overlap audit remains a comparison to
its specified frozen inventories only.

## Recheck

Build `lean/` first. From the repository root run

```sh
LEAN_BIN=/path/to/lean-4.37.1/bin/lean python3 upper/construct23/check_slice_trits.py
```

Use `--list` to inspect the serial dependency order. The proofs use
propext, Classical.choice and Quot.sound.
