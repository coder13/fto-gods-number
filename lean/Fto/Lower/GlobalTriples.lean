import Fto.Lower.Batch

/-! A residual-depth test for entire FTO families. Each colour can use
a different route in the projection. Passing is only necessary. -/
namespace Fto.Lower.GlobalTriples
open Orbit

/-- Retain edge labels and all sites carrying one chosen centre colour. -/
def tag (colour : Nat) (s : State) : State :=
  (fun a => if (24 ≤ a ∧ a < 36) ∨ a = colour then a else 0) ∘ body s

theorem tag_run (colour : Nat) (s : State) (w : List Move) :
    tag colour (run s w) = run (tag colour s) w := by
  have map_run (f : Nat → Nat) (x : State) :
      f ∘ run x w = run (f ∘ x) w := by
    induction w generalizing x with
    | nil => rfl
    | cons m w ih => exact ih (step x m)
  unfold tag
  rw [body_run,map_run]

/-- Reverse expansion on the projection, starting with all 12 frames. -/
def reach (c : Nat) : Nat → State → Prop
  | 0, s => ∃ r, s = tag c (frame r)
  | d+1, s => reach c d s ∨ ∃ m, reach c d (step s m)

theorem reach_iff (c d : Nat) (s : State) :
    reach c d s ↔ ∃ (w : List Move) (r : Fin 12),
      w.length ≤ d ∧ run s w = tag c (frame r) := by
  induction d generalizing s with
  | zero =>
    constructor
    · rintro ⟨r,h⟩
      exact ⟨[],r,Nat.le_refl _,h⟩
    · rintro ⟨w,r,h,e⟩
      have hw : w = [] := List.length_eq_zero_iff.mp (by omega)
      subst w
      exact ⟨r,e⟩
  | succ d ih =>
    rw [reach]
    constructor
    · rintro (h | ⟨m,h⟩)
      · obtain ⟨w,r,l,e⟩ := (ih s).mp h
        exact ⟨w,r,by omega,e⟩
      · obtain ⟨w,r,l,e⟩ := (ih _).mp h
        exact ⟨m :: w,r,by simp; omega,e⟩
    · rintro ⟨w,r,l,e⟩
      cases w with
      | nil => exact Or.inl ((ih _).mpr ⟨[],r,Nat.zero_le _,e⟩)
      | cons m w =>
        exact Or.inr ⟨m,(ih _).mpr ⟨w,r,Nat.le_of_succ_le_succ l,e⟩⟩

def passes (s : State) (d : Nat) :=
  ∀ c : Fin 8, reach (36+c.val) d (tag (36+c.val) s)

theorem necessary {s : State} {d : Nat} (h : within s d) : passes s d := by
  obtain ⟨w,l,r,e⟩ := h
  intro c
  refine (reach_iff _ _ _).mpr ⟨w,r,l,?_⟩
  rw [← tag_run]
  exact congrArg (tag (36+c.val)) e

/-- A rejected family can drop a whole search prefix, for every
corner completion. The prefix cost must already have been charged. -/
theorem discard_prefix {s b : State} {d : Nat} {p : List Move}
    (shared : body s = body b) (reject : ¬ passes (run b p) d) :
    ¬ within (run s p) d := by
  intro h
  apply reject
  intro c
  have e : tag (36+c.val) (run b p) = tag (36+c.val) (run s p) := by
    unfold tag
    rw [body_run,body_run,shared]
  rw [e]
  exact necessary h c

/-- When the centre triples are unnamed, check all assignments.
Failure for every assignment prunes the entire block. -/
theorem discard_block {α : Type} {choices : α → State} {s : State}
    {d : Nat} {p : List Move}
    (shared : ∃ a, body s = body (choices a))
    (reject : ∀ a, ¬ passes (run (choices a) p) d) :
    ¬ within (run s p) d := by
  obtain ⟨a,h⟩ := shared
  exact discard_prefix h (reject a)

end Fto.Lower.GlobalTriples
