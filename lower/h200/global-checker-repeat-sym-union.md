# Repeated-edge full symmetry union

The 48 frozen repeated-edge inputs contain 502,263 witness occurrences
and 502,236 distinct raw positions. All 502,236 remain distinct under
the 576 paired symmetries. This is a union of individual witnessed
positions, with no complete body established by this inventory.

For each distinct edge row, the program finds the unique paired
symmetry taking it to the least edge row. Uniqueness is checked for
all 48 input edges. Applying that transporter to the entire position
gives a canonical full-state key. Equality of keys is equivalent to
membership in the same paired-symmetry orbit on these free edges.
Nonfree edges are rejected, since they require minimization over all
edge transporters.

The program checks all frozen input hashes and replays every supplied
scramble in the native model. It compares one position per pair
against brute minimization over all 576 actions, checks a transformed
position and its transported scramble, and tests rejection of a
nonfree solved edge. The producer separately checked the geometric
model. This is computational evidence, without a Lean proof of the
whole inventory.

The count is confined to these 48 inputs. It does not measure
novelty against every partial historical inventory. The coordinator's
separate comparison against 3,213 complete bodies found no body
matches for these positions. A missing witness gives no distance
lower bound.

Reproduce from the repository root with a new output file.

    python3 -B lower/h200/global_checker_repeat_union.py \
      lower/h200/results/family-wave/repeated-edge-v1 \
      --output /private/tmp/repeat-sym-union-new.json

## Abstract ownership proof

`lean/Fto/Lower/TargetFibre.lean` proves existence and uniqueness of
body-first normalized representatives for an abstract paired action.
It also proves that two targets agree in the full orbit precisely when
their transported corners agree in the normalized body's stabilizer
orbit. The transporter choice does not affect that orbit. The theorem
assumes the action and inverse laws and injective natural-number codes.
The concrete native action and code implementation are checked
computationally here, not instantiated in this Lean file.

The uniqueness and transport lemmas have no axioms. The existence
theorem uses propext, Classical.choice and Quot.sound.
