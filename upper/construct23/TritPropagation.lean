import TritOwnership
import OrbitMaximum

/-! Price one translated trit layer as a physical row, then propagate its
whole witness through an edge-orbit walk. -/
namespace Fto.Construct23.TritPropagation
open Fto
open TritOwnership
open OrbitMaximum

theorem shifted_row {K : Type} (a : Slices K) (t : Fin 81) (w : List Move)
    (n : Nat)
    (cost : ∀ k, k ∈ a.blocks → ∀ s ∈ a.slice t k, within (run s (word t)) n)
    (legalRow : ∀ s ∈ a.shiftedLayer t w, legal s) :
    NativeEdge.geometry.row (NativeEdge.read (run (run a.base (word t)) w))
      (n + w.length) (a.layer t).length := by
  obtain ⟨nd, size, edge⟩ := a.shiftedLayer_spec t w
  refine ⟨a.shiftedLayer t w, nd, ?_, ?_⟩
  · exact Nat.le_of_eq size.symm
  intro s hs
  refine ⟨legalRow s hs, a.shiftedLayer_covered t w n cost s hs, ?_⟩
  funext i
  exact edge s hs _ (Physical.ProductGraph.EdgeSites.isEdge i)

theorem shifted_walk {K : Type} (a : Slices K) (t : Fin 81) (w : List Move)
    (n : Nat)
    (cost : ∀ k, k ∈ a.blocks → ∀ s ∈ a.slice t k, within (run s (word t)) n)
    (legalRow : ∀ s ∈ a.shiftedLayer t w, legal s)
    {v : NativeEdge.Edge → Prop} {q : Nat}
    (path : NativeEdge.geometry.Walk
      (NativeEdge.vertex (NativeEdge.read (run (run a.base (word t)) w))) v q) :
    NativeEdge.geometry.atVertex v ((n + w.length) + q) (a.layer t).length := by
  apply Geometry.walk _ _ path
  exact ⟨_, rfl, shifted_row a t w n cost legalRow⟩

#print axioms shifted_row
#print axioms shifted_walk
end Fto.Construct23.TritPropagation
