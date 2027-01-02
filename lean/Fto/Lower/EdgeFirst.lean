import Std

/-! Lexicographic filtering preserves all minimizers. This is the generic
arithmetic fact used by the edge-first canonical key experiment. -/
namespace Fto.Lower.EdgeFirst

def score (base edge rest : Nat) : Nat := edge * base + rest

theorem edge_strict {base e₁ e₂ r₁ r₂ : Nat}
    (hr : r₁ < base) (he : e₁ < e₂) :
    score base e₁ r₁ < score base e₂ r₂ := by
  have h := Nat.mul_le_mul_right base (show e₁ + 1 ≤ e₂ by omega)
  simp only [Nat.add_mul, Nat.one_mul] at h
  unfold score
  omega

theorem edge_le {base e₁ e₂ r₁ r₂ : Nat}
    (hr : r₂ < base) (hs : score base e₁ r₁ ≤ score base e₂ r₂) :
    e₁ ≤ e₂ := by
  by_cases h : e₁ ≤ e₂
  · exact h
  · have hh := edge_strict (r₁ := r₂) (r₂ := r₁) hr (show e₂ < e₁ by omega)
    omega

theorem rest_le {base e r₁ r₂ : Nat}
    (hs : score base e r₁ ≤ score base e r₂) : r₁ ≤ r₂ := by
  unfold score at hs
  omega

/-- A globally minimal key can be found among minimum-edge images, and
among those images minimizing the remaining key is sufficient. -/
theorem minimum_iff {α : Type} (base : Nat) (edge rest : α → Nat)
    (bounded : ∀ x, rest x < base) (x : α) :
    (∀ y, score base (edge x) (rest x) ≤ score base (edge y) (rest y)) ↔
      (∀ y, edge x ≤ edge y) ∧
      (∀ y, edge y = edge x → rest x ≤ rest y) := by
  constructor
  · intro h
    constructor
    · intro y
      exact edge_le (bounded y) (h y)
    · intro y hy
      have hy' := h y
      rw [hy] at hy'
      exact rest_le hy'
  · rintro ⟨he, hr⟩ y
    by_cases h : edge x = edge y
    · rw [h]
      unfold score
      exact Nat.add_le_add_left (hr y h.symm) _
    · exact Nat.le_of_lt (edge_strict (bounded x) (show edge x < edge y by
          have := he y
          omega))

#print axioms minimum_iff
end Fto.Lower.EdgeFirst
