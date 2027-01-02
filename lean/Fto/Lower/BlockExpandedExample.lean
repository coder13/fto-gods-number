import Fto.Lower.BlockFingerprint
import Fto.Lower.BlockExample

namespace Fto.Lower.BlockRelabel
open BlockLadder BlockExample

def inputs := [root 2 x,root 0 z]

theorem independent : (fingerprints (images inputs)).Nodup := by decide +kernel

theorem expandedExample :
    RegionMass.HasMass (unionOf (images inputs)) 44789760 ∧
    RegionMass.Sound (unionOf (images inputs)) 23 := by
  apply fingerprintMass independent
  intro s h
  simp [inputs] at h
  rcases h with rfl|rfl
  · exact first
  · exact second

#print axioms expandedExample
end Fto.Lower.BlockRelabel
