import OrbitInventory215
import Fto.NineIndex.Inverse

/-! Discharge the shell injectivity premise with the existing inverse codec. -/
namespace Fto.Construct23.PhysicalOrbit215
open Fto Fto.Construct23.Family215 Fto.Construct23.CheckerSideSwap
open Fto.Construct23.OrbitInventory215 Fto.Lower.FamilyRewrite
noncomputable section
open scoped Classical

theorem physical_inventory (s : State) (hs : legal s) :
    (inventory s).length = 933120 ∧ (inventory s).Nodup ∧
      ∀ t, t ∈ inventory s ↔ BReach s t :=
  ⟨inventory_length s, inventory_nodup hs Fto.NineIndex.hd, inventory_mem hs⟩

theorem physical_perm (s : State) (hs : legal s)
    (w : List Move) (hw : ∀ m ∈ w, onB m) :
    ((inventory s).map (fun t => run t w)).Perm (inventory s) :=
  inventory_perm hs Fto.NineIndex.hd w hw

theorem physical_uniform {s a b : State} (hs : legal s)
    (side : Site → Prop)
    (closed : ∀ m, onB m → ∀ i, side i → side (src m i))
    (hab : BReach a b) :
    (inventory s).countP (fun t => decide (ProjectionUniform.agrees side t a)) =
      (inventory s).countP (fun t => decide (ProjectionUniform.agrees side t b)) :=
  uniform_side hs Fto.NineIndex.hd side closed hab

/-- Transport a projected fibre when its representative matches only
    on the selected sites. No equality of the remaining sites is needed. -/
theorem projected_uniform {s a b : State} (hs : legal s)
    (side : Site → Prop)
    (closed : ∀ m, onB m → ∀ i, side i → side (src m i))
    (w : List Move) (hw : ∀ m ∈ w, onB m)
    (hab : ProjectionUniform.agrees side (run a w) b) :
    (inventory s).countP (fun t => decide (ProjectionUniform.agrees side t a)) =
      (inventory s).countP (fun t => decide (ProjectionUniform.agrees side t b)) := by
  have h := physical_uniform hs side closed (show BReach a (run a w) from ⟨w,hw,rfl⟩)
  apply h.trans
  apply List.countP_congr
  intro t ht
  simp only [decide_eq_true_eq]
  exact ⟨fun e i hi => (e i hi).trans (hab i hi),
    fun e i hi => (e i hi).trans (hab i hi).symm⟩

/-- All realizable joint center fibres have the same cardinality,
    including repeated-color patterns with nontrivial stabilizers. -/
theorem joint_uniform {s a b : State} (hs : legal s)
    (u v : List Move) (hu : ∀ m ∈ u, onB m) (hv : ∀ m ∈ v, onB m)
    (h0 : ProjectionUniform.agrees side0 (run a u) b)
    (h1 : ProjectionUniform.agrees side1 (run a v) b) :
    (inventory s).countP (fun t => decide (ProjectionUniform.agrees ProjectionUniform.bothSides t a)) =
      (inventory s).countP (fun t => decide (ProjectionUniform.agrees ProjectionUniform.bothSides t b)) := by
  obtain ⟨w,hw,_,ha,hb⟩ := ProjectionUniform.mix_native a u v hu hv
  apply projected_uniform hs _ ProjectionUniform.both_closed w hw
  apply (ProjectionUniform.agrees_both _ _).mpr
  exact ⟨fun i hi => (ha i hi).trans (h0 i hi),
    fun i hi => (hb i hi).trans (h1 i hi)⟩

#print axioms joint_uniform
#print axioms physical_inventory
#print axioms physical_perm
#print axioms physical_uniform
end
end Fto.Construct23.PhysicalOrbit215
