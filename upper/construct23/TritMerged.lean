import TritOwnership
import ArrivalUnion

/-! Merge priced arrivals on full physical states before assigning a block
    key. Equal block keys alone do not imply equal priced slices. -/
namespace Fto.Construct23.TritMerged
open Fto TritOwnership
noncomputable section
attribute [local instance] Classical.propDecidable
local instance : DecidableEq State := by classical exact inferInstance
open ArrivalUnion

structure Feed (K : Type) (n : Nat) where
  blocks : List K
  unique : blocks.Nodup
  base : State
  key : State → K
  offers : Fin 81 → List (List State)
  distinct : ∀ t xs, xs ∈ offers t → xs.Nodup
  edge : ∀ t xs, xs ∈ offers t → ∀ s ∈ xs,
    Priced.agree s (run base (word t))
  key_mem : ∀ t xs, xs ∈ offers t → ∀ s ∈ xs, key (Priced.pull t s) ∈ blocks
  legal_offer : ∀ t xs, xs ∈ offers t → ∀ s ∈ xs, legal s
  cost : ∀ t xs, xs ∈ offers t → ∀ s ∈ xs, within s n
  base_inj : ∀ i j, Projection.edge i → Projection.edge j → base i = base j → i = j

namespace Feed
variable {K : Type} {n : Nat} (a : Feed K n) [DecidableEq K]

def merged (t : Fin 81) : List State := ExactUnion.collect (a.offers t)

def target (t : Fin 81) (k : K) : List State :=
  (a.merged t).filter fun s => decide (a.key (Priced.pull t s) = k)

omit [DecidableEq K] in
theorem mem_merged (t : Fin 81) (s : State) :
    s ∈ a.merged t ↔ ∃ xs ∈ a.offers t, s ∈ xs :=
  ExactUnion.mem_collect s _

theorem mem_target (t : Fin 81) (k : K) (s : State) :
    s ∈ a.target t k ↔ (∃ xs ∈ a.offers t, s ∈ xs) ∧ a.key (Priced.pull t s) = k := by
  simp only [target, List.mem_filter, decide_eq_true_eq, a.mem_merged]

theorem exact_union (t : Fin 81) (s : State) :
    (∃ k ∈ a.blocks, s ∈ a.target t k) ↔ ∃ xs ∈ a.offers t, s ∈ xs := by
  constructor
  · rintro ⟨k, _, h⟩
    exact ((a.mem_target t k s).1 h).1
  · intro h
    obtain ⟨xs, hx, hs⟩ := h
    exact ⟨_, a.key_mem t xs hx s hs, (a.mem_target t _ s).2 ⟨⟨xs, hx, hs⟩, rfl⟩⟩

-- On one normalized block the remaining holes are exactly the
-- intersection of the holes of every offer, including partially
-- overlapping offers with the same key.
theorem hole_iff (t : Fin 81) (k : K) (s : State)
    (hk : a.key (Priced.pull t s) = k) :
    s ∉ a.target t k ↔ ∀ xs ∈ a.offers t, s ∉ xs := by
  rw [a.mem_target]
  constructor
  · intro h xs hx hs
    exact h ⟨⟨xs, hx, hs⟩, hk⟩
  · intro h hs
    obtain ⟨⟨xs, hx, hv⟩, _⟩ := hs
    exact h xs hx hv

theorem complete_block (t : Fin 81) (k : K)
    (noHole : ∀ s, legal s → Priced.agree s (run a.base (word t)) →
      a.key (Priced.pull t s) = k → ¬ (∀ xs ∈ a.offers t, s ∉ xs)) :
    ∀ s, legal s → Priced.agree s (run a.base (word t)) →
      a.key (Priced.pull t s) = k → s ∈ a.target t k ∧ within s n := by
  intro s hl he hk
  have hs : s ∈ a.target t k := by
    by_cases hm : s ∈ a.target t k
    · exact hm
    · exact False.elim (noHole s hl he hk ((a.hole_iff t k s hk).1 hm))
  obtain ⟨⟨xs, hx, hv⟩, _⟩ := (a.mem_target t k s).1 hs
  exact ⟨hs, a.cost t xs hx s hv⟩

def priced : Priced.Targets K where
  blocks := a.blocks
  unique := a.unique
  base := a.base
  key := a.key
  target := a.target
  edge := by
    intro t k hk s hs
    obtain ⟨⟨xs, hx, hs⟩, _⟩ := (a.mem_target t k s).1 hs
    exact a.edge t xs hx s hs
  owner := by
    intro t k hk s hs
    exact ((a.mem_target t k s).1 hs).2
  distinct := by
    intro t k hk
    apply ExactUnion.filter_nd
    exact ExactUnion.collect_nd _ (a.distinct t)
  base_inj := a.base_inj

theorem priced_cost (t : Fin 81) (k : K) (_hk : k ∈ a.blocks)
    (s : State) (hs : s ∈ a.target t k) : within s n := by
  obtain ⟨⟨xs, hx, hs⟩, _⟩ := (a.mem_target t k s).1 hs
  exact a.cost t xs hx s hs

theorem target_legal (t : Fin 81) (k : K) (s : State)
    (hs : s ∈ a.target t k) : legal s := by
  obtain ⟨⟨xs, hx, hv⟩, _⟩ := (a.mem_target t k s).1 hs
  exact a.legal_offer t xs hx s hv

theorem certified : ((List.finRange 81).flatMap fun t => a.blocks.flatMap (a.target t)).Nodup ∧
    ∀ s ∈ ((List.finRange 81).flatMap fun t => a.blocks.flatMap (a.target t)), within s n :=
  ⟨a.priced.target_union_nd, a.priced.target_covered n a.priced_cost⟩

theorem certified_membership (s : State) :
    s ∈ ((List.finRange 81).flatMap fun t => a.blocks.flatMap (a.target t)) ↔
      ∃ t, ∃ xs ∈ a.offers t, s ∈ xs := by
  constructor
  · intro h
    obtain ⟨t, ht, h⟩ := List.mem_flatMap.mp h
    exact ⟨t, (a.exact_union t s).1 (List.mem_flatMap.mp h)⟩
  · rintro ⟨t, h⟩
    apply List.mem_flatMap.mpr
    exact ⟨t, List.mem_finRange t, List.mem_flatMap.mpr ((a.exact_union t s).2 h)⟩
end Feed

#print axioms Feed.certified
#print axioms Feed.certified_membership
#print axioms Feed.complete_block
end
end Fto.Construct23.TritMerged
