import Std

/-! Projection-level obstruction for unions of complete palette rows and
columns. The native edge census and physical group action are separate. -/
namespace Fto.Lower.PaletteLines

variable {A B : Type} (row : A → Prop) (col : B → Prop)

theorem uncovered (x : A) (y : B) :
    ¬ (row x ∨ col y) ↔ ¬ row x ∧ ¬ col y := by
  simp

theorem complete :
    (∀ x y, row x ∨ col y) ↔ (∀ x, row x) ∨ (∀ y, col y) := by
  constructor
  · intro h
    by_cases hr : ∀ x, row x
    · exact Or.inl hr
    · obtain ⟨x, hx⟩ := Classical.not_forall.mp hr
      exact Or.inr fun y => (h x y).resolve_left hx
  · rintro (hr | hc) x y
    · exact Or.inl (hr x)
    · exact Or.inr (hc y)

-- A swap identifies B's line labels with A's. For every unselected
-- label there is a diagonal pair missed in both orientations.
theorem swapped (f : B → A) (onto : ∀ x, ∃ y, f y = x) :
    (∀ x y, row x ∨ row (f y)) ↔ (∀ x, row x) := by
  constructor
  · intro h x
    obtain ⟨y, hy⟩ := onto x
    have hh := h x y
    rw [hy] at hh
    exact hh.elim id id
  · exact fun h x _ => Or.inl (h x)

-- If a and b count both kinds of remaining line labels and k is the
-- number of pair labels per proof, this is a bound on required repairs.
theorem repairFloor (a b k n : Nat) (cover : a * b ≤ n * k) (hk : k > 0) :
    (a * b + k - 1) / k ≤ n := by
  apply Nat.le_of_lt_succ
  apply (Nat.div_lt_iff_lt_mul hk).2
  rw [Nat.succ_mul]
  omega

#print axioms complete
#print axioms swapped
#print axioms repairFloor
end Fto.Lower.PaletteLines
