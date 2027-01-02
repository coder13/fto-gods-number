import Fto.Model
namespace Fto.Construct23.Lift78.Part0
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s1 : State := readSite 0x2b2a2a28272a262929282728272b2b262926252425242524211d23221f201e1c1b1a1918030004010605070201040207000305060602040007050301
def w1 : List Move := [2,15,9,8,5,0,13,4,8,1,8,12,8,13,14,10,0,4,0,5,8,1]
theorem receipt1 : within s1 23 := by
  refine ⟨w1, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s1 w1 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s17 : State := readSite 0x28272a2b272a252929282a28272b2b262426252925242624201d22231f211e1c1b1a1918070104020605070201070503050600030602040003000401
def w17 : List Move := [2,7,13,1,8,1,0,12,5,2,0,4,5,9,3,12,2,0,5,10,1,13,9]
theorem receipt17 : within s17 23 := by
  refine ⟨w17, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s17 w17 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s18 : State := readSite 0x28272a2b272a252929282a28272b2b262426252925242624201d22231f211e1c1b1a1918030107050305060000040103010402070602040006050702
def w18 : List Move := [2,6,13,0,9,0,5,1,11,1,5,3,2,8,4,11,1,10,1,8,2,0,9]
theorem receipt18 : within s18 23 := by
  refine ⟨w18, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s18 w18 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s19 : State := readSite 0x2a2b2a27282729242928282b272a2b262629252526242425201d22231f211e1c1b1a1918040006020705030105070206000401030600030504020701
def w19 : List Move := [1,0,6,8,5,8,2,0,7,2,9,14,15,10,5,9,8,12,2,1,0,2]
theorem receipt19 : within s19 23 := by
  refine ⟨w19, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s19 w19 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s20 : State := readSite 0x2a2b2a27282729242928282b272a2b262629252526242425201d22231f211e1c1b1a1918070503010701040202060507000602040300040106000305
def w20 : List Move := [10,5,7,0,9,0,9,2,13,4,8,14,13,1,5,1,11,9,11,13,1,8]
theorem receipt20 : within s20 23 := by
  refine ⟨w20, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s20 w20 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s37 : State := readSite 0x2a2b2a272a2729292428282b27282b252626262525292424231d21201f221e1c1b1a1918060507020300040101040207050600030705030104000602
def w37 : List Move := [13,6,4,6,3,13,3,6,4,11,0,14,5,7,4,6,12,8,15,6,11,4,14]
theorem receipt37 : within s37 23 := by
  refine ⟨w37, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s37 w37 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
#print axioms receipt1
end Fto.Construct23.Lift78.Part0
