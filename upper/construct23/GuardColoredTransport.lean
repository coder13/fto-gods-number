import GuardCostedTransport

/-! A charged tail need only fix the actual colors of the entrance body. -/
namespace Fto.Construct23.GuardColoredTransport
open Fto Fto.Construct23.TraceCapacity Fto.Construct23.GuardPatternTransfer
open Fto.Construct23.GuardCostedTransport Fto.Construct23.Guard221Symmetry

def preserves (u v : List Move) : Prop :=
  ∀ i : Site, 24 ≤ i.val → run solved u (pull v i) = run solved u i

theorem fits_eq_colored (s : State) (u v : List Move)
    (hv : preserves u v) (hf : fits s u v) : s = run solved (u ++ v) := by
  funext i
  rw [run_append, read_pull]
  by_cases hi : 24 ≤ i.val
  · rw [hv i hi]
    exact hf.1 i hi
  · exact hf.2 i (by omega)

theorem generated_fits_colored (u v : List Move) (hv : preserves u v) :
    fits (run solved (u ++ v)) u v := by
  constructor
  · intro i hi
    rw [run_append, read_pull, hv i hi]
  · intro i _
    rw [run_append, read_pull]

theorem solve_colored (s : State) (u v : List Move) (k : Nat)
    (hv : preserves u v) (hf : fits s u v) (cost : u.length + v.length ≤ k) :
    legal s ∧ within s k := by
  rw [fits_eq_colored s u v hv hf]
  refine ⟨⟨_,rfl⟩,back (u ++ v), ?_, ?_⟩
  · simpa only [back_length, List.length_append] using cost
  · rw [run_back]
    exact Fto.Construct23.GuardSelectedCornerFamily.goal_solved

theorem slice_append_colored (p : Slice) (u v : List Move)
    (hu : sliceMatch p (run solved u)) (hv : preserves u v) :
    sliceMatch p (run solved (u ++ v)) := by
  rw [run_append]
  intro i
  rw [read_pull]
  have hi : 24 ≤ (Fto.Construct23.GuardSideCodec.slot p.side i).val :=
    (by decide +kernel : ∀ b j, 24 ≤ (Fto.Construct23.GuardSideCodec.slot b j).val) _ _
  rw [hv _ hi]
  exact hu i

theorem upper_of_colored_fits
    (supply : ∀ s, legal s → ∃ w : List Move, w.length ≤ 2 ∧
      ∃ a : Symmetry.Index, ∃ u v : List Move,
        preserves u v ∧ fits (Symmetry.act a (run s w)) u v ∧
          u.length + v.length ≤ 21) : upper 23 := by
  intro s hs
  obtain ⟨w,hw,a,u,v,hv,hf,hc⟩ := supply s hs
  have ht := Fto.Construct23.SymmetryLegalTransfer.paired_transfer (legal_run hs w) a 21
  exact prepend (ht.2 (solve_colored _ u v 21 hv hf hc).2) (by omega)

#print axioms fits_eq_colored
#print axioms solve_colored
#print axioms slice_append_colored
#print axioms upper_of_colored_fits
end Fto.Construct23.GuardColoredTransport
