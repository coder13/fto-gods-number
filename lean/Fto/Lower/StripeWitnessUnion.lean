import Fto.Lower.LegalStripeUpper

/-! A target-owned schedule can consume witnesses from arbitrary overlapping
source lists. A source is a pair of a state and a solving scramble. Transport
from producer coordinates, when needed, must be proved before ingestion. -/
namespace Fto.Lower.StripeWitnessUnion
open Fto Fto.Lower.LegalCoordinates

structure Receipt where
  state : State
  scramble : List Move

def Valid (receipt : Receipt) (x : Position) : Prop :=
  receipt.state = x.val ∧ receipt.scramble.length ≤ 23 ∧
    goal (run receipt.state receipt.scramble)

theorem valid_within {r : Receipt} {x : Position} (h : Valid r x) :
    within x.val 23 := by
  obtain ⟨he, hl, hg⟩ := h
  exact ⟨r.scramble, hl, he ▸ hg⟩

/-- Each canonical legal target needs one valid receipt in its owner's
source union. Sources may repeat and need not be disjoint. -/
theorem upper_of_union {n : Nat} (hn : 0 < n)
    (sources : Fin n → List Receipt)
    (covered : ∀ x : Position, LegalSymmetrySchedule.normal x = x →
      ∃ r ∈ sources (LegalStripeUpper.owner hn (LegalStripeUpper.slot x)),
        Valid r x) : upper 23 := by
  apply LegalStripeUpper.upper_of_stripes hn
  intro j x hx hj
  obtain ⟨r, _, hr⟩ := covered x hx
  exact valid_within hr

/-- Adding a second inventory cannot invalidate a previously covered target. -/
theorem covered_append {a b : List Receipt} {x : Position}
    (h : ∃ r ∈ a, Valid r x) : ∃ r ∈ a ++ b, Valid r x := by
  obtain ⟨r, hr, hv⟩ := h
  exact ⟨r, List.mem_append.mpr (Or.inl hr), hv⟩

theorem covered_reorder {a b : List Receipt} {x : Position}
    (h : ∀ r, r ∈ a → r ∈ b) :
    (∃ r ∈ a, Valid r x) → ∃ r ∈ b, Valid r x := by
  rintro ⟨r, hr, hv⟩
  exact ⟨r, h r hr, hv⟩

#print axioms upper_of_union
end Fto.Lower.StripeWitnessUnion
