import Fto.Model

/-! A necessary first-move condition for two additive weighted bounds. -/
namespace Fto.Lower.JointWeightedDescent
open Fto

private theorem walkBound (h : State → Nat)
    (edge : ∀ s m, h s ≤ h (step s m) + 3)
    (s : State) (w : List Move) :
    h s ≤ h (run s w) + 3 * w.length := by
  induction w generalizing s with
  | nil => simp [run]
  | cons m w ih =>
    have e := edge s m
    have r := ih (step s m)
    change h s ≤ h (run (step s m) w) + 3 * (w.length + 1)
    omega

/-- A weighted sum with no feasible first move excludes the move budget.
    Costs on the two projections add to three for every move. -/
theorem rejectWeightedTight
    (a b : State → Nat) (ca cb : Move → Nat)
    (cost : ∀ m, ca m + cb m = 3)
    (ae : ∀ s m, a s ≤ a (step s m) + ca m)
    (be : ∀ s m, b s ≤ b (step s m) + cb m)
    (ag : ∀ s, goal s → a s = 0) (bg : ∀ s, goal s → b s = 0)
    {s : State} {n slack : Nat}
    (positive : 0 < a s + b s)
    (tight : a s + b s + slack = 3 * (n + 1))
    (noMove : ∀ m, slack <
      (ca m + a (step s m) - a s) + (cb m + b (step s m) - b s)) :
    ¬ within s (n + 1) := by
  let h : State → Nat := fun x => a x + b x
  have he : ∀ x m, h x ≤ h (step x m) + 3 := by
    intro x m
    have x1 := ae x m
    have x2 := be x m
    have x3 := cost m
    dsimp [h]
    omega
  rintro ⟨w, hw, hg⟩
  cases w with
  | nil =>
    change goal s at hg
    have x := ag s hg
    have y := bg s hg
    omega
  | cons m w =>
    have len : w.length ≤ n := by
      simp only [List.length_cons] at hw
      omega
    change goal (run (step s m) w) at hg
    have x := ag _ hg
    have y := bg _ hg
    have z := walkBound h he (step s m) w
    have x1 := ae s m
    have x2 := be s m
    have x3 := cost m
    have x4 := noMove m
    dsimp [h] at z
    omega

#print axioms rejectWeightedTight
end Fto.Lower.JointWeightedDescent
