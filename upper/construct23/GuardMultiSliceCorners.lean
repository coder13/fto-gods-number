import GuardExpandedCornerFamily

/-! Multiple short physical entrances with a common checked corner bank. -/
namespace Fto.Construct23.GuardMultiSliceCorners
open Fto Fto.Construct23.Guard221Symmetry Fto.Construct23.GuardFamilySymmetry
open Fto.Construct23.GuardExpandedCornerFamily (words words_ok)
open Fto.Construct23.GuardSelectedCornerFamily (goal_solved)
open Fto.Construct23.GuardPatternTransfer Fto.Construct23.TraceCapacity
set_option maxRecDepth 50000
set_option maxHeartbeats 300000000

def entries : List (List Move × Slice) := [
  ([3,8,9,8,1], ⟨false, fun i => ([39,39,40,39,40,42,40,43,42,42,43,43] : List Nat).getD i.val 0⟩),
  ([3,9,0,1,0], ⟨false, fun i => ([39,39,40,39,40,42,40,43,42,42,43,43] : List Nat).getD i.val 0⟩),
  ([4,8,9,8,1], ⟨false, fun i => ([39,39,40,39,40,42,40,43,42,42,43,43] : List Nat).getD i.val 0⟩),
  ([4,9,0,1,0], ⟨false, fun i => ([39,39,40,39,40,42,40,43,42,42,43,43] : List Nat).getD i.val 0⟩),
  ([5,8,13,10,6], ⟨false, fun i => ([39,39,40,43,43,42,39,40,42,40,42,43] : List Nat).getD i.val 0⟩),
  ([6,8,9,8,1], ⟨false, fun i => ([39,39,40,39,40,42,40,43,42,42,43,43] : List Nat).getD i.val 0⟩),
  ([6,9,0,1,0], ⟨false, fun i => ([39,39,40,39,40,42,40,43,42,42,43,43] : List Nat).getD i.val 0⟩),
  ([7,8,9,8,1], ⟨false, fun i => ([39,39,40,39,40,42,40,43,42,42,43,43] : List Nat).getD i.val 0⟩),
  ([7,9,0,1,0], ⟨false, fun i => ([39,39,40,39,40,42,40,43,42,42,43,43] : List Nat).getD i.val 0⟩),
  ([8,9,8,1], ⟨false, fun i => ([39,39,40,39,40,42,40,43,42,42,43,43] : List Nat).getD i.val 0⟩),
  ([8,15,9,8,1], ⟨false, fun i => ([39,39,40,39,40,42,40,43,42,42,43,43] : List Nat).getD i.val 0⟩),
  ([9,0,1,0], ⟨false, fun i => ([39,39,40,39,40,42,40,43,42,42,43,43] : List Nat).getD i.val 0⟩),
  ([9,14,0,1,0], ⟨false, fun i => ([39,39,40,39,40,42,40,43,42,42,43,43] : List Nat).getD i.val 0⟩),
  ([10,5,8,9,13], ⟨false, fun i => ([39,39,40,39,43,42,43,42,43,40,40,42] : List Nat).getD i.val 0⟩),
  ([10,7,10,12,10], ⟨false, fun i => ([39,39,39,40,40,43,40,42,42,42,43,43] : List Nat).getD i.val 0⟩),
  ([11,8,9,8,1], ⟨false, fun i => ([39,39,40,39,40,42,40,43,42,42,43,43] : List Nat).getD i.val 0⟩),
  ([11,9,0,1,0], ⟨false, fun i => ([39,39,40,39,40,42,40,43,42,42,43,43] : List Nat).getD i.val 0⟩),
  ([12,8,9,8,1], ⟨false, fun i => ([39,39,40,39,40,42,40,43,42,42,43,43] : List Nat).getD i.val 0⟩),
  ([12,9,0,1,0], ⟨false, fun i => ([39,39,40,39,40,42,40,43,42,42,43,43] : List Nat).getD i.val 0⟩),
  ([13,2,12,10,5], ⟨false, fun i => ([39,39,39,40,40,43,40,42,42,42,43,43] : List Nat).getD i.val 0⟩),
  ([13,3,8,5,7], ⟨false, fun i => ([39,39,40,43,40,42,42,39,40,42,43,43] : List Nat).getD i.val 0⟩),
  ([13,3,8,5,14], ⟨false, fun i => ([39,39,40,43,40,42,39,40,42,43,43,42] : List Nat).getD i.val 0⟩),
  ([13,3,8,14,5], ⟨false, fun i => ([39,39,40,43,40,42,42,39,40,42,43,43] : List Nat).getD i.val 0⟩),
  ([13,11,8,3,5], ⟨false, fun i => ([39,39,40,43,40,42,39,40,42,43,43,42] : List Nat).getD i.val 0⟩),
  ([14,8,9,8,1], ⟨false, fun i => ([39,39,40,39,40,42,40,43,42,42,43,43] : List Nat).getD i.val 0⟩),
  ([15,9,0,1,0], ⟨false, fun i => ([39,39,40,39,40,42,40,43,42,42,43,43] : List Nat).getD i.val 0⟩)
]

