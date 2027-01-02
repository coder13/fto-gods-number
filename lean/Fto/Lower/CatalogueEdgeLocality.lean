import Fto.Lower.CatalogueStripeUpper

/-! Reduce compressed-catalogue coverage to edge-only evidence.
Symmetries preserve the edge sites and their colour action is pointwise. -/
namespace Fto.Lower.CatalogueEdgeLocality
open Fto Fto.Lower.LegalCoordinates Fto.Lower.CatalogueStripeUpper

def image (x : Position) (a : Symmetry.Index) : Position :=
  ⟨Symmetry.act a x.val, LegalOrbitSchedule.image_legal x.property a⟩

theorem edgeOf_eq_iff (x y : Position) :
    edgeOf x = edgeOf y ↔ LegalEdges.row x.val = LegalEdges.row y.val := by
  constructor
  · intro h
    exact funext (LegalCoordinates.edgeRank_eq x.property y.property h)
  · intro h
    have hn : edgeName x.val x.property = edgeName y.val y.property := by
      funext i
      apply Fin.ext
      change LegalEdges.row x.val i - 24 = LegalEdges.row y.val i - 24
      rw [h]
    unfold edgeOf edgeRank
    apply Fin.ext
    change PermutationIndex.rank _ (List.ofFn (edgeName x.val x.property)) =
      PermutationIndex.rank _ (List.ofFn (edgeName y.val y.property))
    rw [hn]

private theorem edge_pos_range : ∀ (r : Fin 12) (c : Fin 48) (i : Fin 12),
    24 ≤ (Symmetry.pos (r,c) (LegalEdges.site i)).val ∧
    (Symmetry.pos (r,c) (LegalEdges.site i)).val < 36 := by
  decide +kernel

/-- The transformed edge coordinate depends only on the original edges. -/
theorem image_edge_eq {x y : Position} (h : edgeOf x = edgeOf y)
    (a : Symmetry.Index) : edgeOf (image x a) = edgeOf (image y a) := by
  apply (edgeOf_eq_iff _ _).mpr
  have hr := (edgeOf_eq_iff x y).mp h
  funext i
  have hi : 24 ≤ (Symmetry.pos a (LegalEdges.site i)).val ∧
      (Symmetry.pos a (LegalEdges.site i)).val < 36 := edge_pos_range a.1 a.2 i
  let j : Fin 12 := ⟨(Symmetry.pos a (LegalEdges.site i)).val - 24, by omega⟩
  have hj : LegalEdges.site j = Symmetry.pos a (LegalEdges.site i) := by
    apply Fin.ext
    change 24 + ((Symmetry.pos a (LegalEdges.site i)).val - 24) = _
    omega
  change Symmetry.col a (x.val (Symmetry.pos a (LegalEdges.site i))) =
    Symmetry.col a (y.val (Symmetry.pos a (LegalEdges.site i)))
  rw [← hj]
  exact congrArg (Symmetry.col a) (congrFun hr j)

/-- A catalogue can be checked on one legal representative per occupied
edge rank. The same action then transports every state with that edge. -/
theorem covers_of_edge_representatives (cat : Catalogue)
    (check : ∀ r : EdgeRank, (h : ∃ x : Position, edgeOf x = r) →
      ∃ a e, edgeOf (image (Classical.choose h) a) = cat e) :
    Covers cat := by
  intro x
  let h : ∃ y : Position, edgeOf y = edgeOf x := ⟨x,rfl⟩
  obtain ⟨a,e,he⟩ := check (edgeOf x) h
  refine ⟨a,e,?_⟩
  have hx : edgeOf x = edgeOf (Classical.choose h) := (Classical.choose_spec h).symm
  exact (image_edge_eq hx a).trans he

#print axioms image_edge_eq
#print axioms covers_of_edge_representatives
end Fto.Lower.CatalogueEdgeLocality
