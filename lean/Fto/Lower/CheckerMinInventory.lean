import Std

/-! Capacity bound for a union of fibres with two independent inventories. -/
namespace Fto.Lower.CheckerMinInventory

def selected {T : Type} (p : List T × List T) : List T :=
  if p.1.length ≤ p.2.length then p.1 else p.2

theorem selected_length {T : Type} (p : List T × List T) :
    (selected p).length = min p.1.length p.2.length := by
  unfold selected
  split <;> rename_i h
  · exact (Nat.min_eq_left h).symm
  · exact (Nat.min_eq_right (Nat.le_of_lt (Nat.lt_of_not_ge h))).symm

theorem mem_selected {T : Type} (p : List T × List T) {t : T}
    (h : t ∈ p.1 ∧ t ∈ p.2) : t ∈ selected p := by
  unfold selected
  split
  · exact h.1
  · exact h.2

def inventory {T : Type} (groups : List (List T × List T)) : List T :=
  groups.flatMap selected

def capacity {T : Type} (groups : List (List T × List T)) : Nat :=
  (groups.map fun p => min p.1.length p.2.length).sum

theorem inventory_length {T : Type} (groups : List (List T × List T)) :
    (inventory groups).length = capacity groups := by
  induction groups with
  | nil => rfl
  | cons p ps ih =>
    change (selected p ++ inventory ps).length =
      min p.1.length p.2.length + capacity ps
    rw [List.length_append, selected_length, ih]

/-- A target belongs to both lists in its fibre. Selecting the smaller
inventory in each fibre gives a bound even when fibres overlap. -/
theorem bound {T : Type} (groups : List (List T × List T))
    (targets : List T) (unique : targets.Nodup)
    (covered : ∀ t ∈ targets, ∃ p ∈ groups, t ∈ p.1 ∧ t ∈ p.2) :
    targets.length ≤ capacity groups := by
  have sub : targets ⊆ inventory groups := by
    intro t ht
    obtain ⟨p, hp, h⟩ := covered t ht
    exact List.mem_flatMap.mpr ⟨p, hp, mem_selected p h⟩
  simpa only [inventory_length] using unique.length_le_of_subset sub

#print axioms bound
end Fto.Lower.CheckerMinInventory
