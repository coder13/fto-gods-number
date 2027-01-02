import Fto.CornerTail

namespace Fto.LabelChoice

/-- A source counts still-uncovered corner completions with their frame.
For each label, targets lists the true counts at its raw projections.
Transport through an entrance and relabelling bounds a source by *each*
of those counts. Unselected source indices may have source count zero. -/
structure Plan where
  reaches : Nat → Nat → Bool
  source : Nat → Nat
  targets : Nat → List Nat
  transport : ∀ x j, reaches x j = true → ∀ n ∈ targets j, source x ≤ n

namespace Plan
variable (a : Plan)

def bill (xs : List Nat) : Nat := (xs.map a.source).sum

def unassigned (j : Nat) (xs : List Nat) : List Nat := xs.filter fun x => !(a.reaches x j)

/-- A search may leave unequal numbers of misses at equivalent targets.
Its upper bound on their sum suffices. The 12 counts spatial frames. -/
def total (j q m : Nat) : Prop :=
  (a.targets j).length = q ∧ (a.targets j).sum ≤ 12 * m

private theorem many {n : Nat} (ys : List Nat) (h : ∀ y ∈ ys, n ≤ y) :
    ys.length * n ≤ ys.sum := by
  induction ys with
  | nil => simp
  | cons y ys ih =>
    have := Nat.add_le_add (ih (fun z hz => h z (List.mem_cons_of_mem _ hz))) (h y (by simp))
    simpa [Nat.succ_mul, Nat.add_comm] using this

theorem perStart {j q m x : Nat} (h : a.total j q m) (r : a.reaches x j = true) :
    q * a.source x ≤ 12 * m := by
  rw [← h.1]
  exact Nat.le_trans (many _ (a.transport x j r)) h.2

/-- Remove only the starts that can use this label. Repeated applications
account exactly once for every start with at least one available label. -/
theorem step {xs ys : List Nat} {j q m : Nat}
    (h : a.total j q m) (rest : ys = a.unassigned j xs) :
    q * a.bill xs + 12 * m * ys.length ≤ q * a.bill ys + 12 * m * xs.length := by
  subst ys
  induction xs with
  | nil => simp [bill, unassigned]
  | cons x xs ih =>
    cases r : a.reaches x j with
    | false =>
      simp [bill, unassigned, r, Nat.mul_add, Nat.mul_succ] at ih ⊢
      omega
    | true =>
      have one := a.perStart h r
      simp [bill, unassigned, r, Nat.mul_add, Nat.mul_succ] at ih ⊢
      omega

end Plan
end Fto.LabelChoice

#print axioms Fto.LabelChoice.Plan.step
