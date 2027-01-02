import PhysicalPortfolio

/-! Two charged exits on a physical commuting-move control.
    This is a small regression case, not a slice certificate. -/
namespace Fto.Construct23.PhysicalPortfolioControl
open Fto Fto.Algebra Fto.Construct23.ArrivalUnion
open Fto.Construct23.PhysicalPortfolio
set_option maxRecDepth 100000
set_option maxHeartbeats 0

private def base (b : Bool) : State := if b then run solved [0] else solved
private def bank (b : Bool) : List Move := if b then [7] else []
private def out (b : Bool) : List Move := if b then [0] else []

private theorem base_solved (b : Bool) : within (base b) (if b then 1 else 0) := by
  cases b with
  | false => exact ⟨[],by decide,solved_goal⟩
  | true =>
    refine ⟨back [0], ?_, ?_⟩
    · rw [back_length]
      decide
    · change goal (run (run solved [0]) (back [0]))
      rw [ArrivalUnion.undo]
      exact solved_goal

private theorem commute :
    run (run solved [7]) [0] = run (run solved [0]) [7] := by
  apply align_from_conjugacy
  decide +kernel

def control : Portfolio Bool Bool Bool where
  base := base
  legalBase b := ⟨out b, by cases b <;> rfl⟩
  price b := if b then 1 else 0
  solveBase := base_solved
  bank := bank
  available x y := x = y
  valid x _ _ := x = false
  exit _ e := out e
  next _ e := e
  transport _ _ y := y
  align := by
    intro x e y hx
    change x = false at hx
    subst x
    cases e <;> cases y
    · rfl
    · rfl
    · rfl
    · funext i
      exact congrFun commute i

theorem complementary (y : Bool) :
    fitsExit control 3 false y false ↔ y = false := by
  cases y <;> simp [fitsExit, control, priceAt, out, bank]

theorem complementary' (y : Bool) :
    fitsExit control 3 false y true ↔ y = true := by
  cases y <;> simp [fitsExit, control, priceAt, out, bank]

theorem control_cover : ∀ x y, legal (source control x y) ∧
    within (source control x y) 3 := by
  intro x y
  cases x with
  | false =>
    cases y with
    | false =>
      exact ⟨source_legal _ _ _, exit_sound _ ((complementary false).mpr rfl)⟩
    | true =>
      exact ⟨source_legal _ _ _, exit_sound _ ((complementary' true).mpr rfl)⟩
  | true =>
    refine ⟨source_legal _ _ _, ?_⟩
    have h := MixedCornerBank.covered (base_solved true) (bank y)
    change within (run (base true) (bank y)) 3
    apply weaken h
    cases y <;> decide

#print axioms control_cover
end Fto.Construct23.PhysicalPortfolioControl
