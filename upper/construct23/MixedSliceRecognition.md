# Recognition of translated slice certificates

`MixedSliceRecognition.lean` imports `MixedSliceTranslations` and
links its 81 physical edge readings to the existing literal B-family
recognizer.

* `image_iff` is an exact characterization of the 933,120 fixed-frame
  states. Read the edges, identify the unique matching suffix, undo it,
  then test the original B-family.
* `projected_iff` replaces the latter full-state test by corner
  agreement and the off-tip and on-tip center equations. The existing
  `NativeSliceBody.corner_catalogue` gives a unique corner index for
  legal states. The center equations still have to be checked.
* `projected_access` transports the test through a paired symmetry and
  a physical access word, charging the access length and the selected
  suffix length against the seven turns remaining after the 16-turn
  certificate. It does not count all symmetry images as disjoint.

These are exact membership results for this particular family.
Failure of the test does not establish a lower bound. They add no
states to the earlier fixed-frame count. The 576-image expansion
recorded in `MixedSliceTranslations.md` remains a native audit.

## Kernel check

Build `MixedSliceTranslations` and its dependencies first. With those
oleans and the project's `lean/.lake/build/lib/lean` on `LEAN_PATH`, run

```sh
lean -j1 -o /tmp/MixedSliceRecognition.olean upper/construct23/MixedSliceRecognition.lean
```

The printed axioms are propext, Classical.choice and Quot.sound.
