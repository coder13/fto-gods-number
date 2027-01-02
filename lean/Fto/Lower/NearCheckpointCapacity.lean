import Fto.Lower.CheckpointCapacity

/-! Capacity of a finite union of checkpoint products. The concrete
centre census and its linkage to physical moves are separate obligations. -/
namespace Fto.Lower.NearCheckpointCapacity
open Fto.Lower.CheckpointCapacity

def inventory {α β γ : Type} (combine : α → β → γ) :
    List (List α × List β) → List γ
  | [] => []
  | (a,b) :: rest => products combine a b ++ inventory combine rest

def bound : List (Nat × Nat) → Nat
  | [] => 0
  | (a,b) :: rest => a*b + bound rest

theorem inventory_length {α β γ : Type} (combine : α → β → γ)
    (groups : List (List α × List β)) :
    (inventory combine groups).length =
      bound (groups.map fun g => (g.1.length, g.2.length)) := by
  induction groups with
  | nil => rfl
  | cons g gs ih =>
    rcases g with ⟨a,b⟩
    simp only [inventory, List.length_append, products_length, List.map_cons,
      bound]
    rw [ih]

theorem mem_inventory {α β γ : Type} (combine : α → β → γ)
    (groups : List (List α × List β)) (g : List α × List β) {t : γ}
    (hg : g ∈ groups) (ht : t ∈ products combine g.1 g.2) :
    t ∈ inventory combine groups := by
  induction groups with
  | nil => simp at hg
  | cons a as ih =>
    rcases List.mem_cons.mp hg with h | h
    · subst a
      exact List.mem_append.mpr (Or.inl ht)
    · exact List.mem_append.mpr (Or.inr (ih h))

/-- Distinct targets covered by any of the grouped products fit in the
sum of the individual product sizes. Overlap is allowed. -/
theorem capacity {α β γ : Type} (combine : α → β → γ)
    (groups : List (List α × List β)) (targets : List γ)
    (unique : targets.Nodup)
    (covered : ∀ t ∈ targets, ∃ g ∈ groups,
      ∃ x ∈ g.1, ∃ y ∈ g.2, combine x y = t) :
    targets.length ≤ bound (groups.map fun g => (g.1.length, g.2.length)) := by
  have sub : targets ⊆ inventory combine groups := by
    intro t ht
    obtain ⟨g, hg, x, hx, y, hy, he⟩ := covered t ht
    have hm : t ∈ products combine g.1 g.2 :=
      List.mem_flatMap.mpr ⟨x, hx, List.mem_map.mpr ⟨y, hy, he⟩⟩
    exact mem_inventory combine groups g hg hm
  have h := unique.length_le_of_subset sub
  rw [inventory_length] at h
  exact h

#print axioms capacity
end Fto.Lower.NearCheckpointCapacity
