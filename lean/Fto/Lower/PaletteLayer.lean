namespace Fto.Lower.PaletteLayer

/-- One edge at a fixed seam. Each source path has its own compatible
goal bucket. The charge counts source paths with at least j finishes. -/
theorem split {α : Type} (xs : List α) (r s n : α → Nat) (D t i j : Nat)
    (far : ∀ x ∈ xs, j ≤ n x → D ≤ r x + 1 + s x)
    (layer : i ≤ (xs.filter fun x => decide (j ≤ n x)).length) :
    i ≤ (xs.filter fun x => decide (t ≤ r x)).length ∨
      ∃ x ∈ xs, j ≤ n x ∧ D - t ≤ s x := by
  by_cases h : ∃ x ∈ xs, j ≤ n x ∧ D - t ≤ s x
  · exact Or.inr h
  left
  apply Nat.le_trans layer
  have imp : ∀ x ∈ xs, j ≤ n x → t ≤ r x := by
    intro x hx hj
    have h1 := far x hx hj
    have h2 : ¬ D - t ≤ s x := fun hs => h ⟨x,hx,hj,hs⟩
    omega
  clear h layer far
  induction xs with
  | nil => simp
  | cons x xs ih =>
    have head := imp x (by simp)
    have tail := ih (fun y hy => imp y (by simp [hy]))
    by_cases a : j ≤ n x <;> by_cases b : t ≤ r x <;>
      simp only [List.filter_cons, List.length_cons, a, b, decide_true, decide_false,
        ite_true, Bool.false_eq_true, ite_false] <;> omega

theorem deficits :
    2 * 1956337216 + 345117568 = 369600 * 11520 ∧
    4 * 888350262 + 704390952 = 369600 * 11520 := by decide

#print axioms split
#print axioms deficits
end Fto.Lower.PaletteLayer
