import Fto.Lower.CostPartitionCeiling

/-! A ceiling for independently minimized three-projection costs.
The concrete projection path bounds and allocation census are separate. -/
namespace Fto.Lower.ThreeCostCeiling
open Fto Fto.Lower.CostPartitionCeiling

/-- A projected minimum is bounded by any unweighted path. A separate
zero-cost path need not have bounded length. -/
theorem path_bound (p : Move → Nat) (hp : ∀ m, p m ≤ 1)
    (ok : List Move → Prop) (d n : Nat)
    (hd : ∀ w, ok w → d ≤ cost p w)
    (path : ∃ w, ok w ∧ w.length ≤ n) :
    d ≤ n ∧ ((∃ w, ok w ∧ cost p w = 0) → d = 0) := by
  obtain ⟨w, hw, hl⟩ := path
  constructor
  · exact Nat.le_trans (hd w hw) (Nat.le_trans (cost_le_length p hp w) hl)
  · rintro ⟨v, hv, hz⟩
    have := hd v hv
    omega

theorem sum_ceiling (de dc dz : Nat) (he : de ≤ 11)
    (hc : dc ≤ 6) (hz : dz ≤ 12)
    (zero : de = 0 ∨ dc = 0 ∨ dz = 0) : de + dc + dz ≤ 23 := by
  rcases zero with h | h | h <;> omega

#print axioms path_bound
#print axioms sum_ceiling
end Fto.Lower.ThreeCostCeiling
