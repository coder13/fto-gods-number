import Fto.Lower.NearExpanded
namespace Fto.Lower.NearRectangle.Expanded
open CheckerRectangle BlockLadder BlockRelabel

theorem owned (l : List Input) (x : Nat) (h : area l x) :
    ∃ t, region t x ∧ signature t.val ∈ l.map label := by
  obtain ⟨i,hi,t,ht,u⟩ := h
  refine ⟨t,u.1,List.mem_map.mpr ⟨i,hi,?_⟩⟩
  obtain ⟨w,ew,_,hw⟩ := ht
  have pathEq : ∀ a, Algebra.eWord (path a) = a := by decide +kernel
  rw [← hw]
  exact (signatureRow (rowSame _ (ew.trans (pathEq i.a).symm))).symm

theorem sepExtra (x : Nat) (h : combined x) (g : area extra x) : False := by
  obtain ⟨t,q,ht⟩ := owned _ _ g
  obtain ⟨ds,rest,sep⟩ := List.nodup_append.mp distinctExtra
  rcases h with p|p
  · obtain ⟨s,hs,a⟩ := p
    obtain ⟨l,_,_,mem,e⟩ := Trim.collect Trim.rows ds
    exact sep _ (e s ((mem s).mpr hs)).1 _ (List.mem_append.mpr (Or.inr ht))
      (preserved ((overlap s t).mp ⟨x,a,q⟩)).symm
  · obtain ⟨s,a,hs⟩ := owned _ _ p
    exact (List.nodup_append.mp rest).2.2 _ hs _ ht
      (preserved ((overlap s t).mp ⟨x,a,q⟩)).symm

def covered : RegionMass.Region := fun x => combined x ∨ area extra x

theorem resultAll : RegionMass.HasMass covered 75326123587488 ∧ RegionMass.Sound covered 23 := by
  refine ⟨RegionMass.disjoint total.1 extraResult.1 sepExtra,?_⟩
  intro x h
  exact h.elim (total.2 x) (extraResult.2 x)

theorem remainderAll : RegionMass.HasMass (fun n => RegionMass.domain n ∧ ¬covered n)
    31408133303868756412512 := (RegionMass.residual resultAll.1 resultAll.2).1

open LegalCoordinates LegalSymmetrySchedule in
theorem remainingObligation : upper 23 ↔
    ∀ s : Position, ¬covered (rank (RotationPopulation.normalize s)) → within s.val 23 := by
  constructor
  · exact fun h s _ => h _ s.property
  · intro h s hs
    let t : Position := ⟨s,hs⟩
    by_cases a : covered (rank (RotationPopulation.normalize t))
    · obtain ⟨i,e,w⟩ := resultAll.2 _ a
      rw [rank_injective e] at w
      exact (NativeRotation.within_rotation _ t.val 23).mp w
    · exact h t a

#print axioms remainingObligation
#print axioms resultAll
#print axioms remainderAll
end Fto.Lower.NearRectangle.Expanded
