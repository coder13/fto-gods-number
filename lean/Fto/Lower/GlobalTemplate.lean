import Fto.Lower.GlobalPalette

/-! Exact recurrence for the unnamed-centre projection. This justifies
discarding a prefix for every corner row and every colour assignment.
The native quotient graph and its enumeration remain separate checks. -/
namespace Fto.Lower.GlobalTemplate
open Orbit GlobalPalette

/-- No constraint on corners or centre names at the projected goal. -/
def reachable : Nat → State → Prop
  | 0, b => ∃ r, Passes b r
  | n+1, b => reachable n b ∨ ∃ m, reachable n (step b m)

theorem reachable_iff (n : Nat) (b : State) :
    reachable n b ↔ ∃ (w : List Move) (r : Fin 12),
      w.length ≤ n ∧ Passes (run b w) r := by
  induction n generalizing b with
  | zero =>
    constructor
    · rintro ⟨r,h⟩
      exact ⟨[],r,Nat.le_refl _,h⟩
    · rintro ⟨w,r,l,h⟩
      have e : w = [] := List.length_eq_zero_iff.mp (by omega)
      subst w
      exact ⟨r,h⟩
  | succ n ih =>
    rw [reachable]
    constructor
    · rintro (h | ⟨m,h⟩)
      · obtain ⟨w,r,l,e⟩ := (ih b).mp h
        exact ⟨w,r,by omega,e⟩
      · obtain ⟨w,r,l,e⟩ := (ih _).mp h
        exact ⟨m :: w,r,by simp; omega,e⟩
    · rintro ⟨w,r,l,h⟩
      cases w with
      | nil => exact Or.inl ((ih _).mpr ⟨[],r,Nat.zero_le _,h⟩)
      | cons m w =>
        exact Or.inr ⟨m,(ih _).mpr ⟨w,r,Nat.le_of_succ_le_succ l,h⟩⟩

theorem prune {base : State} {d : Nat} {p : List Move}
    (miss : ¬ reachable d (run (body base) p)) :
    ∀ s, Shares base s → ¬ within (run s p) d := by
  rintro s h ⟨w,l,r,e⟩
  apply miss
  apply (reachable_iff _ _).mpr
  refine ⟨w,r,l,?_⟩
  rw [← run_append]
  exact passes h ((run_append s p w).trans e)

/-- If a projected position is further away than the remaining budget
plus k turns, every continuation of length k fails the same test. -/
theorem prune_subtree {base : State} {d k : Nat} {p : List Move}
    (miss : ¬ reachable (k+d) (run (body base) p)) :
    ∀ s, Shares base s → ∀ q : List Move, q.length ≤ k →
      ¬ within (run s (p++q)) d := by
  intro s h q l
  rw [run_append]
  exact fun hw => prune miss s h (prepend hw (Nat.add_le_add_right l d))

end Fto.Lower.GlobalTemplate
