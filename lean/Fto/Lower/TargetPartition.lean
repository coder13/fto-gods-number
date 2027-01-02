import Std

/-! Least representatives of an equivalence relation with an injective rank.
The native edge and centre enumerators separately realize the relation. -/
namespace Fto.Lower.TargetPartition

private theorem least (p : Nat → Prop) (h : ∃ n, p n) :
    ∃ n, p n ∧ ∀ m, p m → n ≤ m := by
  classical
  have aux : ∀ n, p n → ∃ k, p k ∧ ∀ m, p m → k ≤ m := by
    intro n
    induction n using Nat.strongRecOn with
    | ind n ih =>
      intro hn
      by_cases e : ∃ m, m < n ∧ p m
      · obtain ⟨m, hm, hp⟩ := e
        exact ih m hm hp
      · exact ⟨n, hn, fun m hm => Nat.le_of_not_gt (fun hlt => e ⟨m, hlt, hm⟩)⟩
  obtain ⟨n, hn⟩ := h
  exact aux n hn

variable {α : Type} (R : α → α → Prop) (rank : α → Nat)
variable (refl : ∀ x, R x x)

include refl in
private theorem existsRep (x : α) :
    ∃ y, R x y ∧ ∀ z, R x z → rank y ≤ rank z := by
  classical
  obtain ⟨n, ⟨y, hy, hr⟩, hn⟩ := least (fun n => ∃ y, R x y ∧ rank y = n)
    ⟨rank x, x, refl x, rfl⟩
  exact ⟨y, hy, fun z hz => by rw [hr]; exact hn _ ⟨z, hz, rfl⟩⟩

noncomputable def normal (x : α) : α := Classical.choose (existsRep R rank refl x)

theorem related (x : α) : R x (normal R rank refl x) :=
  (Classical.choose_spec (existsRep R rank refl x)).1

theorem minimal (x y : α) (h : R x y) :
    rank (normal R rank refl x) ≤ rank y :=
  (Classical.choose_spec (existsRep R rank refl x)).2 y h

theorem same
    (symm : ∀ {x y}, R x y → R y x)
    (trans : ∀ {x y z}, R x y → R y z → R x z)
    (injective : Function.Injective rank) {x y : α} (h : R x y) :
    normal R rank refl x = normal R rank refl y := by
  apply injective
  apply Nat.le_antisymm
  · exact minimal R rank refl x _ (trans h (related R rank refl y))
  · exact minimal R rank refl y _ (trans (symm h) (related R rank refl x))

theorem same_iff
    (symm : ∀ {x y}, R x y → R y x)
    (trans : ∀ {x y z}, R x y → R y z → R x z)
    (injective : Function.Injective rank) (x y : α) :
    normal R rank refl x = normal R rank refl y ↔ R x y := by
  constructor
  · intro h
    have hx : R x (normal R rank refl y) := h ▸ related R rank refl x
    exact trans hx (symm (related R rank refl y))
  · exact same R rank refl symm trans injective

end Fto.Lower.TargetPartition
