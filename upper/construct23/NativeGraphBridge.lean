import OrbitMaximum
import NativeGraphSample

/-! The sampled archived arcs satisfy the indexed geometry interface. -/
namespace Fto.Construct23.NativeGraphBridge
open Fto OrbitMaximum NativeGraphSample
open Physical.ProductGraph

private def naturalIndex (j : Fin 12) : Fin 12 :=
  Fin.ofNat 12 ((EdgeSites.site j).val - 24)

private theorem site_bridge : ∀ j, site (naturalIndex j) = EdgeSites.site j := by
  decide +kernel

def targetRow (i : Fin 6) (a : Fin 16) : NativeEdge.Edge :=
  fun j => dest i a (naturalIndex j)

/-- The actual move followed by its recorded symmetry aligns the entire
    native edge row. This is the endpoint hypothesis of `indexed_sound`. -/
theorem aligned (i : Fin 6) (a : Fin 16) (s : State) (hs : bounded s)
    (h : ∀ j, s (site j) = source i j) :
    NativeEdge.vertex (NativeEdge.read (step s (move a))) =
      NativeEdge.vertex (targetRow i a) := by
  have hr : NativeEdge.read (Symmetry.act (sym i a) (step s (move a))) = targetRow i a := by
    funext j
    change Symmetry.act (sym i a) (step s (move a)) (EdgeSites.site j) = dest i a (naturalIndex j)
    rw [← site_bridge j]
    exact replay i a s h (naturalIndex j)
  rw [NativeEdge.vertex_image _ (bounded_step hs _) (sym i a), hr]

#print axioms aligned
end Fto.Construct23.NativeGraphBridge
