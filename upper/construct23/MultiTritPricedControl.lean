import MultiTritPriced

/-! Physical control for one-turn exits at two distinct paired frames. -/
namespace Fto.Construct23.MultiTritPricedControl
open Fto Fto.Construct23.MultiTritSymmetry Fto.Construct23.MultiTritPriced

def cheap (i : Fin 2) : Family := if i.val = 0 then .inl 56 else .inl 63

theorem cheap_price : ∀ i : Fin 2, price (cheap i) = 17 := by
  decide +kernel

def pick (i : Fin 2) : Symmetry.Index × Family :=
  if i.val = 0 then ((8,9), .inl 56) else ((6,8), .inl 56)

def exitWord (i : Fin 2) : List Move := if i.val = 0 then [0] else [6]

private theorem separate : Function.Injective (fun i =>
    afterEdges (exitWord i) (edgeImage (pick i).1 (signature (pick i).2))) := by
  have h : ∀ i j : Fin 2,
      afterEdges (exitWord i) (edgeImage (pick i).1 (signature (pick i).2)) 5 =
        afterEdges (exitWord j) (edgeImage (pick j).1 (signature (pick j).2)) 5 → i = j := by
    decide +kernel
  intro i j hij
  exact h i j (congrFun hij 5)

theorem distinct : Function.Injective (endpoint pick exitWord) :=
  endpoint_injective pick exitWord separate

theorem bounded (z : Fin 2 × Shell.Index) :
    legal (endpoint pick exitWord z) ∧ within (endpoint pick exitWord z) 18 := by
  have h := endpoint_spec pick exitWord z
  have hc : price (pick z.1).2 + (exitWord z.1).length = 18 := by
    cases z with
    | mk i c =>
      have : ∀ j : Fin 2, price (pick j).2 + (exitWord j).length = 18 := by
        decide +kernel
      exact this i
  exact ⟨h.1, hc ▸ h.2⟩

#print axioms distinct
#print axioms bounded
#print axioms cheap_price
end Fto.Construct23.MultiTritPricedControl
