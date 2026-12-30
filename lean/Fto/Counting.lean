import Std
namespace Fto.Counting
-- Count integer loads one horizontal layer at a time. The items in a list
-- may have repetitions, which serve as multiplicities.
variable {α β : Type}
def above (xs : List α) (f : α → Nat) (k : Nat) :=
  xs.countP fun x => decide (k < f x)
def capped (xs : List α) (f : α → Nat) (k : Nat) :=
  (xs.map fun x => min k (f x)).sum

theorem nextLayer (xs : List α) (f : α → Nat) (k : Nat) :
    capped xs f (k+1) = capped xs f k + above xs f k := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    simp only [capped,above,List.map_cons,List.sum_cons,List.countP_cons,decide_eq_true_eq] at *
    split <;> omega

theorem atZero (xs : List α) (f : α → Nat) : capped xs f 0 = 0 := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp [capped] at *; exact ih

theorem full (xs : List α) (f : α → Nat) {k : Nat} (h : (xs.map f).sum ≤ k) :
    capped xs f k = (xs.map f).sum := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    simp only [capped,List.map_cons,List.sum_cons] at *
    rw [ih (by omega),Nat.min_eq_right (by omega)]

theorem layers (xs : List α) (ys : List β) (f : α → Nat) (g : β → Nat) (L : Nat)
    (h : ∀ k, above xs f k ≤ L * above ys g k) :
    (xs.map f).sum ≤ L * (ys.map g).sum := by
  have hc : ∀ k, capped xs f k ≤ L * capped ys g k := by
    intro k
    induction k with
    | zero => simp [atZero]
    | succ k ih =>
      rw [nextLayer,nextLayer,Nat.mul_add]
      exact Nat.add_le_add ih (h k)
  specialize hc ((xs.map f).sum + (ys.map g).sum)
  rw [full xs f (by omega),full ys g (by omega)] at hc
  exact hc

-- The executable computes the largest ratio over all subsets of labels.
-- xs counts depth-ten projections, ys counts the individual goal projections.
def loadBound (xs : List α) (ys : List β) (routes : α → List β) (L : Nat) :=
  ∀ u : β → Bool, xs.countP (fun x => (routes x).all u) ≤ L * ys.countP u

theorem charge (xs : List α) (ys : List β) (routes : α → List β)
    (f : α → Nat) (g : β → Nat) (L : Nat)
    (hl : loadBound xs ys routes L)
    (inj : ∀ x ∈ xs, ∀ j ∈ routes x, f x ≤ g j) :
    (xs.map f).sum ≤ L * (ys.map g).sum := by
  apply layers
  intro k
  apply Nat.le_trans _ (hl (fun j => decide (k < g j)))
  apply List.countP_mono_left
  intro x hx ht
  apply List.all_eq_true.mpr
  intro j hj
  exact decide_eq_true (Nat.lt_of_lt_of_le (of_decide_eq_true ht) (inj x hx j hj))

-- All multiplicities are integers. Use a common scale for averages over
-- orbits, e.g. 288, and count positions modulo the twelve spatial frames.
theorem residual (xs : List α) (ys : List β) (routes : α → List β)
    (f : α → Nat) (g : β → Nat) (unresolved : Nat)
    (hl : loadBound xs ys routes 1201443)
    (inj : ∀ x ∈ xs, ∀ j ∈ routes x, f x ≤ g j)
    (tail : (ys.map g).sum ≤ 288 * (307366026849 + 91479353 + 3))
    (split : 288 * unresolved ≤ (xs.map f).sum + 288 * 96 * 28740096000) :
    unresolved ≤ 369395427676669815 := by
  have := charge xs ys routes f g 1201443 hl inj
  omega
-- Only the certificates of length 23 can still be hard in the last
-- two layers. For the fixed side at depth 11 only opposite depth 10
-- remains, given direct solutions at (11,11) and the base 23 finish.
theorem refined (xs : List α) (ys : List β) (routes : α → List β)
    (f : α → Nat) (g : β → Nat) (unresolved : Nat)
    (hl : loadBound xs ys routes 1201443)
    (inj : ∀ x ∈ xs, ∀ j ∈ routes x, f x ≤ g j)
    (tail : (ys.map g).sum ≤ 288 * (307366026849 + 56604290))
    (split : 288 * unresolved ≤ (xs.map f).sum + 288 * 20576747520) :
    unresolved ≤ 369350788800281097 := by
  have := charge xs ys routes f g 1201443 hl inj
  omega
end Fto.Counting
