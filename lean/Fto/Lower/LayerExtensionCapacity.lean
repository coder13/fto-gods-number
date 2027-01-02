import Fto.Lower.CheckpointCapacity

/-! A finite inventory bound for extending an exact distance layer.
The layer and suffix inventories must separately be linked to the
concrete projected graph. -/
namespace Fto.Lower.LayerExtensionCapacity
open Fto.Lower.CheckpointCapacity

theorem bound {α β γ : Type} (extend : α → β → γ)
    (early : List γ) (layer : List α) (suffix : List β)
    (targets : List γ) (unique : targets.Nodup)
    (covered : ∀ t ∈ targets, t ∈ early ∨
      ∃ x ∈ layer, ∃ y ∈ suffix, extend x y = t) :
    targets.length ≤ early.length + layer.length * suffix.length := by
  have sub : targets ⊆ early ++ products extend layer suffix := by
    intro t ht
    rcases covered t ht with h | ⟨x, hx, y, hy, he⟩
    · exact List.mem_append.mpr (Or.inl h)
    · exact List.mem_append.mpr (Or.inr
        (List.mem_flatMap.mpr ⟨x, hx, List.mem_map.mpr ⟨y, hy, he⟩⟩))
  have h := unique.length_le_of_subset sub
  simpa only [List.length_append, products_length] using h

/-- A strict deficit yields an uncovered target in the given inventory. -/
theorem uncovered {α β γ : Type} (extend : α → β → γ)
    (early : List γ) (layer : List α) (suffix : List β)
    (targets : List γ) (unique : targets.Nodup)
    (deficit : early.length + layer.length * suffix.length < targets.length) :
    ∃ t ∈ targets, t ∉ early ∧ ∀ x ∈ layer, ∀ y ∈ suffix, extend x y ≠ t := by
  classical
  apply Classical.byContradiction
  intro h
  have cover : ∀ t ∈ targets, t ∈ early ∨
      ∃ x ∈ layer, ∃ y ∈ suffix, extend x y = t := by
    intro t ht
    by_cases he : t ∈ early
    · exact Or.inl he
    · by_cases hp : ∃ x ∈ layer, ∃ y ∈ suffix, extend x y = t
      · exact Or.inr hp
      · exfalso
        apply h
        refine ⟨t, ht, he, ?_⟩
        intro x hx y hy eq
        exact hp ⟨x, hx, y, hy, eq⟩
  have := bound extend early layer suffix targets unique cover
  exact (Nat.not_lt_of_ge this) deficit

-- The suffix factor and layer counts are native census inputs.
theorem cornerEdgeCapacity :
    916951152 + 10262879916 * 195 = 2002178534772 := by decide

theorem cornerEdgeDeficit :
    2002178534772 + 756870681228 = 2759049216000 := by decide

#print axioms bound
#print axioms uncovered
#print axioms cornerEdgeCapacity
#print axioms cornerEdgeDeficit
end Fto.Lower.LayerExtensionCapacity