theorem entry_checks : ∀ e ∈ entries, e.1.length ≤ 5 ∧
    ∀ i : Fin 12, run solved e.1 (Fto.Construct23.GuardSideCodec.slot e.2.side i) =
      e.2.colors i := by
  decide +kernel

def state (e : List Move × Slice) (w : List Move) := run solved (e.1 ++ w)

/-- A shared body-fixed bank extends every checked entrance at its
    actual charged cost. The side target may differ per entrance. -/
theorem covered (e : List Move × Slice) (he : e ∈ entries)
    (w : List Move) (hw : w ∈ words) :
    legal (state e w) ∧ sliceMatch e.2 (state e w) ∧ within (state e w) 21 := by
  refine ⟨⟨_,rfl⟩, ?_, ?_⟩
  · unfold state
    rw [run_append]
    intro i
    rw [read_pull]
    have hi : 24 ≤ (Fto.Construct23.GuardSideCodec.slot e.2.side i).val :=
      (by decide +kernel : ∀ b j, 24 ≤ (Fto.Construct23.GuardSideCodec.slot b j).val) _ _
    rw [(words_ok w hw).2 _ hi]
    exact (entry_checks e he).2 i
  · refine ⟨back (e.1 ++ w), ?_, ?_⟩
    · rw [back_length, List.length_append]
      have a := (entry_checks e he).1
      have b := (words_ok w hw).1
      omega
    · unfold state
      rw [run_back]
      exact goal_solved

theorem images_covered (e : List Move × Slice) (he : e ∈ entries)
    (w : List Move) (hw : w ∈ words) (a : Symmetry.Index) :
    legal (Symmetry.act a (state e w)) ∧ within (Symmetry.act a (state e w)) 21 := by
  obtain ⟨hl,_,hs⟩ := covered e he w hw
  have h := within_act hl a 21
  exact ⟨h.1,h.2 hs⟩

/-- The same replay accepts any tighter budget justified by the two actual
    word lengths. This separates the four-turn entrances from the rest. -/
theorem covered_at (e : List Move × Slice) (he : e ∈ entries)
    (w : List Move) (hw : w ∈ words) (k : Nat)
    (hc : e.1.length + w.length ≤ k) :
    legal (state e w) ∧ sliceMatch e.2 (state e w) ∧ within (state e w) k := by
  obtain ⟨hl,hs,_⟩ := covered e he w hw
  refine ⟨hl,hs,back (e.1 ++ w), ?_, ?_⟩
  · simpa only [back_length, List.length_append] using hc
  · unfold state
    rw [run_back]
    exact goal_solved

#print axioms covered_at
#print axioms entry_checks
#print axioms covered
#print axioms images_covered
end Fto.Construct23.GuardMultiSliceCorners
