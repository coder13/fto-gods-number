import GatewayPhysical
import Fto.Lower.LegalCoordinates

/-! A logical inventory of all legal physical states. Its construction is
    deliberately noncomputable and is not a practical enumeration. -/
namespace Fto.Construct23.GatewayInventory
open Fto Fto.Lower.LegalCoordinates Fto.Construct23.GatewayPhysical
open Fto.Construct23.GatewayKey Fto.Construct23.BalancedTransport
noncomputable section
open scoped Classical
set_option maxHeartbeats 30000000

private def pairs {α β : Type} (as : List α) (bs : List β) : List (α × β) :=
  as.flatMap fun a => bs.map fun b => (a,b)

private theorem pairs_complete {α β : Type} (as : List α) (bs : List β)
    (a : α) (b : β) (ha : a ∈ as) (hb : b ∈ bs) : (a,b) ∈ pairs as bs := by
  exact List.mem_flatMap.mpr ⟨a,ha,List.mem_map.mpr ⟨b,hb,rfl⟩⟩

private def coords : List Coordinate :=
  pairs (List.finRange _) (pairs (List.finRange _) (pairs (List.finRange _) (List.finRange _)))

private theorem coords_complete (k : Coordinate) : k ∈ coords := by
  rcases k with ⟨a,b,c,d⟩
  exact pairs_complete _ _ _ _ (List.mem_finRange a)
    (pairs_complete _ _ _ _ (List.mem_finRange b)
      (pairs_complete _ _ _ _ (List.mem_finRange c) (List.mem_finRange d)))

private def unique {α : Type} : List α → List α
  | [] => []
  | a :: as => if a ∈ as then unique as else a :: unique as

private theorem mem_unique {α : Type} (x : α) (xs : List α) :
    x ∈ unique xs ↔ x ∈ xs := by
  induction xs with
  | nil => rfl
  | cons a as ih =>
    by_cases h : a ∈ as
    · simp [unique, h, ih]; intro e; subst x; exact h
    · simp [unique, h, ih]

private theorem nodup_unique {α : Type} (xs : List α) : (unique xs).Nodup := by
  induction xs with
  | nil => simp [unique]
  | cons a as ih =>
    by_cases h : a ∈ as
    · simpa [unique, h] using ih
    · rw [unique, if_neg h]
      exact List.nodup_cons.mpr ⟨fun ha => h ((mem_unique _ _).mp ha), ih⟩

def inventory : List State :=
  unique ((coords.map representative).filter fun s => decide (legal s))

theorem inventory_nodup : inventory.Nodup := nodup_unique _

theorem inventory_mem (s : State) : s ∈ inventory ↔ legal s := by
  constructor
  · intro h
    have h' := (mem_unique _ _).mp h
    exact of_decide_eq_true (List.mem_filter.mp h').2
  · intro hs
    apply (mem_unique _ _).mpr
    apply List.mem_filter.mpr
    refine ⟨List.mem_map.mpr ?_, decide_eq_true hs⟩
    exact ⟨coordinates ⟨s,hs⟩,coords_complete _,representative_coordinates _⟩

theorem inventory_closed (s : State) (hs : s ∈ inventory) (w : List Move) :
    run s w ∈ inventory := (inventory_mem _).mpr (legal_run ((inventory_mem _).mp hs) w)

/-- The numerical table obligations suffice on the actual legal inventory.
    The inventory is only a proof device. -/
theorem legal_gateway {ρ : Type} (rs : List ρ) (word : ρ → List Move)
    (units : ρ → Nat) (src dst : ρ → State) (good : State → Bool)
    (row col n radius : Nat)
    (lengths : ∀ r ∈ rs, (word r).length ≤ radius)
    (endpoints : ∀ r ∈ rs, matrix (run (src r) (word r)) = matrix (dst r))
    (solves : ∀ y, legal y → good y = true → within y n)
    (outgoing : ∀ x, legal x →
      total rs (fun r => if matrix x = matrix (src r) then units r else 0) = row)
    (incoming : ∀ x, legal x → good x = true →
      total rs (fun r => if matrix x = matrix (dst r) then units r else 0) = col) :
    col * inventory.countP good ≤ row * inventory.countP
      (fun x => decide (within x (radius + n))) := by
  apply gateway_matrix inventory inventory_nodup inventory_closed rs word units src dst good
    row col n radius lengths endpoints
  · exact fun y hy => solves y ((inventory_mem _).mp hy)
  · exact fun x hx => outgoing x ((inventory_mem _).mp hx)
  · exact fun x hx => incoming x ((inventory_mem _).mp hx)

#print axioms inventory_mem
#print axioms legal_gateway
end
end Fto.Construct23.GatewayInventory
