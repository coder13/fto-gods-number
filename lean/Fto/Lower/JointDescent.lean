import Fto.Model

/-! A common first move is necessary when two admissible bounds are tight. -/
namespace Fto.Lower.JointDescent
open Fto

private theorem walkBound (h : State → Nat)
    (edge : ∀ s m, h s ≤ h (step s m) + 1)
    (s : State) (w : List Move) : h s ≤ h (run s w) + w.length := by
  induction w generalizing s with
  | nil => exact Nat.le_refl _
  | cons m w ih =>
    have e := edge s m
    have r := ih (step s m)
    change h s ≤ h (run (step s m) w) + (w.length + 1)
    omega

/-- If every first move leaves one projection at least n+1 away,
    a state with a positive bound cannot be solved within n+1. -/
theorem rejectNoCommonMove
    (a b : State → Nat)
    (ae : ∀ s m, a s ≤ a (step s m) + 1)
    (be : ∀ s m, b s ≤ b (step s m) + 1)
    (ag : ∀ s, goal s → a s = 0)
    (bg : ∀ s, goal s → b s = 0)
    {s : State} {n : Nat}
    (positive : 0 < a s)
    (noCommon : ∀ m, n < a (step s m) ∨ n < b (step s m)) :
    ¬ within s (n + 1) := by
  rintro ⟨w, hw, hg⟩
  cases w with
  | nil =>
    have z : a s = 0 := ag s hg
    omega
  | cons m w =>
    have len : w.length ≤ n := by
      simp only [List.length_cons] at hw
      omega
    change goal (run (step s m) w) at hg
    have za := ag _ hg
    have zb := bg _ hg
    have ba := walkBound a ae (step s m) w
    have bb := walkBound b be (step s m) w
    rcases noCommon m with h | h <;> omega

/-- The tight-bound form used by the descent-mask test. -/
theorem rejectDisjointTight
    (a b : State → Nat)
    (ae : ∀ s m, a s ≤ a (step s m) + 1)
    (be : ∀ s m, b s ≤ b (step s m) + 1)
    (ag : ∀ s, goal s → a s = 0)
    (bg : ∀ s, goal s → b s = 0)
    {s : State} {n : Nat}
    (ha : a s = n + 1) (hb : b s = n + 1)
    (disjoint : ∀ m, a (step s m) ≠ n ∨ b (step s m) ≠ n) :
    ¬ within s (n + 1) := by
  apply rejectNoCommonMove a b ae be ag bg (by omega)
  intro m
  have x := ae s m
  have y := be s m
  rcases disjoint m with h | h
  · left; omega
  · right; omega

#print axioms rejectNoCommonMove
#print axioms rejectDisjointTight
end Fto.Lower.JointDescent
