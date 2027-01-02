import GatewayPacked

/-! Reduction of the physical uniform-weight obligation to a finite packed
    code table. Completeness of the table on legal states is explicit. -/
namespace Fto.Construct23.GatewayPackedTable
open Fto Fto.Construct23.GatewayPacked Fto.Construct23.GatewayKey
open Fto.Construct23.GatewayPhysical Fto.Construct23.GatewayInventory
open Fto.Construct23.BalancedTransport
noncomputable section
open scoped Classical
set_option maxHeartbeats 30000000

private theorem sum_congr {α : Type} (rs : List α) (f g : α → Nat)
    (h : ∀ r ∈ rs, f r = g r) : total rs f = total rs g := by
  unfold total
  congr 1
  exact List.map_congr_left h

/-- Finite-table obligations suffice for physical transport. The code cover
    is required only on legal states. Equalities of labels are compared only
    for canonical codes; no assumption of a free symmetry action is made. -/
theorem from_table {ρ : Type} (codes : List Nat) (rs : List ρ)
    (u v : ρ → Nat) (word : ρ → List Move) (rename : ρ → Fin 12 → Fin 12)
    (units : ρ → Nat) (good : State → Bool) (selected : Nat → Bool)
    (row col n radius : Nat)
    (canon : ∀ z ∈ codes, canonical z)
    (src_can : ∀ r ∈ rs, canonical (u r))
    (dst_can : ∀ r ∈ rs, canonical (v r))
    (cover : ∀ x, legal x → ∃ z ∈ codes, key x = key (rep z))
    (selects : ∀ x, legal x → good x = true →
      ∀ z ∈ codes, key x = key (rep z) → selected z = true)
    (checks : ∀ r ∈ rs, check (u r) (word r) (v r) (rename r) = true)
    (lengths : ∀ r ∈ rs, (word r).length ≤ radius)
    (solves : ∀ x, legal x → good x = true → within x n)
    (out : ∀ z ∈ codes, total rs
      (fun r => if label z = label (u r) then units r else 0) = row)
    (inc : ∀ z ∈ codes, selected z = true → total rs
      (fun r => if label z = label (v r) then units r else 0) = col) :
    col * inventory.countP good ≤ row * inventory.countP
      (fun x => decide (within x (radius + n))) := by
  classical
  apply legal_gateway rs word units (fun r => rep (u r)) (fun r => rep (v r))
    good row col n radius lengths
  · intro r hr
    exact (matrix_iff _ _).mpr (endpoint _ _ _ _ (checks r hr))
  · exact solves
  · intro x hx
    obtain ⟨z,hz,he⟩ := cover x hx
    simp only [matrix_iff]
    calc
      _ = total rs (fun r => if label z = label (u r) then units r else 0) := by
        apply sum_congr
        intro r hr
        rw [he]
        simp only [canonical_key _ _ (canon z hz) (src_can r hr)]
      _ = row := out z hz
  · intro x hx hg
    obtain ⟨z,hz,he⟩ := cover x hx
    simp only [matrix_iff]
    calc
      _ = total rs (fun r => if label z = label (v r) then units r else 0) := by
        apply sum_congr
        intro r hr
        rw [he]
        simp only [canonical_key _ _ (canon z hz) (dst_can r hr)]
      _ = col := inc z hz (selects x hx hg z hz he)

#print axioms from_table
end
end Fto.Construct23.GatewayPackedTable
