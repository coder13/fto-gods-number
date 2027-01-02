# Fixed-trit physical certificate in the native move model

`PiNativeBridge.lean` is Pi's primitive-model serialization bridge,
copied with its original namespace and attribution retained here. It
checks the initial packed row, all 16 move rows, and all 12 frame rows
against the project's physical model. It also contains the generator
row checks supplied by Pi.

`NativeSliceLink.nativeCore_eq` identifies the native-model run of
each indexed fixed-trit core with its physical Lean endpoint.
`native_family` certifies 6,635,520 distinct legal states within
16 turns, including all 576 paired images of the 11,520-state fiber.
These are the same states as `SliceSignature.concrete`; this linkage
adds no coverage. The proof uses the kernel-checked physical core
and edge-signature separation, not an assumption that the native
corner index order equals Shell's order.

`sample_bound` additionally checks the first frozen native export
row and its explicit 13-turn solution. The data audit checks the
source row, primitive serialization, and native replay. The equality
of the entire exported native file with the physical family remains
the separate native audit in `lower/h200/weak_slice_core_audit.py`.
No kernel equality to that gzip file is asserted.

`native_endpoint` applies to any actual B-word endpoint at the
frozen entrance and exit that satisfies the literal slice. The
slice classification forces the selected trit. A general state in
the named slice still needs a physical access certificate. No full
slice or global upper bound of 23 follows.

## Recheck

Build `lean/` first. From the repository root run

```sh
LEAN_BIN=/path/to/lean-4.37.1/bin/lean python3 upper/construct23/check_native_slice_link.py
python3 -B upper/construct23/check_native_slice_data.py
```

Use `--list` to inspect the serial build order. All reported final
theorems use only propext, Classical.choice and Quot.sound.

## Indexed access

`NativeIndexedAccess.lean` adds a charged access rule to the same
physical family. `core_access_23` requires a legal starting state,
at most seven actual native-model moves, and equality of all sixty
sites after the paired action with an indexed fixed-trit core.
The sixteen-turn suffix is supplied by `core_bound`. The
symmetry transfer is legal-state aware. `point_access` handles the
already transported indexed family directly and charges the exact
length of the access word.

`sample_indexed` proves that the first frozen native export row
is an actual indexed core, using the complete-trit theorem. This
links a concrete export row without asserting kernel equality of
the entire compressed file. These access rules add no counted
states without separately verified access words and distinctness.

The serial checker defaults to `NativeIndexedAccess`; use
`--target NativeSliceLink` to stop at the earlier bridge. To
check only the new file against cached imports, run

```sh
LEAN_PATH="/private/tmp/fto-check23:$PWD/lean/.lake/build/lib/lean" \
  /path/to/lean-4.37.1/bin/lean -j1 \
  -o /private/tmp/fto-check23/NativeIndexedAccess.olean \
  upper/construct23/NativeIndexedAccess.lean
```

## Exact physical recognition

`NativeSliceBody.lean` proves that the 11,520 fixed-trit cores have
distinct corner projections and exhaust the legal corner catalogue.
For any legal state the corner stickers therefore select a unique
core. The remaining test compares the off-tip base to the control and
the twelve B-face center stickers to the selected core's tip action.
`legal_test` and `reduced_bound` link this test to the 16-turn
certificate. The corner inversion uses classical choice.

The fixed-trit family does not cover the entire named slice.
`outside` is a concrete legal state in the slice with a changed edge;
`outside_not_fit` rejects it and `outside_bound` separately proves
a 14-turn upper bound. This is a counterexample to coverage by this
family, with no claim of optimality.

The default serial checker now includes this file. The 6,635,520
paired images remain the same previously counted family. The new
theorem does not add globally distinct states or prove the full slice.

## Full B orbit at the same entrance and exit

`FullBPhysical.lean` allows all 81 trits. Its
`full_orbit` proves 933,120 distinct legal physical states within
16 turns, and `image_iff` identifies exactly the endpoints of all
B words between the frozen head and tail. The physical edge rings
separate the trits even where center colors repeat. The corner
action is separately recovered from its physical reads.

`point_slice` and `slice_image` show that exactly the 11,520
trit-6 endpoints are in the literal selected slice. The remaining
921,600 indexed endpoints lie outside that slice. This is a
fixed-frame count, with no multiplier for symmetries or claim of
novelty against other certificate inventories. `access` charges
a supplied native access word before using the 16-turn orbit
certificate. A general legal state still needs a matching entrance.

The serial checker defaults to `FullBPhysical`. Use
`--target NativeSliceBody` or `--target NativeIndexedAccess` for
the smaller checkpoints.
