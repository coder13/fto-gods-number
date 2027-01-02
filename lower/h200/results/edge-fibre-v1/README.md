# Edge-fibre and corner union, constructive ≤23

The middle scramble may fix the edges while moving corners. Two
selected banks are used.

* A contains 9,623,175 center color pairs, with witnesses fixing
  labelled corners and edges. These are the short center actions and
  their ≤2-turn conjugates from `nested-factors-v1`.
* B contains 11,146,983 center color pairs with witnesses fixing the
  edges. Equal-edge 5+6 and shorter joins are included, together with
  6+6 joins in edge buckets selected by a fixed hash stride of 16.
  Corners may move. The shortest recorded witness is kept per center
  key, with ties resolved by first encounter in sorted half-path order.

For each bank entry, prepend one of the 225 corner witnesses of cost
0, 9 or 18. For A, its corner effect is identity. For B, apply its
actual corner permutation to the corner witness. Union the resulting
states by center key and full corner colors, taking the minimum recorded
cost, and discard costs above 23. For each edge arrangement, append one
fixed shortest edge witness when the total budget permits. Distinct edge
arrangements separate the outer factors, and applying the same outer
scramble is injective. This counts the **union** of the two selected
products without double-counting. `global_checker_joint_fibre_union.cpp`
performs the inner union; `global_checker_joint_count.py` checks it
against physical-model controls and convolves with the edge histogram.

The union has **2,848,252,556,142,769** distinct fixed-frame states
within 23. At most 576 equivalent fixed-frame states per class gives
**at least 4,944,882,909,971** symmetry classes in the selected set.
This is a lower bound on the selected set's orbit count, not an exact
symmetry census or a global coverage proof. Other historical inventories
and additional witnesses for the same center key are not included in
this union. The earlier fixed-frame overlap with the symbolic region
in `fixed-frame-overlap.json` applies to the earlier product alone.

## Evidence

* `fibre56.json` is the full 5+6 pilot with independent Python replay
  of all 7,234,379 witnesses. `fibre-s16.json` adds sampled 6+6
  buckets, with native projection replay of every retained witness and
  2,722 Python physical replays. The native projection check includes
  all edge sites and both center palettes.
* `joint-union.json` records the full union, 128 shared-center,
  128 A-only and 128 B-only physical controls, and input hashes.
  The inner union has 8,263,848 shared center/corner states, including
  5,227,709 whose recorded cost improves through B.
* Generic factor separation is kernel-checked in
  `lean/Fto/Lower/InvariantFactor.lean`. Frozen histogram arithmetic
  is kernel-checked in `InvariantFactorCount.lean`. Native enumeration,
  concrete banks and their linkage to those histograms remain
  computational obligations.

The exact input archives are preserved read-only outside the Git
repository in
`data/fto-nested-banks-20270101/`.
The SHA256 of the uncompressed A table is
`121019dd86cd8f27b6bda8b6e077af825826c905ef1a630a7f0697c100a3c256`.
The uncompressed B table is
`9a61f6633b750ddb703ab130957b167f07829f8b4bf398c614cbade84972275f`.
The gzip SHA256 values are respectively
`e6b3ff793a585f5e14101f66a4e831f627a011bf48d41da1b40509fddb789899` and
`cb22eecc0f6d99031ff63806e922b2fece9b87bd45fed125cbac6304351a1703`.
A uses little-endian 8-byte packed center colors plus 1-byte cost.
B uses little-endian key, two packed 32-bit scramble halves and
two byte lengths, 18 bytes per row. The archive preserves the exact
chosen witnesses, including ties.

## Reproduction

From the repository root, use fresh output paths.

```sh
python3 -B lower/h200/global_checker_center_conjugates.py --output /tmp/a.json --dump /tmp/a.bin
python3 -B lower/h200/global_checker_edge_fibre.py --depth 6 --sample-66 16 --output /tmp/b.json --bank /tmp/b.bin
python3 -B lower/h200/global_checker_joint_count.py --centers /tmp/a.bin --fibre /tmp/b.bin --output /tmp/joint.json
(cd lean && lake env lean Fto/Lower/InvariantFactor.lean)
(cd lean && lake env lean Fto/Lower/InvariantFactorCount.lean)
```

For the exact archived input, decompress the two archives and pass
the resulting files to `global_checker_joint_count.py`. Native hash
iteration can reorder rows across toolchains. The frozen archive hashes
identify the precise input used for the reported union.
