import Std

/-! A capacity cut for overlapping target inventories. The target list is
noduplicated. Every target in the cut has both owners among the selected
owners. A certificate must be provided by one of its two owners. -/
namespace Fto.Lower.OwnerCapacityCut

def inventory {O T : Type} (owners : List O) (receipts : O → List T) :
    List T := owners.flatMap receipts

theorem cut_bound {A B T : Type}
    (targets : List T) (a : T → A) (b : T → B)
    (ia : List A) (ib : List B)
    (ra : A → List T) (rb : B → List T)
    (unique : targets.Nodup)
    (owners : ∀ t ∈ targets, a t ∈ ia ∧ b t ∈ ib)
    (proven : ∀ t ∈ targets, t ∈ ra (a t) ∨ t ∈ rb (b t)) :
    targets.length ≤ (inventory ia ra).length + (inventory ib rb).length := by
  have sub : targets ⊆ inventory ia ra ++ inventory ib rb := by
    intro t ht
    obtain ⟨ha, hb⟩ := owners t ht
    rcases proven t ht with h | h
    · exact List.mem_append.mpr (Or.inl (List.mem_flatMap.mpr ⟨a t, ha, h⟩))
    · exact List.mem_append.mpr (Or.inr (List.mem_flatMap.mpr ⟨b t, hb, h⟩))
  simpa using unique.length_le_of_subset sub

theorem missing {A B T : Type} [DecidableEq T]
    (targets : List T) (a : T → A) (b : T → B)
    (ia : List A) (ib : List B) (ra : A → List T) (rb : B → List T)
    (unique : targets.Nodup)
    (owners : ∀ t ∈ targets, a t ∈ ia ∧ b t ∈ ib)
    (small : (inventory ia ra).length + (inventory ib rb).length < targets.length) :
    ∃ t ∈ targets, t ∉ ra (a t) ∧ t ∉ rb (b t) := by
  classical
  apply Classical.byContradiction
  intro h
  have all : ∀ t ∈ targets, t ∈ ra (a t) ∨ t ∈ rb (b t) := by
    intro t ht
    by_cases ha : t ∈ ra (a t)
    · exact Or.inl ha
    · right
      apply Classical.byContradiction
      intro hb
      exact h ⟨t, ht, ha, hb⟩
  exact Nat.not_lt_of_ge (cut_bound targets a b ia ib ra rb unique owners all) small

#print axioms cut_bound
#print axioms missing
end Fto.Lower.OwnerCapacityCut
