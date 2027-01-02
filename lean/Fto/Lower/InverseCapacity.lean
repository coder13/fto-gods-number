import Std

/-! A finite-list capacity lemma for state-level inverse transport.
All distinct inverse candidates sharing a projection must be reached by
actions fixing that projection if they belong to a single symmetry orbit. -/
namespace Fto.InverseCapacity

theorem length_bound {A B : Type} (actions : List A) (candidates : List B)
    (image : A → B) (eligible : A → Bool)
    (distinct : candidates.Nodup)
    (cover : ∀ y ∈ candidates, ∃ a ∈ actions, eligible a = true ∧ image a = y) :
    candidates.length ≤ (actions.filter eligible).length := by
  have sub : candidates ⊆ (actions.filter eligible).map image := by
    intro y hy
    obtain ⟨a, ha, he, hi⟩ := cover y hy
    exact List.mem_map.mpr ⟨a, List.mem_filter.mpr ⟨ha, he⟩, hi⟩
  have h := distinct.length_le_of_subset sub
  simpa only [List.length_map] using h

/-- A proposed single-orbit interpretation fails when there are more
distinct inverse candidates than eligible actions. -/
theorem obstruction {A B : Type} (actions : List A) (candidates : List B)
    (image : A → B) (eligible : A → Bool) (distinct : candidates.Nodup)
    (tooMany : (actions.filter eligible).length < candidates.length) :
    ¬ (∀ y ∈ candidates, ∃ a ∈ actions, eligible a = true ∧ image a = y) := by
  intro cover
  exact Nat.not_lt_of_ge (length_bound actions candidates image eligible distinct cover) tooMany

#print axioms length_bound
#print axioms obstruction
end Fto.InverseCapacity
