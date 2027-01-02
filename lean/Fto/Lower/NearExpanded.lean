import Fto.Lower.NearChunks
namespace Fto.Lower.NearRectangle.Expanded
set_option maxRecDepth 50000
set_option maxHeartbeats 5000000
def extra := (batch0 ++ batch1 ++ batch2 ++ batch3 ++ batch4 ++ batch5 ++ batch6 ++ batch7 ++ batch8 ++ batch9 ++ batch10).map build
def labels := keys0 ++ keys1 ++ keys2 ++ keys3 ++ keys4 ++ keys5 ++ keys6 ++ keys7 ++ keys8 ++ keys9 ++ keys10

theorem checked : extra.map label = labels := by
  simp only [extra,labels,List.map_append,audit0,audit1,audit2,audit3,audit4,audit5,audit6,audit7,audit8,audit9,audit10]

theorem validExtra : ∀ i ∈ extra, valid i := by
  have allValid : ∀ k : Fin 104, valid (bank[k.val]!) := by decide +kernel
  intro i hi
  obtain ⟨k,_,rfl⟩ := List.mem_map.mp hi
  exact allValid k.1

theorem distinctExtra : (old ++ (fresh ++ extra.map label)).Nodup := by
  rw [checked]
  apply (perm 7100 old (fresh ++ labels)).nodup_iff.mp
  apply (CheckerRectangle.strict _ ?_).imp (fun e => Nat.ne_of_lt e)
  decide +kernel

theorem extraResult : RegionMass.HasMass (area extra) 44250506846624 ∧
    RegionMass.Sound (area extra) 23 := by
  have h := compile extra validExtra (List.nodup_append.mp (List.nodup_append.mp distinctExtra).2.1).2.1
  rw [show extra.length = 4117 by decide +kernel] at h
  exact h

#print axioms extraResult
end Fto.Lower.NearRectangle.Expanded
