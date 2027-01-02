import Fiber12Veto
import ProjectedTargetCapacity

/-! Complete five-turn-head capacity veto on the actual slice-12 fiber.
    Unlike the pinned-source filter this permits every head of length ≤ 5. -/
namespace Fto.Construct23.Fiber12Capacity
open Fto Fto.Algebra Fto.Construct23.CenterFiberGeneral
open Fto.Construct23.Fiber12Scope Fto.Construct23.ProjectedTarget
open Fto.Construct23.ProjectedPalette Fto.Construct23.BOrbitForest
open Fto.Construct23.FullBPhysical Fto.Construct23.ProjectedTargetCapacity
open Fto.Construct23.SymmetryLegalTransfer Fto.Construct23.ProjectedHead

noncomputable section
set_option maxHeartbeats 4000000
set_option maxRecDepth 100000

private def index (n : Fin 2759049216000) : CenterFixedFiber.Index :=
  (⟨n.val / 11520, by have := n.isLt; omega⟩,
   ⟨n.val % 11520, by omega⟩)

private theorem index_inj : Function.Injective index := by
  intro a b h
  have h₁ : a.val / 11520 = b.val / 11520 := congrArg (fun p => p.1.val) h
  have h₂ : a.val % 11520 = b.val % 11520 := congrArg (fun p => p.2.val) h
  apply Fin.ext
  omega

/-- No selector-independent filtering or source pricing can rescue this
    particular fixed-access grammar, even with all five-turn heads allowed.
    The hypothesis permits every B action of cost at most eleven. -/
theorem no_five_head_fiber_supply :
    ¬ (∀ t : Fiber ⟨target, target_scope.1⟩,
       ∃ w : List Move, w.length ≤ 5 ∧ radius (run frame w) (decode t.val.val) 11) := by
  intro supply
  let f := Classical.choose fiber_scope
  have hf : Function.Injective f := (Classical.choose_spec fiber_scope).1
  let g (n : Fin 2759049216000) : State := (f (index n)).val.val
  have hg : Function.Injective g := by
    intro a b hab
    apply index_inj
    apply hf
    exact Subtype.ext (Subtype.ext hab)
  let xs := (List.finRange 2759049216000).map g
  have hn : xs.Nodup := by
    apply List.pairwise_map.mpr
    exact (List.nodup_finRange _).imp (fun h e => h (hg e))
  have hl : xs.length = 2759049216000 := by
    simp only [xs, List.length_map, List.length_finRange]
  have sub : xs ⊆ candidates := by
    intro t ht
    obtain ⟨n,_,hn⟩ := List.mem_map.mp ht
    subst t
    have ht : legal (g n) := (f (index n)).val.property
    obtain ⟨w,hw,v,hv,_,he⟩ := supply (f (index n))
    have hs : legal (run frame w) := legal_run (goal_legal (show goal frame from ⟨3,rfl⟩)) w
    have hit : decode (g n) ∈ BOrbitForest.inventory (run frame w) :=
      (inventory_mem hs _).2 ⟨v,hv,he⟩
    change g n ∈ (words 5).flatMap (fun w => (BOrbitForest.inventory (run frame w)).map encode)
    have hm : g n ∈ (BOrbitForest.inventory (run frame w)).map encode :=
      List.mem_map.mpr ⟨decode (g n),hit,encode_decode ht⟩
    exact List.mem_flatMap.mpr ⟨w,words_complete w 5 hw,hm⟩
  have bound := hn.length_le_of_subset sub
  rw [hl, candidates_length] at bound
  omega

#print axioms no_five_head_fiber_supply
end
end Fto.Construct23.Fiber12Capacity
