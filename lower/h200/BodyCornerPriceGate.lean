import Fto.Lower.Normal

/-! Conditional cost and cardinality gate for body alignments followed by
    a pinned corner bank. Native minimum costs and absence of short body
    alignments are separate premises. -/
namespace Fto.Construct23.BodyCornerPriceGate

theorem no_nonempty_at_21 {d c : Nat} (hd : 13 ≤ d) (hc : 9 ≤ c) :
    ¬ d+c ≤ 21 := by omega

theorem price_at_23 {d c : Nat} (hd : 13 ≤ d) (h : d+c ≤ 23) :
    c ≤ 10 := by omega

theorem flat_bound {α β : Type} (l : List α) (f : α → List β) (b : Nat)
    (h : ∀ a ∈ l, (f a).length ≤ b) :
    (l.flatMap f).length ≤ l.length*b := by
  induction l with
  | nil => simp
  | cons a l ih =>
    have ha := h a (by simp)
    have hl := ih (fun x hx => h x (by simp [hx]))
    simp only [List.flatMap_cons, List.length_append, List.length_cons,
      Nat.succ_mul]
    omega

theorem cover_bound {α β : Type} (targets : List β) (unique : targets.Nodup)
    (aligns : List α) (f : α → List β) (b : Nat)
    (h : ∀ a ∈ aligns, (f a).length ≤ b)
    (cover : targets ⊆ aligns.flatMap f) :
    targets.length ≤ aligns.length*b :=
  Nat.le_trans (unique.length_le_of_subset cover) (flat_bound aligns f b h)

theorem need_21 {n : Nat} (h : 11520 ≤ n*1) : 11520 ≤ n := by omega
theorem need_23 {n : Nat} (h : 11520 ≤ n*17) : 678 ≤ n := by omega

#print axioms cover_bound
#print axioms no_nonempty_at_21
#print axioms need_23
end Fto.Construct23.BodyCornerPriceGate
