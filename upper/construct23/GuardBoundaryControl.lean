import GatewayControls
import Guard221Symmetry
import TraceCapacity

/-! A physical boundary control for the 223 selection. The native A22
    exclusion is a hypothesis, not a kernel-checked distance lower bound. -/
namespace Fto.Construct23.GuardBoundaryControl
open Fto Fto.Construct23.Guard221Symmetry
open Fto.Construct23.SymmetryLegalTransfer Fto.Construct23.TraceCapacity
open Fto.Construct23.GuardSideCodec Fto.Construct23.GuardPatternTransfer
open Fto.Construct23.GatewayControls

/-- Side 0, representative row 6, color orbit 0 in the 223 table. -/
def selected : Slice := ⟨false, fun i =>
  ([39,39,40,39,40,42,40,43,42,42,43,43] : List Nat).getD i.val 0⟩

theorem sample_legal : legal sample := by
  have h := run_back solution sample
  rw [physical] at h
  exact ⟨back solution,h⟩

theorem selected_route :
    sliceMatch selected (Symmetry.act (8,15) (run sample [0,3])) := by
  have h : ∀ i : Fin 12,
      Symmetry.act (8,15) (run sample [0,3]) (slot false i) = selected.colors i := by
    decide +kernel
  exact h

/-- If the selected full slice is solved in 21, this actual two-turn
    arrival is solved in 21 after undoing the paired action. -/
theorem arrival_21
    (solve : ∀ s, legal s → sliceMatch selected s → within s 21) :
    within (run sample [0,3]) 21 := by
  have h := paired_transfer (legal_run sample_legal [0,3]) (8,15) 21
  exact h.2 (solve _ h.1 selected_route)

/-- The native exclusion through 22 forces this arrival to need ≥21. -/
theorem arrival_not_20 (exclude : ¬ within sample 22) :
    ¬ within (run sample [0,3]) 20 := by
  intro h
  exact exclude (prepend h (by decide))

#print axioms sample_legal
#print axioms selected_route
#print axioms arrival_21
#print axioms arrival_not_20
end Fto.Construct23.GuardBoundaryControl
