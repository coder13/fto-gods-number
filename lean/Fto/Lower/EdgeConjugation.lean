import Fto.Lower.CenterThreeCorrection

/-! Conjugating a pointwise edge-only scramble preserves its support.
This is independent of the centre colours of the conjugator. -/
namespace Fto.Lower.EdgeConjugation
open Fto Fto.LocalMoveRelations Fto.Lower.CenterThreeCorrection

def isEdge (i : Site) : Prop := 24 ≤ i.val ∧ i.val < 36
instance (i : Site) : Decidable (isEdge i) := inferInstanceAs
  (Decidable (24 ≤ i.val ∧ i.val < 36))

theorem src_edge : ∀ m : Move, ∀ i : Site, isEdge (src m i) ↔ isEdge i := by
  decide +kernel

theorem address_edge (w : List Move) (i : Site) :
    isEdge (address w i) ↔ isEdge i := by
  induction w with
  | nil => rfl
  | cons m w ih =>
    change isEdge (src m (address w i)) ↔ isEdge i
    exact (src_edge m _).trans ih

theorem address_append (u v : List Move) (i : Site) :
    address (u ++ v) i = address u (address v i) := by
  induction u with
  | nil => rfl
  | cons m u ih =>
    change src m (address (u ++ v) i) = src m (address u (address v i))
    rw [ih]

theorem address_cancel (w : List Move) (i : Site) :
    address w (address (reverseScramble w) i) = i := by
  have h := congrFun (undo_run (fun j : Site => j.val) w) i
  rw [run_apply, run_apply] at h
  exact Fin.ext h

theorem conjugate_only (g w : List Move)
    (hw : ∀ i : Site, ¬ isEdge i → address w i = i) :
    ∀ i : Site, ¬ isEdge i →
      address (g ++ w ++ reverseScramble g) i = i := by
  intro i hi
  have hn : ¬ isEdge (address (reverseScramble g) i) :=
    fun h => hi ((address_edge _ _).mp h)
  rw [address_append, address_append, hw _ hn, address_cancel]

theorem conjugate_length (g w : List Move) :
    (g ++ w ++ reverseScramble g).length = w.length + 2 * g.length := by
  simp only [List.length_append, reverse_length]
  omega

/-- Colour-level conjugation. The seed may permute equal-colour sites;
the compatibility test is on the state after the conjugator. -/
theorem visible_conjugate (g w : List Move)
    (hw : ∀ j : Site, ¬ isEdge j →
      (run solved g) (address w j) = (run solved g) j) :
    ∀ i : Site, ¬ isEdge i →
      run solved (g ++ w ++ reverseScramble g) i = solved i := by
  intro i hi
  have hn : ¬ isEdge (address (reverseScramble g) i) :=
    fun h => hi ((address_edge _ _).mp h)
  have h := hw _ hn
  rw [run_apply, run_apply] at h
  rw [run_apply, address_append, address_append, h, address_cancel]

theorem visible_pair (u v : List Move)
    (hu : ∀ j : Site, ¬ isEdge j → run solved u j = solved j)
    (hv : ∀ j : Site, ¬ isEdge j → run solved v j = solved j) :
    ∀ j : Site, ¬ isEdge j → run solved (u ++ v) j = solved j := by
  intro j hj
  have hk : ¬ isEdge (address v j) := fun h => hj ((address_edge v j).mp h)
  rw [run_apply, address_append]
  have h := hu _ hk
  rw [run_apply] at h
  exact h.trans ((run_apply solved v j).symm.trans (hv j hj))

#print axioms visible_conjugate
#print axioms visible_pair
#print axioms conjugate_only
#print axioms conjugate_length
end Fto.Lower.EdgeConjugation
