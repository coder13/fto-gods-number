import Fto.EntranceStep
import Fto.ReturnClosure
import Fto.ReturnTailList

namespace Fto.Physical.KeyBatch.ReturnUnion
open Algebra Sliced Coverage ReturnTwelve

theorem listedShifts : ∀ x ∈ reached, solves x :=
  fun _ h => fromBundles ReturnTwelve.connected everyBundle h

theorem completeCensus : ∃ xs : List Entry, xs.length = 1716798 ∧ xs.Nodup ∧
    ∀ x ∈ xs, Family.required .eleven x.1 = true ∧ balanced x.2 ∧ solves x :=
  ⟨reached,reachedSize,throughTwelve,fun x h =>
    ⟨reachedLabels h,colourBalance (x := x) (listedShifts x h),listedShifts x h⟩⟩

theorem remainingBound (ys : List Entry) (nd : ys.Nodup)
    (bad : ∀ y ∈ ys, shortKey y ∧ ¬solves y) : ys.length ≤ 2348802 :=
  remainderBound completeCensus ys nd bad

theorem complete32 (entrance : Family.OneEntrance) (rest : Remaining)
    (long : Family.Long .eleven) : upper 32 :=
  Family.one32 entrance (closeShort listedShifts rest) long

end Fto.Physical.KeyBatch.ReturnUnion
