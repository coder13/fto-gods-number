import Fto.Lower.NearExpandedUnion
import Fto.Lower.NearReverseData

namespace Fto.Lower.NearReverse
open NearRectangle NearRectangle.Expanded CheckerRectangle BlockLadder BlockRelabel
set_option maxRecDepth 65000
set_option maxHeartbeats 8000000

def prior := old ++ (fresh ++ extra.map label)

theorem distinctAll : (prior ++ selected.map label).Nodup := by
  unfold prior
  rw [labelled,checked]
  apply ((perm 7100 old (fresh ++ labels)).append_right stamps).nodup_iff.mp
  apply (perm 10000 (combine 7100 old (fresh ++ labels)) stamps).nodup_iff.mp
  apply (strict _ ?_).imp (fun e => Nat.ne_of_lt e)
  decide +kernel

theorem ownedPrior (x : Nat) (h : Expanded.covered x) :
    ∃ t, region t x ∧ signature t.val ∈ prior := by
  rcases h with (p|p)|p
  · obtain ⟨t,ht,g⟩ := p
    obtain ⟨l,_,_,mem,f⟩ := Trim.collect Trim.rows (List.nodup_append.mp distinctExtra).1
    exact ⟨t,g,List.mem_append.mpr (Or.inl (f t ((mem t).mpr ht)).1)⟩
  · obtain ⟨t,g,f⟩ := owned _ _ p
    exact ⟨t,g,List.mem_append.mpr (Or.inr (List.mem_append.mpr (Or.inl f)))⟩
  · obtain ⟨t,g,f⟩ := owned _ _ p
    exact ⟨t,g,List.mem_append.mpr (Or.inr (List.mem_append.mpr (Or.inr f)))⟩

def enlarged : RegionMass.Region := fun x => Expanded.covered x ∨ area selected x

theorem merged : RegionMass.HasMass enlarged 106839965237792 ∧ RegionMass.Sound enlarged 23 := by
  constructor
  · apply RegionMass.disjoint resultAll.1 NearReverse.result.1
    intro x p q
    obtain ⟨s,a,hs⟩ := ownedPrior x p
    obtain ⟨t,b,ht⟩ := owned _ _ q
    exact (List.nodup_append.mp distinctAll).2.2 _ hs _ ht
      (preserved ((overlap s t).mp ⟨x,a,b⟩)).symm
  · intro x h
    exact h.elim (resultAll.2 x) (NearReverse.result.2 x)

theorem remainder : RegionMass.HasMass (fun n => RegionMass.domain n ∧ ¬ enlarged n)
    31408133272354914762208 := (RegionMass.residual merged.1 merged.2).1

#print axioms remainder
#print axioms merged
end Fto.Lower.NearReverse
