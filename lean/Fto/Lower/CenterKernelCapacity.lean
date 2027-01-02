import Fto.Lower.CheckpointCapacity

/-! Capacity of concatenating up to two short centre-only scrambles.
The concrete inventory cardinalities are native census inputs. -/
namespace Fto.Lower.CenterKernelCapacity
open Fto.Lower.CheckpointCapacity

def inventory {α : Type} (unit : α) (mul : α → α → α)
    (a b c : List α) : List α :=
  [unit] ++ a ++ b ++ c ++ products mul a a ++
    products mul a b ++ products mul b a ++
    products mul a c ++ products mul c a ++ products mul b b ++
    products mul b c ++ products mul c b

theorem inventory_length {α : Type} (unit : α) (mul : α → α → α)
    (a b c : List α) (ha : a.length = 5136)
    (hb : b.length = 6736) (hc : c.length = 93084) :
    (inventory unit mul a b c).length = 2351235837 := by
  simp only [inventory, List.length_append, List.length_cons, List.length_nil,
    products_length, ha, hb, hc]

/-- Any nodup target set covered by these products satisfies the census cap.
Here a, b, c represent actions of minimum costs 10, 11 and 12 respectively.
Two cost-12 actions exceed the budget. -/
theorem capacity {α : Type} (unit : α) (mul : α → α → α)
    (a b c targets : List α) (ha : a.length = 5136)
    (hb : b.length = 6736) (hc : c.length = 93084)
    (unique : targets.Nodup)
    (cover : targets ⊆ inventory unit mul a b c) :
    targets.length ≤ 2351235837 := by
  have h := unique.length_le_of_subset cover
  rw [inventory_length unit mul a b c ha hb hc] at h
  exact h

theorem deficit : 2351235837 < 136604160000 := by decide

#print axioms inventory_length
#print axioms capacity
#print axioms deficit
end Fto.Lower.CenterKernelCapacity
