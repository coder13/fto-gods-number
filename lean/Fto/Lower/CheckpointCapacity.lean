import Fto.Model

/-! Finite inventory bounds for a centre-preserving checkpoint.
The concrete inventories and their group-action linkage are checked by
native enumeration, separately from these abstract list lemmas.
-/
namespace Fto.Lower.CheckpointCapacity

def products {α β γ : Type} (combine : α → β → γ)
    (a : List α) (b : List β) : List γ :=
  a.flatMap fun x => b.map (combine x)

theorem products_length {α β γ : Type} (combine : α → β → γ)
    (a : List α) (b : List β) :
    (products combine a b).length = a.length * b.length := by
  induction a with
  | nil => simp [products]
  | cons x xs ih =>
    simp only [products, List.flatMap_cons, List.length_append,
      List.length_map, List.length_cons] at *
    simp [Nat.succ_mul, ih, Nat.add_comm]

/-- If every distinct target is the product of two available
checkpoint actions, the number of targets is bounded by their
Cartesian-product inventory. -/
theorem capacity {α β γ : Type} (combine : α → β → γ)
    (a : List α) (b : List β) (targets : List γ)
    (unique : targets.Nodup)
    (covered : ∀ t ∈ targets, ∃ x ∈ a, ∃ y ∈ b, combine x y = t) :
    targets.length ≤ a.length * b.length := by
  have sub : targets ⊆ products combine a b := by
    intro t ht
    obtain ⟨x, hx, y, hy, he⟩ := covered t ht
    apply List.mem_flatMap.mpr
    exact ⟨x, hx, List.mem_map.mpr ⟨y, hy, he⟩⟩
  have h := unique.length_le_of_subset sub
  rw [products_length] at h
  exact h

theorem concrete_deficit : 5601 * 35437 < 2759049216000 := by decide

theorem balanced_deficit : 35437 * 35437 < 2759049216000 := by decide

#print axioms capacity
#print axioms concrete_deficit
end Fto.Lower.CheckpointCapacity
