import Fto.Model

/-! A ceiling on the power of a cost-partition heuristic.
Prices are integer multiples of a common scale. The concrete projection
coverage and distance tables remain separate obligations. -/
namespace Fto.Lower.CostPartitionCeiling
open Fto

def cost (price : Move → Nat) : List Move → Nat
  | [] => 0
  | m :: w => price m + cost price w

theorem cost_le_length (price : Move → Nat) (h : ∀ m, price m ≤ 1)
    (w : List Move) : cost price w ≤ w.length := by
  induction w with
  | nil => exact Nat.le_refl _
  | cons m w ih =>
    change price m + cost price w ≤ w.length + 1
    have hm := h m
    omega

/-- If each projection can reach a goal within its unweighted ceiling,
then the sum of its independently minimized prices cannot exceed the
sum of those ceilings. The two paths may differ. -/
theorem sum_ceiling
    (p q : Move → Nat) (hp : ∀ m, p m ≤ 1) (hq : ∀ m, q m ≤ 1)
    (u v : List Move) (a b : Nat)
    (hu : u.length ≤ a) (hv : v.length ≤ b) :
    cost p u + cost q v ≤ a + b := by
  have h₁ := cost_le_length p hp u
  have h₂ := cost_le_length q hq v
  omega

#print axioms sum_ceiling
end Fto.Lower.CostPartitionCeiling
