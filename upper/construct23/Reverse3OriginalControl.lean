import ProjectionScreen

namespace Fto.Construct23.Reverse3OriginalControl
open Fto Fto.Construct23.EntranceObstruction

def state : State := readSite 0x2b2b2b2a2a2a29292928282827272726262625252524242423212022181d1f1a1c191b1e030107050402070105070206050600030602040004010300
def word : List Move := [3,6,4,8,4,11,14,15,9,3,6,12,15,4,15,10,3,13,14,10,13,2,9]
def exampleBody : State :=
  fun i => if 24 ≤ i.val ∧ i.val < 36 then
    -- Physical edge labels from the frozen deficient edge.
    ([30,27,25,28,26,31,29,24,34,32,33,35] : List Nat).getD (i.val - 24) 0
  else solved i

theorem replay : goal (run state word) := by
  refine ⟨1, ?_⟩
  funext i
  have h : ∀ i : Site, run state word i =
      solved (Fin.ofNat 60 (readSite (frameRow 1) i)) := by
    decide +kernel
  exact h i

theorem bounded : within state 23 := ⟨word, by decide, replay⟩

theorem same_body : BodyEq state exampleBody := by
  unfold BodyEq
  decide +kernel

#print axioms bounded
#print axioms same_body
end Fto.Construct23.Reverse3OriginalControl
