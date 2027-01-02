import Fto.Lower.NearPair
namespace Fto.Lower.NearPair
open NearRectangle
set_option maxRecDepth 8192
set_option maxHeartbeats 2000000
def panel : List Input := [
  ⟨4,11,14,71⟩,
  ⟨4,14,11,71⟩,
  ⟨6,11,15,49⟩,
  ⟨6,15,11,49⟩,
  ⟨11,4,14,71⟩,
  ⟨11,6,15,49⟩,
  ⟨11,15,6,49⟩,
  ⟨11,14,4,71⟩,
  ⟨15,6,11,49⟩,
  ⟨15,11,6,49⟩,
  ⟨14,4,11,71⟩,
  ⟨14,11,4,71⟩]

theorem common : ∀ i ∈ panel, label i = 10128450465 := by
  exact fun i h => of_decide_eq_true (List.all_eq_true.mp
    (by decide +kernel : panel.all (fun t => decide (label t = 10128450465)) = true) i h)

theorem twelve : RegionMass.HasMass (area panel) 128978888064 ∧ RegionMass.Sound (area panel) 23 := by
  apply joint
  · exact fun i h => of_decide_eq_true (List.all_eq_true.mp
      (by decide +kernel : panel.all (fun t => decide (valid t)) = true) i h)
  · decide +kernel

#print axioms common
#print axioms twelve
end Fto.Lower.NearPair
