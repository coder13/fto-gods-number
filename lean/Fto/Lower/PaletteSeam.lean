namespace Fto.Lower.PaletteSeam

/-- One height pair in the two multiplicity histograms.
    For an injective matching, caller bounds each filtered side by the
    available distinct edges. The cut may differ for each height pair. -/
theorem cut {α : Type} (xs : List α) (r s : α → Nat) (D t u v : Nat)
    (far : ∀ x ∈ xs, D ≤ r x + 1 + s x)
    (left : (xs.filter fun x => decide (t ≤ r x)).length ≤ u)
    (right : (xs.filter fun x => decide (D - t ≤ s x)).length ≤ v) :
    xs.length ≤ u + v := by
  suffices xs.length ≤ (xs.filter fun x => decide (t ≤ r x)).length +
      (xs.filter fun x => decide (D - t ≤ s x)).length by omega
  clear left right
  induction xs with
  | nil => simp
  | cons x xs ih =>
    have h := far x (by simp)
    have h' := ih (fun y hy => far y (by simp [hy]))
    by_cases a : t ≤ r x <;> by_cases b : D - t ≤ s x <;>
      simp only [List.filter_cons, List.length_cons, a, b, decide_true, decide_false, ite_true, Bool.false_eq_true, ite_false] <;> omega

theorem missing (a b : Nat) (ha : a ≤ 4139453340) (hb : b ≤ 2645197508) :
    118338660 + a ≤ 369600 * 11520 ∧ 1612594492 + b ≤ 369600 * 11520 := by
  omega

#print axioms cut
#print axioms missing
end Fto.Lower.PaletteSeam
