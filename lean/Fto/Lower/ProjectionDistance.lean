import Fto.Model

/-! Soundness of projected distance gates. Concrete table construction and
the finite verification of the hypotheses are separate obligations. -/
namespace Fto.Lower.ProjectionDistance
open Fto

def Gate (α : Type) := α → Nat

theorem walk_bound (h : State → Nat)
    (edge : ∀ s m, h s ≤ h (step s m) + 1)
    (s : State) (w : List Move) :
    h s ≤ h (run s w) + w.length := by
  induction w generalizing s with
  | nil => exact Nat.le_refl _
  | cons m w ih =>
    have e := edge s m
    have r := ih (step s m)
    change h s ≤ h (run (step s m) w) + (w.length + 1)
    omega

theorem within_bound (h : State → Nat)
    (edge : ∀ s m, h s ≤ h (step s m) + 1)
    (goals : ∀ s, goal s → h s = 0)
    {s : State} {n : Nat} (hw : within s n) : h s ≤ n := by
  obtain ⟨w, len, done⟩ := hw
  have b := walk_bound h edge s w
  have z := goals _ done
  omega

theorem reject (h : State → Nat)
    (edge : ∀ s m, h s ≤ h (step s m) + 1)
    (goals : ∀ s, goal s → h s = 0)
    {s : State} {n : Nat} (tooFar : n < h s) : ¬within s n := by
  intro hw
  have b := within_bound h edge goals hw
  omega

theorem lift_gate {α : Type} (project : State → α)
    (next : α → Move → α) (dist : Gate α)
    (commutes : ∀ s m, project (step s m) = next (project s) m)
    (edge : ∀ a m, dist a ≤ dist (next a m) + 1)
    (goals : ∀ s, goal s → dist (project s) = 0)
    {s : State} {n : Nat} (tooFar : n < dist (project s)) : ¬within s n := by
  apply reject (fun t => dist (project t)) _ goals tooFar
  intro t m
  rw [commutes]
  exact edge _ _

theorem max_edge (a b : State → Nat)
    (ha : ∀ s m, a s ≤ a (step s m) + 1)
    (hb : ∀ s m, b s ≤ b (step s m) + 1) (s : State) (m : Move) :
    max (a s) (b s) ≤ max (a (step s m)) (b (step s m)) + 1 := by
  have := ha s m
  have := hb s m
  omega

#print axioms within_bound
#print axioms lift_gate
#print axioms max_edge
end Fto.Lower.ProjectionDistance
