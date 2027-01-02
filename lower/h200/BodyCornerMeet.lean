import ChargedSourceAbsorption

/-! Completeness of a balanced target/goal meeting test on an invariant
    projection. The native dictionary still has to implement that test. -/
namespace Fto.Construct23.BodyCornerMeet
open Fto Fto.Lower Fto.Construct23.ChargedSourceAbsorption

variable (R : State → State → Prop)
variable (stable : ∀ {s t}, R s t → ∀ m, R (step s m) (step t m))

include stable

theorem run_stable {s t : State} (h : R s t) (w : List Move) :
    R (run s w) (run t w) := by
  induction w generalizing s t with
  | nil => exact h
  | cons m w ih => exact ih (stable h m)

/-- Every path of length at most twice the half radius has a meeting
    of normalized halves, preserving the full endpoints. -/
theorem meet_complete {s g : State} {d : Nat} (w : List Move)
    (hw : w.length ≤ 2*d) (hr : R (run s w) g) :
    ∃ u v, u.length ≤ d ∧ v.length ≤ d ∧ normal u ∧ normal v ∧
      R (run s u) (run g v) := by
  let a := w.take d
  let b := w.drop d
  have hab : a ++ b = w := List.take_append_drop d w
  have ha : a.length ≤ d := by
    change (w.take d).length ≤ d
    rw [List.length_take]
    exact Nat.min_le_left _ _
  have hb : b.length ≤ d := by simp [b]; omega
  have h := run_stable R stable hr (back b)
  have h' : R (run s a) (run g (back b)) := by
    rw [← hab, run_append, undo] at h
    exact h
  obtain ⟨u, hu, eu, nu⟩ := normalize s a
  obtain ⟨v, hv, ev, nv⟩ := normalize g (back b)
  rw [back_length] at hv
  exact ⟨u, v, Nat.le_trans hu ha, Nat.le_trans hv hb, nu, nv, by rw [eu, ev]; exact h'⟩

#print axioms meet_complete
end Fto.Construct23.BodyCornerMeet
